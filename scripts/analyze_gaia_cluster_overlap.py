#!/usr/bin/env python3
"""Compare Hunt & Reffert (2024) cluster members with app Gaia DR3 IDs.

Run from repository root:
  python scripts/analyze_gaia_cluster_overlap.py --data-dir wip/mw

Uses only Python's standard library. VizieR TAP returns only the needed member
columns for high-quality open clusters. The script does not change app data.
"""
from __future__ import annotations

import argparse
import base64
import collections
import csv
import json
import struct
import time
import urllib.parse
import urllib.request
from pathlib import Path

TAP = "https://tapvizier.cds.unistra.fr/TAPVizieR/tap"
ADQL = """SELECT m.ID, m.Name, m.GaiaDR3, m.Prob, m.inrj, m.inrt
FROM "J/A+A/686/A42/members" AS m
JOIN "J/A+A/686/A42/clusters" AS c ON m.ID = c.ID
WHERE c.Type = 'o' AND c.CMDCl50 > 0.5 AND c.CST > 5"""


def read_existing_gaia_ids(data_dir: Path):
    meta = json.loads((data_dir / "meta.json").read_text(encoding="utf-8"))
    ids_by_set = {}
    for key in ("near", "far", "mc"):
        raw = base64.b64decode((data_dir / f"{key}.b64.txt").read_bytes())
        offsets, offset = {}, 0
        for col in meta[key]["columns"]:
            offsets[col["name"]] = (offset, col["type"])
            offset += meta[key]["count"] * {"u32": 4, "u16": 2, "u8": 1}.get(col["type"], 4)
        hi_off, hi_type = offsets["sid_hi"]
        lo_off, lo_type = offsets["sid_lo"]
        if hi_type != "u32" or lo_type != "u32":
            raise RuntimeError(f"Unexpected Gaia ID column types in {key}")
        if len(raw) != meta[key]["bytes"]:
            raise RuntimeError(f"Binary length mismatch for {key}: {len(raw)} != {meta[key]['bytes']}")
        ids = set()
        for i in range(meta[key]["count"]):
            hi = struct.unpack_from("<I", raw, hi_off + i * 4)[0]
            lo = struct.unpack_from("<I", raw, lo_off + i * 4)[0]
            if hi or lo:
                ids.add((hi, lo))
        ids_by_set[key] = ids
    return ids_by_set


