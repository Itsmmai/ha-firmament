# Firmament

**English** · [Nederlands](README.nl.md)

Weather and sky effects over your Home Assistant dashboards: snow when snow is forecast, a full moon when the moon is full, fireworks on New Year's Eve. No card needed; clicks pass through.

## Effects

| Group | Effects |
|---|---|
| Weather | Snow, rain, thunder, fog, hail, wind (leaves), clouds, sun, stars |
| Sky | Full moon, meteor showers, fireworks |
| Special days | Birthday balloons, confetti, hearts, Halloween bats, Sinterklaas pepernoten, Christmas lights |

Snow, thunder, full moon, meteor showers and fireworks are on by default. The rest you enable yourself.

## Requirements

- Home Assistant 2026.10 or newer
- A weather integration (a `weather.*` entity)

## Install

**HACS**

1. HACS → ⋮ → Custom repositories
2. Add `https://github.com/Itsmmai/ha-firmament`, type *Integration*
3. Download **Firmament** and restart Home Assistant

**Manual:** copy `custom_components/firmament` to your `config/custom_components` folder and restart.

Then: **Settings → Devices & services → Add integration → Firmament** and pick your weather entity.

## Try it

Set the **Demo** selector of Firmament to **All**, or open a dashboard with `?sky=snow,moon`. Set the selector back to **Off** afterwards.

## Good to know

- The animations are decoration, not measurements. The lightning does not show real strikes.
- Firmament fetches nothing from the internet. It only reads your own Home Assistant.

Settings, data sources, meteor sensor and troubleshooting: see the **[manual](docs/manual.md)**.

## License

[MIT](LICENSE)
