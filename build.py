#!/usr/bin/env python3
"""HolyFin build: src/ -> dist/

  python3 build.py            build everything and run all checks
  python3 build.py --check    only run the checks

Each variant becomes one file (dist/holyfin-<variant>.css + .min.css):
fonts -> variant tokens -> Jellyfin bridge -> core -> variant rules.
dist/holyfin-switcher.css contains all variants, picked by the built-in
Jellyfin theme each user chooses (Settings -> Display -> Theme).

Needs: pip install tinycss2 rcssmin
"""
import re
import sys
import urllib.parse
from pathlib import Path

import rcssmin
import tinycss2

ROOT = Path(__file__).resolve().parent
SRC, DIST, ASSETS = ROOT / "src", ROOT / "dist", ROOT / "assets"
VERSION = (ROOT / "VERSION").read_text().strip()
REPO = "HeiligerG/HolyFin"

# Built-in Jellyfin theme -> HolyFin variant (switcher build).
# The first entry is the default for every theme not listed.
SWITCHER = [("vesper", None), ("halo", "blueradiance"), ("patina", "wmc")]

REQUIRED_TOKENS = """
ink surface raised field overlay drawer-bg hover hover-strong line line-strong bg-image
text text-2 text-3 btn-hover accent accent-hover accent-dark accent-ink accent-2 accent-soft signal star
progress progress-height radius-card radius radius-sm radius-btn radius-pill radius-tag radius-person
font-ui font-display font-mono title-weight title-tracking title-size-mobile detail-title-size
detail-title-size-mobile detail-title-weight detail-section-size login-title-style login-title-size
meta-font meta-tracking appbar-bg appbar-line appbar-blur panel-blur nav-font nav-size nav-weight
nav-tracking nav-case nav-padding nav-radius nav-icons nav-hover-bg nav-active-fg nav-active-bg
nav-active-shadow card-hover-shadow card-hover-filter card-bg-1 card-bg-2 card-bg-3 card-bg-4
card-bg-5 badge-bg badge-fg backdrop-veil grain grain-opacity ribbon-bg chip-bg chip-line
detail-btn-bg detail-btn-radius play-bg play-bg-hover play-shadow hero-veil slider-height
slider-thumb chapter-markers skip-bg skip-fg skip-line tag-bg tag-fg tag-line pause-blur shadow
logo-mask logo-fill logo-wordmark wordmark-ratio
""".split()

# MUI channel variables (R G B) generated from hex tokens
CHANNELS = {
    "primary-mainChannel": "accent",
    "primary-lightChannel": "accent-hover",
    "primary-darkChannel": "accent-dark",
    "primary-contrastTextChannel": "accent-ink",
    "secondary-mainChannel": "accent-2",
    "secondary-lightChannel": "accent-2",
    "secondary-darkChannel": "accent-2",
    "secondary-contrastTextChannel": "ink",
    "error-mainChannel": "signal",
    "error-lightChannel": "signal",
    "error-darkChannel": "signal",
    "background-defaultChannel": "ink",
    "background-paperChannel": "surface",
    "text-primaryChannel": "text",
    "text-secondaryChannel": "text-2",
    "dividerChannel": "text",
    "action-activeChannel": "text",
    "action-selectedChannel": "accent",
}

# Contrast rules: (foreground, background, minimum, what)
CONTRAST = [
    ("text", "ink", 7.0, "body text"),
    ("text", "surface", 7.0, "text on panels"),
    ("text", "raised", 4.5, "text on raised"),
    ("text-2", "ink", 4.5, "secondary text"),
    ("text-2", "surface", 4.5, "secondary text on panels"),
    ("text-3", "ink", 4.5, "tertiary text"),
    ("accent-ink", "accent", 4.5, "text on accent buttons"),
    ("accent", "ink", 3.0, "accent as focus ring / icon"),
]

