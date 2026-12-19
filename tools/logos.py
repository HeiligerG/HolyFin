"""Builds the HolyFin logo family into assets/logo/.

Marks are single-colour shapes, so the theme can tint them with CSS masks.
Wordmarks convert the text to paths with fontTools, so no font has to be installed.
Run: python3 tools/logos.py
"""
from pathlib import Path

from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.transformPen import TransformPen
from fontTools.ttLib import TTFont

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "assets" / "logo"
FONTS = ROOT / "assets" / "fonts"
OUT.mkdir(parents=True, exist_ok=True)

# Geometry in a 128 x 128 box
HALO = '<ellipse cx="78" cy="20" rx="27" ry="7.5" fill="none" stroke="{c}" stroke-width="{w}" transform="rotate(-10 78 20)"/>'
FIN = "M14 114 C 22 84, 46 50, 92 38 C 80 62, 84 94, 116 114 Q 65 106 14 114 Z"
PLAY = "M54 76 L54 102 L76 89 Z"


def mark(color="#000", play=True, halo_w=7.0, outline=False):
    halo = HALO.format(c=color, w=halo_w)
    if outline:
        body = (f'<path d="{FIN}" fill="none" stroke="{color}" stroke-width="4" stroke-linejoin="round"/>'
                f'<path d="{PLAY}" fill="{color}"/>')
    else:
        d = FIN + (" " + PLAY if play else "")
        body = f'<path fill="{color}" fill-rule="evenodd" d="{d}"/>'
    return f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 128 128">{halo}{body}</svg>\n'


def gradient_mark(play=True):
    defs = ('<defs><linearGradient id="hf" x1="0.1" y1="1" x2="0.9" y2="0">'
            '<stop offset="0" stop-color="#4f46e5"/><stop offset="0.5" stop-color="#3b82f6"/>'
            '<stop offset="1" stop-color="#22d3ee"/></linearGradient></defs>')
    return mark("url(#hf)", play=play).replace('viewBox="0 0 128 128">', 'viewBox="0 0 128 128">' + defs, 1)


class Text:
    def __init__(self, path, wght=None):
        self.font = TTFont(path)
        if wght is not None and "fvar" in self.font:
            from fontTools.varLib.instancer import instantiateVariableFont
            self.font = instantiateVariableFont(self.font, {"wght": wght})
        self.gs = self.font.getGlyphSet()
        self.cmap = self.font.getBestCmap()
        self.upm = self.font["head"].unitsPerEm
        self.hmtx = self.font["hmtx"]

    def path(self, text, size, x, baseline, tracking=0.0):
        scale = size / self.upm
        pen = SVGPathPen(self.gs)
        for ch in text:
            g = self.cmap[ord(ch)]
            self.gs[g].draw(TransformPen(pen, (scale, 0, 0, -scale, x, baseline)))
            x += self.hmtx[g][0] * scale + tracking * size
        return pen.getCommands(), x


def wordmark(name, parts, mark_svg, gap=20, height=128, pad=6):
    """parts: list of (TextObj, text, size, fill, tracking)."""
    inner = mark_svg.split(">", 1)[1].rsplit("</svg>", 1)[0]
    defs = ""
    if "<defs>" in inner:
        defs, inner = inner.split("</defs>", 1)
        defs += "</defs>"
    x = 128 + gap
    paths = []
    for font, text, size, fill, tracking in parts:
        d, x = font.path(text, size, x, 96, tracking)
        paths.append(f'<path fill="{fill}" d="{d}"/>')
        x += size * 0.02
    w = int(x + pad)
    svg = (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {height}">{defs}'
           f'{inner}{"".join(paths)}</svg>\n')
    (OUT / name).write_text(svg)


def main():
    # Single-colour masks (tinted by CSS)
    (OUT / "holyfin-mark.svg").write_text(mark())
    (OUT / "holyfin-mark-compact.svg").write_text(mark(play=False, halo_w=9))
    (OUT / "holyfin-mark-outline.svg").write_text(mark(outline=True, halo_w=4))

    # Coloured marks per variant
    (OUT / "halo-mark.svg").write_text(gradient_mark())
    (OUT / "vesper-mark.svg").write_text(mark("#EDE6D8").replace('stroke="#EDE6D8" stroke-width', 'stroke="#F2E3C6" stroke-width', 1))
    (OUT / "patina-mark.svg").write_text(mark("#6FBFAE"))

    serif = Text(FONTS / "instrument-serif" / "instrument-serif-latin-400-normal.woff2")
    serif_i = Text(FONTS / "instrument-serif" / "instrument-serif-latin-400-italic.woff2")
    inter = Text(FONTS / "inter" / "inter-latin-wght-normal.woff2", wght=700)
    mono = Text(FONTS / "ibm-plex-mono" / "ibm-plex-mono-latin-500-normal.woff2")

    # Vesper: serif "Holy" + italic "Fin", ivory
    wordmark("vesper-wordmark.svg",
             [(serif, "Holy", 92, "#EDE6D8", -0.01), (serif_i, "Fin", 92, "#F2E3C6", -0.01)],
             mark("#EDE6D8").replace('stroke="#EDE6D8" stroke-width', 'stroke="#F2E3C6" stroke-width', 1))
    # Halo: bold sans, gradient "Fin"
    wordmark("halo-wordmark.svg",
             [(inter, "Holy", 76, "#f1f5ff", -0.03), (inter, "Fin", 76, "#38bdf8", -0.03)],
             gradient_mark())
    wordmark("halo-wordmark-light.svg",
             [(inter, "Holy", 76, "#0f172a", -0.03), (inter, "Fin", 76, "#2563eb", -0.03)],
             gradient_mark())
    # Patina: spaced mono capitals
    wordmark("patina-wordmark.svg",
             [(mono, "HOLYFIN", 58, "#E6ECEA", 0.12)],
             mark("#6FBFAE"), gap=24)
    print("logos written to", OUT)


if __name__ == "__main__":
    main()
