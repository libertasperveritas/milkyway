#!/usr/bin/env python3
"""Reusable integrity checks for Gaia DR3 app data and DR4 pilot crossmatches.

Checks are read-only: no application data is changed or repaired automatically.
Exit code 1 is reserved for integrity errors that make the pilot unsafe to use.
"""
from __future__ import annotations

import argparse
import base64
import csv
import json
import math
import struct
from collections import Counter, defaultdict
from pathlib import Path


def load_ids(data_dir: Path, key: str) -> list[int]:
    meta = json.loads((data_dir / "meta.json").read_text(encoding="utf-8"))
    entry = meta[key]
    count = int(entry["count"])
    offsets: dict[str, tuple[int, str]] = {}
    offset = 0
    sizes = {"f32": 4, "u32": 4, "u16": 2, "u8": 1}
    for col in entry["columns"]:
        offsets[col["name"]] = (offset, col["type"])
        offset += count * sizes[col["type"]]
    if "sid_hi" not in offsets or "sid_lo" not in offsets:
        raise RuntimeError(f"{key}: Gaia source-ID columns are missing")
    hi_off, hi_type = offsets["sid_hi"]
    lo_off, lo_type = offsets["sid_lo"]
    if hi_type != "u32" or lo_type != "u32":
        raise RuntimeError(f"{key}: unexpected Gaia source-ID types")
    raw = base64.b64decode((data_dir / f"{key}.b64.txt").read_bytes())
    if len(raw) != int(entry["bytes"]):
        raise RuntimeError(f"{key}: binary length does not match meta.json")
    return [
        (struct.unpack_from("<I", raw, hi_off + i * 4)[0] << 32)
        | struct.unpack_from("<I", raw, lo_off + i * 4)[0]
        for i in range(count)
    ]


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--data-dir", type=Path, default=Path("wip/mw"))
    parser.add_argument("--pilot-dir", type=Path, default=Path("gaia-dr4-pilot"))
    parser.add_argument("--out", type=Path, default=Path("gaia-data-quality"))
    args = parser.parse_args()

    errors: list[dict[str, str]] = []
    warnings: list[dict[str, str]] = []
    sets: dict[str, list[int]] = {}
    for key in ("near", "far", "mc"):
        ids = load_ids(args.data_dir, key)
        sets[key] = ids
        counts = Counter(ids)
        repeated = sum(n - 1 for n in counts.values() if n > 1)
        zero_ids = sum(1 for value in ids if value == 0)
        if repeated:
            errors.append({"check": "duplicate_ids_within_dataset", "dataset": key,
                           "count": str(repeated), "detail": "Repeated Gaia IDs in source dataset"})
        if zero_ids:
            errors.append({"check": "zero_source_ids", "dataset": key,
                           "count": str(zero_ids), "detail": "Zero-valued Gaia source IDs"})
    set_ids = {key: set(values) for key, values in sets.items()}
    for left, right in (("near", "far"), ("near", "mc"), ("far", "mc")):
        overlap = set_ids[left] & set_ids[right]
        if overlap:
            warnings.append({"check": "overlap_between_datasets", "dataset": f"{left}/{right}",
                             "count": str(len(overlap)),
                             "detail": "Same DR3 source appears in both datasets; review before combining"})

    crossmatch_path = args.pilot_dir / "crossmatch.csv"
    summary_path = args.pilot_dir / "summary.json"
    if not crossmatch_path.exists() or not summary_path.exists():
        raise RuntimeError("Pilot crossmatch.csv or summary.json is missing")
    summary = json.loads(summary_path.read_text(encoding="utf-8"))
    rows: list[dict[str, str]] = []
    with crossmatch_path.open("r", encoding="utf-8-sig", newline="") as stream:
        rows = list(csv.DictReader(stream))

    rows_by_dr3: dict[int, list[dict[str, str]]] = defaultdict(list)
    for row in rows:
        try:
            rows_by_dr3[int(row["dr3_source_id"])].append(row)
        except (KeyError, ValueError):
            errors.append({"check": "invalid_dr3_id_in_export", "dataset": "",
                           "count": "1", "detail": "Export row has missing or invalid DR3 ID"})

    sample_per_set = int(summary.get("sample_per_set_requested", 0))
    if sample_per_set < 1:
        raise RuntimeError("Pilot summary has no valid sample_per_set_requested")
    sampled_sets: dict[str, set[int]] = {}
    for key, values in sets.items():
        n = min(sample_per_set, len(values))
        indices = sorted({round(i * (len(values) - 1) / max(1, n - 1)) for i in range(n)})
        sampled_sets[key] = {values[i] for i in indices if values[i]}
    expected_ids = set().union(*sampled_sets.values())
    returned_ids = set(rows_by_dr3)
    unknown_ids = returned_ids - expected_ids
    missing_rows = expected_ids - returned_ids
    if unknown_ids:
        errors.append({"check": "unexpected_dr3_ids_in_export", "dataset": "",
                       "count": str(len(unknown_ids)), "detail": "Export contains IDs absent from app data"})
    if missing_rows:
        # A missing counterpart is not automatically data loss; compare with the TAP summary.
        reported_no_match = int(summary.get("dr3_ids_without_returned_counterpart", -1))
        if reported_no_match != len(missing_rows):
            errors.append({"check": "crossmatch_accounting_mismatch", "dataset": "",
                           "count": str(len(missing_rows)),
                           "detail": "Missing IDs do not agree with the TAP summary"})
        else:
            warnings.append({"check": "no_dr4_counterpart", "dataset": "",
                             "count": str(len(missing_rows)),
                             "detail": "These DR3 IDs have no returned DR4 candidate; not silently discarded"})

    probable_by_dr3: dict[int, list[dict[str, str]]] = defaultdict(list)
    probable_dr4_to_dr3: dict[int, set[int]] = defaultdict(set)
    invalid_coords = 0
    for dr3_id, candidates in rows_by_dr3.items():
        for row in candidates:
            if row.get("probable_match", "").strip().lower() == "true":
                probable_by_dr3[dr3_id].append(row)
                try:
                    probable_dr4_to_dr3[int(row["dr4_source_id"])].add(dr3_id)
                except (KeyError, ValueError):
                    errors.append({"check": "invalid_dr4_id", "dataset": "",
                                   "count": "1", "detail": "Probable match has missing or invalid DR4 ID"})
                try:
                    ra, dec = float(row["ra"]), float(row["dec"])
                    if not (math.isfinite(ra) and math.isfinite(dec) and 0 <= ra < 360 and -90 <= dec <= 90):
                        invalid_coords += 1
                except (KeyError, ValueError, TypeError):
                    invalid_coords += 1
    multi_probable = sum(1 for values in probable_by_dr3.values() if len(values) > 1)
    if multi_probable:
        errors.append({"check": "multiple_probable_dr4_matches", "dataset": "",
                       "count": str(multi_probable),
                       "detail": "A DR3 source has more than one probable DR4 match"})
    reused_dr4 = sum(1 for ids in probable_dr4_to_dr3.values() if len(ids) > 1)
    if reused_dr4:
        errors.append({"check": "dr4_id_reused_by_multiple_dr3", "dataset": "",
                       "count": str(reused_dr4),
                       "detail": "A probable DR4 source is assigned to multiple DR3 sources"})
    if invalid_coords:
        errors.append({"check": "invalid_probable_match_coordinates", "dataset": "",
                       "count": str(invalid_coords),
                       "detail": "Probable match has missing or out-of-range RA/Dec"})

    ambiguous = sum(1 for dr3_id, candidates in rows_by_dr3.items()
                    if len(candidates) > 1 and len(probable_by_dr3.get(dr3_id, [])) != 1)
    if ambiguous:
        warnings.append({"check": "ambiguous_candidates", "dataset": "",
                         "count": str(ambiguous),
                         "detail": "Multiple candidates without exactly one probable match; do not auto-select"})
    no_probable = sum(1 for dr3_id in expected_ids if len(probable_by_dr3.get(dr3_id, [])) == 0)
    if no_probable:
        warnings.append({"check": "no_probable_match", "dataset": "",
                         "count": str(no_probable),
                         "detail": "No probable DR4 match; leave unresolved"})

    report = {
        "status": "FAIL" if errors else ("WARN" if warnings else "PASS"),
        "read_only": True,
        "app_dataset_counts": {key: len(values) for key, values in sets.items()},
        "unique_ids_by_dataset": {key: len(set(values)) for key, values in sets.items()},
        "cross_dataset_overlaps": {
            f"{left}/{right}": len(set_ids[left] & set_ids[right])
            for left, right in (("near", "far"), ("near", "mc"), ("far", "mc"))
        },
        "expected_unique_dr3_ids": len(expected_ids),
        "export_rows": len(rows),
        "dr3_ids_with_candidates": len(returned_ids),
        "dr3_ids_without_candidates": len(missing_rows),
        "dr3_ids_with_one_probable_match": sum(1 for x in expected_ids if len(probable_by_dr3.get(x, [])) == 1),
        "dr3_ids_with_multiple_probable_matches": multi_probable,
        "probable_dr4_ids_reused": reused_dr4,
        "invalid_probable_match_coordinates": invalid_coords,
        "errors": errors,
        "warnings": warnings,
        "note": "Cross-dataset overlaps and unresolved Gaia matches are reported, not automatically deleted or repaired."
    }
    args.out.mkdir(parents=True, exist_ok=True)
    (args.out / "report.json").write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    with (args.out / "issues.csv").open("w", encoding="utf-8", newline="") as stream:
        writer = csv.DictWriter(stream, fieldnames=["severity", "check", "dataset", "count", "detail"])
        writer.writeheader()
        for issue in errors:
            writer.writerow({"severity": "ERROR", **issue})
        for issue in warnings:
            writer.writerow({"severity": "WARNING", **issue})
    print(json.dumps(report, indent=2))
    return 1 if errors else 0


if __name__ == "__main__":
    raise SystemExit(main())
