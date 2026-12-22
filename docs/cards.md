# Dashboard cards

The integration comes with dashboard cards that draw your controller's data
the way its Web UI does. They're installed with the integration: there's no
resource to add and nothing else to download. After installing or updating,
reload your browser once so it picks up the new cards.

The cards need controller firmware that shares preset settings and shot
curves with Home Assistant, and the Stats cards need firmware that shares its
Stats charts too. With older firmware a card asks you to update.

## Preset card

Shows how a preset decides when to stop a shot: the weight it stops at over
time (the red *Stop at* line), the on-recipe window, how far it extends a fast
shot or shortens a slow one, and when your recent shots reached the target.
Labels on the line name the target and how far it moves, for example
*Up to 42 g* and *Down to 33 g*.

Drag along the chart, or use the arrow keys once it has focus, to move the
example shot. The line under the chart tells you when that shot would reach
the target, whether the preset calls it fast, on recipe, or slow, and at what
weight it would stop.

If the preset has **Brew by weight** off, the card keeps its header but shows no
chart, because you stop each shot yourself. In its place, the card reminds you that
a shot you forget to stop ends at 60 seconds.

<p>
  <img src="images/cards/preset.png" alt="Preset card: the stop line, on-recipe window, extend and shorten bands, recent shots, and a draggable example shot" width="414">
  <img src="images/cards/preset-dark.png" alt="The same preset card in dark mode" width="414">
</p>

### Add it

Edit a dashboard, choose **Add card**, and search for **Open Brew by Weight
preset**. Pick your controller in the card settings. In YAML:

```yaml
type: custom:open-brew-by-weight-preset-card
device_id: 0123456789abcdef0123456789abcdef
```

`device_id` is the Home Assistant device, which the visual editor fills in for
you.

### Options

| Option | Default | What it does |
| --- | --- | --- |
| `device_id` | | The controller to show. |
| `preset` | `active` | `active` follows whichever preset is active. A preset number pins one preset, even when another is active. |
| `title` | the preset's name | Replaces the title. |
| `show_header` | `true` | The title, the preset's target and dose, and the preset selector. |
| `show_selector` | `true` | A dropdown that changes the active preset. Only shown while following the active preset; it's unavailable while a shot is running. |
| `show_example` | `true` | The example shot you can drag. |
| `show_readout` | `true` | The line under the chart that reads the example shot. |
| `show_arrivals` | `true` | Dots on the cut line where your recent shots stopped. |
| `show_legend` | `true` | The legend. |
| `show_note` | `true` | The note on how the typical pace is drawn. |

A pinned, minimal card for a wall tablet:

```yaml
type: custom:open-brew-by-weight-preset-card
device_id: 0123456789abcdef0123456789abcdef
preset: 2
title: Morning single
show_selector: false
show_legend: false
show_note: false
```

<img src="images/cards/preset-pinned.png" alt="A pinned preset card without selector, legend, or note" width="414">

## Last shot card

Charts your last shot the moment the controller saves it. Four charts, the
same ones the controller's Web UI draws:

- **Preset + weight**: the shot's weight over the preset it ran with, so you
  see where it crossed the stop line and whether it landed on recipe. Only
  the band the shot ended in is shaded.
- **Weight + flow**: weight and flow rate on one grid, weight on the left
  axis and flow on the right. Each 10 g line is also a flow line.
- **Weight** or **Flow** alone.

In the weight charts the line changes color where a guard stepped in: green
on recipe, red once a fast shot was extended, blue once a slow one was
shortened, gray while the scale was lost. A dashed tail shows the drips after
the stop, and faint dots mark touches the controller ignored.

Hover over the chart, drag along it, or use the arrow keys once it has focus
to read the shot at any moment. In *Preset + weight* the reading includes the
stop line at that time.

Viewers can switch charts with the buttons above it; the pick is remembered
in that browser. Turn the buttons off to always show the configured chart.

<p>
  <img src="images/cards/shot-chart-preset.png" alt="Last shot card, Preset + weight: the shot over the preset it ran with" width="414">
  <img src="images/cards/shot-chart-weight-flow.png" alt="Last shot card, Weight + flow: weight on the left axis, flow on the right" width="414">
</p>

### Add it

Search for **Open Brew by Weight last shot** when adding a card. In YAML:

