# Entity guide

Everything the integration adds lives on one device: your controller. Entity
names below are what you'll see in Home Assistant. Entity IDs are built from
your device's name, so a controller called *Openbrewbyweight* gives you IDs
like `sensor.openbrewbyweight_last_shot_final_weight`. If you renamed the
controller in its Web UI, your IDs use that name instead; check
**Settings → Devices & services → Entities** when in doubt.

The device page also has a **Visit** link that opens the controller's Web UI.

## Right now

| Entity | What it tells you |
| --- | --- |
| **Shot state** | *Brewing* while a shot is running, *Idle* otherwise. It changes the instant the controller sees the shot start or end. |

## Last shot

These describe the newest shot the controller recorded, the same one shown on
the controller's Home page when it's idle. Very short or near-empty activations
(2 g or less) don't count as shots, so a quick flush won't replace your last
real espresso here.

| Entity | What it tells you |
| --- | --- |
| **Last shot** | When the shot ended. Unavailable if the controller hadn't set its clock yet when you pulled it. |
| **Last shot duration** | How long the shot ran, in seconds. |
| **Last shot final weight** | What ended up in the cup, in grams. |
| **Last shot target weight** | What you asked for, in grams. |
| **Last shot average flow** | Average flow over the shot, in grams per second. |
| **Last shot first drop** | Seconds from start until the first drop hit the cup. |
| **Last shot type** | *Automatic* (stopped by weight), *Timer only*, or *Manual*. |
| **Last shot stop detail** | Why the shot ended. See below. |
| **Last shot preset** | The preset you were using. |
| **Last shot rating** | The stars you gave it in the Web UI, or *Unrated*. |

### Why a shot ended

**Last shot stop detail** tells you what ended the shot. A fast or slow shot reads
*Target reached* too, if it stopped at its target weight.

| Shown as | Meaning |
| --- | --- |
| Target reached | The shot hit its target weight and stopped. |
| Fast shot, stopped above target | The shot reached your target too soon, so **Extend fast shots** let it run a few grams more. |
| Slow shot, stopped below target | The shot was taking too long, so **Shorten slow shots** stopped it a few grams before your target. |
| Fast shot, stopped by time / Slow shot, stopped by time | You'll only see these with older controller firmware, which could stop a fast or slow shot at a time you set. |
| Scale-loss backup | The scale disconnected during the shot, so the controller stopped it by time, as close to your target as it could. |
| Cup removed | Cup protection stopped the shot when the cup left the scale. |
| Scale touched | Something kept pressing on the cup or the scale for a second, so the controller stopped the shot. You may have more or less coffee than you wanted. A quick bump doesn't do this. |
| Stopped at the machine | You stopped it with the paddle or the brew button. |
| Web UI shot stopped at the machine | You started it in the Web UI, then moved the paddle or pressed the brew button. |
| Stopped in Web UI | You stopped it from the Web UI. |
| Web UI disconnected | The Web UI that was running the shot lost its connection. Only older controller firmware stops a shot for this. |
| Auto-stop at 60 s | Nothing had stopped it after 60 seconds, so the controller did. |
| Max time | It reached **Max shot time**, the longest a shot can run with that preset. |
| Unusual weight | The scale showed more than 1 kg, so the controller couldn't trust it and stopped the shot. Check what's on the scale. |
| Safety stop | The controller found a fault in itself and stopped the shot. Check **Diagnostic → Log** in its Web UI before you pull another. |
| Other | Anything else. |

In automations, use the raw values: `normal_target`, `extended_max_weight`,
`extended_min_time`, `slow_max_time`, `slow_min_weight`, `auto_to_manual`,
`cup_removed`, `touch_weight_fallback`, `activator`, `physical_override`,
`web_stop`, `web_heartbeat`, `hard_limit`, `wall_limit`, `weight_anomaly`,
`relay_safety`, and `other`.

## Last activation

Your machine does more than pull shots. These follow the newest entry in the
controller's History page, whatever it was.

| Entity | What it tells you |
| --- | --- |
| **Last activation** | When it happened. |
| **Last activation type** | *Shot*, *Rinse*, *Backflush*, *Full clean*, *Power on*, *Other*, or *Blocked: no scale* (a shot attempt the scale guard blocked because no scale was connected). |
| **Last activation duration** | How long the machine was active, in seconds. |

*Backflush* means the controller confirmed the machine's own quick automatic
backflush ran, even if it was interrupted. *Full clean* is the controller's
guided cleaning: the maker's full routine with cleaner, step by step, recorded
whether it finished or stopped early. Neither ever touches your shot
statistics. If newer controller firmware records a kind of activation this
version of the integration doesn't know yet, **Last activation type** shows
as unknown until you update, and the other sensors keep working.

## Stats

Averages over your ten most recent recorded shots, the same numbers as the
controller's Stats page. They're great in a history graph. They always come from
the controller, so a companion or a larger number of shots in the Web UI doesn't
change them.

