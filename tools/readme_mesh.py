"""Build the GitHub README's native STL viewer from the original fourteen-pair plate."""
from argparse import ArgumentParser
from math import cos, hypot, pi, sin
from pathlib import Path
from xml.etree import ElementTree


ROOT = Path(__file__).resolve().parents[1]
PLATE = ROOT / "figures/03-fourteen-pairs.svg"
BEGIN = "<!-- BEGIN interactive STL -->"
END = "<!-- END interactive STL -->"
SVG = "{http://www.w3.org/2000/svg}"


def coordinate(value):
    # The integer construction grid has 100 subdivisions per display unit.
    return f"{value / 100:.2f}".rstrip("0").rstrip(".")


def triangle(a, b, c):
    ux, uy, uz = (b[i] - a[i] for i in range(3))
    vx, vy, vz = (c[i] - a[i] for i in range(3))
    normal = (uy*vz - uz*vy, uz*vx - ux*vz, ux*vy - uy*vx)
    norm = hypot(*normal)
    if not norm:
        raise ValueError("Degenerate triangle in the drawing")
    direction = " ".join(f"{x / norm:.3g}" for x in normal)
    vertices = ["vertex " + " ".join(coordinate(v) for v in point) for point in (a, b, c)]
    return "\n".join([f"facet normal {direction}", "outer loop", *vertices, "endloop", "endfacet"])


def stroke(profile, radius, half_width):
    # Three tracks form a closed, very shallow ridge along the original ink line.
    depth = max(1, round(half_width / 3))
    tracks = [[(round(x * r), round(y * r), z) for x, y in profile]
              for r, z in ((radius+half_width, -depth), (radius, depth), (radius-half_width, -depth))]
    for outer, inner in zip(tracks, tracks[1:] + tracks[:1]):
        for i in range(len(profile)):
            j = (i + 1) % len(profile)
            yield triangle(outer[i], outer[j], inner[i])
            yield triangle(outer[j], inner[j], inner[i])


def drawing():
    pairs = ElementTree.parse(PLATE).getroot().findall(f"{SVG}g/{SVG}g")
    if len(pairs) != 14:
        raise ValueError("Expected the original fourteen circle-and-square pairs")
    scale = 10000 / float(pairs[0].find(f"{SVG}circle").get("r"))
    data = ["solid LUMIX"]
    square = [(1, 1), (-1, 1), (-1, -1), (1, -1)]
    for i, pair in enumerate(pairs):
        steps = 48 if i < 3 else 32 if i < 8 else 24
        circle = [(cos(2*pi*j/steps), sin(2*pi*j/steps)) for j in range(steps)]
        half_width = scale * float(pair.get("stroke-width")) / 2
        radius = scale * float(pair.find(f"{SVG}circle").get("r"))
        half_edge = scale * float(pair.find(f"{SVG}rect").get("width")) / 2
        data.extend(stroke(circle, radius, half_width))
        data.extend(stroke(square, half_edge, half_width))
    data.append("endsolid LUMIX")
    return "\n".join(data)


if __name__ == "__main__":
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("readme", type=Path)
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()
    text = args.readme.read_text(encoding="utf-8")
    if text.count(BEGIN) != 1 or text.count(END) != 1:
        parser.error("Place the two interactive STL markers around the model.")
    before, _, remainder = text.partition(BEGIN)
    _, _, after = remainder.partition(END)
    result = before + BEGIN + "\n\n```stl\n" + drawing() + "\n```\n\n" + END + after
    if len(result.encode()) >= 500 * 1024:
        parser.error("The model exceeds GitHub's rendered README size limit.")
    if args.check:
        if text != result:
            parser.error("Refresh the README model from the original plate.")
    else:
        args.readme.write_text(result, encoding="utf-8")