```yaml
type: custom:open-brew-by-weight-shot-chart-card
device_id: 0123456789abcdef0123456789abcdef
chart: weight_flow
```

### Options

| Option | Default | What it does |
| --- | --- | --- |
| `device_id` | | The controller to show. |
| `chart` | `preset_weight` | The chart shown first: `preset_weight`, `weight_flow`, `weight`, or `flow`. A shot without its preset settings shows `weight_flow` instead of `preset_weight`. |
| `mode_switch` | `true` | Buttons that switch the chart. |
| `title` | Last shot | Replaces the title. |
| `show_header` | `true` | The title, when the shot ended, its preset, and how it ended. |
| `show_readout` | `true` | The line under the chart that reads the shot at the cursor. |
| `show_legend` | `true` | The legend. |

A flow chart for a small tile, with nothing to switch:

```yaml
type: custom:open-brew-by-weight-shot-chart-card
device_id: 0123456789abcdef0123456789abcdef
chart: flow
mode_switch: false
show_legend: false
```

<img src="images/cards/shot-chart-flow.png" alt="A flow-only last shot card without chart buttons or legend" width="414">

## Shot details card

Every number of your last shot, like a shot card on the controller's Stats
page: duration and yield in large type, then the rest in a grid that fits the
card's width.

<img src="images/cards/shot-details.png" alt="Shot details card: duration and yield in large type, then every field of the shot" width="414">

| Field | What it is |
| --- | --- |
| `duration`, `yield` | How long the shot ran and what ended up in the cup. A shot the scale lost shows its estimate, such as *~35 g est.* |
| `goal` | The target weight. |
| `error` | How far the yield landed from where the shot was meant to stop: the stop line at that moment, or the target. Shown in the accent color when over, green when under. |
| `drip` | What dripped in after the stop, when the yield was weighed after the drips. |
| `avg_flow`, `max_flow` | Average flow since the first drop, and the highest flow on the curve. |
| `first_drop` | When the first drop reached the cup. |
| `dose`, `ratio` | The preset's dose and the brew ratio. |
| `target_temp` | The machine's target temperature, when it reports one. Left out otherwise. |
| `cut_at` | The weight and time the controller stopped the shot. |
| `drip_delay` | How long the controller waited for the last drips before saving the final weight. |
| `late_cup` | When during the shot a cup placed late was tared, or *None*. |
| `ended` | Why the shot ended: on recipe, fast, slow, manual, max time, cup removed, and so on. |
| `shot_type` | Automatic, timer only, or manual. |
| `preset`, `scale` | The preset and the scale used. |
| `rating` | The stars you gave the shot in the Web UI. |

### Add it

Search for **Open Brew by Weight shot details** when adding a card. In YAML:

```yaml
type: custom:open-brew-by-weight-shot-card
device_id: 0123456789abcdef0123456789abcdef
```

### Options

| Option | Default | What it does |
| --- | --- | --- |
| `device_id` | | The controller to show. |
| `title` | Last shot | Replaces the title. |
| `show_header` | `true` | The title, when the shot ended, its preset, and how it ended. |
| `hero` | `[duration, yield]` | Fields shown as large numbers, in order. `[]` shows none. |
| `fields` | every other field | Fields in the grid, in order. |
| `columns` | fits the width | Grid columns, 1 to 6. |
| `show_empty` | `true` | Show fields the shot has no value for, as *—*. |

In the visual editor, drag fields to reorder them. A small tile with what
matters most each morning:

```yaml
type: custom:open-brew-by-weight-shot-card
device_id: 0123456789abcdef0123456789abcdef
hero: [yield]
fields: [goal, error, first_drop, ended, rating]
columns: 3
```

<img src="images/cards/shot-details-compact.png" alt="A compact shot details card: yield, then five fields in three columns" width="414">

## Stats cards

Three cards bring the charts of the controller's **Stats** page to your
dashboard, drawn exactly as the Web UI draws them, with the same figures,
colors and legends:

- **Shot time** (`open-brew-by-weight-shot-time-card`): when your shots reach
  their target, as a curve split into fast, on recipe and slow, with the share
  of shots in each.
- **Shot consistency** (`open-brew-by-weight-shot-consistency-card`): each
  shot's time to target against its preset's average, oldest on the left,
  with how consistent you are, the spread, and a band that follows your recent
  shots.
