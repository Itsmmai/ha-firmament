# Firmament manual

[Nederlands](handleiding.md) · [Deutsch](anleitung.md) · [Français](mode-d-emploi.md) · [Back to README](../README.md)

## Settings

Open **Settings → Devices & services → Firmament → Configure**. The menu has *General*, *Weather*, *Sky and fireworks* and *Special days*. Each screen is saved with **Save and back**, which returns you to its menu. **Done** closes the window.

To change the default weather entity, use **Reconfigure**.

### General

| Setting | What it does |
|---|---|
| Sun | Entity that decides whether it is night (`sun.sun`) |
| Opacity, frames per second | How visible and how smooth |
| Intensity | More or fewer particles |
| Snow and rain follow the real wind | Uses wind speed and direction of the weather entity |
| Stop after minutes | Ends an effect after this long (0 = never) |
| Seconds to play after opening | Short mode: plays after opening a page or when the weather changes (0 = always) |
| Quiet hours from / until | No effects in these hours (equal = none) |
| Respect reduced motion | No animation on devices that ask for less motion |
| Only on these dashboards | Pick dashboards or tabs (empty = everywhere) |
| Not on these dashboards | Everywhere except the ones you pick here |
| Not for these users | Screens where one of these users is logged in show nothing, for example a tablet with its own account |

### Per effect

Every effect has **Enabled** and **Custom trigger**. With a custom trigger entity, its state replaces the normal rule: `on` shows the effect. Weather effects can also use their own weather entity.

### Tip: your own rain and wind gauge

A weather station in your garden knows better than a forecast service what happens at your home. Under **Settings → Devices & services → Helpers → Create helper → Template → Binary sensor**, make two sensors, using your own entities instead of these examples. Set a **delay off** of 10 minutes in the advanced options to prevent flickering.

Raining (but not when it snows), and windy (from 20 km/h or gusts from 40 km/h):

```jinja
{{ states('sensor.your_rain_gauge') | float(0) > 0
   and states('sensor.your_outdoor_temperature') | float(99) > 1
   and not is_state('weather.home', 'snowy') }}
```

```jinja
{{ states('sensor.your_wind_speed') | float(0) >= 20
   or states('sensor.your_wind_gust') | float(0) >= 40 }}
```

The temperature line keeps rain off at 1 °C or lower. It is a rule of thumb, not a measurement.

**Snow:** the line with `snowy` keeps rain off while your forecast service reports snow. The gauge itself cannot tell the difference. If you have your own snow sensor, add it: `and is_state('binary_sensor.your_snow_sensor', 'off')`.

Then pick these sensors in Firmament as **Custom trigger** for **Rain** and **Wind**. Melting snow in the rain gauge can still count as rain after snowfall.

## When does an effect show?

| Effect | Shows when | Source |
|---|---|---|
| Snow | Snow is forecast for today, or falls now (your choice; sleet optional) | Weather entity |
| Thunder | Current condition is `lightning` or `lightning-rainy` | Weather entity |
| Rain | `rainy`, `pouring` or `lightning-rainy`; twice as dense when pouring | Weather entity |
| Fog | `fog` | Weather entity |
| Hail | `hail` | Weather entity |
| Wind | `windy` or `windy-variant`, or wind speed reaches your limit (40 km/h) | Weather entity |
| Clouds | `cloudy` or `partlycloudy` | Weather entity |
| Sun | Daytime and `sunny` | Weather entity, sun |
| Stars | Night and a clear sky | Weather entity, sun |
| Moon | The phase you chose: full only (default), full and quarters, or every night. Drawn in its real shape; at night by default | Calculated |
| Eclipse (off by default) | A solar or lunar eclipse that can be seen from your location | Calculated |
| Meteor shower | A shower peaks and its radiant is above your horizon, at night by default | Built-in calendar or your own sensor |
| Fireworks | 31 December and your extra dates, between 23:00 and 02:00 by default | Home Assistant clock |
| Balloons | Your dates, or a birthday in your calendar | Home Assistant clock and calendar |
| Confetti, hearts, Halloween, Sinterklaas, Christmas | Your dates (`23-05` every year, `23-05-2027` once; month first in the US) | Home Assistant clock |
| Chinese New Year (off by default) | From New Year's Eve, by default through New Year's Day (up to 15 days). Lanterns with the animal of the year | Built-in Chinese calendar (2027-2040) |