FONTS = {
    "instrument-serif": [
        ("Instrument Serif", "normal", "400", "instrument-serif-latin-400-normal.woff2", "latin"),
        ("Instrument Serif", "normal", "400", "instrument-serif-latin-ext-400-normal.woff2", "latin-ext"),
        ("Instrument Serif", "italic", "400", "instrument-serif-latin-400-italic.woff2", "latin"),
        ("Instrument Serif", "italic", "400", "instrument-serif-latin-ext-400-italic.woff2", "latin-ext"),
    ],
    "geist": [
        ("Geist", "normal", "100 900", "geist-latin-wght-normal.woff2", "latin"),
        ("Geist", "normal", "100 900", "geist-latin-ext-wght-normal.woff2", "latin-ext"),
    ],
    "geist-mono": [
        ("Geist Mono", "normal", "100 900", "geist-mono-latin-wght-normal.woff2", "latin"),
        ("Geist Mono", "normal", "100 900", "geist-mono-latin-ext-wght-normal.woff2", "latin-ext"),
    ],
    "ibm-plex-sans": [
        ("IBM Plex Sans", "normal", "100 700", "ibm-plex-sans-latin-wght-normal.woff2", "latin"),
        ("IBM Plex Sans", "normal", "100 700", "ibm-plex-sans-latin-ext-wght-normal.woff2", "latin-ext"),
    ],
    "ibm-plex-mono": [
        ("IBM Plex Mono", "normal", "400", "ibm-plex-mono-latin-400-normal.woff2", "latin"),
        ("IBM Plex Mono", "normal", "400", "ibm-plex-mono-latin-ext-400-normal.woff2", "latin-ext"),
        ("IBM Plex Mono", "normal", "500", "ibm-plex-mono-latin-500-normal.woff2", "latin"),
        ("IBM Plex Mono", "normal", "500", "ibm-plex-mono-latin-ext-500-normal.woff2", "latin-ext"),
    ],
    "inter": [
        ("Inter", "normal", "100 900", "inter-latin-wght-normal.woff2", "latin"),
        ("Inter", "normal", "100 900", "inter-latin-ext-wght-normal.woff2", "latin-ext"),
    ],
}
RANGES = {
    "latin": "U+0000-00FF, U+0131, U+0152-0153, U+02BB-02BC, U+02C6, U+02DA, U+02DC, U+0304, U+0308, "
             "U+0329, U+2000-206F, U+20AC, U+2122, U+2191, U+2193, U+2212, U+2215, U+FEFF, U+FFFD",
    "latin-ext": "U+0100-02BA, U+02BD-02C5, U+02C7-02CC, U+02CE-02D7, U+02DD-02FF, U+0304, U+0308, U+0329, "
                 "U+1D00-1DBF, U+1E00-1E9F, U+1EF2-1EFF, U+2020, U+20A0-20AB, U+20AD-20C0, U+2113, "
                 "U+2C60-2C7F, U+A720-A7FF",
}

NOISE = ('<svg xmlns="http://www.w3.org/2000/svg" width="160" height="160">'
         '<filter id="n"><feTurbulence type="fractalNoise" baseFrequency="0.85" numOctaves="2" stitchTiles="stitch"/>'
         '<feColorMatrix values="0 0 0 0 1 0 0 0 0 1 0 0 0 0 1 0 0 0 0.55 0"/></filter>'
         '<rect width="100%" height="100%" filter="url(#n)"/></svg>')

errors, warnings = [], []


# ----------------------------------------------------------------- helpers
def data_uri(svg):
    svg = re.sub(r">\s+<", "><", svg.strip()).replace('"', "'")
    return "data:image/svg+xml," + urllib.parse.quote(svg, safe="/:=' ,.-()")


def logo(name):
    return data_uri((ASSETS / "logo" / name).read_text())


def ratio(name):
    vb = re.search(r'viewBox="0 0 ([\d.]+) ([\d.]+)"', (ASSETS / "logo" / name).read_text())
    return f"{vb.group(1)} / {vb.group(2)}"


def hex_rgb(value):
    v = value.strip().lstrip("#")
    if len(v) == 3:
        v = "".join(c * 2 for c in v)
    return tuple(int(v[i:i + 2], 16) for i in (0, 2, 4))


def luminance(rgb):
    def ch(c):
        c /= 255
        return c / 12.92 if c <= 0.03928 else ((c + 0.055) / 1.055) ** 2.4
    r, g, b = (ch(c) for c in rgb)
    return 0.2126 * r + 0.7152 * g + 0.0722 * b


def contrast(a, b):
    la, lb = sorted((luminance(hex_rgb(a)), luminance(hex_rgb(b))), reverse=True)
    return (la + 0.05) / (lb + 0.05)


