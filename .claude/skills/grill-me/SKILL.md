---
name: grill-me
description: "Question session that stress-tests a plan or design with the owner, one round of numbered questions at a time, until every branch is decided. Use when the owner says \"grill me\", asks for a question session (20/30/50 questions), or a design talk (mounts, bags, Zone 2) needs settling before it becomes a card."
---

<!-- Adapted from mattpocock/skills (grilling + grill-me), MIT. See .claude/skills/README.md. Our CLAUDE.md wins where they differ. -->

Interview the owner until you both share one picture of the plan. Map it as a **design tree**: every decision branches into the decisions that hang off it.

## Rounds

Work the tree in **rounds**. The **frontier** is every decision whose earlier decisions are already settled: the questions you can ask now without guessing at answers you haven't heard. Ask the whole frontier in one round (he likes batches; up to about 10 per round, more if he asked for a long session), number them, give your recommended answer for each, then wait.

```
**Q1. <short title>:** <the question in plain words, with the choices as A/B/C if there are any>
➡️ My pick: <recommendation and one line why>
```

- Word each question so "yes" takes your pick. He answers by number and often gives takes instead of answers: after each round, say which numbers he didn't answer.
- A question that depends on another one still open this round goes in a later round.
- If a question is about something he can look at (art, a layout, a clip), it goes on a page, numbered from 1 at the top with your pick, the thing itself below (CLAUDE.md "Questions: 1, 2, 3 at the top"); the reply only says how many are waiting there.
- Plain words, no jargon. Use the names in `docs/glossary.md`.

## Facts are ours, decisions are his

Never ask him for a fact you can look up: the repo, the board, the sim, the docs, a quick bit of math (math first, CLAUDE.md). Look it up or send a helper. The decisions are his: put each one to him and wait.

Call him out when an answer drifts from his own plan or a design pillar (CLAUDE.md "Call me out"), plainly, once, then go with his call.

## Done

The session is done when the frontier is empty: every branch visited, every fact looked up, nothing quietly assumed. Then:

1. Play back the decisions in a short list and ask him to confirm.
2. Only after he confirms: write them where they belong (the card on the board or `docs/backlog.md`, `docs/design.md` for big rules), new or changed names into `docs/glossary.md`, and push with `bash tools/push.sh`.

Don't build anything from the session until he confirms; ideas still go to the backlog first.