def tap_query(cache: Path, refresh: bool) -> Path:
    """Submit an async VizieR TAP job and save its CSV result locally."""
    cache.mkdir(parents=True, exist_ok=True)
    result_path = cache / "high_quality_open_cluster_members.csv"
    if refresh and result_path.exists():
        result_path.unlink()
    if result_path.exists() and result_path.stat().st_size:
        return result_path

    form = urllib.parse.urlencode({
        "REQUEST": "doQuery", "LANG": "ADQL", "FORMAT": "csv",
        "QUERY": ADQL, "PHASE": "RUN",
    }).encode()
    req = urllib.request.Request(
        TAP + "/async", data=form,
        headers={"Content-Type": "application/x-www-form-urlencoded",
                 "User-Agent": "VR-Werkstatt-Gaia-audit/1.0"},
        method="POST",
    )
    with urllib.request.urlopen(req, timeout=120) as response:
        job_url = response.geturl().rstrip("/")
        location = response.headers.get("Location")
        if location:
            job_url = urllib.parse.urljoin(job_url + "/", location).rstrip("/")
    if job_url.endswith("/async"):
        raise RuntimeError("VizieR TAP did not return a job URL.")

    phase_url = job_url + "/phase"
    deadline = time.time() + 1800
    while time.time() < deadline:
        with urllib.request.urlopen(phase_url, timeout=60) as response:
            phase = response.read().decode("ascii", "replace").strip().upper()
        if phase == "COMPLETED":
            break
        if phase in ("ERROR", "ABORTED"):
            raise RuntimeError(f"VizieR TAP job ended with phase {phase}: {job_url}")
        time.sleep(5)
    else:
        raise TimeoutError("VizieR TAP query exceeded 30 minutes.")

    with urllib.request.urlopen(job_url + "/results/result", timeout=300) as response:
        data = response.read()
    if not data:
        raise RuntimeError("VizieR TAP returned an empty result.")
    result_path.write_bytes(data)
    return result_path


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--data-dir", type=Path, default=Path("wip/mw"))
    ap.add_argument("--cache", type=Path, default=Path(".cache/gaia-clusters"))
    ap.add_argument("--out", type=Path, default=Path("gaia-cluster-overlap"))
    ap.add_argument("--refresh", action="store_true", help="Run a fresh TAP query instead of using cached CSV.")
    args = ap.parse_args()

    print("Reading Gaia DR3 source IDs from existing binary datasets …")
    existing = read_existing_gaia_ids(args.data_dir)
    union = set().union(*existing.values())
    print("Existing Gaia IDs:", {k: len(v) for k, v in existing.items()}, "union:", len(union))

    csv_path = tap_query(args.cache, args.refresh)
    member_count_by_cluster = collections.Counter()
    cluster_names = {}
    ids_by_cluster = collections.defaultdict(set)
    all_member_ids = set()
    duplicate_membership_rows = 0
    prob_ge_05 = prob_ge_08 = in_jacobi = in_king = 0

    with csv_path.open("r", encoding="utf-8-sig", newline="") as stream:
        reader = csv.DictReader(stream)
        for row in reader:
            row = {str(k).strip().lower(): (v or "").strip() for k, v in row.items() if k}
            cluster_id = row.get("id", "")
            try:
                source_id = int(row["gaiadr3"])
            except (KeyError, ValueError):
                continue
            pair = ((source_id >> 32) & 0xFFFFFFFF, source_id & 0xFFFFFFFF)
            cluster_names[cluster_id] = row.get("name", "")
            member_count_by_cluster[cluster_id] += 1
            if pair in ids_by_cluster[cluster_id]:
                duplicate_membership_rows += 1
            ids_by_cluster[cluster_id].add(pair)
            all_member_ids.add(pair)

            try:
                probability = float(row.get("prob", ""))
            except ValueError:
                probability = None
            if probability is not None and probability >= 0.5: prob_ge_05 += 1
            if probability is not None and probability >= 0.8: prob_ge_08 += 1
            if row.get("inrj") == "1": in_jacobi += 1
            if row.get("inrt") == "1": in_king += 1

    matched_by_set = {
        key: sum(1 for pair in all_member_ids if pair in ids)
        for key, ids in existing.items()
    }
    matched_union_ids = set()
    for ids in existing.values():
        matched_union_ids.update(all_member_ids.intersection(ids))
    new_ids = all_member_ids - matched_union_ids

    args.out.mkdir(parents=True, exist_ok=True)
    cluster_csv = args.out / "cluster_overlap.csv"
    with cluster_csv.open("w", newline="", encoding="utf-8") as stream:
        writer = csv.writer(stream)
        writer.writerow(["cluster_id", "cluster_name", "member_rows", "unique_gaia_ids",
                         "already_in_app", "new_gaia_ids", "overlap_fraction"])
        for cid in sorted(ids_by_cluster, key=lambda x: cluster_names.get(x, x)):
            ids = ids_by_cluster[cid]
            overlap = sum(1 for pair in ids if pair in union)
            writer.writerow([cid, cluster_names.get(cid, ""), member_count_by_cluster[cid],
                             len(ids), overlap, len(ids) - overlap,
                             round(overlap / len(ids), 6) if ids else ""])

    summary = {
        "catalogue": "Hunt & Reffert 2024, VizieR J/A+A/686/A42",
        "selection": "Type=o, CMDCl50>0.5, CST>5",
        "selected_clusters_with_members": len(ids_by_cluster),
        "expected_high_quality_clusters": 3530,
        "existing_app_gaia_ids": {k: len(v) for k, v in existing.items()},
        "existing_app_gaia_id_union": len(union),
        "selected_member_rows": sum(member_count_by_cluster.values()),
        "selected_member_unique_gaia_ids": len(all_member_ids),
        "duplicate_membership_rows_within_selected_sample": duplicate_membership_rows,
        "unique_ids_already_in_app_union": len(matched_union_ids),
        "unique_ids_already_in_near": matched_by_set["near"],
        "unique_ids_already_in_far": matched_by_set["far"],
        "unique_ids_already_in_mc": matched_by_set["mc"],
        "unique_new_gaia_ids": len(new_ids),
        "membership_rows_prob_ge_0_5": prob_ge_05,
        "membership_rows_prob_ge_0_8": prob_ge_08,
        "membership_rows_inside_jacobi_radius": in_jacobi,
        "membership_rows_inside_king_tidal_radius": in_king,
        "cluster_detail_csv": str(cluster_csv),
        "caution": "ID overlap only; not a new astronomical discovery or a validation of cluster membership."
    }
    summary_path = args.out / "summary.json"
    summary_path.write_text(json.dumps(summary, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(json.dumps(summary, indent=2, ensure_ascii=False))
    if len(ids_by_cluster) != 3530:
        print(f"WARNING: expected 3530 selected clusters, received {len(ids_by_cluster)}.")
    print("Wrote:", summary_path, cluster_csv)


if __name__ == "__main__":
    main()
