# Firmament-Anleitung

[English](manual.md) · [Nederlands](handleiding.md) · [Français](mode-d-emploi.md) · [Zurück zur README](../README.md)

## Installation

1. **Einstellungen → Marketplace**
2. Suche nach **Firmament**
3. Lade es herunter und starte Home Assistant neu

Ältere Versionen: **HACS** → nach **Firmament** suchen → herunterladen und neu starten.

Danach: **Einstellungen → Geräte & Dienste → Integration hinzufügen → Firmament** und deine Wetter-Entität wählen. Benötigt Home Assistant 2026.10 oder neuer.

## Beispiele

<img src="images/example-moon-de.jpg" width="32%" alt="Vollmond">
<img src="images/example-snow-de.jpg" width="32%" alt="Schnee">
<img src="images/example-thunder-de.jpg" width="32%" alt="Gewitter und Regen">
<img src="images/example-lunar-new-year-de.jpg" width="32%" alt="Chinesisches Neujahr">
<img src="images/example-birthday-de.jpg" width="32%" alt="Geburtstag">

## Einstellungen

Öffne **Einstellungen → Geräte & Dienste → Firmament → Konfigurieren**. Das Menü enthält *Allgemein*, *Wetter*, *Himmel und Feuerwerk* und *Besondere Tage*. Jeder Bildschirm wird mit **Speichern und zurück** gespeichert und führt in sein Menü zurück. **Fertig** schließt das Fenster.

Die Standard-Wetter-Entität änderst du über **Neu konfigurieren**.

### Allgemein

| Einstellung | Wirkung |
|---|---|
| Sonne | Entität, die bestimmt, ob Nacht ist (`sun.sun`) |
| Deckkraft, Bilder pro Sekunde | Wie sichtbar und wie flüssig |
| Intensität | Mehr oder weniger Teilchen |
| Schnee und Regen folgen dem echten Wind | Nutzt Windstärke und -richtung der Wetter-Entität |
| Nach Minuten stoppen | Beendet einen Effekt nach dieser Zeit (0 = nie) |
| Sekunden Wiedergabe nach dem Öffnen | Kurzmodus: spielt nach dem Öffnen einer Seite oder bei Wetterwechsel (0 = immer) |
| Ruhezeit von / bis | Keine Effekte in diesen Stunden (gleich = keine) |
| „Bewegung reduzieren“ beachten | Keine Animation auf Geräten, die weniger Bewegung verlangen |
| Nur auf diesen Dashboards | Dashboards oder Tabs wählen (leer = überall) |
| Nicht auf diesen Dashboards | Überall außer auf den hier gewählten |
| Nicht für diese Benutzer | Bildschirme, auf denen einer dieser Benutzer angemeldet ist, zeigen nichts, etwa ein Tablet mit eigenem Konto |

### Je Effekt

Jeder Effekt hat **Aktiviert** und **Eigener Auslöser**. Mit einem eigenen Auslöser ersetzt dessen Zustand die normale Regel: `on` zeigt den Effekt. Wettereffekte können auch eine eigene Wetter-Entität nutzen.

### Tipp: eigener Regen- und Windmesser

Eine Wetterstation im Garten weiß besser als ein Wetterdienst, was bei dir passiert. Lege unter **Einstellungen → Geräte & Dienste → Helfer → Helfer erstellen → Template → Binärsensor** zwei Sensoren an, mit deinen eigenen Entitäten statt dieser Beispiele. Stelle in den erweiterten Optionen eine **Ausschaltverzögerung** von 10 Minuten ein, damit nichts flackert.

Regen (aber nicht bei Schnee) und Wind (ab 20 km/h oder Böen ab 40 km/h):

```jinja
{{ states('sensor.dein_regenmesser') | float(0) > 0
   and states('sensor.deine_aussentemperatur') | float(99) > 1
   and not is_state('weather.zuhause', 'snowy') }}
```

```jinja
{{ states('sensor.deine_windgeschwindigkeit') | float(0) >= 20
   or states('sensor.deine_windboeen') | float(0) >= 40 }}
```

Die Temperaturzeile verhindert Regen bei 1 °C oder weniger. Das ist eine Faustregel, keine Messung.

**Schnee:** Die Zeile mit `snowy` verhindert Regen, solange dein Wetterdienst Schnee meldet. Der Regenmesser selbst erkennt den Unterschied nicht. Hast du einen eigenen Schneesensor, ergänze ihn: `and is_state('binary_sensor.dein_schneesensor', 'off')`.

