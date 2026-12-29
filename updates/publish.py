#!/usr/bin/env python3
"""Run from any directory: python3 updates/publish.py [version]."""
import base64, hashlib, json, re, sys
from pathlib import Path
root = Path(__file__).resolve().parents[1]
html = (root / "game/index.html").read_bytes()
release = root / "updates/game.json"
old = json.loads(release.read_text(encoding="utf-8"))["version"] if release.exists() else 0
version = int(sys.argv[1]) if len(sys.argv) > 1 else old + 1
if not old < version <= 2147483647: raise SystemExit("Version must increase")
if not 100 <= len(html) <= 3 * 1024 * 1024 or not re.search(br'<html\b',html,re.I) or b'</html>' not in html:
    raise SystemExit("Invalid or oversized HTML")
data = {"schema": 1, "version": version, "sha256": hashlib.sha256(html).hexdigest(),
        "html": base64.b64encode(html).decode("ascii")}
payload = json.dumps(data, indent=2) + "\n"
# GitHub Contents API returns base64 only for files up to 1 MB. Keep release within this limit.
if len(payload.encode()) > 1_000_000: raise SystemExit("Release exceeds GitHub Contents API size limit")
release.write_text(payload, encoding="utf-8")
print("Prepared content release", version, data["sha256"])
