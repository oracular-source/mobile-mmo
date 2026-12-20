---
name: to-questionnaire
description: "Turn a question the owner can't answer alone into a short questionnaire for someone else (his brother, a playtester like Elijah, his sister, a coworker) to fill in. Use when he says \"ask my brother\", \"make questions for the testers\", or a decision needs someone else's know-how."
---

<!-- Adapted from mattpocock/skills (to-questionnaire), MIT. See .claude/skills/README.md. Our CLAUDE.md wins where they differ. -->

Ask the owner only about the send, which he can always answer; the questions inside go to the other person.

1. **Who is it going to?** In one go: who they are, what they know that he doesn't (his brother: software and tooling; testers: how it plays), how much of the game they've seen.
2. **What does he need back?** In one go: the decisions or facts he needs from them.
3. **Write it** as a doc he can share or send (a Docs artifact when the session has one, otherwise a page), and give him the link. He never reads GitHub, so not a repo file.

## Shape

- Title, then one line on why it exists and what decision rides on it.
- **Context:** one short paragraph for someone who wasn't in our chats. Testers get what to play first.
- **How to answer:** rough time it takes; "I don't know" and partial answers are fine.
- Questions grouped under headings, most important first, one idea each, plain words, room to answer under each. A one-line "why this matters" only where a question could be misread.
- **Anything else?** to close.

No real names in made-up examples. When answers come back, sort them into cards like any other notes.
