---
name: to-spec
description: "Turn what's already been talked through into a short written spec for a big card, saved in docs/specs/ and linked from its card on the board. No new interview. Use when the owner says \"spec it\" or \"write it up\", or before a big or wide card (a new system, a whole-zone pass, the Godot move) goes to a building chat."
---

<!-- Adapted from mattpocock/skills (to-spec), MIT. See .claude/skills/README.md. Our CLAUDE.md wins where they differ. -->

Write down what's already been decided. Don't interview him again; if something important is undecided, list it under Open questions (or run `grill-me` first).

## Steps

1. Read what touches the card: the board card, `docs/backlog.md`, `docs/design.md`, `docs/glossary.md` (use its names), and the code it would change if that helps. Respect earlier decisions on the board's Decisions list.
2. Write `docs/specs/<CARD>.md` (e.g. `docs/specs/MOUNT1.md`) from the template below. Keep it to about a page.
3. Link it from the card on the board (`spec: docs/specs/<CARD>.md`) and push with `bash tools/push.sh`.
4. He never reads GitHub: give him the Goal, What the player sees and Open questions right in the reply (or on a page if it needs pictures), and ask him to confirm.

## Template

```md
# <CARD>: <title>

**Goal:** what this is for, in the owner's words, and which design pillar it serves.

## What the player sees
A numbered list of what a player can do or notice once it's built. "As a <solo Druid / group of 4 / new player>, I can <thing>, so <why>." Cover every case, phone and PC.

## Decisions
What's settled: rules, numbers he picked, what each lane builds (Code / Art 1 / Art 2 / Sound), what gets saved (save version bump?), multiplayer per player id, pictures not code (ENG1). No file paths or code.

## How we'll know it works
How he tests it (open, tap, see), what check.py or a short sim should show, and the sim baseline: unchanged, or moved on purpose.

## Pilot
The one small example to build and show him first (pilot-first rule), and what fans out after his OK.

## Not in this card
What's left out on purpose, and where it went (backlog code).

## Open questions
Numbered, with your recommendation, for anything still undecided.
```
