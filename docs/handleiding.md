# Handleiding Firmament

[English](manual.md) · [Deutsch](anleitung.md) · [Français](mode-d-emploi.md) · [Terug naar README](../README.nl.md)

## Instellingen

Ga naar **Instellingen → Apparaten & diensten → Firmament → Configureren**. Het menu heeft *Algemeen*, *Weer*, *Hemel en vuurwerk* en *Speciale dagen*. Elk scherm sla je op met **Opslaan en terug**, waarna je weer in zijn menu staat. **Klaar** sluit het venster.

De standaard weerentiteit wijzig je met **Opnieuw configureren**.

### Algemeen

| Instelling | Wat het doet |
|---|---|
| Zon | Entiteit die bepaalt of het nacht is (`sun.sun`) |
| Zichtbaarheid, beelden per seconde | Hoe duidelijk en hoe vloeiend |
| Intensiteit | Meer of minder deeltjes |
| Sneeuw en regen waaien met de echte wind mee | Gebruikt windsnelheid en -richting van de weerentiteit |
| Stop na minuten | Stopt een effect na deze tijd (0 = nooit) |
| Seconden afspelen na openen | Korte modus: speelt na het openen van een pagina of als het weer verandert (0 = altijd) |
| Stille uren vanaf / tot | Geen effecten in deze uren (gelijk = geen) |
| Respecteer 'minder beweging' | Geen animatie op apparaten die om minder beweging vragen |
| Alleen op deze dashboards | Kies dashboards of tabbladen (leeg = overal) |
| Niet op deze dashboards | Overal behalve op wat je hier kiest |
| Niet tonen voor deze gebruikers | Schermen waarop een van deze gebruikers is ingelogd tonen niets, bijvoorbeeld een tablet met een eigen account |

### Per effect

Elk effect heeft **Aan** en **Eigen trigger**. Kies je een eigen trigger, dan vervangt die de normale regel: `on` toont het effect. Weereffecten kunnen ook een eigen weerentiteit gebruiken.

### Tip: je eigen regen- en windmeter

Heb je een weerstation in de tuin, dan weet dat beter dan de weerdienst wat er bij jou gebeurt. Maak onder **Instellingen → Apparaten & diensten → Helpers → Helper maken → Template → Binaire sensor** twee sensoren, met je eigen entiteiten op de plek van deze voorbeelden. Zet bij de aanvullende opties een **uitschakelvertraging** van 10 minuten tegen geknipper.

Regent het (maar niet bij sneeuw), en waait het (vanaf 20 km/u of vlagen vanaf 40 km/u):

```jinja
{{ states('sensor.jouw_regenmeter') | float(0) > 0
   and states('sensor.jouw_buitentemperatuur') | float(99) > 1
   and not is_state('weather.thuis', 'snowy') }}
```

```jinja
{{ states('sensor.jouw_windsnelheid') | float(0) >= 20
   or states('sensor.jouw_windstoten') | float(0) >= 40 }}
```

De regel met de temperatuur houdt de regen tegen bij 1 °C of lager. Dat is een vuistregel, geen meting.

**Sneeuw:** de regel met `snowy` zorgt dat er geen regen komt zolang je weerdienst sneeuw meldt. De regenmeter zelf ziet het verschil niet. Heb je een eigen sneeuwsensor, zet die er dan bij: `and is_state('binary_sensor.jouw_sneeuwsensor', 'off')`.

Kies de sensoren daarna in Firmament bij **Regen** en **Wind** als **Eigen trigger**. Smeltende sneeuw in de regenmeter kan na een sneeuwbui nog als regen tellen.

## Wanneer zie je een effect?

| Effect | Verschijnt als | Bron |
|---|---|---|
| Sneeuw | Er sneeuw voorspeld is voor vandaag, of het nu sneeuwt (zelf te kiezen; natte sneeuw optioneel) | Weerentiteit |
| Onweer | Het weer nu `lightning` of `lightning-rainy` is | Weerentiteit |
| Regen | `rainy`, `pouring` of `lightning-rainy`; twee keer zo dicht bij stortregen | Weerentiteit |
| Mist | `fog` | Weerentiteit |
| Hagel | `hail` | Weerentiteit |
| Wind | `windy` of `windy-variant`, of de windsnelheid haalt je grens (40 km/u) | Weerentiteit |
| Wolken | `cloudy` of `partlycloudy` | Weerentiteit |
| Zon | Overdag en `sunny` | Weerentiteit, zon |
| Sterren | Nacht en een heldere lucht | Weerentiteit, zon |
| Maan | De stand die je kiest: alleen vol (standaard), vol en kwartieren, of elke nacht. Getekend in de echte vorm; standaard alleen 's nachts | Berekend |
| Eclips (standaard uit) | Een zons- of maansverduistering die op jouw locatie te zien is | Berekend |
| Meteorenregen | Een zwerm piekt en staat boven je horizon, standaard alleen 's nachts | Ingebouwde kalender of je eigen sensor |
| Vuurwerk | 31 december en je extra datums, standaard van 23:00 tot 02:00 | Klok van Home Assistant |
| Ballonnen | Op je datums, of bij een verjaardag in je agenda | Klok en agenda van Home Assistant |
| Confetti, hartjes, Halloween, Sinterklaas, kerst | Op je datums (`23-05` elk jaar, `23-05-2027` één keer) | Klok van Home Assistant |
| Chinees nieuwjaar (standaard uit) | Vanaf de avond ervoor, standaard t/m nieuwjaarsdag (tot 15 dagen in te stellen). Lampionnen met het dier van het jaar | Ingebouwde Chinese kalender (2027-2040) |

