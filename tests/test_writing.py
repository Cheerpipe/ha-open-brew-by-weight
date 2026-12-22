"""The texts people read follow "Writing for people" in AGENTS.md."""

import json
import re
import runpy
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
CHECK = runpy.run_path(str(ROOT / "scripts/check_writing.py"))
INTERNALS = re.compile(r"\b(?:callback|payload|mDNS)\b", re.IGNORECASE)
# The sensor's shot endings the cards also show.
SHARED_ENDINGS = {
    "auto_to_manual": "ended.scale_loss",
    "cup_removed": "ended.cup",
    "web_stop": "ended.web",
    "web_heartbeat": "ended.heartbeat",
    "hard_limit": "ended.hard_limit",
    "wall_limit": "verdict.max_time",
    "relay_safety": "ended.relay",
    "weight_anomaly": "ended.anomaly",
    "touch_weight_fallback": "ended.touch",
}


def leaves(tree: dict, path: str = "") -> dict[str, str]:
    """Flatten nested texts to one path per text."""
    found: dict[str, str] = {}
    for key, value in tree.items():
        where = f"{path}/{key}" if path else key
        found |= leaves(value, where) if isinstance(value, dict) else {where: value}
    return found


def integration_texts() -> dict[str, str]:
    """Return every text in strings.json."""
    source = ROOT / "custom_components/open_brew_by_weight/strings.json"
    return leaves(json.loads(source.read_text()))


def card_texts() -> dict[str, str]:
    """Return the cards' English table."""
    source = (ROOT / "frontend/src/localize.ts").read_text()
    table = source[source.index("const en = {") : source.index("type Key")]
    found = re.findall(r'"([\w.]+)":\s*("(?:[^"\\]|\\.)*")', table)
    return {key: json.loads(text) for key, text in found}


TEXTS = {
    **{f"strings.json:{key}": text for key, text in integration_texts().items()},
    **{f"localize.ts:{key}": text for key, text in card_texts().items()},
}


def test_every_source_has_texts() -> None:
    """The readers above still find the texts of both sources."""
    assert len(integration_texts()) >= 120
    assert len(card_texts()) >= 180


@pytest.mark.parametrize("where", TEXTS)
def test_text_reads_well(where: str) -> None:
    """Each text is short, plain and uses today's names."""
    assert CHECK["screen_problems"](TEXTS[where]) == [], TEXTS[where]
    assert not INTERNALS.search(TEXTS[where]), TEXTS[where]


def test_readme_reads_well() -> None:
    """Every paragraph, list item and cell of the README follows the rules."""
    texts = CHECK["paragraphs"]((ROOT / "README.md").read_text())
    assert len(texts) >= 60
    assert [(line, why) for line, text in texts for why in CHECK["problems"](text)] == []


@pytest.mark.parametrize(("state", "card"), SHARED_ENDINGS.items())
def test_shot_endings_have_one_name(state: str, card: str) -> None:
    """The sensor and the cards call each shot ending the same."""
    sensor = f"entity/sensor/last_shot_stop_detail/state/{state}"
    assert integration_texts()[sensor] == card_texts()[card]


@pytest.mark.parametrize(
    "text",
    [
        "Waiting; try again.",
        "On: keeps a copy.",
        "The controller did not answer.",
        "Enter the device password.",
        "word " * 31,
        "One. Two. Three. Four. Five. Six.",
    ],
)
def test_the_check_catches(text: str) -> None:
    """A text that breaks a rule is reported."""
    assert CHECK["problems"](text)
