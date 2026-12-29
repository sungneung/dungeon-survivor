#!/usr/bin/env python3
"""Build the per-resource manifest for the Android 2.0+ game updater."""
import hashlib
import json
from pathlib import Path
import re
import sys

ROOT = Path(__file__).resolve().parent.parent
GAME = ROOT / "game"
DEST = ROOT / "updates" / "manifest.json"
VERSION = int(sys.argv[1])
if VERSION < 15:
    raise SystemExit("Schema 2 content starts at version 15")
files = [GAME / "index.html", *sorted((GAME / "assets").iterdir())]
entries = []
for file in files:
    path = file.relative_to(GAME).as_posix()
    if not file.is_file() or not (path == "index.html" or re.fullmatch(r"assets/[A-Za-z0-9][A-Za-z0-9_-]*\.(webp|png|jpg|jpeg|mp3|ogg|wav|woff2)", path)):
        raise SystemExit(f"Invalid resource: {path}")
    data = file.read_bytes()
    limit = (3 if path == "index.html" else 24) * 1024 * 1024
    if not 0 < len(data) <= limit:
        raise SystemExit(f"Resource size limit exceeded: {path}")
    if path == "index.html" and (b"<html" not in data.lower() or b"</html>" not in data.lower()):
        raise SystemExit("Invalid HTML")
    entries.append(dict(path=path, size=len(data), sha256=hashlib.sha256(data).hexdigest()))
total = sum(x["size"] for x in entries)
if not 0 < len(entries) <= 160 or total > 128*1024*1024:
    raise SystemExit("Package limit exceeded")
payload = (json.dumps(dict(schema=2, version=VERSION, files=entries), ensure_ascii=False, indent=2) + "\n").encode()
if len(payload)>256*1024: raise SystemExit("Manifest too large")
if DEST.exists():
    previous = json.loads(DEST.read_bytes())
    if VERSION < previous["version"] or (VERSION == previous["version"] and previous != json.loads(payload)):
        raise SystemExit("Increase the content version before modifying resources")
DEST.write_bytes(payload)
(GAME / "manifest.json").write_bytes(payload)
print(f"v{VERSION}: {len(entries)} files, {total:,} bytes; manifest {len(payload):,} bytes")
