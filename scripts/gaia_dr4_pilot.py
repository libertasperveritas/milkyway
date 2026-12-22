#!/usr/bin/env python3
"""Reproducible Gaia DR3 -> DR4 crossmatch pilot for the VR-Milkyway app.

Run expanded validation (up to 9,999 unique IDs):
  python scripts/gaia_dr4_pilot.py --data-dir wip/mw --sample-per-set 3333

The pilot samples existing Gaia IDs evenly from the app's near/far/mc datasets.
It does not modify app data. Results are written to gaia-dr4-pilot/.
"""
from __future__ import annotations

import argparse
import base64
import csv
import json
import random
import struct
import time
import urllib.parse
import urllib.request
from pathlib import Path

TAP_ENDPOINTS = ("https://gaia.aip.de/tap", "https://gea.esac.esa.int/tap-server/tap")


def read_sample_ids(data_dir: Path, per_set: int):
    meta = json.loads((data_dir / "meta.json").read_text(encoding="utf-8"))
    samples = {}
    for key in ("near", "far", "mc"):
        raw = base64.b64decode((data_dir / f"{key}.b64.txt").read_bytes())
        count = meta[key]["count"]
        offsets = {}
        offset = 0
        sizes = {"f32": 4, "u32": 4, "u16": 2, "u8": 1}
        for col in meta[key]["columns"]:
            offsets[col["name"]] = (offset, col["type"])
            offset += count * sizes[col["type"]]
        hi_off, hi_type = offsets["sid_hi"]
        lo_off, lo_type = offsets["sid_lo"]
        if hi_type != "u32" or lo_type != "u32":
            raise RuntimeError(f"Unexpected Gaia ID type in {key}")
        if len(raw) != meta[key]["bytes"]:
            raise RuntimeError(f"Binary length mismatch in {key}")
        n = min(per_set, count)
        # Deterministic, evenly spaced sampling avoids favoring only the first
        # records and makes reruns directly comparable.
        indices = sorted({round(i * (count - 1) / max(1, n - 1)) for i in range(n)})
        ids = []
        for i in indices:
            hi = struct.unpack_from("<I", raw, hi_off + i * 4)[0]
            lo = struct.unpack_from("<I", raw, lo_off + i * 4)[0]
            source_id = (hi << 32) | lo
            if source_id:
                ids.append(source_id)
        samples[key] = ids
    return samples


def request_with_retry(url, data=None, headers=None, timeout=120, attempts=5):
    last_error = None
    for attempt in range(attempts):
        try:
            req = urllib.request.Request(url, data=data, headers=headers or {}, method="POST" if data else "GET")
            return urllib.request.urlopen(req, timeout=timeout)
        except Exception as exc:
            last_error = exc
            if attempt + 1 == attempts:
                break
            time.sleep(min(60, 2 ** attempt))
    raise RuntimeError(f"Request failed after {attempts} attempts: {url}: {last_error}") from last_error