Wähle die Sensoren dann in Firmament bei **Regen** und **Wind** als **Eigener Auslöser**. Schmelzender Schnee im Regenmesser kann nach Schneefall noch als Regen zählen.

## Wann erscheint ein Effekt?

| Effekt | Erscheint, wenn | Quelle |
|---|---|---|
| Schnee | Für heute Schnee vorhergesagt ist oder jetzt fällt (wählbar; Schneeregen optional) | Wetter-Entität |
| Gewitter | Das aktuelle Wetter `lightning` oder `lightning-rainy` ist | Wetter-Entität |
| Regen | `rainy`, `pouring` oder `lightning-rainy`; bei Starkregen doppelt so dicht | Wetter-Entität |
| Nebel | `fog` | Wetter-Entität |
| Hagel | `hail` | Wetter-Entität |
| Wind | `windy` oder `windy-variant`, oder die Windgeschwindigkeit erreicht deine Grenze (40 km/h) | Wetter-Entität |
| Wolken | `cloudy` oder `partlycloudy` | Wetter-Entität |
| Sonne | Tagsüber und `sunny` | Wetter-Entität, Sonne |
| Sterne | Nachts bei klarem Himmel | Wetter-Entität, Sonne |
| Mond | Die gewählte Phase: nur Vollmond (Standard), Vollmond und Viertel, oder jede Nacht. In echter Form gezeichnet; standardmäßig nachts | Berechnet |
| Finsternis (standardmäßig aus) | Eine Sonnen- oder Mondfinsternis, die an deinem Standort zu sehen ist | Berechnet |
| Meteorschauer | Ein Strom hat sein Maximum und sein Radiant steht über dem Horizont, standardmäßig nachts | Eingebauter Kalender oder eigener Sensor |
| Feuerwerk | 31. Dezember und deine zusätzlichen Daten, standardmäßig von 23:00 bis 02:00 | Uhr von Home Assistant |
| Luftballons | An deinen Daten oder bei einem Geburtstag im Kalender | Uhr und Kalender von Home Assistant |
| Konfetti, Herzen, Halloween, Sinterklaas, Weihnachten | An deinen Daten (`MM-TT`) | Uhr von Home Assistant |
| Chinesisches Neujahr (standardmäßig aus) | Ab Silvester, standardmäßig bis Neujahr (bis 15 Tage einstellbar). Lampions mit dem Tier des Jahres | Eingebauter chinesischer Kalender (2027-2040) |

Standarddaten: Konfetti `04-27`, Herzen `02-14`, Halloween `10-31`, Sinterklaas `12-05`, Weihnachten `12-24 12-25 12-26`. Luftballons haben kein Standarddatum.

Wie genau das Wetter ist, hängt von deiner Wetter-Integration ab. Es gelten die Quellenangabe und Bedingungen des jeweiligen Anbieters.

## Kalender

Wähle einen oder mehrere Kalender unter *Besondere Tage → Geburtstage (Luftballons)*. Solange ein Termin läuft:

- *Geburtstag*, *birthday*, *verjaardag*, *jarig* oder *anniversaire* im Titel zeigt Luftballons;
- `sky:<Effekt>` im Titel zeigt diesen Effekt, zum Beispiel `sky:confetti`.

Der Effekt selbst muss aktiviert sein.

## Finsternisse

Firmament berechnet die Positionen von Sonne und Mond für den Standort deines Home Assistant. Eine Finsternis erscheint nur, solange sie dort zu sehen ist: Die Sonne (oder der verfinsterte Mond) muss über dem Horizont stehen. Halbschatten-Mondfinsternisse werden ausgelassen. Die Zeiten stimmen auf wenige Minuten, die Bedeckung auf wenige Prozent. Wolken werden nicht berücksichtigt. **Niemals ohne Finsternisbrille in die Sonne schauen.**

## Meteorschauer

