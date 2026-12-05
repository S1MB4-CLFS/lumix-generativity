"""Export the three-stage model and its construction notes as one public HTML page."""
from argparse import ArgumentParser
from html.parser import HTMLParser
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]


class NotesBoundary(HTMLParser):
    def __init__(self):
        super().__init__()
        self.end = None
        self.last_section = None

    def handle_endtag(self, tag):
        if tag == "details" and self.last_section == "original-drawings":
            self.end = self.getpos()
            self.last_section = None

    def handle_starttag(self, tag, attrs):
        if tag == "details":
            self.last_section = dict(attrs).get("id")


def public_page(source):
    parser = NotesBoundary()
    parser.feed(source)
    parser.close()
    if parser.end is None:
        raise ValueError("The original drawings must end the public reading.")
    line, column = parser.end
    lines = source.splitlines(keepends=True)
    end = sum(map(len, lines[:line-1])) + column + len("</details>")
    return source[:end] + """
<p class="readme-return"><a href="#lumix-projection">Back to the model</a></p>
</section>
</main>
<footer>Generativity · Marek Paweł Bargiel with Simba · 5 December 2026</footer>
</body>
</html>
"""


if __name__ == "__main__":
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    source_path = ROOT / "index.html"
    if args.output.resolve() == source_path:
        parser.error("Choose an export path separate from the full research edition.")
    args.output.write_text(public_page(source_path.read_text(encoding="utf-8")), encoding="utf-8")
