---
name: handoff
description: "Write a clean pickup note so a fresh chat can carry on this chat's work. Use when the chat light goes 🟡 or 🔴, when the owner says \"hand off\" or \"new chat\", or when work moves to another lane."
---

<!-- Adapted from mattpocock/skills (handoff), MIT. See .claude/skills/README.md. Our CLAUDE.md wins where they differ. -->

A new chat starts from the board and `docs/status.md`, not from this conversation, so the pickup note goes there.

1. **The board's Now for this lane:** the card in progress at the top with exactly where it stands (what's done, what's next, any helper worktrees or drafts not yet merged), then the rest of the lane in order.
2. **This lane's row in `docs/status.md`:** Last / Next / Waiting on owner, one line each.
3. **Anything only this chat knows** (his takes from this talk, half-made decisions, which showcase questions he hasn't answered, flags like `?malflow`): a short **Pickup** line on the card. Don't repeat what's already in a card, spec, commit or showcase; point to it.
4. **Work for another lane:** a card in that lane's list on the board. If GitHub can't be reached, write it in the Project doc `claude/desk-handoff.md` instead.
5. Push with `bash tools/push.sh`, upload `docs/status.md` to the Project, and tell him the start phrase for the next chat ("Connect to GitHub. Code chat.").

Start the Pickup line with the date and time: it was true then, so the next chat checks the repo before acting on it. Never put passwords, keys or private details in it.
