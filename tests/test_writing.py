"""The texts people read follow "Writing for people" in AGENTS.md."""

import json
import re
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
MAX_CHARACTERS = 250
MAX_SENTENCES = 5
MAX_WORDS = 30

PROBLEMS = {
    "semicolon": r";",
    "On:/Off: pattern": r"(^|[.] )(On|Off): ",
    "stiff negative": r"\b(could|did|does|do|is|are|was|were|has|have|will|can) ?not\b",
    "internal word": r"\b(callback|payload|mDNS|cycles?|extractions?|activator)\b",
    "old name": r"\bdevice'?s? (password|name)\b",
}
# Written for lawyers, not for someone about to brew.
README_SKIPS = {"License"}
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


def readme_texts() -> dict[str, str]:
    """Return the README's paragraphs, list items and cells as people see them."""
    text = (ROOT / "README.md").read_text()
    text = "".join(
        part
        for part in re.split(r"^(?=## )", text, flags=re.MULTILINE)
        if part.partition("\n")[0].removeprefix("## ") not in README_SKIPS
    )
    text = re.sub(r"<[^>]+>|`[^`]*`|!\[[^\]]*\]\([^)]*\)|^>( \[!\w+\])?", "", text, flags=re.M)
    text = re.sub(r"\[([^\]]*)\]\([^)]*\)", r"\1", text)
    parts = re.split(r"\n\s*\n|\n(?=\s*(?:[-*|#]|\d+\.) ?)|\|", text)
    return {
        f"{number}": " ".join(part.split()) for number, part in enumerate(parts) if part.strip()
    }


TEXTS = {
    f"{source}:{key}": text
    for source, texts in (
        ("strings.json", integration_texts()),
        ("localize.ts", card_texts()),
        ("README.md", readme_texts()),
    )
    for key, text in texts.items()
}


def problems(text: str) -> list[str]:
    """Name every writing rule the text breaks."""
    found = [name for name, rule in PROBLEMS.items() if re.search(rule, text, re.IGNORECASE)]
    for part in re.split(r"\n+", text):
        sentences = re.split(r"(?<=[.!?])\**\s+", part)
        if len(part) > MAX_CHARACTERS:
            found.append("too long")
        if len(sentences) > MAX_SENTENCES:
            found.append("too many sentences")
        if any(len(sentence.split()) > MAX_WORDS for sentence in sentences):
            found.append("sentence too long")
    return found


def test_every_source_has_texts() -> None:
    """The readers above still find the texts of all three sources."""
    assert len(integration_texts()) >= 120
    assert len(card_texts()) >= 180
    assert len(readme_texts()) >= 60


@pytest.mark.parametrize("where", TEXTS)
def test_text_reads_well(where: str) -> None:
    """Each text is short, plain and uses today's names."""
    # A README paragraph may run longer than a text on a screen.
    allowed = {"too long"} if where.startswith("README.md") else set()
    assert set(problems(TEXTS[where])) <= allowed, TEXTS[where]


@pytest.mark.parametrize(("state", "card"), SHARED_ENDINGS.items())
def test_shot_endings_have_one_name(state: str, card: str) -> None:
    """The sensor and the cards call each shot ending the same."""
    sensor = f"entity/sensor/last_shot_stop_detail/state/{state}"
    assert integration_texts()[sensor] == card_texts()[card]


@pytest.mark.parametrize(
    ("text", "problem"),
    [
        ("Waiting; try again.", "semicolon"),
        ("On: keeps a copy.", "On:/Off: pattern"),
        ("The controller did not answer.", "stiff negative"),
        ("The callback failed.", "internal word"),
        ("Enter the device password.", "old name"),
        ("word " * 31, "sentence too long"),
        ("word. " * 6, "too many sentences"),
        ("word " * 60, "too long"),
    ],
)
def test_the_check_catches(text: str, problem: str) -> None:
    """A text that breaks a rule is reported."""
    assert problem in problems(text)
