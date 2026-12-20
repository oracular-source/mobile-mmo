---
name: glossary
description: "Keep docs/glossary.md, the one list of the game's names and words (bosses, areas, classes, lanes, card codes, mechanics). Use when something gets a new name or is renamed, when the owner and the docs use different words for one thing, or when a term is fuzzy. Read the glossary before naming anything."
---

<!-- Adapted from mattpocock/skills (domain-modeling), MIT. See .claude/skills/README.md. Our CLAUDE.md wins where they differ. -->

`docs/glossary.md` is the one place that says what each of our words means. Every chat uses the names in it, so a rename (Brother Malrec to **Brother Iris**, Build to **Code**) happens once and sticks.

## While talking

- **Catch clashes.** When the owner or a doc uses a word that clashes with the glossary, say so right away: "The glossary calls this the crypt under the graveyard; do you mean that, or the Dungeon 1 crypt?"
- **Sharpen fuzzy words.** When one word could mean two things, offer one clear name for each and ask him to pick.
- **Check against the game.** When he says how something works, check the code or the board agrees. If it doesn't, ask which is right.
- **Write it down at once.** When a name is settled, update `docs/glossary.md` in the same push. Don't save them up.

## Format

```md
**Brother Iris**:
Dungeon 1's last boss, a puppet priest hung by his sleeves in the sanctum. Fought after the **Bellringer** and the **Drowned Prior**.
_Avoid_: Malrec, Brother Malrec, Boss 1
```

- **Pick one name.** Old names and other words for the same thing go under `_Avoid_`, so search finds them and nobody brings them back.
- **One or two sentences.** Say what it is, not how the code does it. No file names, numbers or balance values (those live in `js/data/` and the board).
- **Bold other glossary words** inside a definition.
- **Only our words.** Game names, areas, classes, systems, lanes, card codes that stick around. Not general game or coding words.
- **Group under headings** (People and bosses, Places, Classes, Systems, How we work, Card codes).
- **Placeholders stay placeholders** (Town 1, Zone 2) until the owner names them (project rule).

No separate decision records: decisions go on the board's Decisions list or the card, as they do today.
