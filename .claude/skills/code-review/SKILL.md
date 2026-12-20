---
name: code-review
description: "Second look at a code change before it's pushed, on two counts kept apart: does it follow our rules (CLAUDE.md tech stack, split rules, game rules), and does it do what its card asked. Use in the Code chat (and any chat changing js/ or index.html) before running push.sh on a feature or fix, or when the owner asks for a review."
---

<!-- Adapted from mattpocock/skills (code-review), MIT. See .claude/skills/README.md. Our CLAUDE.md wins where they differ. -->

Two checks on the change, run apart so one doesn't hide the other:

- **Rules:** does the code follow how we build?
- **Card:** does it do what the card (and its spec) asked, no more, no less?

Keep it light (owner: "don't beat a dead horse"): a one-line tweak or a numbers-only balance change gets a quick read, not two helpers. Use helpers for a feature or a fix that touches several files.

## Steps

1. **What changed:** `git fetch origin main`, then `git diff origin/main...HEAD` plus untracked files, and `git log origin/main..HEAD --oneline`. Stop if it's empty.
2. **The card:** the card code from the commit messages, found on the board (`docs/board.md`) or `docs/backlog.md`, plus `docs/specs/<CARD>.md` if there is one and the owner's notes in this chat. No card: say so and skip the Card check.
3. **Run both checks at once** as two helpers with fresh context.
   - **Rules helper** gets the diff and these rules from CLAUDE.md: the Tech stack section (plain scripts in one shared scope and load order, unique top-level names, `js/data/` numbers only, game rules don't draw or read input, saving only through `store` with a `SAVE_VERSION` bump and upgrade step, every gameplay roll through `rng()`, one-line note at the top of each file, cache tag bumped), the Game rules to protect (20-minute stopping points, soloable, role not bigger numbers, 8 buttons max, phone first), multiplayer per player id with solo unchanged, pictures not code for new art (ENG1). Plus these judgement calls: names that don't say what they hold; the same logic pasted twice; extra options or hooks nothing asked for; one change spread over many files. Brief: "Report each place the diff breaks a rule (name the rule) or has one of the judgement calls (quote the lines). Mark which are hard breaks and which are judgement calls. Skip what check.py already catches."
   - **Card helper** gets the diff and the card text. Brief: "Report: (a) what the card asked for that's missing or half done; (b) what the diff does that nobody asked for; (c) what looks done but wrong. Quote the card line for each."
4. **Report** the two lists under **Rules** and **Card**, not merged or re-ranked, with one line saying how many findings each has and the worst one in each.
5. **Then:** fix hard breaks and wrong or missing behaviour before pushing. Judgement calls get fixed only if quick and clearly better; otherwise leave them (the code moves to Godot after Zone 1, ENG1). Scope creep: take it out, or ask the owner if he'd want it. Run `python3 tools/check.py --quick` and push with `bash tools/push.sh`.

Tell the owner in one plain line what the review caught, only if it changed something.
