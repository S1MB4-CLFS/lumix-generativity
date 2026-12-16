"""Embed the recorded scans in the portable page and refresh its script hash."""
from base64 import b64encode
import csv
from hashlib import sha256
from itertools import groupby
import json
from pathlib import Path
import re

ROOT = Path(__file__).resolve().parents[1]
RESULTS = ROOT / "experiments/through-zero/results"
PAGE = ROOT / "through-zero.html"


def rows(name):
    with (RESULTS / name).open(encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f))


def records():
    scan = sorted(rows("bands.csv"), key=lambda r: int(r["ms"]))
    assert [int(r["ms"]) for r in scan] == list(range(1700, 2151))
    assert all(r["pre"] == "00" for r in scan)
    bands = []
    for key, group in groupby(scan, lambda r: r["last"]):
        points = list(group)
        bands.append([int(points[0]["ms"]), int(points[-1]["ms"]), key])
    presets = {}
    for r in rows("stress.csv"):
        if r["block"] == "2" and r["j1"] == r["j3"] == "0" and r["j2"] != "0":
            assert r["pre"] == "00"
            presets.setdefault(r["delay"], {})[380 + int(r["j2"])] = [
                r["mid"], r["last"], float(r["max_error_deg"])]
    assert len(presets) == 4 and all(set(p) == {379, 381} for p in presets.values())
    return {"bands": bands, "presets": presets, "nominal": [
        [r["mid"], r["last"], float(r["pre_max_deg"])] for r in scan]}


def render(source):
    data = json.dumps(records(), sort_keys=True, separators=(",", ":"))
    page, count = re.subn(r"^const records = .*;$", "const records = " + data + ";",
                          source, flags=re.MULTILINE)
    assert count == 1
    js = page.split("<script>")[1].split("</script>")[0]
    digest = b64encode(sha256(js.encode()).digest()).decode()
    page, count = re.subn(r"script-src 'sha256-[^']+'", f"script-src 'sha256-{digest}'", page)
    assert count == 1
    return page


if __name__ == "__main__":
    PAGE.write_text(render(PAGE.read_text(encoding="utf-8")), encoding="utf-8")