Standaarddatums: confetti `04-27`, hartjes `02-14`, Halloween `10-31`, Sinterklaas `12-05`, kerst `12-24 12-25 12-26`. Ballonnen hebben geen standaarddatum.

Hoe nauwkeurig het weer is, hangt af van je weerintegratie. Daarvoor gelden de bronvermelding en voorwaarden van die aanbieder.

## Agenda

Kies een of meer agenda's onder *Speciale dagen → Verjaardagen (ballonnen)*. Zolang een afspraak loopt:

- *verjaardag*, *jarig*, *birthday*, *Geburtstag* of *anniversaire* in de titel geeft ballonnen;
- `sky:<effect>` in de titel toont dat effect, bijvoorbeeld `sky:confetti`.

Het effect zelf moet wel aanstaan.

## Eclipsen

Firmament berekent de stand van zon en maan voor de locatie van je Home Assistant. Een eclips verschijnt alleen zolang hij daar te zien is: de zon (of de verduisterde maan) moet boven de horizon staan. Bijschaduw-maansverduisteringen tellen niet mee. De tijden kloppen op enkele minuten, de bedekking op enkele procenten. Bewolking telt niet mee. **Kijk nooit zonder eclipsbril naar de zon.**

## Meteorenregen

De ingebouwde kalender bevat acht zwermen met hun jaarlijkse piek, gebaseerd op de [IMO Meteor Shower Calendar](https://www.imo.net/resources/calendar/). De aantallen gelden voor een ideale hemel (ZHR); bewolking, maanlicht en lichtvervuiling tellen niet mee. Het aantal wordt gecorrigeerd voor de hoogte van de zwerm op jouw locatie (uit te zetten).

In plaats van de ingebouwde lijst kun je bij **Zwermenlijst** kiezen voor [meteorshowercal.com](https://meteorshowercal.com/) (CC BY 4.0). Firmament haalt daar eens per week de zwermen op en rekent de piekdatums zelf uit voor het lopende jaar. Je locatie wordt niet meegestuurd. Lukt het ophalen niet, dan geldt de ingebouwde kalender. Een ingevulde meteorensensor gaat voor.

Je kunt ook een sensor of getal kiezen met het aantal meteoren per uur. Het effect verschijnt vanaf het minimum dat je instelt; meer meteoren geeft meer en snellere strepen.

### Voorbeeldsensor: Global Meteor Network (optioneel)

Dit hoort niet bij Firmament. Voeg de integratie **Scrape** toe met `https://globalmeteornetwork.org/flux/`, en daarin een sensor met selector `text:-soup-contains('meteors/hr')` en waardetemplate `{{ value | regex_findall_index('([0-9]+)[^0-9]{0,5}meteors/hr') }}`. Het is een voorspelling voor de komende 24 uur, geen live telling, en hij werkt niet meer als de pagina verandert. Vermeld het [Global Meteor Network](https://globalmeteornetwork.org/) als bron en lees hun voorwaarden.

## Entiteiten

- Per effect een binaire sensor, te gebruiken in automatiseringen
- Een schakelaar om alle effecten te tonen of te verbergen
- Een keuzelijst **Demo**: toont een effect of alles op elk scherm, los van de regels

## De maan verplaatsen

Houd de maan (of de eclips) even ingedrukt en sleep hem naar de gewenste plek. Met de knoppen maak je hem kleiner, groter, vager of feller. **Standaard** zet alles terug, **Klaar** sluit af. Dit wordt per apparaat en browser onthouden. Een korte tik gaat gewoon door naar de kaart eronder.

## Eigen spelregels per effect

Elk effect heeft onderaan het blok **Eigen spelregels**: intensiteit, zichtbaarheid, duur, speeltijd, stille uren en dashboards. Vul alleen in wat anders moet; een leeg veld volgt **Algemeen**. Een eigen dashboardlijst (alleen of niet) vervangt beide algemene lijsten. Voorbeeld: regen op intensiteit 0,5 geeft half zoveel regen, de rest blijft gelijk.

## Per scherm

Zet achter het adres van een dashboard:

| Toevoeging | Resultaat |
|---|---|
| `?firmament=off` | Dit apparaat toont niets, ook later niet |
| `?firmament=on` | Weer aanzetten |
| `?firmament=all` of `?firmament=snow,moon` | Voorbeeld op alleen dit scherm |
| `?firmament=meteors&rate=150` | Voorbeeld met een aantal meteoren |

Namen van de effecten: `snow`, `rain`, `thunder`, `fog`, `hail`, `wind`, `clouds`, `sun`, `stars`, `moon`, `eclipse`, `meteors`, `fireworks`, `balloons`, `confetti`, `hearts`, `halloween`, `sinterklaas`, `christmas`, `lanterns`.

## Problemen oplossen

**Je ziet niets.** Controleer in deze volgorde:

1. Staat het effect aan, en is zijn binaire sensor aan?
2. Staat de schakelaar van Firmament aan?
3. Zijn het stille uren?
4. Mag dit dashboard volgens *Alleen op deze dashboards*?
5. Is dit apparaat uitgezet met `?firmament=off`?
6. Vraagt het apparaat om minder beweging?

**Niets veranderd na een update.** Herstart Home Assistant en laad de pagina opnieuw (in de app: sluiten en weer openen).

## Verwijderen

Verwijder Firmament onder **Apparaten & diensten**, haal hem weg in de Marktplaats (of HACS) en herstart Home Assistant.
