#!/usr/bin/env bash
# Safe push to main (Nov 28): two chats pushing at once broke the live game twice
# (leftover merge lines). This puts your commits on top of the newest main, refuses
# to push if a rebase is stuck or any merge line is left, runs the quick checks,
# then pushes. Use it for every push:  bash tools/push.sh
# Nov 29: also merges docs/status.md clashes on its own and bumps a version number
# another chat already took.
set -u
cd "$(git rev-parse --show-toplevel)" || exit 1

CLASH="STOP: your work clashes with a newer push. Fix the clash (or git rebase --abort), then run this again."

# git-path, not .git/...: in a worktree copy .git is a file, so the old check never fired there.
rebasing() { [ -d "$(git rev-parse --git-path rebase-merge)" ] || [ -d "$(git rev-parse --git-path rebase-apply)" ]; }

if rebasing || [ -f "$(git rev-parse --git-path MERGE_HEAD)" ]; then
  echo "STOP: a rebase or merge is still in progress. Finish or abort it first."; exit 1
fi
if [ -n "$(git status --porcelain --untracked-files=no)" ]; then
  echo "STOP: uncommitted changes. Commit them first."; exit 1
fi

# Rebase onto origin/main. Every chat edits docs/status.md, so when that file is the
# ONLY clash, tools/merge_status.py merges it (other chats' copy + our own row and
# Last shipped lines). Anything else, or a merge it can't do cleanly, stays a STOP.
rebase_on_main() {
  git rebase -q origin/main >/tmp/rebase.txt 2>&1 && return 0
  while rebasing; do
    [ "$(git diff --name-only --diff-filter=U)" = "docs/status.md" ] || return 1
    python3 tools/merge_status.py || return 1
    git add docs/status.md
    # Our status change may already be fully upstream, leaving nothing to commit: skip it then.
    if git diff --cached --quiet; then
      GIT_EDITOR=true git rebase --skip >/tmp/rebase.txt 2>&1 && return 0
    else
      GIT_EDITOR=true git rebase --continue >/tmp/rebase.txt 2>&1 && return 0
    fi
  done
  return 1
}

# Any leftover merge line anywhere in the game or docs stops the whole game from loading.
check_markers() {
  if git grep -n -E '^(<<<<<<<|>>>>>>>)( |$)|^=======$' -- js index.html css docs tools/check-baseline.json >/tmp/markers.txt 2>/dev/null; then
    echo "STOP: leftover merge lines found:"; head -20 /tmp/markers.txt; exit 1
  fi
}

# Archived text coming back (Desk, Dec 14: an Art 1 merge kept "both sides" and put 18 KB of
# archived cards back on the board, twice). Any long line this push adds to the board or
# status that already sits word for word in docs/archive.md on main is an undone cleanup.
check_readded() {
  python3 - <<'PY' || exit 1
import subprocess, sys
def show(ref, path):
    return subprocess.run(['git', 'show', f'{ref}:{path}'], capture_output=True, text=True).stdout
arch = set(show('origin/main', 'docs/archive.md').split('\n'))
bad = []
for f in ('docs/board.md', 'docs/status.md'):
    old = set(show('origin/main', f).split('\n'))
    bad += [(f, l) for l in show('HEAD', f).split('\n') if len(l) > 150 and l not in old and l in arch]
if bad:
    print(f'STOP: this push puts {len(bad)} archived line(s) back (a merge undid a cleanup). Delete them, commit, run again:')
    for f, l in bad[:20]:
        print(f'  {f}: {l[:90]}...')
    sys.exit(1)
PY
}

# Version clash (Nov 29, hit 4 times): two chats both bump to the same number and git
# merges that silently. If this push changes game files and its version isn't above
# main's, take main's + 0.001 for every ?v= tag and the start-screen text in index.html.
# Docs (incl. status.md) are left alone: only index.html holds the real version.
game_version() { git show "$1:index.html" 2>/dev/null | grep -o 'css/game\.css?v=[0-9.]*' | head -1 | sed 's/.*?v=//'; }
# Godot project (GODOT1, Dec 20): godot/ and its web build godot-web/ aren't the web game, so like docs it needs no web
# game, so like docs they need no web version bump and no browser checks.
game_changed() { git diff --name-only "$1" "$2" | grep -v '\.md$' | grep -qv '^godot'; }
fix_version() {
  game_changed origin/main HEAD || return 0   # docs or Godot only: no version
  local mine live new
  mine=$(game_version HEAD); live=$(game_version origin/main)
  if [ -z "$mine" ] || [ -z "$live" ]; then
    echo "STOP: couldn't read the version from index.html (the css/game.css?v= tag)."; exit 1
  fi
  awk -v a="$mine" -v b="$live" 'BEGIN{exit !(a+0 <= b+0)}' || return 0
  new=$(awk -v b="$live" 'BEGIN{printf "%.3f", b+0.001}')
  sed -i -E "s/\?v=[0-9]+\.[0-9]+\"/?v=$new\"/g; s/Prototype v[0-9]+\.[0-9]+ /Prototype v$new /" index.html
  if grep -q -E "\?v=[0-9.]+\"" index.html && grep -o -E "\?v=[0-9.]+\"" index.html | grep -qv "?v=$new\""; then
    echo "STOP: version bump to v$new missed some ?v= tags in index.html."; exit 1
  fi
  grep -q "Prototype v$new " index.html || { echo "STOP: version bump missed the start-screen text."; exit 1; }
  git commit -q -m "Bump version to v$new (clashed with another chat)" -- index.html
  echo "NOTE: v$mine was taken by another chat (main is at v$live); this push is now v$new."
}

git fetch -q --depth=50 origin main || { echo "STOP: fetch failed"; exit 1; }
rebase_on_main || { echo "$CLASH"; exit 1; }
check_markers
check_readded
fix_version

# Docs-only fast path (owner, Nov 29): notes can't break the game, so a push that only
# changes .md files skips the browser checks (the merge-line check above still runs) and
# retries straight away if another chat lands first, instead of losing the race for minutes.
if ! game_changed origin/main HEAD; then
  for try in 1 2 3 4 5 6; do
    git -c push.negotiate=true push -q origin HEAD:main 2>&1 | grep -v negotiat
    git fetch -q --depth=50 origin main
    if [ "$(git rev-parse HEAD)" = "$(git rev-parse origin/main)" ]; then
      echo "PUSHED (docs or Godot only, no web game checks needed): $(git log --oneline -1)"; exit 0
    fi
    rebase_on_main || { echo "$CLASH"; exit 1; }
    check_markers
    check_readded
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
  rebase_on_main || { echo "$CLASH"; exit 1; }
  check_markers
  check_readded
  fix_version   # the commits that just landed may have taken our number too
  if game_changed "$checked" origin/main; then
    if ! python3 tools/check.py --quick $CHROME >/tmp/check.txt 2>&1; then
      echo "STOP: quick checks failed after the rebase:"; tail -15 /tmp/check.txt; exit 1
    fi
  fi
done
echo "STOP: push did not land after 6 tries. Run this again."; exit 1
