"""Export the public projection and three rotor labs, with an optional offline ZIP."""
from argparse import ArgumentParser
from html.parser import HTMLParser
from pathlib import Path
from zipfile import ZIP_DEFLATED, ZipFile, ZipInfo


ROOT = Path(__file__).resolve().parents[1]
ARCHIVE_NAME = "lumix-spin-and-pressure.zip"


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
    parser.add_argument("--with-download", action="store_true",
                        help="Include an offline ZIP next to the page and link it from the navigation.")
    args = parser.parse_args()
    source_path = ROOT / "index.html"
    labs = [ROOT / "pulse-order.html", ROOT / "through-zero.html", ROOT / "let-go.html"]
    lab_outputs = [args.output.with_name(lab.name) for lab in labs]
    if args.output.resolve() in {source_path, *labs, *(p.resolve() for p in lab_outputs)}:
        parser.error("Choose an export path separate from the full research edition.")
    page = public_page(source_path.read_text(encoding="utf-8"))
    lab_data = {lab.name: lab.read_bytes() for lab in labs}
    for lab, output in zip(labs, lab_outputs):
        if output.resolve() != lab:
            output.write_bytes(lab_data[lab.name])
    if args.with_download:
        archive = args.output.with_name(ARCHIVE_NAME)
        if archive.resolve() == args.output.resolve():
            parser.error("The HTML output and the offline ZIP need separate filenames.")
        # Relative links keep all four documents usable in the extracted folder.
        # Only the web copy needs the link to download it.
        nav_end = '<a href="#project-notes">Project notes</a></nav>'
        if page.count(nav_end) != 1:
            raise ValueError("Expected one project navigation bar in the public page.")
        with ZipFile(archive, "w") as package:
            for name, data in [("index.html", page.encode("utf-8")), *lab_data.items()]:
                entry = ZipInfo(name)
                entry.external_attr = 0o100644 << 16
                package.writestr(entry, data, compress_type=ZIP_DEFLATED, compresslevel=9)
        download = f'<a href="{ARCHIVE_NAME}" download>Download offline (ZIP)</a>'
        page = page.replace(nav_end, '<a href="#project-notes">Project notes</a>' + download + '</nav>')
    args.output.write_text(page, encoding="utf-8")
