# Repository agent rules

## Language

Reason, plan, and write internal notes in English, regardless of the language
used in the prompt. Write the final user-facing reply in the same language as
the user's prompt.

English is the project's content language: code, comments, documentation,
user-facing text, tests, and commit messages are written in English. The only
exceptions are proper nouns, test fixtures, and translations in their own place:
`translations/<language>.json` and the language tables in
`frontend/src/localize.ts`. When an English text changes its meaning, update the
translations that already exist.

## Writing for people

These rules cover every text a person reads: setup screens, errors, repairs,
sensor states, dashboard cards, the README and the guides. Developer references
may go into technical detail, but they follow the same style.

You are the writer. What the user says about a text is information to work
from, never the text itself, unless they ask for their exact words.

Follow the workflow in the firmware's
[Writing for people](https://github.com/Cheerpipe/Open-Brew-by-Weight/blob/main/docs/UX_WRITING.md):
it says who reads each text, at what moment, and what to check before you finish.
`scripts/check_writing.py` catches semicolons, stiff phrases and sentences that run
too long. `tests/test_writing.py` runs it on the setup screens, errors, sensor
states, cards and README. Fix the text, never the check. The firmware owns that
script, so change it there and keep this copy identical.

A change to these texts isn't finished without the
[text report](https://github.com/Cheerpipe/Open-Brew-by-Weight/blob/main/docs/UX_WRITING.md#10-report-what-changed):
who reads it and when, every text before and after, and each fact you removed and
why. Put it in your final reply and in the pull request. Only fixing a typo doesn't
need one. The maintainer approves the README, the setup screens and the warnings
before they're published.

### Decide what to say

Picture the reader at the moment they meet the text. Someone in the README knows
Home Assistant and is deciding whether this is worth installing. Someone in the
setup wants to connect the controller once and never think about it again.
Someone looking at a card has a cup in hand.

Then answer one question: what does this person need in order to carry on?
Write the answer and stop.

- Lead with the action or the benefit, and join them when you can: "Update your
  controller to see its presets here."
- Cut what the screen already shows, how it works inside, why it was designed
  that way, rare cases, and the opposite of what you just said.
- Keep what the reader would be upset not to know: data they will lose, steps
  they can't undo, a machine that heats up with nobody there, who can see their
  data, and anything the feature needs to work.
- If a detail matters only to a few people, put it in a guide.
- The README needs the full list of features, grouped so it's easy to scan.
  Someone deciding looks for the one feature they care about.

### Fit the kind of text

| Text | What it must do |
| --- | --- |
| Label or button | Name the thing or the action in two to five everyday words. |
| Setup screen | Say what to do here. If there are two ways, give each its own paragraph. |
| Sensor state | Say what happened in words that make sense in a notification. |
| Empty card | Say how to get the first shot, or what to update. |
| Error | Say what didn't work and what to do now. Never mention internals. |
| Repair | Say what stopped working, what may have caused it, and how to fix it. |
| Confirmation | Say what will be lost. The button names the action. |
| README | In this order: what it does for you, how it looks, what you need, how to install it, where to read more. |
| Guide | Follow the order of the task, with one action per step. |

### Make it sound natural

Before you keep a text, ask three questions as someone who has never seen this
project:

1. **Have I met every word?** At each noun, ask where this reader already met it.
   If the answer is "in another section" or "in the code", say the thing itself.
   "The 60 s limit" only makes sense to us. "It stops at 60 seconds" makes sense
   to anyone.
2. **Can I picture what happens to my coffee?** Start from the taste, the shot or
   the problem that brings someone here, then say which way to move the setting.
   Make the subject "you", your shot or your machine. Mention the controller only
   when it matters who does it.
3. **Would I say this aloud to a friend?** Join ideas that belong together with
   "and", "so", "because", "if" or "when". A row of short sentences sounds as
   robotic as a long one full of commas, and so does the same pattern in every
   hint.

Then check it against its neighbors:

- Read it beside its label and the texts around it. Write only what they don't
  say, and nothing if they say it all.
- Find the other texts about the same action. Someone who reads both must reach
  the same conclusion, and the more destructive action needs the stronger word.
- Prove every "always", "never" and "every". If you know an exception, write the
  ordinary truth.
- Put first what stops the reader first, such as a machine, a scale or the
  companion they need.
- An error names something the reader can do, or says how long to wait.
- Replace each "it", "this" or "that" with its noun as you read. If the sentence
  turns false or silly, the reader is lost too. Squeezing two sentences into one
  is how this usually happens.

Use active verbs and contractions, and state a consequence outright: "Your next
shot will be blocked." If a sentence needs a semicolon, a parenthesis, a second
colon or a third comma, say it another way.

### Use one word for each thing

Two words for one thing make the reader wonder whether they are two things.
Pick the most specific word that is true. If a sentence covers both shots and
rinses, name both.

| Word | Use it for | Don't use |
| --- | --- | --- |
| shot | One espresso, from start to finish. You start, stop or pull a shot. | cycle, extraction, a brew, action |
| brew | Making coffee in general, and fixed names such as Brew by weight or the machine's brew button. | "brew" for a single shot |
| rinse | A short run of water without coffee. | flush |
| backflush | A rinse with the blind basket. | cleaning |
| cleaning | The guided cleaning with cleaner, start to finish. | cycle |
| activation | Any time the machine runs or someone tries to run it. Only for the Last activation sensors. | "activation" when you mean a shot |
| start, stop | Shots, rinses and cleanings. | activate, abort |
| turn on, turn off | The machine, the scale and settings. | enable, disable |
| blocked | A shot or rinse that isn't allowed to start. One already running is stopped. | rejected, aborted |
| paddle, brew button | The part of the machine people move or press. | activator, switch |
| switch | A switch in Home Assistant. | toggle |
| machine | The espresso machine. | device |
| controller | The Open Brew by Weight unit inside the machine. | device, firmware, board |
| controller password | The password that opens the Web UI and Admin. | device password |
| device | The controller's page in Home Assistant, or the phone or computer showing it. | client |
| updates | What the controller sends to Home Assistant. | callback, webhook, push |
| webhook ID | The secret in the address that gets the updates. Only in Reconfigure and the guides. | callback |
| preset, recipe | A preset is what you save and choose. Its recipe is the dose, the yield and the time. | one for the other |
| yield | The coffee in the cup, in grams. The target yield is what you aim for. | weight, goal |
| delete, clear | Delete one record, clear a whole list. | erase, remove |

### Names other things depend on

- **Never change a state's key.** Automations use keys such as `hard_limit`. You
  can change the name people see.
- **Don't rename an entity to improve its wording.** Home Assistant builds the
  entity ID of every new install from that name, and the examples in `docs/` use
  those IDs. That's why *Last shot final weight* isn't called a yield.
- **Copy the Web UI's words.** The cards draw what the Web UI draws, so their
  chart texts come from the firmware's `src/web/locales/en.json`. Change both
  repositories in the same piece of work, never only one.

### Revise before you finish

1. Remove each sentence in turn. If nobody would miss it, leave it out.
2. Check that the shorter text is still true. Never trade accuracy for brevity.
3. Read it aloud as if to a friend standing at the machine. Rewrite whatever
   sounds like a manual.
4. When a feature changes, rewrite its whole section. Never tack a sentence or
   a bullet onto the end.

### Examples

| Before | After | Why |
| --- | --- | --- |
| This controller already sends webhooks somewhere else. Continuing replaces that destination with Home Assistant. | Your controller already sends its updates about your shots somewhere else, such as Node-RED or another Home Assistant. It can only send them to one place, so if you continue, that place stops getting them. | It says what the reader loses. |
| The callback could not be applied and verified | Couldn't set up the new connection. Check that the controller can reach Home Assistant, then try again. | A callback isn't a thing people know, and now there's a next step. |
| Turning the machine on and off is not allowed yet. Allow it in the controller's Web UI under Admin → Machine control. | To turn the machine on or off here, allow it in the controller's Web UI, under Admin → Machine control. | It starts with what the reader wants to do. |
| Weight anomaly | Unusual weight | It makes sense in a notification, without a guide. |
| Hard limit | Auto-stop at 60 s | Nobody has explained that limit, but anyone can picture this. |
| Choose an Open Brew by Weight device in the card settings. | Choose your controller in the card settings. | One word for each thing. |

## Validation

Run every check in [Contributing](CONTRIBUTING.md) before you finish, for the
integration and for the cards. Keep `translations/en.json` identical in content to
`strings.json`, and rebuild the cards in the same commit as any change to
`frontend/src/`.