| Entity | What it tells you |
| --- | --- |
| **Stats shot count** | How many shots the averages are based on (up to ten). |
| **Stats average duration** | Seconds. |
| **Stats average yield** | Grams in the cup. |
| **Stats average error** | How far, on average, shots stopped by weight landed from where they were meant to stop, as a percentage. Lower is better. |
| **Stats average flow** | Grams per second. |
| **Stats shots per day** | Your recent daily pace. |

## Controls

| Entity | What it does |
| --- | --- |
| **Active preset** | Choose which preset the controller uses. The list comes from the presets you've set up on the controller. |
| **Brew by weight** | Off means shots stop by hand for now, without changing your preset. |
| **Scale guard** | Watches for shots started without a usable scale and warns or blocks them, depending on how it's set up on the controller. Turning it back on restores the mode you used last. |
| **Scale-loss backup** | Keep a shot under control if the scale disconnects mid-shot. |
| **Shorten slow shots** | Cut a choking shot short at its limits. |
| **Extend fast shots** | Let a gushing shot run a little longer so the cup isn't thin. |
| **Avoid accidental touch** | Ignore brief bumps, like a hand steadying the cup, so they can't end a shot early. |
| **Cup protection** | Turns on the cup checks set up on the controller, such as stopping the shot if the cup is lifted off the scale. |
| **Machine power** | La Marzocco machines only: shows whether the machine is on or in standby, and turns it on or off. See [Machine power](#machine-power). |
| **Standby after a shot**, **Standby when idle** | La Marzocco machines only: turn on the controller's rules that put the machine in standby after your last shot, or after a while without use. Each has a matching **delay** to choose how long it waits. See [Standby rules](#standby-rules). |
| **Restart Open Brew by Weight** | Restarts the controller. If a shot is running, it waits until the shot finishes. |

A few things worth knowing about the controls:

- **Changes are temporary.** The seven switches from *Brew by weight* to *Cup
  protection* mirror the Web UI header panel, and so does how long a change lasts.
  It's one hour unless you pick another **Duration** in that panel, or less if you
  choose another preset or the controller restarts. With firmware older than
  2.1.0, only those last two end it.
- **Nothing changes mid-shot.** All switches and the preset selector are
  unavailable while a shot is running. The six protection switches are also
  unavailable while *Brew by weight* is off, since there's no automatic stop to
  protect.
- **What you see is what the controller confirmed.** When you pick a preset or
  flip a switch, Home Assistant waits for the controller to accept it before
  showing the new value. If the change doesn't go through, the old value stays and
  you get an error that says what to do.
- **Several switches at once are one change.** A scene or an automation that
  flips several switches together sends them to the controller in a single
  update, so they take effect at the same moment and the controller sends one
  update back.

## Machine power

On a La Marzocco machine, **Machine power** shows whether the machine is on or
in standby and lets you switch it, for example to start heating before you
wake up. The controller does the switching, exactly like the power button on
its Home page: through La Marzocco's cloud or, when the cloud is down and the
controller's firmware supports it, over Bluetooth. The switch works the same
either way, so your automations need no changes.

- **Allow it on the controller first.** Until **Allow turning the Micra on
  and off** is on in the controller's Web UI under **Admin → Machine
  control**, the switch still shows the machine's state, but using it gives
  an error that tells you where to allow it.
- **Not during a shot.** The machine can't be switched on or off during a
  shot, a rinse or a cleaning; you get an error and can try again when it
  ends.
- **It follows the machine.** The switch changes when the machine confirms
  the new state, also when someone uses the La Marzocco app or the machine
  turns on with the scale. It's unavailable while the controller can't tell,
  for example when **Show power state** is off in the controller's Settings.
- **Heating with nobody around is your call.** An automation that switches
  the machine on means it heats up with nobody next to it.

The switch appears only on controllers built for a La Marzocco machine and
running firmware that offers it.

## Standby rules

On a La Marzocco machine, the controller can put the machine in standby by
itself, and these four entities change the same settings as **Settings →
Machine power** in its Web UI:

- **Standby after a shot** and **Standby after a shot: delay** (5 to 30
  min): standby a while after your last shot, backflush or cleaning.
- **Standby when idle** and **Standby when idle: delay** (30 min to 4 h):
  standby once nobody has used the machine for a while, rinses included.

They sit with the device's settings rather than its controls, because they
are saved on the controller and keep working without Home Assistant. Unlike
the switches above, a change here is permanent; like them, it can't be made
during a shot. The controller never switches the machine off during a shot, a rinse or
a cleaning, and both rules need **Show power state** on in its Settings. A
change made in the Web UI shows up here within 5 minutes. See the
controller's guide for how the rules behave.

They appear only on controllers built for a La Marzocco machine and running
firmware that offers them.

## Diagnostic entities

These describe the controller itself and live in the device's *Diagnostic*
section.

| Entity | What it tells you |
| --- | --- |
| **Controller** | The controller's hardware profile, such as `esp32-s3-relay-x1-speaker`, with the chip and firmware version as attributes. |
| **Machine** | The espresso machine the firmware was built for, such as *La Marzocco Linea Micra*. |
| **Controller IP** | The controller's current address. It follows along if your router hands out a new one. |

The device page also lists the controller's Wi-Fi and Bluetooth addresses, so
you can match it to what your router or a Bluetooth scanner shows.