- **Cut accuracy** (`open-brew-by-weight-cut-accuracy-card`): how close each
  automatic stop settled to its target, with bullseyes, the share within
  0.2 g, the average miss and which way you lean. Shots a guard stopped on
  purpose are drawn with a dashed outline and not scored.

A shot that **Max shot time** stopped before it reached its target still shows
on these charts, drawn in gray with a gray dashed outline: as a slow shot at
the time it was stopped, when that was past its window, and on Cut accuracy
with how far it fell short, without counting as a missed cut.

Drag along a chart, or use the arrow keys once it has focus, to read one point
or one shot. The consistency and cut accuracy readouts name each shot by its
number, the same one its card shows on the controller's Shots page (with
older controller firmware, by its place in the chart instead).

Each card follows a preset and a number of recent shots, like the buttons
above the charts on the Stats page. By default it follows the active preset
and your last 10 shots; when the controller has no shots of that preset, it
shows all presets. Viewers can pick another preset or another number of shots
from the dropdowns in the card, and the pick is remembered in that browser.
Turn the dropdowns off to always show what you configured; the header then
says what the chart covers.

**With the companion.** When an
[Open Brew by Weight Companion](https://github.com/Cheerpipe/open-brew-by-weight-companion)
keeps your shot archive, the cards read it there, over your whole history, and
also offer the last 500 and 1,000 shots, like the Stats page opened through the
companion. There's nothing to set up: Home Assistant learns the companion's
address from the controller and trusts its certificate the first time. If the
companion can't answer, the cards show the controller's own shots (up to the
last 100) until it can. If the companion later presents a different
certificate, for example after it moved to another address, Home Assistant
keeps using the controller and asks you under **Settings → Repairs** whether
to trust the new one.

The charts are read again only after a new shot, never during one, so a
dashboard full of them adds no traffic to the controller while you brew.

### Add them

Search for **Open Brew by Weight shot time**, **shot consistency** or **cut
accuracy** when adding a card. In YAML:

```yaml
type: custom:open-brew-by-weight-shot-consistency-card
device_id: 0123456789abcdef0123456789abcdef
preset: all
shots: 50
```

### Options

| Option | Default | What it does |
| --- | --- | --- |
| `device_id` | | The controller to show. |
| `preset` | `active` | The preset the chart follows: `active`, `all`, or a preset id. |
| `shots` | `10` | How many recent shots it covers: `10`, `25`, `50`, `100`, and with the companion `500` or `1000`. With fewer shots stored, the card covers what there is. |
| `title` | The chart's name | Replaces the title. |
| `show_header` | `true` | The title and, when there are no dropdowns, what the chart covers. |
| `show_shots_selector` | `true` | A dropdown to pick how many shots. |
| `show_preset_selector` | `true` | A dropdown to pick the preset. |
| `show_figures` | `true` | The figures above the chart. |
| `show_legend` | `true` | The legend. |
| `band` | `range` | Consistency and cut accuracy only: the band behind the bars, `range` (the spread of the last five shots) or `ewma` (the recent average and reach, newest shots counting most). |

The cards use the space you give them: in a sections dashboard, give one more
rows and the chart grows taller; in a narrow column the dropdowns move under
the title and the figures wrap.

## Styling the cards

Every color and line in the cards can be changed with
[UIX](https://github.com/Lint-Free-Technology/uix) (or card-mod), or set once
for all cards in a Home Assistant theme. The defaults follow the controller's
Web UI and switch with Home Assistant's dark mode.

Set the variables on `ha-card`:

```yaml
type: custom:open-brew-by-weight-preset-card
device_id: 0123456789abcdef0123456789abcdef
uix:
  style: |
    ha-card {
      --obbw-fast-color: #8e44ad;
      --obbw-slow-color: #f39c12;
      --obbw-on-recipe-color: #00897b;
      --obbw-cut-line-color: #000;
      --obbw-cut-line-width: 4px;
    }
```

<img src="images/cards/styling-colors.png" alt="A preset card restyled with UIX: purple extend bands, orange shorten bands, a teal window, and a thick black stop line" width="414">

The cards' own rules are written so a plain selector in your style wins without
`!important`. To hide the legend and enlarge the title:

```yaml
uix:
  style: |
    .legend { display: none; }
    .title { font-size: 20px; }
```

<img src="images/cards/styling-no-legend.png" alt="A preset card restyled with UIX: no legend and a larger title" width="414">

Brand colors for weight and flow, with a lighter flow fill and thicker lines:

```yaml
type: custom:open-brew-by-weight-shot-chart-card
device_id: 0123456789abcdef0123456789abcdef
chart: weight_flow
uix:
  style: |
    ha-card {
      --obbw-weight-color: #6d4c41;
      --obbw-flow-color: #ef6c00;
      --obbw-flow-fill-opacity: 0.25;
      --obbw-series-line-width: 2.4;
    }
```

<img src="images/cards/styling-brand-colors.png" alt="A last shot card restyled with UIX: brown weight and orange flow lines" width="414">

Warmer tiles, larger numbers, and matching stars on the details card:

```yaml
type: custom:open-brew-by-weight-shot-card
device_id: 0123456789abcdef0123456789abcdef
hero: [duration, yield, ratio]
fields: [goal, error, first_drop, rating]
columns: 4
uix:
  style: |
    ha-card {
      --obbw-tile-background: #efebe9;
      --obbw-hero-font-size: 32px;
      --obbw-star-color: #6d4c41;
    }
```

<img src="images/cards/styling-tiles.png" alt="A shot details card restyled with UIX: warm tiles, larger numbers, and brown stars" width="414">

In a theme, the same variables apply to every card:

```yaml
my_theme:
  obbw-fast-color: "#8e44ad"
  obbw-cut-line-width: 3px
```

### Colors

| Variable | Used for |
| --- | --- |
| `--obbw-fast-color` | Fast shots: the *Extend* bands. |
| `--obbw-slow-color` | Slow shots: the *Shorten* bands. |
| `--obbw-on-recipe-color` | The on-recipe window and its edges. |
| `--obbw-corridor-fast-full-color`, `--obbw-corridor-fast-partial-color`, `--obbw-corridor-on-recipe-color`, `--obbw-corridor-slow-partial-color`, `--obbw-corridor-slow-full-color` | One band each, when it should differ from its fast, slow, or on-recipe color. |
| `--obbw-corridor-…-opacity` (same five names) | How strong each band is at the top. |
| `--obbw-corridor-fade-opacity` | How strong every band is at the bottom (default `0.03`). |
| `--obbw-band-full`, `--obbw-band-partial`, `--obbw-band-window` | Base strength of the full, partial, and window bands. |
| `--obbw-cut-line-color` | The *Stop at* line. |
| `--obbw-max-time-color` | The dotted *Max* line (defaults to the stop line's color). |
| `--obbw-window-edge-color` | The dotted window edges. |
| `--obbw-pace-line-color`, `--obbw-pace-line-opacity` | The typical-pace curves. |
| `--obbw-example-shot-color` | The example shot and its guide. |
| `--obbw-handle-color` | The example shot's handle. |
| `--obbw-recent-shot-color` | Recent-shot dots. |
| `--obbw-target-line-color`, `--obbw-target-label-color` | The target line and its label. |
| `--obbw-hold-label-color` | The *Up to* and *Down to* labels on the stop line. |
| `--obbw-no-cut-hatch-color` | The hatching before weight cuts start. |
| `--obbw-grid-color`, `--obbw-axis-label-color` | Grid lines and axis labels. |
| `--obbw-chart-background`, `--obbw-chart-radius` | Behind the chart (transparent by default). |
| `--obbw-text-color`, `--obbw-muted-color` | Main and secondary text. |
| `--obbw-title-color`, `--obbw-subtitle-color` | The header. |
| `--obbw-readout-color`, `--obbw-legend-color`, `--obbw-note-color` | Text under the chart. |
| `--obbw-selector-background`, `--obbw-selector-border-color`, `--obbw-selector-radius` | The preset dropdown. |
| `--obbw-pill-border-color` | The bubble shown while dragging the example shot (defaults to the stop line's color). |
| `--obbw-mid-color` | Stats: shots that landed a little off (amber), between green and red. |
| `--obbw-fair-color`, `--obbw-poor-color` | Stats: the consistency verdict when it is *Fairly consistent* or *Varies a lot*. |
| `--obbw-shot-line-color` | The last shot over its preset, its stop and final-weight dots. |
| `--obbw-weight-color` | Weight while on recipe (defaults to the on-recipe color). |
| `--obbw-flow-color` | The flow rate line and its fill. |
| `--obbw-weight-fill-opacity`, `--obbw-flow-fill-opacity` | How strong the fill under each line is at the top. |
| `--obbw-flow-label-color` | Flow axis labels in *Weight + flow*. |
| `--obbw-cursor-color` | The cursor's dot on the weight line. |
| `--obbw-switch-background`, `--obbw-switch-active-background` | The chart buttons and the selected one. |
| `--obbw-tile-background` | Behind each large number. |
| `--obbw-label-color`, `--obbw-value-color` | Field names and values. |
| `--obbw-error-high-color`, `--obbw-error-low-color` | An error over or under where the shot was meant to stop. |
| `--obbw-star-color`, `--obbw-star-off-color` | Rating stars, given and not. |

### Sizes and type

| Variable | Default |
| --- | --- |
| `--obbw-cut-line-width` | `2.5` |
| `--obbw-pace-line-width` | `0.8` |
| `--obbw-example-shot-width` | `1.5` |
| `--obbw-shot-line-width` | `1.8` |
| `--obbw-series-line-width` | `1.6` (weight and flow lines) |
| `--obbw-hero-font-size` | `28px` |
| `--obbw-label-font-size`, `--obbw-value-font-size` | `11px`, `14px` |
| `--obbw-field-min-width` | `104px` (narrowest grid column) |
| `--obbw-field-gap` | `10px` |
| `--obbw-tile-radius` | `10px` |
| `--obbw-card-padding` | `16px` |
| `--obbw-font-family` | Home Assistant's font |
| `--obbw-title-font-size` | `16px` |
| `--obbw-axis-font-size`, `--obbw-readout-font-size`, `--obbw-legend-font-size`, `--obbw-note-font-size` | `11px`, `12px`, `12px`, `12px` |

### Parts you can target

| Selector | Element |
| --- | --- |
| `.header`, `.title`, `.subtitle`, `.selector` | The header. |
| `.chart` | The chart area. |
| `.band.fast-full`, `.band.fast-partial`, `.band.on-recipe`, `.band.slow-partial`, `.band.slow-full` | The bands. |
| `.cut-line`, `.pace-line`, `.target-line`, `.max-line`, `.window-edge` | Lines. |
| `.recent-shot`, `.no-cut`, `.grid-line`, `.axis-label`, `.axis-label.hold` | Marks, axes, and the *Up to* and *Down to* labels. |
| `.scrub`, `.example-shot`, `.scrub-handle` | The example shot. |
| `.readout`, `.legend`, `.note`, `.message` | Text under the chart, and status messages. |
| `.chip`, `.chip.on_recipe`, `.chip.fast`, `.chip.slow`, `.chip.manual` | How the last shot ended, as the Web UI's verdict pill. |
| `.views`, `.view`, `.view[aria-pressed="true"]` | The chart buttons. |
| `.shot-line`, `.shot-line.drip`, `.stop-point`, `.final-point`, `.held` | The last shot over its preset. |
| `.series.bbw`, `.series.fast`, `.series.slow`, `.series.atm`, `.series.flow`, `.series-fill` | Weight by phase, flow, and their fills. |
| `.cursor`, `.cursor-guide`, `.cursor-dot` | The cursor. |
| `.selectors`, `.zones`, `.plot`, `.slegend` | Stats cards: the dropdowns, the figures, the chart, and the legend. |
| `.dens-line.fast`, `.dens-line.on_recipe`, `.dens-line.slow` | Shot time: the curve in each zone. |
| `.bar`, `.cap`, `.rim`, `.over`, `.ring` | Consistency and cut accuracy: each shot's bar, its tip, a guard stop's dashed outline, the mark past the scale, and a bullseye. Size classes `.near`, `.mid`, `.far` and guards `.g1`, `.g2` color them. |
| `.range`, `.spread`, `.mean`, `.avg` | The band behind the bars, its recent average, and the reference line. |
| `.edge`, `.tick`, `.guide`, `.handle` | The scale, the axis labels, and the cursor. |
| `.hero`, `.hero-field`, `.fields`, `.field`, `.label`, `.value` | The details card. Each field carries its name, so `.field[data-field="scale"]` targets one. |
| `.value.high`, `.value.low`, `.stars` | The error's tone and the rating. |

The same names are exposed as CSS `part`s. Variable and part names are kept
stable between releases; a rename is announced in the changelog.