def read_variant(name):
    text = (SRC / "variants" / f"{name}.css").read_text()
    meta = dict(re.findall(r"@(\w+)\s+(.+)", text.split("*/", 1)[0]))
    tokens = dict(re.findall(r"--hf-([\w-]+):\s*([^;]+);", text))
    tok_block, _, rules = text.partition("/* ------------------------------------------------------ SIGNATURE RULES */")
    return meta, tokens, tok_block, rules


def font_faces(families):
    out = []
    for fam in families:
        for family, style, weight, file, subset in FONTS[fam]:
            out.append(
                "@font-face {\n"
                f'    font-family: "{family}";\n'
                f"    font-style: {style};\n"
                f"    font-weight: {weight};\n"
                "    font-display: swap;\n"
                f'    src: url("../assets/fonts/{fam}/{file}") format("woff2");\n'
                f"    unicode-range: {RANGES[subset]};\n"
                "}\n")
    return "\n".join(out)


def channels(tokens):
    lines = []
    for var, tok in CHANNELS.items():
        value = tokens.get(tok, "")
        if not re.fullmatch(r"#[0-9a-fA-F]{3,6}", value.strip()):
            errors.append(f"token --hf-{tok} must be a hex colour for --jf-palette-{var} (got {value!r})")
            continue
        r, g, b = hex_rgb(value)
        lines.append(f"    --jf-palette-{var}: {r} {g} {b};")
    return "\n".join(lines)


def resolve_assets(css):
    css = re.sub(r'url\("@logo:([\w.-]+)"\)', lambda m: f'url("{logo(m.group(1))}")', css)
    css = re.sub(r"@ratio:([\w.-]+)", lambda m: ratio(m.group(1)), css)
    css = css.replace('url("@noise")', f'url("{data_uri(NOISE)}")')
    return css


def core():
    parts = []
    for f in sorted((SRC / "core").glob("*.css")):
        if f.name.startswith("02-"):
            continue
        parts.append(f"/* ===== core/{f.name} ===== */\n" + f.read_text())
    return "\n".join(parts)


def bridge(scope, tokens):
    return ((SRC / "core" / "02-bridge-jf.css").read_text()
            .replace("%TOKENSCOPE", scope).replace("%CHANNELS", channels(tokens)))


def header(title, extra=""):
    return (f"/*! HolyFin {VERSION} | {title} | Jellyfin 12 Modern layout\n"
            f" *  https://github.com/{REPO} | MIT\n"
            f" *  Fonts: SIL Open Font License 1.1 (see assets/fonts){extra}\n */\n")


# ----------------------------------------------------------------- checks
def check_variant(name, meta, tokens):
    missing = [t for t in REQUIRED_TOKENS if t not in tokens]
    if missing:
        errors.append(f"{name}: missing tokens: {', '.join(missing)}")
    for fam in meta.get("fonts", "").split():
        if fam not in FONTS:
            errors.append(f"{name}: unknown font family {fam}")
    for fg, bg, minimum, what in CONTRAST:
        try:
            c = contrast(tokens[fg], tokens[bg])
        except (KeyError, ValueError):
            errors.append(f"{name}: cannot check contrast {fg}/{bg} (needs hex values)")
            continue
        flag = "OK " if c >= minimum else "LOW"
        line = f"  {flag} {name:7} {what:30} {c:5.2f}:1 (min {minimum})"
        print(line)
        if c < minimum:
            warnings.append(line.strip())


def check_css(label, css):
    rules = tinycss2.parse_stylesheet(css, skip_comments=True, skip_whitespace=True)
    for r in rules:
        if r.type == "error":
            errors.append(f"{label}: parse error {r.message} at line {r.source_line}")
        if r.type == "qualified-rule":
            for d in tinycss2.parse_declaration_list(r.content, skip_comments=True, skip_whitespace=True):
                if d.type == "error":
                    errors.append(f"{label}: declaration error in {tinycss2.serialize(r.prelude)[:60]!r}: {d.message}")
    seen_rule = False
    for r in rules:
        if r.type == "at-rule" and r.lower_at_keyword == "import" and seen_rule:
            errors.append(f"{label}: @import after other rules")
        if r.type != "at-rule" or r.lower_at_keyword not in ("charset", "import"):
            seen_rule = True
    body = re.sub(r"/\*.*?\*/", "", css, flags=re.S)
    body = re.sub(r'url\("[^"]*"\)', "", body)
    if re.search(r"\.css-[a-z0-9]{4,}", body):
        errors.append(f"{label}: targets an Emotion hash class (.css-xxxx); these change every release")
    for leftover in ("%TOKENSCOPE", "%VSCOPE", "%CHANNELS", "@logo:", "@ratio:", "@noise"):
        if leftover in css:
            errors.append(f"{label}: unresolved placeholder {leftover}")
    if css.count("{") != css.count("}"):
        errors.append(f"{label}: unbalanced braces")


