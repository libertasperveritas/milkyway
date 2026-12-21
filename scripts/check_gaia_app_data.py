#!/usr/bin/env python3
"""Offline, read-only integrity audit for the app's Gaia DR3 ID datasets."""
from __future__ import annotations

import argparse
import base64
import csv
import json
import struct
from collections import Counter
from pathlib import Path


def load_ids(data_dir: Path, key: str) -> list[int]:
    meta = json.loads((data_dir / "meta.json").read_text(encoding="utf-8"))
    entry = meta[key]
    count = int(entry["count"])
    offsets: dict[str, tuple[int, str]] = {}
    offset = 0
    sizes = {"f32": 4, "u32": 4, "u16": 2, "u8": 1}
    for col in entry["columns"]:
        if col["type"] not in sizes:
            raise RuntimeError(f"{key}: unsupported column type {col['type']}")
        offsets[col["name"]] = (offset, col["type"])
        offset += count * sizes[col["type"]]
    for name in ("sid_hi", "sid_lo"):
        if name not in offsets or offsets[name][1] != "u32":
            raise RuntimeError(f"{key}: missing or invalid {name} column")
    raw = base64.b64decode((data_dir / f"{key}.b64.txt").read_bytes(), validate=True)
    if len(raw) != int(entry["bytes"]) or len(raw) != offset:
        raise RuntimeError(f"{key}: binary length does not match metadata")
    hi_off, _ = offsets["sid_hi"]
    lo_off, _ = offsets["sid_lo"]
    return [
        (struct.unpack_from("<I", raw, hi_off + i * 4)[0] << 32)
        | struct.unpack_from("<I", raw, lo_off + i * 4)[0]
        for i in range(count)
    ]


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--data-dir", type=Path, default=Path("wip/mw"))
    parser.add_argument("--out", type=Path, default=Path("gaia-app-data-quality"))
    args = parser.parse_args()

    errors: list[dict[str, str]] = []
    warnings: list[dict[str, str]] = []
    datasets: dict[str, list[int]] = {}
    for key in ("near", "far", "mc"):
        ids = load_ids(args.data_dir, key)
        datasets[key] = ids
        duplicates = sum(n - 1 for n in Counter(ids).values() if n > 1)
        zeros = sum(value == 0 for value in ids)
        if duplicates:
            errors.append({"check": "duplicate_ids_within_dataset", "dataset": key,
                           "count": str(duplicates), "detail": "Repeated Gaia source IDs"})
        if zeros:
            errors.append({"check": "zero_source_ids", "dataset": key,
                           "count": str(zeros), "detail": "Zero-valued Gaia source IDs"})

    sets = {key: set(ids) for key, ids in datasets.items()}
    overlap_pairs = (("near", "far"), ("near", "mc"), ("far", "mc"))
    overlaps = {}
    overlap_rows = []
    for left, right in overlap_pairs:
        shared = sorted(sets[left] & sets[right])
        overlaps[f"{left}/{right}"] = len(shared)
        for source_id in shared:
            overlap_rows.append({"dataset_a": left, "dataset_b": right, "gaia_dr3_source_id": source_id})
        if shared:
            warnings.append({"check": "overlap_between_datasets", "dataset": f"{left}/{right}",
                             "count": str(len(shared)), "detail": "Shared IDs are reported, not removed"})

    report = {
        "status": "FAIL" if errors else ("WARN" if warnings else "PASS"),
        "read_only": True,
        "datasets": {
            key: {"rows": len(ids), "unique_ids": len(sets[key]),
                  "duplicate_rows": len(ids) - len(sets[key]),
                  "zero_ids": sum(value == 0 for value in ids)}
            for key, ids in datasets.items()
        },
        "cross_dataset_overlaps": overlaps,
        "overlap_detail_file": "overlap_ids.csv",
        "errors": errors,
        "warnings": warnings,
        "note": "Offline app-data integrity only; no DR4 matching and no data modification."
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
    with (args.out / "overlap_ids.csv").open("w", encoding="utf-8", newline="") as stream:
        writer = csv.DictWriter(stream, fieldnames=["dataset_a", "dataset_b", "gaia_dr3_source_id"])
        writer.writeheader()
        writer.writerows(overlap_rows)
    print(json.dumps(report, indent=2))
    print(f"Detailed shared-ID list: {args.out / 'overlap_ids.csv'} ({len(overlap_rows)} rows)")
    return 1 if errors else 0


if __name__ == "__main__":
    raise SystemExit(main())
