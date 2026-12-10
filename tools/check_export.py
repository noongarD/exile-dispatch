"""Check whether GGG published a newer passive tree export than the one in data/ggg-export.

Usage:  python tools/check_export.py
Exit code 0 = up to date, 10 = newer export available, 2 = network or format error.
Reads only the public GitHub API (no token). Uses the Python standard library only.
"""
import json, pathlib, sys, urllib.request

REPO = "grindinggear/poe2-skilltree-export"
HERE = pathlib.Path(__file__).resolve().parent.parent
local = (HERE / "data" / "ggg-export" / "VERSION").read_text().split()
local_ver, local_sha = local[0], local[1]

try:
    req = urllib.request.Request(f"https://api.github.com/repos/{REPO}/commits?per_page=1",
                                 headers={"User-Agent": "exile-dispatch-check"})
    latest = json.load(urllib.request.urlopen(req, timeout=20))[0]
except Exception as e:  # network down, rate limit, unexpected format
    print("Could not read the export repo:", e)
    sys.exit(2)

ver = latest["commit"]["message"].strip().splitlines()[0]
sha = latest["sha"][:7]
print(f"local: {local_ver} ({local_sha})   latest: {ver} ({sha})")
if sha == local_sha:
    print("Up to date.")
    sys.exit(0)
print("Newer export available. Steps are in tools/REFRESH.md.")
sys.exit(10)