# ----------------------------------------------------------------- build
def write(path, css):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(css)
    mini = rcssmin.cssmin(css, keep_bang_comments=True)
    path.with_suffix(".min.css").write_text(mini)
    return len(css), len(mini)


def build_variant(name, write_files=True):
    meta, tokens, tok_block, rules = read_variant(name)
    check_variant(name, meta, tokens)
    css = (header(meta.get("title", name))
           + font_faces(meta.get("fonts", "").split()) + "\n"
           + tok_block.split("*/", 1)[1].replace("%TOKENSCOPE", "html[data-theme]")
           + bridge("html[data-theme]", tokens) + "\n"
           + core() + "\n"
           + "/* ===== variant rules ===== */" + rules.replace("%VSCOPE", "html"))
    css = resolve_assets(css)
    check_css(f"holyfin-{name}", css)
    if write_files:
        size = write(DIST / f"holyfin-{name}.css", css)
        print(f"  built holyfin-{name}.css  {size[0] / 1024:.1f} KB  (min {size[1] / 1024:.1f} KB)")


def build_switcher(write_files=True):
    others = [t for _, t in SWITCHER if t]
    fams, blocks, rule_blocks = [], [], []
    for name, theme in SWITCHER:
        meta, tokens, tok_block, rules = read_variant(name)
        fams += [f for f in meta.get("fonts", "").split() if f not in fams]
        tscope = f'html[data-theme="{theme}"]' if theme else "html[data-theme]"
        vscope = (f'html[data-theme="{theme}"]' if theme
                  else "html" + "".join(f':not([data-theme="{t}"])' for t in others))
        blocks.append(f"/* ===== {name} ({theme or 'default'}) ===== */\n"
                      + tok_block.split("*/", 1)[1].replace("%TOKENSCOPE", tscope)
                      + bridge(tscope, tokens))
        rule_blocks.append(f"/* ===== {name} rules ===== */" + rules.replace("%VSCOPE", vscope))
    mapping = ", ".join(f"{t or 'all other themes'} -> {n}" for n, t in SWITCHER)
    css = (header("Switcher (experimental)", f"\n *  Variant follows the Jellyfin theme: {mapping}")
           + font_faces(fams) + "\n" + "\n".join(blocks) + "\n" + core() + "\n" + "\n".join(rule_blocks))
    css = resolve_assets(css)
    check_css("holyfin-switcher", css)
    if write_files:
        size = write(DIST / "holyfin-switcher.css", css)
        print(f"  built holyfin-switcher.css  {size[0] / 1024:.1f} KB  (min {size[1] / 1024:.1f} KB)")


def build_addons(write_files=True):
    for f in sorted((SRC / "addons").glob("*.css")):
        css = f"/*! HolyFin {VERSION} add-on: {f.stem} | MIT */\n" + f.read_text()
        check_css(f"addon {f.stem}", css)
        if write_files:
            write(DIST / "addons" / f.name, css)
            print(f"  built addons/{f.name}")


def main():
    only_check = "--check" in sys.argv
    variants = sorted(p.stem for p in (SRC / "variants").glob("*.css"))
    print(f"HolyFin {VERSION}: variants {', '.join(variants)}")
    print("Contrast (WCAG 2.2):")
    for v in variants:
        build_variant(v, not only_check)
    build_switcher(not only_check)
    build_addons(not only_check)
    for w in warnings:
        print("WARNING:", w)
    for e in errors:
        print("ERROR:", e)
    if errors:
        sys.exit(1)
    print("All checks passed." if not warnings else f"Checks passed with {len(warnings)} warning(s).")


if __name__ == "__main__":
    main()
