#!/usr/bin/env python3
"""Compare Hunt & Reffert (2024) cluster members with the app's Gaia DR3 IDs.

Run from the repository root:
  python scripts/analyze_gaia_cluster_overlap.py --index wip/mw/index.html

Only Python's standard library is required. The script downloads the two CDS
fixed-width tables on first run and caches them in .cache/gaia-clusters/.
It does not modify application data.
"""
from __future__ import annotations

import argparse
import base64
import collections
import csv
import html.parser
import json
import struct
import urllib.request
from pathlib import Path

BASE = "https://cdsarc.cds.unistra.fr/ftp/J/A%2BA/686/A42/"
TABLES = {
    "clusters.dat": BASE + "clusters.dat",
    "members.dat": BASE + "members.dat",
}


class ScriptCollector(html.parser.HTMLParser):
    def __init__(self):
        super().__init__()
        self.current = None
        self.parts = {}
    def handle_starttag(self, tag, attrs):
        if tag.lower() == "script":
            attrs = dict(attrs)
            self.current = attrs.get("id")
            if self.current:
                self.parts[self.current] = []
    def handle_endtag(self, tag):
        if tag.lower() == "script":
            self.current = None
    def handle_data(self, data):
        if self.current:
            self.parts[self.current].append(data)


def read_embedded_datasets(index_path: Path):
    parser = ScriptCollector()
    parser.feed(index_path.read_text(encoding="utf-8"))
    if "embedded-meta" not in parser.parts:
        raise RuntimeError("embedded-meta script tag not found in index.html")
    meta = json.loads("".join(parser.parts["embedded-meta"]))
    ids_by_set = {}
    for key in ("near", "far", "mc"):
        tag = "embedded-" + key
        if tag not in parser.parts:
            raise RuntimeError(f"{tag} script tag not found")
        raw = base64.b64decode("".join(parser.parts[tag]).strip())
        columns = meta[key]["columns"]
        offsets, offset = {}, 0
        for col in columns:
            offsets[col["name"]] = (offset, col["type"])
            offset += meta[key]["count"] * {"u32": 4, "u16": 2, "u8": 1}.get(col["type"], 4)
        if "sid_hi" not in offsets or "sid_lo" not in offsets:
            raise RuntimeError(f"{key} has no sid_hi/sid_lo columns")
        hi_off, hi_type = offsets["sid_hi"]
        lo_off, lo_type = offsets["sid_lo"]
        if hi_type != "u32" or lo_type != "u32":
            raise RuntimeError(f"Unexpected Gaia ID column types in {key}")
        ids = set()
        for i in range(meta[key]["count"]):
            hi = struct.unpack_from("<I", raw, hi_off + i * 4)[0]
            lo = struct.unpack_from("<I", raw, lo_off + i * 4)[0]
            if hi or lo:
                ids.add((hi, lo))
        ids_by_set[key] = ids
    return ids_by_set


def get_table(name: str, cache: Path) -> Path:
    cache.mkdir(parents=True, exist_ok=True)
    path = cache / name
    if not path.exists():
        request = urllib.request.Request(TABLES[name], headers={"User-Agent": "VR-Werkstatt-Gaia-audit/1.0"})
        with urllib.request.urlopen(request, timeout=120) as response, path.open("wb") as target:
            while True:
                block = response.read(1024 * 1024)
                if not block:
                    break
                target.write(block)
    return path


def rows(path: Path):
    with path.open("r", encoding="ascii", errors="replace") as stream:
        for line in stream:
            if line.strip() and not line.startswith("#"):
                yield line.rstrip("\r\n")


