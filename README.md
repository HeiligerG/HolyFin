<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="Theme/assets/img/holyfin-logo.svg">
    <img src="Theme/assets/img/holyfin-logo-light.svg" alt="HolyFin" height="90">
  </picture>
</p>

<p align="center">A deep-blue theme for the <b>Jellyfin 12 Modern layout</b>.</p>

---

## Install

1. In your user settings under **Display**, set **Theme** to **Dark** and keep the Modern layout (display mode *Auto* or *Desktop*).
2. Go to **Dashboard → General (Branding) → Custom CSS** and paste:

```css
@import url("https://cdn.jsdelivr.net/gh/HeiligerG/HolyFin@v2.0.1/Theme/HolyFin-modern.css");
```

3. Save and reload with `Ctrl` + `F5`.

Optional: under **Dashboard → Branding**, enable the splash screen and upload `Theme/assets/img/holyfin-splash.png`.

## Features

- Deep-blue palette with an indigo → cyan accent and the Inter font
- Glass app bar; libraries shown as compact pills on one line
- HolyFin logo in place of the Jellyfin icon (app bar and drawer)
- Rounded cards with an accent ring on hover (no zoom)
- Detail page with glass buttons and a gradient play button
- Player with a gradient seek bar; chapter markers hidden on desktop
- Built on Jellyfin 12's own colour variables, so the admin dashboard matches
- [Jellyfin Enhanced](https://github.com/n00bcodr/Jellyfin-Enhanced) picks up the colours automatically

## Custom colours

Add overrides **after** the import line, for example:

```css
:root {
    --hf-accent: #8b5cf6;
    --hf-accent-hover: #a78bfa;
}

html[data-theme] {
    --jf-palette-primary-main: #8b5cf6;
    --jf-palette-primary-mainChannel: 139 92 246;
}
```

## Compatibility

| Jellyfin   | Layout | HolyFin |
|------------|--------|---------|
| 12.x       | Modern | v2.x    |
| 10.10–10.11 | Legacy | v1.x ([HolyFin-v1](https://github.com/HeiligerG/HolyFin-v1)) |

## Credits

Inspired by [ElegantFin](https://github.com/lscambo13/ElegantFin) by lscambo13.
HolyFin v2 is written from scratch and shares no code with it.

## License

[MIT](LICENSE)
