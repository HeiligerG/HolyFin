<p align="center">
  <img src="assets/logo/vesper-wordmark.svg" alt="HolyFin" height="84">
</p>

<p align="center">
  Three dark themes for the <b>Jellyfin 12 Modern layout</b>, built on Jellyfin's own colour variables.<br>
  Self-hosted fonts, no Google requests, MIT licensed.
</p>

<p align="center"><img src="docs/HolyFin-v3-Vorschau.png" alt="Vesper, Halo and Patina" width="100%"></p>

---

## Variants

| | Variant | Mood | Fonts |
|---|---|---|---|
| <img src="assets/logo/vesper-mark.svg" width="28"> | **Vesper** | Warm ink-black, ivory light, serif titles with roman-numeral kickers. Matte, no glass. The flagship. | Instrument Serif · Geist · Geist Mono |
| <img src="assets/logo/halo-mark.svg" width="28"> | **Halo** | Deep blue night with an indigo → cyan accent, glass app bar, rounded cards. Successor of v2 "Deep Blue". | Inter |
| <img src="assets/logo/patina-mark.svg" width="28"> | **Patina** | Graphite and verdigris, like a film archive: flat, numbered sections, archive card on the detail page. No blur, the fastest variant. | IBM Plex Sans · IBM Plex Mono |

## Install

1. Each user: **Settings → Display → Theme: Dark**. Keep the Modern layout (display mode *Auto* or *Desktop*).
2. Server: **Dashboard → General → Custom CSS**, paste **one** line:

```css
@import url("https://cdn.jsdelivr.net/gh/HeiligerG/HolyFin@v3.0.0/dist/holyfin-vesper.min.css");
```

Swap `vesper` for `halo` or `patina` to change variant. Save and reload with `Ctrl` + `F5`.

### Switcher (experimental): every user picks their own variant

```css
@import url("https://cdn.jsdelivr.net/gh/HeiligerG/HolyFin@v3.0.0/dist/holyfin-switcher.min.css");
```

The variant then follows the built-in theme each user picks under **Settings → Display → Theme**:

| Jellyfin theme | HolyFin variant |
|---|---|
| Blue Radiance | Halo |
| Windows Media Center | Patina |
| Dark (and every other theme) | Vesper |

The Light theme is not supported.

### Add-ons

Add one more line **after** the variant:

```css
/* Lumen: backdrops become soft ambient light (needs Backdrops on in Settings → Display) */
@import url("https://cdn.jsdelivr.net/gh/HeiligerG/HolyFin@v3.0.0/dist/addons/lumen.min.css");

/* Lite: no blur, grain, shadows or animations, for weak devices */
@import url("https://cdn.jsdelivr.net/gh/HeiligerG/HolyFin@v3.0.0/dist/addons/lite.min.css");
```

`@import` lines must come first in the Custom CSS box.

## What it changes

- **App bar:** Vesper fades from transparent to ink with a hairline as you scroll; Halo uses glass; Patina is flat. Library links stay on one line.
- **Logo:** the HolyFin mark replaces the Jellyfin icon in the app bar and drawer, tinted per variant; the wordmark sits above the login form.
- **Home:** variant-specific section titles (Vesper: serif with roman numerals, Patina: `01 /` numbering).
- **Cards:** a ring on hover, no zoom; thin progress lines; the badges and the progress bar Jellyfin hard-codes in blue are recoloured.
- **Detail page:** full-screen backdrop with a vignette (and film grain in Vesper), large titles, a pill-shaped play button.
- **Player:** variant-coloured seek bar, mono time codes, styled skip-intro button. The header stays transparent over the video.
- **Plugins:** Jellyfin Enhanced (panel, tags, toasts, pause screen), Seerr buttons, Media Bar Enhanced.
- **TV layout and reduced motion:** blur and grain are switched off, focus rings get stronger.

The admin dashboard is not themed: Jellyfin 12 does not load Custom CSS there.

## Custom colours

Every value is a `--hf-*` token. Override tokens after the import line:

```css
@import url("https://cdn.jsdelivr.net/gh/HeiligerG/HolyFin@v3.0.0/dist/holyfin-vesper.min.css");

html[data-theme] {
    --hf-accent: #e8c9a0;
    --hf-grain-opacity: 0;
}
```

Hex colours that MUI also needs as channels (`--hf-accent`, `--hf-ink`, `--hf-text` …) are converted at build time, so for a deep change copy a file in `src/variants/` and build it yourself.

## Build

```bash
pip install tinycss2 rcssmin
python3 build.py          # builds dist/ and runs all checks
python3 build.py --check  # checks only
```

The build checks CSS syntax, required tokens, WCAG contrast of the key colour pairs, leftover placeholders and selectors on Emotion hash classes (`.css-xxxx`), which change every release. `tools/logos.py` regenerates the logos.

```
src/core/       shared styles (bridge to --jf-palette-*, base, controls, app bar, cards, details, login, player, TV, plugins)
src/variants/   one file per variant: tokens + a few signature rules
src/addons/     lumen, lite
assets/         logos and self-hosted fonts (OFL)
dist/           built files served by jsDelivr
```

## Compatibility

See [COMPATIBILITY.md](COMPATIBILITY.md). In short: Jellyfin 12.x, Modern layout, web client and clients that embed it (browsers, Jellyfin Desktop / Media Player, the Android app in web mode). Native apps (Swiftfin, Android TV, Roku) ignore Custom CSS.

## Credits

Written from scratch by HolyG. Thanks to the authors of ElegantFin, matqueme's theme and JellyThemes, whose work showed what the Modern layout allows. No code was copied from them.
Fonts: Instrument Serif, Geist, Geist Mono, Inter, IBM Plex Sans/Mono, all under the SIL Open Font License 1.1 (see `assets/fonts/*/OFL.txt` and [NOTICE](NOTICE)).

## License

[MIT](LICENSE)
