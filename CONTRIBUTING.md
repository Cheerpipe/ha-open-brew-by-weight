# Contributing

Thanks for wanting to help. Bug reports, fixes, translations, and better docs
are all welcome.

## Where things go

This repository holds the Home Assistant side only. The controller firmware,
its Web UI, and the integration API it exposes live in the
[firmware repository](https://github.com/Cheerpipe/Advanced-Shot-Stopper),
which documents that API in `docs/INTEGRATION_API.md`. A change that needs new
data from the controller starts there.

## Set up

You need [uv](https://docs.astral.sh/uv/getting-started/installation/). It
installs the right Python and the exact package versions in `uv.lock`, which
follow the Home Assistant release this integration targets.

```sh
uv python install 3.14
uv sync --locked --group test
```

No Home Assistant instance or controller is needed for the tests.

## Check your change

```sh
uv run --no-sync pytest
uv run --no-sync ruff check .
uv run --no-sync mypy
```

The tests must keep at least 95% coverage. `--no-sync` keeps the commands from
quietly changing your environment; `--locked` refuses a stale lockfile.

GitHub Actions runs the same checks on every push and pull request, plus
Home Assistant's hassfest and the HACS validation.

## Dashboard cards

The cards live in `frontend/` (TypeScript and Lit). The integration ships the
built module, `custom_components/open_brew_by_weight/frontend/open-brew-by-weight-cards.js`,
so rebuild it in the same commit as any change to `frontend/src/`:

```sh
cd frontend
npm ci
npm run typecheck
npm test
npm run build
```

`npm run dev` opens a page with every card in light and dark themes against
the test fixtures. To try them in a real Home Assistant without a machine,
`scripts/fake_controller.py` stands in for a controller: it serves the
integration API with realistic presets and a realistic last shot, answers the
webhook test, and `POST /demo/shot` pretends a new shot just ended.

The screenshots in `docs/images/cards/` come from such a Home Assistant: a
dashboard holding the examples in `docs/cards.md`, in order (preset cards,
then last shot cards, then details cards, then the styling examples), with
UIX installed and a login that needs no password. Retake them with
`node scripts/screenshots.mjs <Home Assistant URL> <dashboard path>`. The chart math is ported from the controller's Web UI;
`test/fixtures/preset-golden.json` pins it to the firmware's own output. After
the firmware changes its charts, regenerate it with
`node scripts/golden-from-firmware.mjs <path to the firmware repository>` and
port the difference. The Stats cards work the same way:
`test/fixtures/stats-golden.json` is what the firmware's own `stats.js` draws
for `test/fixtures/stats-charts.json`; regenerate it with
`node scripts/stats-golden-from-firmware.mjs <path to the firmware repository>`.

Every change to a chart in the controller's Web UI (its drawing, colors,
figures, legends or texts) needs the matching change to the card that copies
it here, in the same piece of work, so the cards never drift from the Web UI.
`scripts/fake_controller.py --companion <IP>` also announces a companion at
that address, for trying the Stats cards' companion path.

## Controller fixtures

`tests/fixtures/` holds sample messages and snapshots copied from the firmware
repository's `src/tests/fixtures/`. They pin the wire format this integration
understands, including `wire_contracts_v1.json`, which lists the shot stop
reasons the tests check `const.py` and the translations against. When the
firmware changes its contract, copy the updated fixtures here in the same pull
request that teaches the integration about it.

## Translations

User-facing text lives in `custom_components/open_brew_by_weight/strings.json`.
Keep `translations/en.json` identical to it in content. New languages go in
`translations/<language>.json`.

## Make a release

1. Update `version` in `custom_components/open_brew_by_weight/manifest.json`
   and `pyproject.toml`, then run `uv lock` so the lockfile records it.
2. Add the release notes to `CHANGELOG.md`.
3. Commit, push, and wait for the Validate and Tests workflows to pass.
4. Create a GitHub release (a full release, not just a tag) named `vX.Y.Z`
   from `main`. The Marketplace offers releases to users as updates.
