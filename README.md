<p align="center">
  <img src="https://raw.githubusercontent.com/Cheerpipe/ha-open-brew-by-weight/main/custom_components/open_brew_by_weight/brand/logo.png" alt="Open Brew by Weight" width="256">
</p>

# Open Brew by Weight for Home Assistant

[![HACS Custom](https://img.shields.io/badge/HACS-Custom-41BDF5.svg)](https://hacs.xyz/)
[![Validate](https://github.com/Cheerpipe/ha-open-brew-by-weight/actions/workflows/validate.yml/badge.svg)](https://github.com/Cheerpipe/ha-open-brew-by-weight/actions/workflows/validate.yml)
[![Tests](https://github.com/Cheerpipe/ha-open-brew-by-weight/actions/workflows/tests.yml/badge.svg)](https://github.com/Cheerpipe/ha-open-brew-by-weight/actions/workflows/tests.yml)
[![License: AGPL v3](https://img.shields.io/badge/License-AGPL_v3-blue.svg)](https://github.com/Cheerpipe/ha-open-brew-by-weight/blob/main/LICENSE)

See every espresso shot in Home Assistant a moment after it ends, switch presets
from your dashboard, and build automations around your coffee.

This integration connects Home Assistant to
[Open Brew by Weight](https://github.com/Cheerpipe/Open-Brew-by-Weight), a small
controller inside your espresso machine that stops each shot at the weight you
want. They talk over your home network, so you don't need an account or a cloud
service.

> [!IMPORTANT]
> **Home Assistant never starts or stops a shot.** You always do that yourself.
> On a La Marzocco machine, Home Assistant can turn the machine on or put it in
> standby, but only after you allow it on the controller. An automation that turns
> it on heats it up even if nobody is there.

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
- **Shot time, Shot consistency and Cut accuracy.** Bring these charts from the
  controller's Stats page to your dashboard. With a
  [companion](https://github.com/Cheerpipe/open-brew-by-weight-companion), they
  cover your whole shot history.

You can change every color. See [Dashboard cards](https://github.com/Cheerpipe/ha-open-brew-by-weight/blob/main/docs/cards.md).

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

- **Switch presets** from a dropdown, a dashboard button or an automation.
- **Change how your shots stop.** Turn brew by weight, scale guard, scale-loss
  backup, shorten slow shots, extend fast shots, avoid accidental touch and cup
  protection on or off. Changes last an hour unless you choose another
  **Duration** in the Web UI, and your presets stay as you saved them.
- **Restart the controller.** If a shot is running, it waits for it to end.

You can't switch presets or change how shots stop during a shot.

### On a La Marzocco machine

- **Machine power.** See whether the machine is on, and heat it up before you wake
  up. [Machine power](https://github.com/Cheerpipe/ha-open-brew-by-weight/blob/main/docs/entities.md#machine-power)
- **Standby rules.** Put the machine in standby after your last shot, or when
  nobody has used it for a while.
  [Standby rules](https://github.com/Cheerpipe/ha-open-brew-by-weight/blob/main/docs/entities.md#standby-rules)

### Ideas for automations

Get a summary on your phone after each shot, switch to decaf in the afternoon, or
warm up the kitchen lights while you brew. Copy them from
[Automation and dashboard ideas](https://github.com/Cheerpipe/ha-open-brew-by-weight/blob/main/docs/automations.md).

## What you need

- **Home Assistant 2026.9 or newer.**
- **A controller with Open Brew by Weight.** If its firmware is too old, the setup
  tells you to update it.
- **One home network you trust.** Without a password, anyone on that network can
  change your presets and how your shots stop. Keep the controller off guest and
  shared networks.
- **A local address for Home Assistant that starts with `http://`.** The controller
  sends its updates there and can't use `https://`. Set it under
  **Settings → System → Network → Local network**, for example
  `http://192.168.1.20:8123`.

## Install it

### With HACS (recommended)

[![Open your Home Assistant instance and open this repository inside HACS.](https://my.home-assistant.io/badges/hacs_repository.svg)](https://my.home-assistant.io/redirect/hacs_repository/?owner=Cheerpipe&repository=ha-open-brew-by-weight&category=integration)

1. Click the button above, or open **HACS** and search for **Open Brew by Weight**.
   If it isn't there, open **HACS → ⋮ → Custom repositories**, paste
   `https://github.com/Cheerpipe/ha-open-brew-by-weight` and choose **Integration**.
2. Select **Download**.
3. Restart Home Assistant.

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

The controller can only send its updates to one place. If it already sends them
somewhere else, such as Node-RED or an old YAML setup, Home Assistant asks before
it takes over.

### If your controller has a password

If the Web UI password is on, Home Assistant asks for permission once. Use either
way:

- **Approve it in the Web UI.** Home Assistant shows a four-digit code. Open the
  Web UI on your phone, check that it shows the same code and tap **Allow**. Then
  select **Submit** in Home Assistant. You have two minutes.
- **Type the controller password** in Home Assistant. It's used once and never
  saved.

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
