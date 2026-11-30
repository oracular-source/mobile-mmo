#!/usr/bin/env bash
# Safe push to main (Nov 28): two chats pushing at once broke the live game twice
# (leftover merge lines). This puts your commits on top of the newest main, refuses
# to push if a rebase is stuck or any merge line is left, runs the quick checks,
# then pushes. Use it for every push:  bash tools/push.sh
set -u
cd "$(git rev-parse --show-toplevel)" || exit 1

if [ -d .git/rebase-merge ] || [ -d .git/rebase-apply ] || [ -f .git/MERGE_HEAD ]; then
  echo "STOP: a rebase or merge is still in progress. Finish or abort it first."; exit 1
fi
if [ -n "$(git status --porcelain --untracked-files=no)" ]; then
  echo "STOP: uncommitted changes. Commit them first."; exit 1
fi

git fetch -q --depth=50 origin main || { echo "STOP: fetch failed"; exit 1; }
if ! git rebase -q origin/main; then
  echo "STOP: your work clashes with a newer push. Fix the clash (or git rebase --abort), then run this again."; exit 1
fi

# Any leftover merge line anywhere in the game or docs stops the whole game from loading.
if git grep -n -E '^(<<<<<<<|>>>>>>>)( |$)|^=======$' -- js index.html css docs tools/check-baseline.json >/tmp/markers.txt 2>/dev/null; then
  echo "STOP: leftover merge lines found:"; head -20 /tmp/markers.txt; exit 1
fi

# Docs-only fast path (owner, Nov 29): notes can't break the game, so a push that only
# changes .md files skips the browser checks (the merge-line check above still runs) and
# retries straight away if another chat lands first, instead of losing the race for minutes.
if ! git diff --name-only origin/main HEAD | grep -qv '\.md$'; then
  for try in 1 2 3 4 5 6; do
    git -c push.negotiate=true push -q origin HEAD:main 2>&1 | grep -v negotiat
    git fetch -q --depth=50 origin main
    if [ "$(git rev-parse HEAD)" = "$(git rev-parse origin/main)" ]; then
      echo "PUSHED (docs only, no game checks needed): $(git log --oneline -1)"; exit 0
    fi
    git rebase -q origin/main || { echo "STOP: your work clashes with a newer push. Fix the clash (or git rebase --abort), then run this again."; exit 1; }
    if git grep -n -E '^(<<<<<<<|>>>>>>>)( |$)|^=======$' -- js index.html css docs tools/check-baseline.json >/tmp/markers.txt 2>/dev/null; then
      echo "STOP: leftover merge lines found:"; head -20 /tmp/markers.txt; exit 1
    fi
  done
  echo "STOP: push did not land after 6 tries. Run this again."; exit 1
fi

CHROME=""; [ -x /usr/bin/google-chrome ] && CHROME="--chrome /usr/bin/google-chrome"
if ! python3 tools/check.py --quick $CHROME >/tmp/check.txt 2>&1; then
  echo "STOP: quick checks failed:"; tail -15 /tmp/check.txt; exit 1
fi

# Retry on a lost race (Code, Nov 29): the checks take minutes, and other chats often land in that gap.
# Rebase onto what landed; re-run the checks only if those new commits changed game files (not .md),
# since notes can't break the game. Checked = the main our checks last ran on top of.
for try in 1 2 3 4 5 6; do
  checked=$(git rev-parse origin/main)
  git -c push.negotiate=true push -q origin HEAD:main 2>&1 | grep -v negotiat
  git fetch -q --depth=50 origin main
  if [ "$(git rev-parse HEAD)" = "$(git rev-parse origin/main)" ]; then
    echo "PUSHED: $(git log --oneline -1)"; exit 0
  fi
  echo "Another chat landed first; putting this on top and trying again ($try/6)."
  git rebase -q origin/main || { echo "STOP: your work clashes with a newer push. Fix the clash (or git rebase --abort), then run this again."; exit 1; }
  if git grep -n -E '^(<<<<<<<|>>>>>>>)( |$)|^=======$' -- js index.html css docs tools/check-baseline.json >/tmp/markers.txt 2>/dev/null; then
    echo "STOP: leftover merge lines found:"; head -20 /tmp/markers.txt; exit 1
  fi
  if git diff --name-only "$checked" origin/main | grep -qv '\.md$'; then
    if ! python3 tools/check.py --quick $CHROME >/tmp/check.txt 2>&1; then
      echo "STOP: quick checks failed after the rebase:"; tail -15 /tmp/check.txt; exit 1
    fi
  fi
done
echo "STOP: push did not land after 6 tries. Run this again."; exit 1
