"""Merges a docs/status.md rebase clash on its own (push.sh calls it; Nov 29: every chat edits status.md, so rebases kept stopping on it).

Rule it relies on: each chat edits only its own row of the chats table and adds its own lines under "Last shipped".
Takes the upstream copy (what other chats pushed), then puts back this chat's changed row(s) and new Last shipped
lines. Every other line must merge cleanly too, or it gives up (exit 1) and push.sh falls back to its STOP.
Run during a stopped rebase: python3 tools/merge_status.py   (writes docs/status.md, prints what it did)
"""
import re
import subprocess
import sys
import tempfile

PATH = 'docs/status.md'
ROW = re.compile(r'^\| \*\*(Code|Art|Sound|Desk)\*\*')
LIVE = re.compile(r'^\*\*Live version: v([0-9.]+)\*\*')


def stage(n):
    # During a rebase: 1 = common base, 2 = upstream (main plus what's already replayed), 3 = our commit being replayed.
    r = subprocess.run(['git', 'show', f':{n}:{PATH}'], capture_output=True, text=True)
    if r.returncode:
        sys.exit(f'merge_status: no stage {n} copy of {PATH}')
    return r.stdout


def split(text):
    """Pull out the parts each chat owns, leaving placeholders, so the rest can be merged line by line."""
    rows, shipped, live = {}, [], None
    skel, in_shipped, placed = [], False, False
    for line in text.split('\n'):
        if line.startswith('## '):
            in_shipped = line.startswith('## Last shipped')
        m = ROW.match(line)
        if m:
            rows[m.group(1)] = line
            skel.append(f'@@ROW {m.group(1)}@@')
        elif in_shipped and line.startswith('- '):
            shipped.append(line)
            if not placed:
                skel.append('@@SHIPPED@@')
                placed = True
        elif LIVE.match(line):
            live = line
            skel.append('@@LIVE@@')
        else:
            skel.append(line)
    return '\n'.join(skel), rows, shipped, live


def ver(line):
    m = LIVE.match(line or '')
    return tuple(int(p) for p in m.group(1).split('.')) if m else ()


def main():
    base, up, mine = (split(stage(n)) for n in (1, 2, 3))
    notes = []

    # Everything outside the owned parts: a normal 3-way merge; any clash there means a person should look.
    files = []
    for s in (up[0], base[0], mine[0]):
        f = tempfile.NamedTemporaryFile('w', suffix='.md', delete=False)
        f.write(s)
        f.close()
        files.append(f.name)
    r = subprocess.run(['git', 'merge-file', '-p', *files], capture_output=True, text=True)
    if r.returncode:
        sys.exit('merge_status: lines outside the chats table and Last shipped clash')
    skel = r.stdout

    # Rows: ours where this chat changed it, upstream's otherwise. Both changed the same row = a real clash.
    rows = dict(up[1])
    for chat, line in mine[1].items():
        if line != base[1].get(chat):
            if up[1].get(chat, line) not in (line, base[1].get(chat)):
                sys.exit(f'merge_status: both sides changed the {chat} row')
            rows[chat] = line
            notes.append(f'kept our {chat} row')
    for chat in rows:
        if f'@@ROW {chat}@@' not in skel:
            sys.exit(f'merge_status: lost the {chat} row')
        skel = skel.replace(f'@@ROW {chat}@@', rows[chat])

    # Last shipped: upstream's lines, with our new ones (not in base, not already upstream) on top.
    new = [l for l in mine[2] if l not in base[2] and l not in up[2]]
    shipped = new + up[2]
    if new:
        notes.append(f'added {len(new)} Last shipped line(s)')
    if '@@SHIPPED@@' in skel:
        skel = skel.replace('@@SHIPPED@@', '\n'.join(shipped))
    elif shipped:
        sys.exit('merge_status: lost the Last shipped list')

    # Live version: whichever side is higher.
    live = max((up[3], mine[3]), key=ver)
    if '@@LIVE@@' in skel:
        skel = skel.replace('@@LIVE@@', live or '')

    if re.search(r'@@(ROW \w+|SHIPPED|LIVE)@@', skel):
        sys.exit('merge_status: placeholder left over')
    with open(PATH, 'w') as f:
        f.write(skel)
    print('status.md merged on its own: took the other chats\' copy, ' + (', '.join(notes) or 'nothing of ours to re-add'))


if __name__ == '__main__':
    main()
