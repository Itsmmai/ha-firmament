<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="custom_components/firmament/brand/dark_logo@2x.png">
    <img src="custom_components/firmament/brand/logo@2x.png" alt="Firmament" width="420">
  </picture>
</p>

# Firmament

[![HACS](https://img.shields.io/badge/HACS-custom-41BDF5.svg)](https://hacs.xyz)
[![Release](https://img.shields.io/github/v/release/Itsmmai/ha-firmament)](https://github.com/Itsmmai/ha-firmament/releases)
[![Validate](https://github.com/Itsmmai/ha-firmament/actions/workflows/validate.yml/badge.svg)](https://github.com/Itsmmai/ha-firmament/actions/workflows/validate.yml)
[![License](https://img.shields.io/github/license/Itsmmai/ha-firmament)](LICENSE)

<a href="https://ko-fi.com/itsmmai"><img height="42" alt="Ko-fi" src="https://img.shields.io/badge/Ko--fi-Buy%20me%20a%20coffee-FF5E5B?style=for-the-badge&logo=ko-fi&logoColor=white"></a>

**[Try the effects in your browser](https://itsmmai.github.io/ha-firmament/)**

**English** · [Nederlands](README.nl.md) · [Deutsch (Anleitung)](docs/anleitung.md) · [Français (mode d’emploi)](docs/mode-d-emploi.md)

Weather and sky effects over your Home Assistant dashboards: snow when snow is forecast, a full moon when the moon is full, fireworks on New Year's Eve. No card needed; clicks pass through.

## Examples

<img src="docs/images/example-moon-en.jpg" width="32%" alt="Full moon">
<img src="docs/images/example-snow-en.jpg" width="32%" alt="Snow">
<img src="docs/images/example-thunder-en.jpg" width="32%" alt="Thunder and rain">
<img src="docs/images/example-lunar-new-year-en.jpg" width="32%" alt="Chinese New Year">
<img src="docs/images/example-birthday-en.jpg" width="32%" alt="Birthday">

## Effects

| Group | Effects |
|---|---|
| Weather | Snow, rain, thunder, fog, hail, wind (leaves), clouds, sun, stars |
| Sky | Moon phases, eclipses, meteor showers, fireworks |
| Special days | Birthday balloons, confetti, hearts, Halloween bats, Sinterklaas pepernoten, Christmas lights, Chinese New Year lanterns |

Snow, thunder, full moon, meteor showers and fireworks are on by default. The rest you enable yourself.

## Requirements

- Home Assistant 2026.10 or newer
- A weather integration (a `weather.*` entity)

## Install

[![HACS](https://my.home-assistant.io/badges/hacs_repository.svg)](https://my.home-assistant.io/redirect/hacs_repository/?owner=Itsmmai&repository=ha-firmament&category=integration)

**Marketplace (Home Assistant 2026.11 and newer)**

1. **Settings → Marketplace → Add from link**
2. Enter `https://github.com/Itsmmai/ha-firmament` (GitHub must be connected)
3. Download **Firmament** and restart Home Assistant

**HACS (older versions):** HACS → ⋮ → Custom repositories, add the same link, type *Integration*.

**Manual:** copy `custom_components/firmament` to your `config/custom_components` folder and restart.

Then: **Settings → Devices & services → Add integration → Firmament** and pick your weather entity.

## Try it

Set the **Demo** selector of Firmament to **All**, or open a dashboard with `?firmament=snow,moon`. Set the selector back to **Off** afterwards.

## Good to know

- The animations are decoration, not measurements. The lightning does not show real strikes.
- Firmament fetches nothing from the internet and only reads your own Home Assistant, with one exception: if you choose [meteorshowercal.com](https://meteorshowercal.com/) as the shower list, it downloads that list from there once a week. Your location is not sent.

Settings, data sources, meteor sensor and troubleshooting: see the **[manual](docs/manual.md)** (also in [German](docs/anleitung.md) and [French](docs/mode-d-emploi.md)).

## Inspiration

Ideas such as effects for special days and switching them with words in your calendar also live in these projects. Firmament uses none of their code.

- [Weather FX Dashboard](https://github.com/Q14siX/weather-fx-dashboard)
- [Weather Overlay](https://github.com/nwhur/ha-weather-overlay)

## License

[MIT](LICENSE)

## Development

Work happens on the `dev` branch; `main` is what users install. Tests: `pip install -r requirements_test.txt && pytest`. A release is a tag `vX.Y.Z` on `main`.
