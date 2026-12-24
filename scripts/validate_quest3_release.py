#!/usr/bin/env python3
"""Read-only preflight checks for the Milkyway Quest 3 release candidate."""
from __future__ import annotations

import base64
import json
import re
import subprocess
import tempfile
from pathlib import Path

ROOT = Path("wip/mw")
HTML = ROOT / "index.html"
META = ROOT / "meta.json"

if not HTML.is_file() or not META.is_file():
    raise SystemExit("FAIL: wip/mw/index.html or meta.json is missing")

html = HTML.read_text(encoding="utf-8")
meta = json.loads(META.read_text(encoding="utf-8"))

# Check the actual browser module's JavaScript syntax with Node, without executing it.
modules = re.findall(r'<script\s+type=["\']module["\']\s*>(.*?)</script>', html, re.I | re.S)
if len(modules) != 1:
    raise SystemExit(f"FAIL: expected exactly one inline module script, found {len(modules)}")

with tempfile.NamedTemporaryFile("w", suffix=".mjs", encoding="utf-8") as tmp:
    tmp.write(modules[0])
    tmp.flush()
    subprocess.run(["node", "--check", tmp.name], check=True)

# Validate every referenced dataset's Base64 payload and decoded byte length.
total_points = 0
total_bytes = 0
for name, info in meta.items():
    path = ROOT / f"{name}.b64.txt"
    if not path.is_file():
        raise SystemExit(f"FAIL: missing dataset file {path}")
    encoded = path.read_text(encoding="ascii").strip()
    try:
        decoded = base64.b64decode(encoded, validate=True)
    except Exception as exc:
        raise SystemExit(f"FAIL: invalid Base64 in {path}: {exc}") from exc
    expected = int(info["bytes"])
    if len(decoded) != expected:
        raise SystemExit(f"FAIL: {path}: decoded {len(decoded)} bytes, expected {expected}")
    if len(decoded) != sum(
        {"f32": 4, "u32": 4, "u16": 2, "u8": 1}[col["type"]] * int(info["count"])
        for col in info["columns"]
    ):
        raise SystemExit(f"FAIL: {path}: metadata columns/count do not match byte length")
    if not info.get("raw"):  # Bilddaten sind keine Punkte
        total_points += int(info["count"])
    total_bytes += len(decoded)

if total_points != 4_053_991:
    raise SystemExit(f"FAIL: unexpected total point count: {total_points}")

# Verify the app uses the external metadata/data loading path and its module map.
if "fetch('meta.json')" not in html or "importmap" not in html:
    raise SystemExit("FAIL: expected metadata fetch or ES module import map is missing")

print(f"PASS: JavaScript syntax valid; {len(meta)} datasets decoded and verified.")
print(f"PASS: {total_points:,} points; {total_bytes:,} binary bytes.")
