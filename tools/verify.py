"""Check the portable projection, its script integrity, and the original construction."""
from base64 import b64decode, b64encode
from hashlib import sha256
from html.parser import HTMLParser
from math import hypot, isclose, sqrt
from pathlib import Path
from tempfile import TemporaryDirectory
from zipfile import ZipFile
import subprocess
import sys
import xml.etree.ElementTree as ET


ROOT = Path(__file__).resolve().parents[1]
STAGES = (1, 2, 14)
PLATES = ("01-one-pair.png", "02-two-pairs.png", "03-fourteen-pairs.png")


def require(condition, reason):
    if not condition:
        raise SystemExit(reason)


class Page(HTMLParser):
    def __init__(self):
        super().__init__()
        self.resources = []
        self.anchors = set()
        self.downloads = []
        self.stages = []
        self.rates = []
        self.modes = []
        self.pressure_sides = []
        self.speed_limits = {}
        self.script_blocks = []
        self.in_script = False
        self.policy = ""

    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        if "id" in attrs:
            self.anchors.add(attrs["id"])
        for key in ("src", "href"):
            if key in attrs:
                if tag == "a" and key == "href" and "download" in attrs:
                    self.downloads.append(attrs[key])
                else:
                    self.resources.append(attrs[key])
        if tag == "button" and "data-pair-count" in attrs:
            self.stages.append(int(attrs["data-pair-count"]))
        if tag == "button" and "data-hz" in attrs:
            self.rates.append(int(attrs["data-hz"]))
        if tag == "button" and "data-mode" in attrs:
            self.modes.append(attrs["data-mode"])
        if tag == "button" and "data-side" in attrs:
            self.pressure_sides.append(attrs["data-side"])
        if tag == "input" and attrs.get("id") in ("lx-a", "lx-b"):
            self.speed_limits[attrs["id"]] = (attrs.get("min"), attrs.get("max"))
        if tag == "meta" and attrs.get("http-equiv", "").lower() == "content-security-policy":
            self.policy = attrs["content"]
        if tag == "script":
            self.in_script = True
            self.script_blocks.append("")

    def handle_endtag(self, tag):
        if tag == "script":
            self.in_script = False

    def handle_data(self, data):
        if self.in_script:
            self.script_blocks[-1] += data


def check_policy(page):
    require(len(page.script_blocks) == 1, "Expected one self-contained simulator script.")
    digest = b64encode(sha256(page.script_blocks[0].encode()).digest()).decode()
    directives = {directive.strip() for directive in page.policy.split(";")}
    for expected in ("default-src 'none'", "connect-src 'none'", f"script-src 'sha256-{digest}'"):
        require(expected in directives, f"Missing or changed offline policy: {expected}")


def check_order():
    lab = ROOT / "pulse-order.html"
    page = Page()
    page.feed(lab.read_text(encoding="utf-8"))
    page.close()
    check_policy(page)
    require("index.html#lumix-projection" in page.resources, "Missing return to Spin and pressure.")
    require(all(url.startswith("data:") or url in ("index.html#lumix-projection", "through-zero.html", "let-go.html") or
                (url.startswith("#") and url[1:] in page.anchors) for url in page.resources),
            "Unexpected pulse-order resource.")
    require(page.modes == ["0", "1", "2"], "Expected the original link and both probe controls.")
    release = ROOT / "let-go.html"
    experiment = Page()
    experiment.feed(release.read_text(encoding="utf-8"))
    experiment.close()
    check_policy(experiment)
    require(set(experiment.resources) == {"data:,", "index.html#lumix-projection", "pulse-order.html", "through-zero.html"},
            "Check release navigation and external resources.")
    require(experiment.downloads == [release.name], "Expected only the standalone release lab download.")
    require(experiment.modes == ["0", "1", "2"], "Missing a release comparison.")
    require(release.name in page.resources, "Missing link to Let go in Pulse order.")
    zero = ROOT / "through-zero.html"
    require("through-zero.html" in page.resources, "Missing link to the delay replay.")
    replay = Page()
    replay.feed(zero.read_text(encoding="utf-8"))
    replay.close()
    check_policy(replay)
    require(set(replay.resources) == {"data:,", "index.html#lumix-projection", "pulse-order.html", release.name},
            "Check replay navigation and external resources.")
    with TemporaryDirectory() as tmp:
        out = Path(tmp) / "index.html"
        subprocess.run([sys.executable, str(ROOT / "tools/export_public_model.py"),
                        str(out), "--with-download"], check=True)
        require((out.parent / lab.name).read_bytes() == lab.read_bytes(), "Stale public order lab.")
        require('href="pulse-order.html"' in out.read_text(encoding="utf-8"), "Missing lab in export.")
        require((out.parent / zero.name).read_bytes() == zero.read_bytes(), "Stale delay replay.")
        require((out.parent / release.name).read_bytes() == release.read_bytes(), "Stale release lab.")
        require('href="let-go.html"' in (out.parent / zero.name).read_text(encoding="utf-8"),
                "Missing release link in exported delay lab.")
        with ZipFile(out.with_name("lumix-spin-and-pressure.zip")) as archive:
            require(archive.read(lab.name) == lab.read_bytes(), "Offline lab differs from source.")
            require(archive.read(zero.name) == zero.read_bytes(), "Offline delay replay differs.")
            require(set(archive.namelist()) == {"index.html", lab.name, zero.name, release.name},
                    "Unexpected offline inventory.")
            require(archive.read(release.name) == release.read_bytes(), "Offline release lab differs.")
            offline = archive.read("index.html").decode()
            require('href="pulse-order.html"' in offline and 'href="through-zero.html"' in offline
                    and "How_we_reached_this.pdf" not in offline
                    and "lumix-spin-and-pressure.zip" not in offline, "Broken offline navigation.")


