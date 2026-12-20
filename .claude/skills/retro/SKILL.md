---
name: retro
description: "Look back on a chat's work and suggest changes to our setup (CLAUDE.md, the board, push.sh, check.py, the sim, the tools) so future chats go smoother. Use when the owner asks for a retro, a look back, or \"what slowed us down\"."
---

<!-- Adapted from mattpocock/skills (retro), MIT. See .claude/skills/README.md. Our CLAUDE.md wins where they differ. -->

Suggest improvements to how the chats work, not to the game. Default to this chat unless he names another lane or day.

## Look for

- **Finding things:** where did the chat spend a long time hunting for a file, a rule or a decision? Would a pointer in the board or glossary have saved it?
- **Checks that would have caught it:** a mistake `tools/check.py` or `push.sh` could catch. Read those first; a check that exists but isn't run is the finding.
- **Rules that do nothing or clash:** lines in CLAUDE.md, the board or a skill that no chat follows, that repeat each other, or that fight. CLAUDE.md goes into every chat, so a long one costs every chat; moving detail to a doc it points to is a finding.
- **Costly steps:** big file reads, long sims, re-filming, redoing work he hadn't seen (pilot-first). Note what would have been cheaper.
- **Things he had to repeat:** any note he gave twice is a rule we failed to keep.
- **Missing information:** something the chat needed and couldn't get (a log, a screenshot, a phone report).

## Report

List the findings worst first, each with what happened, the fix, and how much it would save. Plain words. Change nothing until he picks which to do; then make the changes, save them where they belong, and push with `bash tools/push.sh`.