Default dates: confetti `04-27`, hearts `02-14`, Halloween `10-31`, Sinterklaas `12-05`, Christmas `12-24 12-25 12-26`. Balloons have no default date.

How accurate the weather is depends on your weather integration. Credit and terms are those of that provider.

## Calendar

Pick one or more calendars under *Special days → Birthdays (balloons)*. While an event is running:

- *birthday*, *verjaardag*, *jarig*, *Geburtstag* or *anniversaire* in the title shows balloons;
- `sky:<effect>` in the title shows that effect, for example `sky:confetti`.

The effect itself must be enabled.

## Eclipses

Firmament calculates the positions of sun and moon for your Home Assistant location. An eclipse shows only while it can be seen there: the sun (or the eclipsed moon) has to be above the horizon. Penumbral lunar eclipses are left out. Times are accurate to a few minutes and coverage to a few percent. Clouds are not taken into account. **Never look at the sun without eclipse glasses.**

## Meteor showers

The built-in calendar holds eight showers with their yearly peaks, based on the [IMO Meteor Shower Calendar](https://www.imo.net/resources/calendar/). Rates are ideal-sky values (ZHR); clouds, moonlight and light pollution are not taken into account. The rate is corrected for how high the shower stands at your Home Assistant location (can be turned off).

Instead of the built-in list you can set **Shower list** to [meteorshowercal.com](https://meteorshowercal.com/) (CC BY 4.0). Firmament fetches the showers once a week and works out the peak dates for the current year itself. Your location is not sent. If the download fails, the built-in calendar is used. A meteor sensor, if you chose one, takes precedence.

You can instead pick a sensor or number that holds meteors per hour. The effect shows from the minimum rate you set; more meteors means more and faster streaks.

### Example sensor: Global Meteor Network (optional)

Not part of Firmament. Add the **Scrape** integration with `https://globalmeteornetwork.org/flux/`, then a sensor with selector `text:-soup-contains('meteors/hr')` and value template `{{ value | regex_findall_index('([0-9]+)[^0-9]{0,5}meteors/hr') }}`. It is a prediction for the next 24 hours, not a live count, and it breaks if the page changes. Credit the [Global Meteor Network](https://globalmeteornetwork.org/) and check their terms.

## Entities

- One binary sensor per effect, usable in automations
- A switch to show or hide all effects
- A **Demo** selector: shows an effect or all of them on every screen, ignoring the rules

## Move the moon

Press and hold the moon (or the eclipse) and drag it where you want it. The buttons make it smaller, larger, fainter or brighter. **Reset** restores the defaults, **Done** closes. This is remembered per device and browser. A short tap still reaches the card underneath.

## Own rules per effect

Every effect has an **Own rules** block at the bottom: intensity, visibility, duration, play time, quiet hours and dashboards. Fill in only what should differ; an empty field follows **General**. An own dashboard list (only or not) replaces both general lists. Example: rain at intensity 0.5 gives half as much rain, the rest stays the same.

## Per screen

Add to the address of a dashboard:

| Address part | Result |
|---|---|
| `?firmament=off` | This device shows nothing, also later |
| `?firmament=on` | Switches it back on |
| `?firmament=all` or `?firmament=snow,moon` | Preview on this screen only |
| `?firmament=meteors&rate=150` | Preview with a meteor rate |

Effect names: `snow`, `rain`, `thunder`, `fog`, `hail`, `wind`, `clouds`, `sun`, `stars`, `moon`, `eclipse`, `meteors`, `fireworks`, `balloons`, `confetti`, `hearts`, `halloween`, `sinterklaas`, `christmas`, `lanterns`.

## Troubleshooting

**Nothing shows.** Check in this order:

1. Is the effect enabled, and is its binary sensor on?
2. Is the Firmament switch on?
3. Is it quiet hours?
4. Is this dashboard allowed under *Only on these dashboards*?
5. Was this device switched off with `?firmament=off`?
6. Does the device ask for reduced motion?

**Nothing changed after an update.** Restart Home Assistant and reload the page (in the app: close it and open it again).

## Remove

Delete Firmament under **Devices & services**, remove it in the Marketplace (or HACS) and restart Home Assistant.