def run_tap(query: str, output: Path, timeout_seconds: int = 1800):
    form = urllib.parse.urlencode({
        "REQUEST": "doQuery", "LANG": "ADQL", "FORMAT": "csv",
        "QUERY": query, "PHASE": "RUN",
    }).encode()
    headers = {
        "Content-Type": "application/x-www-form-urlencoded",
        "User-Agent": "VR-Werkstatt-Gaia-DR4-pilot/1.0",
    }
    submission_errors = []
    job_url = None
    for tap_endpoint in TAP_ENDPOINTS:
        try:
            with request_with_retry(tap_endpoint.rstrip("/") + "/async", data=form, headers=headers) as response:
                job_url = response.geturl().rstrip("/")
                location = response.headers.get("Location")
                if location:
                    job_url = urllib.parse.urljoin(job_url + "/", location).rstrip("/")
            if not job_url.endswith("/async"):
                print(f"Accepted TAP job by {tap_endpoint}")
                break
        except Exception as exc:
            submission_errors.append(f"{tap_endpoint}: {exc}")
            print(f"TAP endpoint unavailable, trying fallback: {tap_endpoint}: {exc}")
    if not job_url or job_url.endswith("/async"):
        raise RuntimeError("All Gaia TAP endpoints failed: " + " | ".join(submission_errors))
    if job_url.endswith("/async"):
        raise RuntimeError("Gaia@AIP TAP did not return a UWS job URL.")

    deadline = time.time() + timeout_seconds
    while time.time() < deadline:
        with request_with_retry(job_url + "/phase", timeout=60) as response:
            phase = response.read().decode("ascii", "replace").strip().upper()
        if phase == "COMPLETED":
            break
        if phase in ("ERROR", "ABORTED"):
            with request_with_retry(job_url + "/error", timeout=60) as response:
                detail = response.read().decode("utf-8", "replace")
            raise RuntimeError(f"Gaia@AIP TAP job {phase}: {detail[:2000]}")
        time.sleep(5)
    else:
        raise TimeoutError(f"Gaia@AIP TAP job exceeded {timeout_seconds} seconds: {job_url}")

    with request_with_retry(job_url + "/results/result", timeout=300) as response:
        data = response.read()
    if not data:
        raise RuntimeError("Gaia@AIP TAP returned an empty result.")
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_bytes(data)
    return job_url


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--data-dir", type=Path, default=Path("wip/mw"))
    parser.add_argument("--out", type=Path, default=Path("gaia-dr4-pilot"))
    parser.add_argument("--sample-per-set", type=int, default=3333)
    parser.add_argument("--batch-size", type=int, default=100)
    parser.add_argument("--timeout", type=int, default=1800)
    args = parser.parse_args()
    if not 1 <= args.sample_per_set <= 10000:
        parser.error("--sample-per-set must be between 1 and 10000")
    if not 1 <= args.batch_size <= 1000:
        parser.error("--batch-size must be between 1 and 1000")

    args.out.mkdir(parents=True, exist_ok=True)
    batch_dir = args.out / "batches"
    batch_dir.mkdir(parents=True, exist_ok=True)
    samples = read_sample_ids(args.data_dir, args.sample_per_set)
    all_ids = sorted(set().union(*[set(v) for v in samples.values()]))
    print("Sample sizes:", {k: len(v) for k, v in samples.items()}, "unique union:", len(all_ids))
    if not all_ids:
        raise RuntimeError("No Gaia source IDs found in pilot sample.")

    # Small, persistent batches make the TAP workload gentler and resumable.
    results = []
    batch_size = args.batch_size
    total_batches = (len(all_ids) + batch_size - 1) // batch_size
    for batch_number, start in enumerate(range(0, len(all_ids), batch_size), start=1):
        batch = all_ids[start:start + batch_size]
        batch_file = batch_dir / f"crossmatch_batch_{batch_number:04d}.csv"
        if batch_file.exists():
            try:
                with batch_file.open("r", encoding="utf-8-sig", newline="") as stream:
                    reader = csv.DictReader(stream)
                    if not {"dr3_source_id", "dr4_source_id"}.issubset(set(reader.fieldnames or [])):
                        raise ValueError("Cached batch has an unexpected CSV header")
                    batch_rows = list(reader)
                results.extend(batch_rows)
                print(f"Reused saved batch {batch_number}/{total_batches}: {len(batch)} IDs, {len(batch_rows)} rows")
                continue
            except Exception as exc:
                print(f"Discarding invalid saved batch {batch_number}: {exc}")
                batch_file.unlink(missing_ok=True)

        id_list = ",".join(str(x) for x in batch)
        query = f"""
SELECT n.dr3_source_id, n.source_id AS dr4_source_id,
       n.probable_match, n.angular_distance, n.magnitude_difference,
       s.ra, s.dec, s.parallax, s.parallax_error, s.parallax_over_error,
       s.pmra, s.pmdec, s.radial_velocity, s.phot_g_mean_mag, s.bp_rp,
       s.ruwe, s.teff, s.mh, s.distance_gspphot
FROM gaiadr4.dr3_neighbourhood AS n
JOIN gaiadr4.gaia_source AS s ON s.source_id = n.source_id
WHERE n.dr3_source_id IN ({id_list})
"""
        run_tap(query, batch_file, args.timeout)
        with batch_file.open("r", encoding="utf-8-sig", newline="") as stream:
            batch_rows = list(csv.DictReader(stream))
        results.extend(batch_rows)
        print(f"Completed batch {batch_number}/{total_batches}: {len(batch)} IDs, {len(batch_rows)} rows, {batch_file.stat().st_size} bytes")

    sample_sets = {k: set(v) for k, v in samples.items()}
    rows_by_dr3 = {}
    for row in results:
        try:
            dr3_id = int(row["dr3_source_id"])
        except (KeyError, ValueError):
            continue
        rows_by_dr3.setdefault(dr3_id, []).append(row)

    summary = {
        "catalogue": "Gaia DR4, gaiadr4.dr3_neighbourhood JOIN gaiadr4.gaia_source",
        "sample_method": "Deterministic evenly spaced sample from each app Gaia DR3 binary set",
        "sample_per_set_requested": args.sample_per_set,
        "sampled_ids_by_set": {k: len(v) for k, v in samples.items()},
        "unique_sampled_dr3_ids": len(all_ids),
        "dr3_ids_with_any_dr4_counterpart": sum(1 for x in all_ids if x in rows_by_dr3),
        "dr3_ids_with_probable_match": sum(
            1 for x in all_ids if any(r.get("probable_match", "").lower() == "true" for r in rows_by_dr3.get(x, []))
        ),
        "dr3_ids_without_returned_counterpart": sum(1 for x in all_ids if x not in rows_by_dr3),
        "dr3_ids_with_multiple_dr4_candidates": sum(1 for x in all_ids if len(rows_by_dr3.get(x, [])) > 1),
        "returned_crossmatch_rows": len(results),
        "probable_match_rows": sum(1 for r in results if r.get("probable_match", "").lower() == "true"),
        "radial_velocity_present_rows": sum(1 for r in results if r.get("radial_velocity", "").strip()),
        "teff_present_rows": sum(1 for r in results if r.get("teff", "").strip()),
        "warning": "Pilot crossmatch only. Not a complete DR4 census and not a discovery claim.",
    }
    args.out.mkdir(parents=True, exist_ok=True)
    with (args.out / "crossmatch.csv").open("w", encoding="utf-8", newline="") as stream:
        fields = ["app_dataset", "dr3_source_id", "dr4_source_id", "probable_match",
                  "angular_distance", "magnitude_difference", "ra", "dec", "parallax",
                  "parallax_error", "parallax_over_error", "pmra", "pmdec",
                  "radial_velocity", "phot_g_mean_mag", "bp_rp", "ruwe", "teff", "mh",
                  "distance_gspphot"]
        writer = csv.DictWriter(stream, fieldnames=fields, extrasaction="ignore")
        writer.writeheader()
        for dr3_id in all_ids:
            set_names = [k for k, ids in sample_sets.items() if dr3_id in ids]
            for row in rows_by_dr3.get(dr3_id, []):
                writer.writerow({"app_dataset": ";".join(set_names), **row})
    (args.out / "summary.json").write_text(json.dumps(summary, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(summary, indent=2))
    print("Wrote", args.out / "summary.json", "and", args.out / "crossmatch.csv")


if __name__ == "__main__":
    main()
