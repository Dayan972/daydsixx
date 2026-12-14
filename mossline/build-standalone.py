#!/usr/bin/env python3
"""Build mossline-standalone.html from index.html.

The standalone page differs from index.html in two ways:
  * the Google Fonts <link> tags are replaced by five latin woff2 faces
    (Inter Tight 400/500/600, JetBrains Mono 400/500) embedded as base64
    @font-face rules;
  * the window.__hero hook (only used by the recording script) is removed.

Usage:
  python3 build-standalone.py                 # downloads the fonts from fonts.gstatic.com
  python3 build-standalone.py --fonts DIR     # reads <file name>.woff2 from DIR instead
"""
import argparse
import base64
import pathlib
import urllib.request

HERE = pathlib.Path(__file__).resolve().parent
SRC = HERE / "index.html"
OUT = HERE / "mossline-standalone.html"

# Static latin instances served by Google Fonts for the css2 request used in index.html.
FACES = [
    ("Inter Tight", 400, "https://fonts.gstatic.com/s/intertight/v9/NGSnv5HMAFg6IuGlBNMjxJEL2VmU3NS7Z2mjDw-aWy5S.woff2"),
    ("Inter Tight", 500, "https://fonts.gstatic.com/s/intertight/v9/NGSnv5HMAFg6IuGlBNMjxJEL2VmU3NS7Z2mjPQ-aWy5S.woff2"),
    ("Inter Tight", 600, "https://fonts.gstatic.com/s/intertight/v9/NGSnv5HMAFg6IuGlBNMjxJEL2VmU3NS7Z2mj0QiaWy5S.woff2"),
    ("JetBrains Mono", 400, "https://fonts.gstatic.com/s/jetbrainsmono/v24/tDbY2o-flEEny0FZhsfKu5WU4zr3E_BX0PnT8RD8yKxTOlOV.woff2"),
    ("JetBrains Mono", 500, "https://fonts.gstatic.com/s/jetbrainsmono/v24/tDbY2o-flEEny0FZhsfKu5WU4zr3E_BX0PnT8RD8-qxTOlOV.woff2"),
]
LATIN = ("U+0000-00FF,U+0131,U+0152-0153,U+02BB-02BC,U+02C6,U+02DA,U+02DC,U+0304,U+0308,"
         "U+0329,U+2000-206F,U+20AC,U+2122,U+2191,U+2193,U+2212,U+2215,U+FEFF,U+FFFD")

FONT_LINKS = (
    '<link rel="preconnect" href="https://fonts.googleapis.com">\n'
    '<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>\n'
    '<link href="https://fonts.googleapis.com/css2?family=Inter+Tight:wght@400;500;600&amp;'
    'family=JetBrains+Mono:wght@400;500&amp;display=swap" rel="stylesheet">\n'
)
HERO_HOOK = (
    "  window.__hero = { ready: () => cached >= NF - 2, settled: () => !busy && nearest(want) === shown };\n\n"
)


def font_bytes(url, fonts_dir):
    if fonts_dir:
        return (pathlib.Path(fonts_dir) / url.rsplit("/", 1)[1]).read_bytes()
    with urllib.request.urlopen(url, timeout=30) as r:
        return r.read()


def replace_once(text, old, new, what):
    n = text.count(old)
    if n != 1:
        raise SystemExit(f"expected exactly one {what} in index.html, found {n}")
    return text.replace(old, new)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--fonts", help="directory holding the five .woff2 files")
    args = ap.parse_args()

    rules = []
    for family, weight, url in FACES:
        data = font_bytes(url, args.fonts)
        if data[:4] != b"wOF2":
            raise SystemExit(f"{url} is not a woff2 file")
        b64 = base64.b64encode(data).decode("ascii")
        rules.append(
            f"@font-face{{font-family:'{family}';font-style:normal;font-weight:{weight};font-display:swap;"
            f"src:url(data:font/woff2;base64,{b64}) format('woff2');unicode-range:{LATIN}}}"
        )

    html = SRC.read_text(encoding="utf-8")
    html = replace_once(html, FONT_LINKS, "<style>\n" + "\n".join(rules) + "\n</style>\n", "font <link> block")
    html = replace_once(html, HERO_HOOK, "", "window.__hero hook")
    OUT.write_text(html, encoding="utf-8")
    print(f"wrote {OUT.name} ({OUT.stat().st_size:,} bytes)")


if __name__ == "__main__":
    main()
