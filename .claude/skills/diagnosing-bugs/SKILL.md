---
name: diagnosing-bugs
description: "Step-by-step hunt for hard bugs and slowdowns (FPS drops, stutters, crashes, things that only happen sometimes). Use when the owner reports something broken, throwing, failing or slow, or says \"debug this\", and the cause isn't obvious at a glance."
---

<!-- Adapted from mattpocock/skills (diagnosing-bugs), MIT. See .claude/skills/README.md. Our CLAUDE.md wins where they differ. -->

For easy bugs (the cause is plain from his note), just fix it. This is for the ones that aren't.

## 0. What did he see?

Ask for what he saw (a screenshot, the FPS report he can hold-to-copy on a phone, the crash report from Settings → Game) before guessing (CLAUDE.md). Note the class, level, area, device, detail and zoom. Read `docs/glossary.md` for names and the board's Known issues in case it's already there.

## 1. Build a check that catches it

This is the heart of it. Before reading code to form a theory, make **one command** that goes red on **his** bug and will go green once it's fixed. Ways, roughly in order:

1. A headless browser script on `index.html?debug` driving `window.__game` (enterZone, player, mobs) that checks for his exact symptom.
2. An existing tool: `tools/check.py --only <class>`, a short sim (`__game.runSim`), `tools/mapcheck.py` for map bugs.
3. Replaying his FPS or crash report's details (area, zoom, detail, what was on screen).
4. Old vs new: the same steps on an earlier commit and now, to find when it started (`git bisect` with the check).
5. Last resort: a few exact steps for him to try on his phone, with what to look for.

Make it quick (seconds) and steady: pin the randomness with `seedRng` and fixed steps. A bug that happens only sometimes: repeat it many times until it shows often enough to chase.

If no check can be made, stop and say so: what you tried, and what you need from him (a screenshot, the report, which steps).

## 2. Make it small

Run the check and watch it fail the way **he** described (not a nearby different bug). Then cut steps, mobs, items and settings one at a time until every part left is needed for it to fail.

## 3. A few guesses, ranked

Write 3-5 guesses, each with what it predicts ("if it's the target ring, turning targeting off makes fights smooth"). Show them to him in plain words if he's around; he often knows ("it started after the trees came in"). Don't wait on him if he isn't.

## 4. Test one thing at a time

Each probe tests one guess. Tag any temporary logs `[DEBUG-xxxx]` so they're easy to remove. **Slowdowns:** measure first (the FPS report's pieces, `performance.now()` timings), then cut things in half to find the cost. Measure, then fix.

## 5. Fix and lock it

If the check can live on as a test where the bug really happens, add it to `tools/check.py` before the fix, watch it fail, fix, watch it pass. If there's no good place for that test, say so on the card. Re-run the original check.

## 6. Clean up

- The original check no longer fails.
- No `[DEBUG-` lines left (grep), no throwaway files left in the repo.
- The commit message says what the cause was; the board's Known issues and changelog updated; tell him exactly how to test it.

Keep it light (CLAUDE.md "Keep sims short"): once the cause is found and fixed, stop. If something else is obviously broken on the way, note it on Known issues and move on.
