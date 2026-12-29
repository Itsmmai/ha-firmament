# Firmament

[English](README.md) · **Nederlands**

Weer- en hemeleffecten over je Home Assistant-dashboards: sneeuw als er sneeuw voorspeld is, een volle maan als het volle maan is, vuurwerk met Oud en Nieuw. Geen kaart nodig; klikken gaat er gewoon doorheen.

## Effecten

| Groep | Effecten |
|---|---|
| Weer | Sneeuw, regen, onweer, mist, hagel, wind (blaadjes), wolken, zon, sterren |
| Hemel | Volle maan, meteorenregen, vuurwerk |
| Speciale dagen | Ballonnen bij verjaardagen, confetti, hartjes, Halloween-vleermuizen, pepernoten, kerstlampjes |

Sneeuw, onweer, volle maan, meteorenregen en vuurwerk staan standaard aan. De rest zet je zelf aan.

## Nodig

- Home Assistant 2026.10 of nieuwer
- Een weerintegratie (een `weather.*`-entiteit)

## Installeren

**HACS**

1. HACS → ⋮ → Aangepaste repositories
2. Voeg `https://github.com/Itsmmai/ha-firmament` toe, type *Integratie*
3. Download **Firmament** en herstart Home Assistant

**Handmatig:** kopieer `custom_components/firmament` naar `config/custom_components` en herstart.

Daarna: **Instellingen → Apparaten & diensten → Integratie toevoegen → Firmament** en kies je weerentiteit.

## Uitproberen

Zet de keuzelijst **Demo** van Firmament op **Alles**, of open een dashboard met `?sky=snow,moon`. Zet de keuzelijst daarna weer op **Uit**.

## Goed om te weten

- De animaties zijn versiering, geen metingen. De bliksem toont geen echte inslagen.
- Firmament haalt niets van internet. Het leest alleen je eigen Home Assistant.

Instellingen, gegevensbronnen, meteorensensor en problemen oplossen: zie de **[handleiding](docs/handleiding.md)**.

## Licentie

[MIT](LICENSE)
