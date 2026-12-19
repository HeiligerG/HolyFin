# Changelog

HolyFin follows semantic versioning. The supported Jellyfin versions are listed in [COMPATIBILITY.md](COMPATIBILITY.md).

## v3.0.0 (2026-12-19)

### Added
- Variant system: shared core + one token file per variant, built into one file per variant in `dist/`.
- **Vesper:** warm ink-black with ivory light, Instrument Serif titles with roman-numeral kickers, an app bar that fades in as you scroll, film grain and a vignette on the detail page, a breathing wordmark on the login page.
- **Halo:** the successor of v2 "Deep Blue".
- **Patina:** graphite and verdigris, numbered sections, an archive card on the detail page, no blur.
- **Switcher (experimental):** the variant follows the built-in Jellyfin theme each user picks.
- Add-ons: **Lumen** (ambient light from backdrops) and **Lite** (no blur, grain, shadows or animations).
- Logo family: full, compact and outline marks plus a wordmark per variant.
- Self-hosted fonts (OFL); nothing is loaded from Google.
- Styling for Jellyfin Enhanced, Seerr buttons, Media Bar Enhanced and the skip-intro button.
- TV layout and reduced-motion handling.
- `build.py` with checks for syntax, tokens, WCAG contrast and Emotion hash selectors.

### Changed
- Files moved from `Theme/` to `dist/`. Old `@v2.0.1` imports keep working, because jsDelivr serves the tag.
- Cards no longer clip hover rings (Jellyfin's `contain: paint` is relaxed).
- The progress bar that Jellyfin hard-codes in blue now uses the variant colour.

### Fixed
- The app bar stays transparent over the video player.
- Backdrop effects are hidden whenever a client draws the video behind the page.

## v2.0.1 (2026-12-19)

- The library links in the top bar stay on one line and are more compact.

## v2.0.0 (2026-12-19)

- New theme written from scratch for the Jellyfin 12 Modern layout ("Deep Blue").
