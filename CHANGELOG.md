# Changelog

## 0.14.0

- **Update Home Assistant first.** You now need Home Assistant 2026.12.2 or newer.
  Earlier versions have
  [critical security vulnerabilities](https://www.home-assistant.io/blog/2026/12/11/critical-security-update-in-home-assistant-2026-12-2/).
- **Install it from the Marketplace.** The README now shows how to install Open Brew by
  Weight from the Marketplace that comes with Home Assistant, instead of HACS.

## 0.13.3

- **Cards for shots you stop yourself.** When a preset has **Brew by weight** off, the
  preset card no longer draws a chart with a stop that won't happen. It reminds you
  that you stop each shot yourself. The last shot card no longer draws the longest
  shot time for those shots.
- **When a forgotten shot ends.** The README now says that a shot you forget ends at
  60 seconds on most machines, but not on all of them. If your machine has a brew
  button and no brew sensor, that only happens when a scale is connected. Without a
  scale, always stop the shot yourself.
- **Scale touched.** The guide now explains that something kept pressing on the cup or
  the scale for a second. A quick bump doesn't end your shot that way.

## 0.13.2

- **Errors that say what to do.** When a preset, a switch or a standby rule can't
  change, Home Assistant tells you what to try. If a shot, a rinse or a cleaning is
  running, it says so. The technical reason is in the Home Assistant log.
- **Clearer setup.** You can see what happens if you don't send the updates to Home
  Assistant. **Reconfigure** explains which address goes in each box.
- **Fast and slow shots.** The reason a shot ended now says *Fast shot, stopped above
  target* or *Slow shot, stopped below target*. Your automations keep working, because
  the values behind the names didn't change. A notification that shows the reason will
  use the new words.
- **A clearer README.** It says that you need a scale, and what each switch does to your
  shot when it's on and when it's off.
- **Preset card.** Screen readers describe the chart in the same words as the Web UI.

## 0.13.1

- **A clearer name for shots that reach 60 seconds.** The sensor and the cards now
  say *Auto-stop at 60 s* instead of *Ended at 60 s*, because the controller stopped
  the shot. Your automations keep working, because the value behind the name is still
  `hard_limit`.

## 0.13.0

- **Setup and errors that say what to do.** The setup screens, errors and repairs
  are rewritten in plain words. They now talk about the **controller password**,
  as the Web UI does.
- **Clearer reasons for how a shot ended.** For example, *Hard limit* is now
  *Ended at 60 s*, and *Sustained weight* is now *Scale touched*. The cards use the
  same names. Your automations keep working, because the values behind the names
  didn't change. A notification that shows the reason will use the new words.
- **A new README.** It lists every feature by what you use it for, and says what
  you need before you install.
- **How long a switch change lasts.** The guides now say that it's one hour with
  controller firmware 2.1.0 or newer, unless you pick another **Duration** in the
  Web UI. See [Controls](docs/entities.md#controls).

## 0.12.0

- **Slow shots stay on the Stats cards.** A shot that **Max shot time**
  stopped before it reached its target now shows on the Shot time, Shot
  consistency and Cut accuracy cards, drawn in gray with a dashed outline and
  labelled **Max shot time**, instead of quietly dropping out. Like a shot a
  guard stopped, it counts as a slow shot on the timing cards, and Cut
  accuracy shows how far it fell short without counting it as a missed cut.
  Needs the controller firmware that sends these shots; with older firmware
  the cards look as before. See [Stats cards](docs/cards.md#stats-cards).

## 0.11.1

- **Machine power explained for cloud outages.** The guide now says what the
  **Machine power** switch does when La Marzocco's cloud is down and the
  controller's firmware can reach the machine over Bluetooth: it works the
  same, and your automations need no changes. Nothing else changed in the
  integration. See [Machine power](docs/entities.md#machine-power).

## 0.11.0

- **Standby rules for your La Marzocco machine.** Firmware that offers them
  adds **Standby after a shot** and **Standby when idle**, each with a
  delay, so you can see and change from Home Assistant when the controller
  puts the machine in standby by itself. See
  [Standby rules](docs/entities.md#standby-rules).

## 0.10.2

- **Works without `default_config`.** If you had removed `default_config`
  from your Home Assistant configuration, the integration could keep retrying
  and never start. It now loads the webhook support it needs by itself.

## 0.10.1

- **Verified on Home Assistant 2026.12.** The integration was checked against
  Home Assistant 2026.12.1 and works; its automated tests now run on that
  release too. Home Assistant 2026.9 is still the oldest version supported.
- **Easier to find.** The integration now declares its category, so HACS and
  the Home Assistant Marketplace can list it with other kitchen devices.

## 0.10.0

- **Turn your La Marzocco machine on and off.** A new **Machine power**
  switch shows whether the machine is on or in standby and can switch it,
  for example to start heating before you wake up. It needs firmware that
  offers it, and works only once you allow it on the controller under
  **Admin → Machine control**. See
  [Machine power](docs/entities.md#machine-power).

## 0.9.2

- **Stats cards name shots by their number.** On the Shot consistency and
  Cut accuracy cards, the shot under the cursor now carries the number shown
  on its card in the controller's Shots page, instead of its position in the
  chart. Controllers on older firmware keep showing the position.
- **Weights and ratios round the way the controller does.** A value that
  falls exactly halfway, such as 36.05 g, or 36.9 g from 18 g for a ratio of
  2.05, now always rounds up (36.1 g, 1:2.1) on the shot card and in the shot
  chart's readout. Before, some of these rounded down.

## 0.9.1

- **Nothing changes in Home Assistant.** This release keeps the integration's
  test data in step with the controller's firmware, whose presets can now
  link their dose and target yield so the ratio stays put while you change
  either one. That link lives in the controller's Settings page; the
  integration doesn't use it, so update whenever it suits you.

## 0.9.0

- **Three new Stats cards.** **Shot time**, **Shot consistency** and **Cut
  accuracy** bring the charts of the controller's Stats page to your
  dashboard, drawn exactly as the Web UI draws them, with the same figures and
  legends. Each follows a preset and a number of recent shots you choose, and
  can let viewers pick another one from the card. See
  [Dashboard cards](docs/cards.md#stats-cards).
- **Your whole history, with the companion.** When an Open Brew by Weight
  Companion keeps your shot archive, the Stats cards read it there and also
  offer the last 500 and 1,000 shots. Home Assistant finds the companion
  through the controller and trusts it the first time; nothing to set up.
- **Pills and chips look like the Web UI's.** The bubble you see while dragging
  the preset card's example shot is outlined in the stop line's red and fits
  its text, and the last shot's verdict uses the Web UI's capsule with a dot.
  The preset dropdown's arrow no longer sits against its border.
- **Needs current firmware.** The Stats cards need controller firmware that
  shares its Stats charts; with older firmware they ask you to update. Their
  companion path needs a companion that accepts Home Assistant's key when the
  Web UI password is on; with an older one, they show the controller's shots.

## 0.8.9

- **Nothing changes in Home Assistant.** This release keeps the integration's
  test data in step with the controller's firmware, whose presets gained the
  La Marzocco steam settings and whose shot records now say what each shot
  did to the drip correction. The integration uses neither, so update
  whenever it suits you.

## 0.8.8

- **Guards and stop reasons look and read as on the controller.** The
  **No-scale BBW** switch is now **Scale guard**, the name the controller's
  Web UI uses. Only its display name changes: your entity, dashboards and
  automations keep working. **Last shot stop detail** now says *Scale-loss
  backup*, *Sustained weight*, *Hard limit*, *Max time* and *Web connection
  lost*, and **Last activation type** says *Blocked: no scale*. The switches
  for brew by weight, fast and slow shots, the scale-loss backup and cup
  protection have new icons that match the controller's.
- **The last shot card says how a shot ended in the controller's words.** A
  shot that touch protection held and sustained weight ended now shows
  *Sustained weight* instead of *Touch fallback*.

## 0.8.7

- **Recent shots sit where they really stopped on the preset card.** Their dots
  always sat on the target line, although a shot stops wherever the cut line
  stands when it gets there. Each dot is now on the cut line, where that shot
  actually stopped, just as in the controller's Web UI.

## 0.8.6

- **Nothing changes in Home Assistant.** This release keeps the integration's
  test data in step with the controller's firmware, which renamed a preset
  field the integration does not use. Update whenever it suits you.

## 0.8.5

- **The preset and last shot cards draw again on current firmware.** Since
  transition firmness became a slider on the controller, the preset card said
  "This preset can't be drawn" and the last shot card lost its preset charts.
  Both now draw any firmness, exactly as the controller's Web UI does, and still
  work with older firmware.

## 0.8.4

- **Your controller can't be impersonated by discovery.** A device on your
  network announcing itself as your controller could quietly take its place and
  receive the integration's access key. An existing controller now moves to a
  new address on its own only when the Web UI password is off and nothing answers
  at the old address. Otherwise use **Reconfigure**. The setup dialogs now show
  the address.
- **A controller that loses power is noticed.** A light check every 5 minutes,
  skipped during a shot, marks its entities unavailable and brings them back
  when it returns. Updates are still pushed.
- **Sturdier against odd answers.** Answers from the controller have a size limit,
  redirects are refused, implausible numbers are rejected, a long webhook is read
  whole, and a failed setup always retries.

## 0.8.3

- **Your statistics stay the controller's.** The Open Brew by Weight
  Companion can now keep your whole shot history and show statistics over
  hundreds of shots in the controller's Web UI. The integration's averages
  keep coming from the controller's ten newest good shots, so they can differ
  from the longer windows you see in the Web UI. The README explains this
  under *Your recent form*. Nothing else changes in this release.

## 0.8.2

- **The last shot chart names its dashed tail.** In *Preset + weight*, the
  legend now separates **Last shot**, the solid weight line up to the stop,
  from **Drip after the stop**, the dashed tail that follows it, matching the
  controller's Web UI. The **Shot stopped** and **Final weight, after drips**
  dots in the legend are now exactly the size of the marks on the chart.

## 0.8.1

- **A quiet log while the controller starts.** Right after the controller
  restarts, it can take a moment before the last shot's curve is ready. The
  integration keeps showing the last shot it already has and refreshes it
  shortly after, and no longer writes a warning to the Home Assistant log each
  time this happens. Real errors are still reported as warnings.

## 0.8.0

- **Charts show the whole weight range.** Next to *Target*, the preset and
  last shot charts now name how far the stop line moves: *Up to 42 g* over
  its high level for fast shots and *Down to 33 g* under its low one for
  slow shots, as the controller's own preset graph does. Fixed presets and
  presets without brew by weight keep just the target. Restyle the new
  labels with `--obbw-hold-label-color`.

## 0.7.1

- **Charts never guess a transition.** The preset and last shot charts draw
  each side's transition only as the controller reports it. If one is ever
  missing, the chart stays hidden instead of falling back to a 5-second smooth
  step that might not match where the controller cuts.

## 0.7.0

- **Charts follow each preset's transitions.** The preset and last shot charts
  draw the cut line with each preset's own Fast and Slow transitions — their
  length and curve, as set in the controller's Settings — and cut exactly where
  the controller does. A last shot keeps the transitions it ran with.
  Controllers on earlier firmware keep drawing their 5-second smooth step.

## 0.6.3

- **Card settings show up for real.** The settings of every card could open
  with an empty *Config* tab. Now the device, the chart, the chart buttons,
  the fields, and every other option show up in the visual editor.
- **Charts fit their card.** At a section's usual width, the preset and last
  shot charts no longer run past the card's right edge.
- **Cards load in every browser.** In browsers where Home Assistant adds its
  own support for scoped elements, the cards could show *Configuration
  error*. They now load there too.
- The last shot card's cursor starts where the shot stopped, so it reads both
  weight and flow; the details card spans the section's width by default and
  keeps the rating stars on one line.
- Card names in the card picker follow Home Assistant's language even when it
  differs from the browser's.
- Ready for Home Assistant 2027.10, which drops an older way of finding a
  device's integration.
- Screenshots of every card and styling example in
  [Dashboard cards](docs/cards.md) and the README.

## 0.6.2

- **Card settings show up.** Opening a card's settings could show an empty
  *Config* tab when no built-in card had been edited first in that session.
  Every option is there now: the device, which chart to show, the chart
  buttons, the fields, and the rest.
- Card names in the card picker follow Home Assistant's language instead of
  the browser's.

## 0.6.1

- **Shot details card:** *Cut at* and *Drip* are right on a shot whose
  curve has no reading after the stop when its last reading and an event,
  such as the first drop, fall at the same moment. The controller's Web UI
  gets the same fix in its next firmware.

## 0.6.0

Two more dashboard cards for your last shot, joining the preset card. Like
it, they come with the integration: update, reload your browser once, and look
for them when adding a card. They need the same controller firmware as 0.5.0.

- **Last shot card.** Your last shot four ways, the same charts as the
  controller's Web UI: over the preset it ran with, weight and flow together,
  or either alone. Buttons above the chart switch between them and each
  browser remembers the pick. Hover, drag, or use the arrow keys to read the
  shot at any moment: time, weight, flow, and the stop line there. The weight
  line changes color where a guard stepped in, and a dashed tail shows the
  drips after the stop.
- **Shot details card.** Every number of your last shot, like a shot card on
  the controller's Stats page: duration and yield in large type, then goal,
  error, drip, flow, first drop, dose, ratio, how it ended, the scale, your
  rating, and more. Choose and order the fields, pick which show as large
  numbers, and set the columns.
- Both show when the shot ended, its preset, and how it ended at the top,
  follow dark mode and your language (English and Spanish), and can be
  restyled with UIX, card-mod, or a theme. See
  [Dashboard cards](docs/cards.md).

## 0.5.0

Your first dashboard card: the **preset card** draws how a preset decides when
to stop a shot, the same chart as the controller's Web UI. It comes with the
integration, so there's no dashboard resource to add: install, reload your
browser once, and look for **Open Brew by Weight preset** when adding a card.

The card needs Open Brew by Weight firmware that shares preset settings and
shot curves with Home Assistant; update the controller together with this
release. With older firmware the integration works as before and the card asks
you to update.

- **See the whole preset.** The *Stop at* line, the on-recipe window, how far
  a fast shot is extended and a slow one shortened, the stretch before weight
  cuts start, and dots for when your recent shots reached the target.
- **Try a shot.** Drag the example shot along the chart, or use the arrow
  keys: the card tells you when it would reach the target, whether that's
  fast, on recipe, or slow, and at what weight it would stop.
- **Switch presets from the card.** An optional dropdown changes the active
  preset; it stays locked while a shot runs.
- **Follow the active preset or pin one**, and hide the header, legend, note,
  example shot, or recent shots to fit your dashboard.
- **Make it yours.** Every color, line, and band can be changed with UIX,
  card-mod, or a Home Assistant theme: fast, slow, and on-recipe colors, each
  band on its own, the stop line's color and width, the background, and more.
  See [Dashboard cards](docs/cards.md).
- Follows Home Assistant's dark mode and language (English and Spanish).
- Home Assistant now keeps each preset's settings and the last shot's weight
  curve, the data behind the controller's charts. It reads the curve once per
  shot and remembers it across restarts, so open dashboards never add traffic
  to the controller.

## 0.4.0

Switches changed together now reach the controller as one change. This needs
Open Brew by Weight firmware that accepts several Quick Settings in one
update; update the controller together with this release.

- A scene or an automation that flips several switches sends them in a single
  update: they apply at the same moment, Home Assistant confirms them once, and
  the controller sends one update back instead of one per switch.

## 0.3.0

Adds support for the controller's optional Web UI password. To use it, the
controller needs Open Brew by Weight firmware that includes that password.
With older firmware, or with the password turned off, the integration works
exactly as before and setup asks for nothing new.

- Works with the controller's optional Web UI password. While it is on, setup
  asks for permission once: approve a four-digit code from the Web UI, or type
  the device password, which is used once and never saved.
- If the controller stops accepting Home Assistant (for example after
  **Disconnect** in its **Admin → Access**), Home Assistant shows a
  reauthentication notice instead of retrying forever. Entities stay
  unavailable until you answer it; nothing is removed.

## 0.2.0

First release from its own repository. The integration itself works the same
as the version that shipped inside the firmware repository.

- Install from HACS, with automatic discovery of controllers on your network.
- Live shot state, last shot, last activation, and recent stats sensors.
- Active preset selector, seven quick toggles mirroring the Web UI header, and
  a shot-safe restart button.
- Brand icons ship with the integration, so they appear without waiting for
  Home Assistant's brands repository.
- New user guides: entities, automation and dashboard ideas, troubleshooting,
  and how it works.