def check_page():
    page = Page()
    page.feed((ROOT / "index.html").read_text(encoding="utf-8"))
    page.close()
    require(tuple(page.stages) == STAGES, "The three stage controls do not match the drawings.")
    require(page.rates == [0, 30, 60, 120], "The live and fixed-rate buttons must be present.")
    require(page.modes == ["mirror", "compare"], "Both views of the simulator must be present.")
    require(page.pressure_sides == ["left", "right", "top", "bottom", "all"],
            "The pressure controls must cover each side and all sides together.")
    require(page.speed_limits == {"lx-a": ("0", "1000000"), "lx-b": ("0", "1000000")},
            "Both exact RPM controls must span the full range.")
    require(page.resources.count("pulse-order.html") == 1, "Expected one link to Pulse order.")
    require(page.resources.count("through-zero.html") == 1, "Expected one link to Through zero.")
    require(all(url.startswith(("data:", "#")) or url in ("pulse-order.html", "through-zero.html")
                for url in page.resources),
            "The page contains a resource reference outside itself.")
    require(all(url[1:] in page.anchors for url in page.resources if url.startswith("#")),
            "A link to a section on the live README is broken.")
    require({"lumix-projection", "project-notes", "from-a-point", "named-chain", "evidence"} <= page.anchors,
            "The live README must contain the simulator and all three research chapters.")
    require(page.downloads == ["How_we_reached_this.pdf"] and (ROOT / page.downloads[0]).is_file(),
            "The illustrated note must be available as an optional local download.")
    check_policy(page)
    embedded = {sha256(b64decode(url.partition(",")[2])).digest()
                for url in page.resources if url.startswith("data:image/png;base64,")}
    for name in PLATES:
        plain = (ROOT / "figures" / name).read_bytes()
        require(sha256(plain).digest() in embedded, f"The page does not contain the original {name}.")


def check_geometry():
    root = ET.parse(ROOT / "figures/03-fourteen-pairs.svg").getroot()
    ns = {"s": "http://www.w3.org/2000/svg"}
    pairs = root.findall("s:g/s:g", ns)
    require(len(pairs) == 14, "The vector drawing must contain fourteen pairs.")
    previous = None
    for i, pair in enumerate(pairs, start=1):
        circle = pair.find("s:circle", ns)
        square = pair.find("s:rect", ns)
        require(circle is not None and square is not None, f"Missing geometry at pair {i}.")
        cx, cy, radius = (float(circle.attrib[k]) for k in ("cx", "cy", "r"))
        x, y, w, h = (float(square.attrib[k]) for k in ("x", "y", "width", "height"))
        require(isclose(cx, 0, abs_tol=1e-10) and isclose(cy, 0, abs_tol=1e-10)
                and isclose(w, h) and radius > 0 and w > 0, f"Shape or center mismatch at pair {i}.")
        for px in (x, x+w):
            for py in (y, y+h):
                require(isclose(hypot(px-cx, py-cy), radius), f"Corner misses the rim at pair {i}.")
        if previous is not None:
            require(isclose(radius, previous/sqrt(2)), f"Circle misses the preceding midpoints at pair {i}.")
        previous = radius


if __name__ == "__main__":
    check_page()
    check_geometry()
    check_order()
    print("OK: four labs, original plates, geometry, offline policies and the four-page ZIP.")
