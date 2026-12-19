# Compatibility

| HolyFin | Jellyfin | Layout | Variants | Status |
|---|---|---|---|---|
| v3.0.0 | 12.4 (12.x) | Modern (desktop and mobile); TV layout with reduced effects | Vesper, Halo, Patina, Switcher | current |
| v2.0.1 | 12.x | Modern | Deep Blue | superseded by Halo |
| v1.x | 10.10 – 10.11 | Legacy | – | archived in HolyFin-v1 |

## Tested

- The jellyfin-web **12.4.0** source in Chromium (desktop 1600 × 900 and phone 390 × 844): login, home, library, detail pages (movie and series), menus, settings and the video player.
- With the Switcher: the Dark, Blue Radiance and Windows Media Center themes.

## Plugins

| Plugin | Support |
|---|---|
| Jellyfin Enhanced | panel, poster tags, toasts, pause screen, Seerr issue form |
| Seerr buttons (via JE) | styled; the class names come from a code analysis and were not checked against 12.4 |
| Media Bar Enhanced | slides, buttons and dots |
| HoverTrailer | set its corner radius to match (Vesper 4 px, Halo 12 px, Patina 2 px) |
| Intro Skipper / media segments | skip button |

## Clients

| Client | Custom CSS |
|---|---|
| Browsers, Jellyfin Desktop / Media Player, Android app (web UI) | yes |
| Samsung Tizen app | yes, but it embeds its own older web client and uses the TV layout |
| Swiftfin, Android TV (native), Roku | no |

## Browser features

`:has()` and scroll-driven animations are used only for extras, each with a fallback. On TVs older than about 2023 (Chromium below 105) the theme still works, without these effects.
