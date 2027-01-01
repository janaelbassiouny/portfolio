"""Build the portfolio page.

Run:  python tools/build.py                    src/index.src.html -> index.html
      python tools/build.py --preview FILE     also write one self-contained HTML file

index.html is the page GitHub Pages serves. Each <!-- svg:name --> marker in the
source is replaced by assets/svg/name.svg, so figures can be animated with CSS.
The preview embeds CSS, JS and images so it opens straight from disk.

Only the Python standard library is used.
"""
import base64
import pathlib
import re
import sys

SITE = pathlib.Path(__file__).resolve().parent.parent
SRC = SITE / "src" / "index.src.html"
MIME = {".svg": "image/svg+xml", ".webp": "image/webp", ".png": "image/png", ".jpg": "image/jpeg"}


def build_index():
    html = SRC.read_text(encoding="utf-8")

    def figure(match):
        return (SITE / "assets" / "svg" / f"{match.group(1)}.svg").read_text(encoding="utf-8").strip()

    html, count = re.subn(r"<!-- svg:([a-z0-9-]+) -->", figure, html)
    banner = "<!-- Built from src/index.src.html by tools/build.py. Edit the source, then rebuild. -->\n"
    html = html.replace("<!DOCTYPE html>\n", "<!DOCTYPE html>\n" + banner, 1)
    (SITE / "index.html").write_text(html, encoding="utf-8", newline="\n")
    print(f"index.html: {count} figures inlined, {len(html.encode('utf-8')) / 1024:.0f} KB")
    return html


def data_uri(rel):
    path = SITE / rel
    return f"data:{MIME[path.suffix]};base64," + base64.b64encode(path.read_bytes()).decode("ascii")


def build_preview(html, target):
    def css(match):
        return "<style>\n" + (SITE / match.group(1)).read_text(encoding="utf-8") + "</style>"

    def js(match):
        return "<script>\n" + (SITE / match.group(1)).read_text(encoding="utf-8") + "</script>"

    html = re.sub(r'<link rel="stylesheet" href="(assets/css/[^"]+)">', css, html)
    html = re.sub(r'<script src="(assets/js/[^"]+)" defer></script>', js, html)
    html = re.sub(r'srcset="[^"]*"\s*', "", html)
    html = re.sub(r'(src|href)="(assets/img/[^"]+)"', lambda m: f'{m.group(1)}="{data_uri(m.group(2))}"', html)
    html = html.replace("<title>", "<title>Private preview · ", 1)
    left = re.findall(r'(?:src|href)="(assets/[^"]+)"', html)
    if left:
        raise SystemExit(f"preview still references files: {left}")
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text(html, encoding="utf-8", newline="\n")
    print(f"preview: {target.name}, {target.stat().st_size / 1024:.0f} KB")


if __name__ == "__main__":
    page = build_index()
    if "--preview" in sys.argv:
        build_preview(page, pathlib.Path(sys.argv[sys.argv.index("--preview") + 1]).resolve())