Der eingebaute Kalender enthält acht Ströme mit ihrem jährlichen Maximum, nach dem [IMO Meteor Shower Calendar](https://www.imo.net/resources/calendar/). Die Raten gelten für einen idealen Himmel (ZHR); Wolken, Mondlicht und Lichtverschmutzung werden nicht berücksichtigt. Die Rate wird für die Höhe des Stroms an deinem Standort korrigiert (abschaltbar).

Firmament lädt nichts aus dem Internet und liest nur dein eigenes Home Assistant, mit einer Ausnahme: der hier beschriebenen Stromliste von meteorshowercal.com.

Statt der eingebauten Liste kannst du bei **Stromliste** [meteorshowercal.com](https://meteorshowercal.com/) (CC BY 4.0) wählen. Firmament lädt die Ströme einmal pro Woche und berechnet die Maximumsdaten für das laufende Jahr selbst. Dein Standort wird nicht übertragen. Schlägt das Laden fehl, gilt der eingebaute Kalender. Ein gewählter Meteorsensor hat Vorrang.

Stattdessen kannst du einen Sensor oder eine Zahl mit Meteoren pro Stunde wählen. Der Effekt erscheint ab der eingestellten Mindestrate; mehr Meteore bedeuten mehr und schnellere Sternschnuppen.

### Beispielsensor: Global Meteor Network (optional)

Nicht Teil von Firmament. Füge die Integration **Scrape** mit `https://globalmeteornetwork.org/flux/` hinzu, dann einen Sensor mit dem Selektor `text:-soup-contains('meteors/hr')` und dem Wert-Template `{{ value | regex_findall_index('([0-9]+)[^0-9]{0,5}meteors/hr') }}`. Es ist eine Vorhersage für die nächsten 24 Stunden, keine Live-Zählung, und funktioniert nicht mehr, wenn sich die Seite ändert. Nenne das [Global Meteor Network](https://globalmeteornetwork.org/) als Quelle und prüfe dessen Bedingungen.

## Entitäten

- Ein Binärsensor je Effekt, nutzbar in Automatisierungen
- Ein Schalter, der alle Effekte ein- oder ausblendet
- Eine Auswahl **Demo**: zeigt einen oder alle Effekte auf jedem Bildschirm, ohne die Regeln

## Den Mond verschieben

Halte den Mond (oder die Finsternis) kurz gedrückt und ziehe ihn an die gewünschte Stelle. Mit den Tasten machst du ihn kleiner, größer, blasser oder kräftiger. **Standard** setzt alles zurück, **Fertig** schließt. Das wird pro Gerät und Browser gespeichert. Ein kurzes Antippen erreicht weiterhin die Karte darunter.

## Eigene Regeln pro Effekt

Jeder Effekt hat unten den Block **Eigene Regeln**: Intensität, Sichtbarkeit, Dauer, Spielzeit, Ruhezeiten und Dashboards. Fülle nur aus, was abweichen soll; ein leeres Feld folgt **Allgemein**. Eine eigene Dashboard-Liste (nur oder nicht) ersetzt beide allgemeinen Listen. Beispiel: Regen mit Intensität 0,5 ergibt halb so viel Regen, alles andere bleibt gleich.

## Je Bildschirm

An die Adresse eines Dashboards anhängen:

| Zusatz | Ergebnis |
|---|---|
| `?firmament=off` | Dieses Gerät zeigt nichts, auch später |
| `?firmament=on` | Schaltet wieder ein |
| `?firmament=all` oder `?firmament=snow,moon` | Vorschau nur auf diesem Bildschirm |
| `?firmament=meteors&rate=150` | Vorschau mit einer Meteorrate |

Namen der Effekte: `snow`, `rain`, `thunder`, `fog`, `hail`, `wind`, `clouds`, `sun`, `stars`, `moon`, `eclipse`, `meteors`, `fireworks`, `balloons`, `confetti`, `hearts`, `halloween`, `sinterklaas`, `christmas`, `lanterns`.

## Fehlersuche

**Es wird nichts angezeigt.** Prüfe in dieser Reihenfolge:

1. Ist der Effekt aktiviert und sein Binärsensor an?
2. Ist der Firmament-Schalter an?
3. Ist gerade Ruhezeit?
4. Ist dieses Dashboard unter *Nur auf diesen Dashboards* erlaubt?
5. Wurde dieses Gerät mit `?firmament=off` abgeschaltet?
6. Verlangt das Gerät reduzierte Bewegung?

**Nach einem Update hat sich nichts geändert.** Starte Home Assistant neu und lade die Seite neu (in der App: schließen und wieder öffnen).

## Entfernen

Lösche Firmament unter **Geräte & Dienste**, entferne es im Marketplace (oder in HACS) und starte Home Assistant neu.
