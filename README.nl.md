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

<a href="https://ko-fi.com/itsmmai"><img height="42" alt="Ko-fi" src="https://img.shields.io/badge/Ko--fi-Trakteer%20op%20koffie-FF5E5B?style=for-the-badge&logo=ko-fi&logoColor=white"></a>

**[Probeer de effecten in je browser](https://itsmmai.github.io/ha-firmament/)**

[English](README.md) · **Nederlands** · [Deutsch (Anleitung)](docs/anleitung.md) · [Français (mode d’emploi)](docs/mode-d-emploi.md)

Weer- en hemeleffecten over je Home Assistant-dashboards: sneeuw als er sneeuw voorspeld is, een volle maan als het volle maan is, vuurwerk met Oud en Nieuw. Geen kaart nodig; klikken gaat er gewoon doorheen.

## Voorbeelden

<img src="docs/images/example-moon-nl.jpg" width="32%" alt="Volle maan">
<img src="docs/images/example-snow-nl.jpg" width="32%" alt="Sneeuw">
<img src="docs/images/example-thunder-nl.jpg" width="32%" alt="Onweer en regen">
<img src="docs/images/example-lunar-new-year-nl.jpg" width="32%" alt="Chinees nieuwjaar">
<img src="docs/images/example-birthday-nl.jpg" width="32%" alt="Verjaardag">

## Effecten

| Groep | Effecten |
|---|---|
| Weer | Sneeuw, regen, onweer, mist, hagel, wind (blaadjes), wolken, zon, sterren |
| Hemel | Maanstanden, eclipsen, meteorenregen, vuurwerk |
| Speciale dagen | Ballonnen bij verjaardagen, confetti, hartjes, Halloween-vleermuizen, pepernoten, kerstlampjes, lampionnen voor Chinees nieuwjaar |

Sneeuw, onweer, volle maan, meteorenregen en vuurwerk staan standaard aan. De rest zet je zelf aan.

## Nodig

- Home Assistant 2026.10 of nieuwer
- Een weerintegratie (een `weather.*`-entiteit)

## Installeren

[![HACS](https://my.home-assistant.io/badges/hacs_repository.svg)](https://my.home-assistant.io/redirect/hacs_repository/?owner=Itsmmai&repository=ha-firmament&category=integration)

**Marktplaats (Home Assistant 2026.11 en nieuwer)**

1. **Instellingen → Marktplaats → toevoegen via link**
2. Vul `https://github.com/Itsmmai/ha-firmament` in (GitHub moet gekoppeld zijn)
3. Download **Firmament** en herstart Home Assistant

**HACS (oudere versies):** HACS → ⋮ → Aangepaste repositories, zelfde link, type *Integratie*.

**Handmatig:** kopieer `custom_components/firmament` naar `config/custom_components` en herstart.

Daarna: **Instellingen → Apparaten & diensten → Integratie toevoegen → Firmament** en kies je weerentiteit.

## Uitproberen

Zet de keuzelijst **Demo** van Firmament op **Alles**, of open een dashboard met `?firmament=snow,moon`. Zet de keuzelijst daarna weer op **Uit**.

## Goed om te weten

- De animaties zijn versiering, geen metingen. De bliksem toont geen echte inslagen.
- Firmament haalt niets van internet en leest alleen je eigen Home Assistant, met één uitzondering: kies je [meteorshowercal.com](https://meteorshowercal.com/) als zwermenlijst, dan haalt het die lijst daar eens per week op. Je locatie wordt niet meegestuurd.

Instellingen, gegevensbronnen, meteorensensor en problemen oplossen: zie de **[handleiding](docs/handleiding.md)** (ook in het [Duits](docs/anleitung.md) en [Frans](docs/mode-d-emploi.md)).

## Inspiratie

Ideeën zoals effecten voor speciale dagen en schakelen met woorden in je agenda zie je ook bij deze projecten. Firmament gebruikt geen code van ze.

- [Weather FX Dashboard](https://github.com/Q14siX/weather-fx-dashboard)
- [Weather Overlay](https://github.com/nwhur/ha-weather-overlay)

## Licentie

[MIT](LICENSE)

## Ontwikkelen

Het werk gebeurt op de tak `dev`; `main` is wat gebruikers installeren. Testen: `pip install -r requirements_test.txt && pytest`. Een release is een tag `vX.Y.Z` op `main`.