def number(text: str):
    text = text.strip()
    if not text or text == "?":
        return None
    try:
        return float(text)
    except ValueError:
        return None


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--index", type=Path, default=Path("wip/mw/index.html"))
    ap.add_argument("--cache", type=Path, default=Path(".cache/gaia-clusters"))
    ap.add_argument("--out", type=Path, default=Path("gaia-cluster-overlap"))
    args = ap.parse_args()

    print("Reading existing Gaia DR3 source IDs from app data …")
    existing = read_embedded_datasets(args.index)
    union = set().union(*existing.values())
    print("Existing Gaia IDs:", {k: len(v) for k, v in existing.items()}, "union:", len(union))

    clusters_file = get_table("clusters.dat", args.cache)
    members_file = get_table("members.dat", args.cache)

    # CDS ReadMe byte positions are one-based and inclusive.
    selected_clusters = {}
    cluster_types = collections.Counter()
    for line in rows(clusters_file):
        if len(line) < 768:
            continue
        kind = line[280:281].strip()
        cluster_types[kind or "(blank)"] += 1
        cst = number(line[282:293])
        cmd50 = number(line[758:768])
        cluster_id = line[21:25].strip()
        # Hunt & Reffert high-quality open-cluster cut:
        # type=o, CMDCl50 > 0.5, astrometric CST > 5.
        if kind == "o" and cst is not None and cst > 5 and cmd50 is not None and cmd50 > 0.5:
            selected_clusters[cluster_id] = line[0:20].strip()

    if len(selected_clusters) != 3530:
        print(f"WARNING: expected 3530 high-quality open clusters; selected {len(selected_clusters)}.")
        print("Check the ReadMe version and selection definition before interpreting results.")

    member_count_by_cluster = collections.Counter()
    ids_by_cluster = collections.defaultdict(set)
    all_member_ids = set()
    duplicate_membership_rows = 0
    prob_ge_05 = prob_ge_08 = in_jacobi = in_king = 0
    matched_near = matched_far = matched_mc = matched_union = 0
    new_ids = set()

    for line in rows(members_file):
        if len(line) < 78:
            continue
        cluster_id = line[29:33].strip()
        if cluster_id not in selected_clusters:
            continue
        try:
            source_id = int(line[34:53].strip())
        except ValueError:
            continue
        hi, lo = (source_id >> 32) & 0xFFFFFFFF, source_id & 0xFFFFFFFF
        pair = (hi, lo)
        member_count_by_cluster[cluster_id] += 1
        if pair in ids_by_cluster[cluster_id]:
            duplicate_membership_rows += 1
        ids_by_cluster[cluster_id].add(pair)
        all_member_ids.add(pair)

        prob = number(line[58:78])
        if prob is not None and prob >= 0.5:
            prob_ge_05 += 1
        if prob is not None and prob >= 0.8:
            prob_ge_08 += 1
        if line[54:55].strip() == "1":
            in_jacobi += 1
        if line[56:57].strip() == "1":
            in_king += 1

    for pair in all_member_ids:
        hits = [key for key, ids in existing.items() if pair in ids]
        if hits:
            matched_union += 1
            if "near" in hits: matched_near += 1
            if "far" in hits: matched_far += 1
            if "mc" in hits: matched_mc += 1
        else:
            new_ids.add(pair)

    args.out.mkdir(parents=True, exist_ok=True)
    cluster_csv = args.out / "cluster_overlap.csv"
    with cluster_csv.open("w", newline="", encoding="utf-8") as stream:
        writer = csv.writer(stream)
        writer.writerow(["cluster_id", "cluster_name", "member_rows", "unique_gaia_ids",
                         "already_in_app", "new_gaia_ids", "overlap_fraction"])
        for cid, name in sorted(selected_clusters.items(), key=lambda item: item[1]):
            ids = ids_by_cluster[cid]
            overlap = sum(1 for pair in ids if pair in union)
            writer.writerow([cid, name, member_count_by_cluster[cid], len(ids),
                             overlap, len(ids) - overlap,
                             round(overlap / len(ids), 6) if ids else ""])

    summary = {
        "catalogue": "Hunt & Reffert 2024, VizieR J/A+A/686/A42",
        "selection": "Type=o, CMDCl50>0.5, CST>5",
        "selected_clusters": len(selected_clusters),
        "cluster_types_in_catalogue": dict(cluster_types),
        "existing_app_gaia_ids": {k: len(v) for k, v in existing.items()},
        "existing_app_gaia_id_union": len(union),
        "selected_member_unique_gaia_ids": len(all_member_ids),
        "duplicate_membership_rows_within_selected_sample": duplicate_membership_rows,
        "unique_ids_already_in_app_union": matched_union,
        "unique_ids_already_in_near": matched_near,
        "unique_ids_already_in_far": matched_far,
        "unique_ids_already_in_mc": matched_mc,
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
    print("Wrote:", summary_path, cluster_csv)


if __name__ == "__main__":
    main()
