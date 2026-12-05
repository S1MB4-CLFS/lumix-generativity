"""Refresh the three research chapters embedded in index.html (requires Pandoc)."""
import argparse
from html import escape
from pathlib import Path
import re
import subprocess


ROOT = Path(__file__).resolve().parents[1]
BEGIN = "<!-- BEGIN embedded research chapters -->"
END = "<!-- END embedded research chapters -->"
CHAPTERS = (
    ("From-a-point-to-LUMIX.md", "from-a-point"),
    ("Chain-0-to-28.md", "named-chain"),
    ("Evidence-and-open-questions.md", "evidence"),
)


def render_chapter(filename, anchor):
    text = (ROOT / "docs" / filename).read_text(encoding="utf-8")
    heading, body = text.split("\n", 1)
    if not heading.startswith("# "):
        raise ValueError(f"Missing chapter title in {filename}")
    title = escape(heading[2:].strip())
    body = body.replace("(../How_we_reached_this.pdf)", "(#illustrated-note)")
    html = subprocess.run(
        ["pandoc", "--from=gfm", "--to=html5", "--wrap=none", "--shift-heading-level-by=1"],
        input=body, text=True, check=True, capture_output=True,
    ).stdout.strip()
    html = re.sub(r"<th(?=[ >])", '<th scope="col"', html)
    html = html.replace("<table>", f'<div class="table-scroll" role="region" aria-label="{title} table" tabindex="0"><table>')
    html = html.replace("</table>", "</table></div>")
    return f'<details id="{anchor}"><summary>{title}</summary>\n<div class="chapter">\n{html}\n</div></details>'


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true", help="check that the reading matches the Markdown sources")
    args = parser.parse_args()
    path = ROOT / "index.html"
    page = path.read_text(encoding="utf-8")
    head, marker, tail = page.partition(BEGIN)
    old, end, foot = tail.partition(END)
    if not marker or not end or END in foot or BEGIN in tail:
        raise SystemExit("Expected exactly one marked research section in index.html.")
    chapters = "\n" + "\n".join(render_chapter(*args) for args in CHAPTERS) + "\n"
    if args.check:
        if chapters != old:
            raise SystemExit("Run python3 tools/refresh_reader.py to refresh the embedded chapters.")
    elif chapters != old:
        path.write_text(head + marker + chapters + end + foot, encoding="utf-8")


if __name__ == "__main__":
    main()
