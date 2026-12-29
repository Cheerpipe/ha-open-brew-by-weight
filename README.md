<p align="center">
  <img src="https://raw.githubusercontent.com/Cheerpipe/ha-open-brew-by-weight/main/custom_components/open_brew_by_weight/brand/logo.png" alt="Open Brew by Weight" width="256">
</p>

# Open Brew by Weight for Home Assistant

[![Home Assistant 2026.12.2+](https://img.shields.io/badge/Home%20Assistant-2026.12.2%2B-41BDF5.svg)](https://www.home-assistant.io/blog/2026/12/11/critical-security-update-in-home-assistant-2026-12-2/)
[![Validate](https://github.com/Cheerpipe/ha-open-brew-by-weight/actions/workflows/validate.yml/badge.svg)](https://github.com/Cheerpipe/ha-open-brew-by-weight/actions/workflows/validate.yml)
[![Tests](https://github.com/Cheerpipe/ha-open-brew-by-weight/actions/workflows/tests.yml/badge.svg)](https://github.com/Cheerpipe/ha-open-brew-by-weight/actions/workflows/tests.yml)
[![License: AGPL v3](https://img.shields.io/badge/License-AGPL_v3-blue.svg)](https://github.com/Cheerpipe/ha-open-brew-by-weight/blob/main/LICENSE)

See every espresso shot in Home Assistant a moment after it ends, choose the
recipe for the next one, and build automations around your coffee.

You need a Bluetooth scale and an espresso machine with
[Open Brew by Weight](https://github.com/Cheerpipe/Open-Brew-by-Weight), a small
controller you install inside it that stops each shot at the weight you want. Home
Assistant talks to it over your home network, so there's no account to create and
no cloud service in between.

> [!IMPORTANT]
> **Home Assistant can't start or stop a shot.** You start each one yourself, and
> the controller stops it at your weight.
>
> An automation can still change your coffee. If it chooses another preset, your next
> shot stops at that preset's weight. The switches below also change how your shots
> stop, and with **Brew by weight** off you stop each one yourself.
>
> On a La Marzocco machine, Home Assistant can also turn the machine on or put it in
> standby, but only after you allow it on the controller. If an automation turns the
> machine on, it heats up even if nobody is there.

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="https://raw.githubusercontent.com/Cheerpipe/ha-open-brew-by-weight/main/docs/images/dashboard/bar-dark.png">
  <img src="https://raw.githubusercontent.com/Cheerpipe/ha-open-brew-by-weight/main/docs/images/dashboard/bar-light.png" alt="A Home Assistant dashboard with the preset card, the last shot chart and details, gauges for duration, flow and rating, the shot time and consistency cards, and the controller's switches">
</picture>

## What you get

### Your shots

- **Your last shot.** Its time, duration, yield, target, average flow and first
  drop, with the preset, your rating and how it ended.
- **A live shot sensor.** It changes when a shot starts and ends, so you can dim
  the lights or pause the music.
- **Your last ten shots.** Their average duration, yield, flow and error, and how
  many shots you pull a day.
- **Everything else the machine does.** Rinses, backflushes, cleanings, power-ons
  and blocked shots have their own sensors, so they don't mix with your shots.

### Dashboard cards

- **Preset.** See when a preset stops a shot, and drag an example shot to try it.
- **Last shot.** See its curve over the preset, or its weight and flow.
- **Shot details.** See every number of your last shot.
- **Shot time.** See how many of your shots run fast, slow or on recipe.
- **Shot consistency.** See how evenly your shots reach their target.
- **Cut accuracy.** See how close each shot that stopped by weight came to its
  target.

The last three cover up to 100 of your newest shots. If you also run the
[companion](https://github.com/Cheerpipe/open-brew-by-weight-companion), an optional
helper on a computer at home, they cover up to 1,000.

You can change the colors of every card. See [Dashboard cards](https://github.com/Cheerpipe/ha-open-brew-by-weight/blob/main/docs/cards.md).

<p>
  <img src="https://raw.githubusercontent.com/Cheerpipe/ha-open-brew-by-weight/main/docs/images/cards/preset.png" alt="Preset card" width="270">
  <img src="https://raw.githubusercontent.com/Cheerpipe/ha-open-brew-by-weight/main/docs/images/cards/shot-chart-preset.png" alt="Last shot card" width="270">
  <img src="https://raw.githubusercontent.com/Cheerpipe/ha-open-brew-by-weight/main/docs/images/cards/shot-details.png" alt="Shot details card" width="270">
</p>

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="https://raw.githubusercontent.com/Cheerpipe/ha-open-brew-by-weight/main/docs/images/dashboard/stats-dark.png">
  <img src="https://raw.githubusercontent.com/Cheerpipe/ha-open-brew-by-weight/main/docs/images/dashboard/stats-light.png" alt="A Stats view with the shot time, shot consistency and cut accuracy cards next to the last shot's weight and flow">
</picture>

### Controls

- **Active preset.** Choose one of the presets you saved on the controller, such as
  a morning double or a decaf. Use a dropdown, a dashboard button or an automation.
- **Restart.** Restart the controller without cutting a shot short, because it waits
  until the shot ends.

Seven switches change how your shots stop. A shot is fast when it reaches
your target before the time window in your preset, and slow when it takes longer:

| Switch | When it's on | When it's off |
| --- | --- | --- |
| Brew by weight | Your shot stops at your target yield. | You stop each shot yourself. If you forget, it ends at 60 seconds on most machines. |
| Scale guard | If you start a shot without a scale, the controller blocks it. | The shot runs without a scale, and you stop it yourself. If you forget, it ends at 60 seconds on most machines. |
| Scale-loss backup | If the scale disconnects, your shot still ends close to your target. | If the scale doesn't come back, you stop the shot yourself. If you forget, it ends at the longest time your preset allows. |
| Shorten slow shots | A slow shot stops a few grams early, so it tastes less bitter. | A slow shot keeps going until your target, or until the longest time your preset allows. |
| Extend fast shots | A fast shot runs a few grams past your target, so the coffee isn't thin. | A fast shot stops at your target. |
| Avoid accidental touch | A bump on the cup doesn't end your shot. | A bump on the cup can end your shot early. |
| Cup protection | Your shot stops if you lift the cup, unless you turned that check off on the controller. | Your shot keeps running if you lift the cup. |

If your machine has a brew button and no [brew sensor](https://github.com/Cheerpipe/Open-Brew-by-Weight/blob/main/docs/settings/momentary.md#stopping-and-time-limits),
a shot you forget only ends at 60 seconds when a scale is connected. Without a scale,
always stop the shot yourself.

While Brew by weight is off, the other six don't apply. Scale guard can block every
shot without a scale or only your first try. You choose which in the controller's Web
UI, the page you open in your browser to set it up.

The switches are for trying something without changing your saved presets. They go
back to what you saved after an hour, or sooner if you choose another preset or the controller
restarts. You can pick a different time in the Web UI.

You can't change the preset or the switches during a shot, a rinse or a cleaning.

### On a La Marzocco machine

- **Machine power.** See whether the machine is on, and have it hot when you wake
  up. [Machine power](https://github.com/Cheerpipe/ha-open-brew-by-weight/blob/main/docs/entities.md#machine-power)
- **Standby rules.** Put the machine in standby after your last shot, or when
  nobody has used it for a while.
  [Standby rules](https://github.com/Cheerpipe/ha-open-brew-by-weight/blob/main/docs/entities.md#standby-rules)

### Ideas for automations

Get a summary on your phone after each shot, switch to decaf in the afternoon, or
warm up the kitchen lights while you brew. Copy them from
[Automation and dashboard ideas](https://github.com/Cheerpipe/ha-open-brew-by-weight/blob/main/docs/automations.md).

## What you need

- **Home Assistant 2026.12.2 or newer.** Earlier versions have
  [critical security vulnerabilities](https://www.home-assistant.io/blog/2026/12/11/critical-security-update-in-home-assistant-2026-12-2/).
- **An espresso machine with an Open Brew by Weight controller.** If its firmware is
  too old, the setup tells you to update it.
  [See which machines it fits](https://github.com/Cheerpipe/Open-Brew-by-Weight#does-it-fit-your-machine)
- **A Bluetooth scale that works with the controller.** Without one, your shots
  don't stop by weight.
  [Check yours](https://github.com/Cheerpipe/Open-Brew-by-Weight/blob/main/libraries/EspressoScaleBLE/README.md#scale-compatibility)
- **One home network you trust,** with Home Assistant and the controller on it. Unless you set a password in the
  controller's Web UI, anyone on that network can change your preset and how your
  shots stop. Keep the controller off guest and shared networks.
- **A local address for Home Assistant that starts with `http://`.** The controller
  sends its updates there and can't use `https://`. Set it under
  **Settings → System → Network → Local network**, for example
  `http://192.168.1.20:8123`.

## Install it

### With the Marketplace (recommended)

[![Open your Home Assistant instance and open this repository inside the Marketplace.](https://my.home-assistant.io/badges/marketplace_repository.svg)](https://my.home-assistant.io/redirect/marketplace_repository/?owner=Cheerpipe&repository=ha-open-brew-by-weight&category=integration)

1. Click the button above and add the repository. You can also open
   **Settings → Marketplace**, select **Add from link** and paste
   `https://github.com/Cheerpipe/ha-open-brew-by-weight`.
2. If the Marketplace asks you to connect GitHub, follow its steps.
3. Open **Open Brew by Weight** in the list and select **Install**.
4. Restart Home Assistant if it asks you to.

### By hand

1. Download the latest release from the
   [releases page](https://github.com/Cheerpipe/ha-open-brew-by-weight/releases).
2. Copy its `custom_components/open_brew_by_weight` folder into the
   `custom_components` folder of your Home Assistant configuration. Create that
   folder if it doesn't exist.
3. Restart Home Assistant.

## Connect your controller

1. Go to **Settings → Devices & services**. Your controller should appear under
   **Discovered**.
2. Select **Add** and confirm.

Your controller appears as one device with all its sensors and controls.

If Home Assistant doesn't find it, add it yourself:

[![Open your Home Assistant instance and start setting up Open Brew by Weight.](https://my.home-assistant.io/badges/config_flow_start.svg)](https://my.home-assistant.io/redirect/config_flow_start/?domain=open_brew_by_weight)

1. Click the button above, or select **Add integration** and choose
   **Open Brew by Weight**.
2. Enter the controller's IP address or its local name, such as
   `openbrewbyweight.local`.

The controller can only send its updates to one place. If they already go somewhere
else, such as Node-RED or an old YAML setup, Home Assistant asks you first, because
that place stops getting them.

### If your controller has a password

If you protected the controller's Web UI with a password, Home Assistant asks for
permission once. Use either way:

- **Approve it in the Web UI.** Home Assistant shows a four-digit code. Open the
  Web UI on your phone, check that it shows the same code and tap **Allow**. Then
  select **Submit** in Home Assistant. You have two minutes.
- **Type the controller password** in Home Assistant, the one you use to open the
  Web UI. It's used once and never saved.

## Learn more

| I want to… | Read |
| --- | --- |
| Know what each sensor and switch does | [Entity guide](https://github.com/Cheerpipe/ha-open-brew-by-weight/blob/main/docs/entities.md) |
| Add or restyle a card | [Dashboard cards](https://github.com/Cheerpipe/ha-open-brew-by-weight/blob/main/docs/cards.md) |
| Copy an automation | [Automation and dashboard ideas](https://github.com/Cheerpipe/ha-open-brew-by-weight/blob/main/docs/automations.md) |
| Fix a problem | [Troubleshooting](https://github.com/Cheerpipe/ha-open-brew-by-weight/blob/main/docs/troubleshooting.md) |
| Change the controller's address or test the connection again | [Reconfigure](https://github.com/Cheerpipe/ha-open-brew-by-weight/blob/main/docs/how-it-works.md#reconfigure) |
| Know who can see my data, or remove the integration | [How it works](https://github.com/Cheerpipe/ha-open-brew-by-weight/blob/main/docs/how-it-works.md) |
| Move from the old YAML package | [Moving from the old YAML package](https://github.com/Cheerpipe/ha-open-brew-by-weight/blob/main/docs/how-it-works.md#moving-from-the-old-yaml-package) |
| See what's new | [Changelog](https://github.com/Cheerpipe/ha-open-brew-by-weight/blob/main/CHANGELOG.md) |
| Contribute | [Contributing](https://github.com/Cheerpipe/ha-open-brew-by-weight/blob/main/CONTRIBUTING.md) |

For problems with the controller, its scale or its Web UI, go to the
[controller's repository](https://github.com/Cheerpipe/Open-Brew-by-Weight).

## License

Copyright © 2024–2026 Felipe Urzúa and contributors.

Licensed under the [GNU Affero General Public License v3.0 or later](https://github.com/Cheerpipe/ha-open-brew-by-weight/blob/main/LICENSE),
the same license as the Open Brew by Weight firmware.
