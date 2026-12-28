#!/usr/bin/env python3
"""Art picks from the picker page (art.html, the user's ask, Dec 5, 2026).

The picker shows every card on the print lists at the printing the rules chose, and lets the user swap any of them
for another printing (other art) or flag it. Picks live on the shared table, tables/t7q2xm4k-art/<key>, one key per
default printing ("SET number", %-escaped): {"p": "SET number" (the chosen printing, absent = keep the default),
"f": "scan" | "custom" | "other" (a flag), "at": ms}. A set code and collector number name one physical printing, so
the override is keyed on the default printing alone and works the same on every list that prints it.

Since Dec 28, 2026 (the user's ask) the picker is only the second print list, and a pick there counts for that card in
that deck alone: its key is "<deck>|<card name>" (plus "|SET number" when the deck prints two versions of the card), always
with an explicit "p" (the rule's printing too) and "f": "none" for no flag. The bare "SET number" keys are the older picks,
which held everywhere: they still apply to a deck's card until it gets a pick of its own (choice()), and they're all the
older lists use (load()). first_print.py reads the table live.

    python tools/art_picks.py          # read the table, write art-picks.json, print what changed

The Star Trek rare sets (the user, Dec 5, 2026) ride on the same keys: "s": 1 (in) or 0 (out) on a "TRK n" / "TRC n" key
says whether that card's line in buylist.txt's "Star Trek rares and mythics" (in unless taken out) or "Star Trek precon rares
and mythics" (out unless tapped in) group is bought; main() rewrites those lines' status to match.

Then rerun the list builders (buylist_print.py, proxy_master.py, proxxied_list.py, proxy_batch.py): each one calls
remap() on its output, so a picked printing replaces the default on every line (both sides of a two-sided card)."""
import json, os, re, urllib.parse, urllib.request
from collections import OrderedDict

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..')
PATH = os.path.join(ROOT, 'art-picks.json')
DB = 'https://commander-life-39708-default-rtdb.firebaseio.com/tables/t7q2xm4k-art.json'


def load():
    """{(SET, number): (SET, number)} for every swapped printing."""
    if not os.path.exists(PATH):
        return {}
    d = json.load(open(PATH, encoding='utf-8'))
    return {tuple(k.split(' ', 1)): tuple(v['p'].split(' ', 1)) for k, v in d.items() if v.get('p') and '|' not in k}


def table():
    """Every answer as it stands on the shared table; art-picks.json (the last copy saved) if it can't be reached."""
    try:
        with urllib.request.urlopen(DB, timeout=60) as r:
            return {urllib.parse.unquote(k): v for k, v in (json.load(r) or {}).items() if isinstance(v, dict)}
    except Exception as e:
        print('WARNING: art picks not read from the table (%s): using art-picks.json, which may be older' % e)
        return json.load(open(PATH, encoding='utf-8')) if os.path.exists(PATH) else {}


def choice(tab, key, old, field):
    """A card's answer in one deck: its own if it has one, else the older pick made for that printing everywhere."""
    v = tab.get(key, {}).get(field) or tab.get(old, {}).get(field)
    return None if v == 'none' else v


def remap(lines):
    """Swap picked printings into an OrderedDict {(name, SET, number): copies}, merging lines that meet."""
    picks = load()
    out = OrderedDict()
    for (name, s, num), n in lines.items():
        s, num = picks.get((s, num), (s, num))
        out[(name, s, num)] = out.get((name, s, num), 0) + n
    return out


def original():
    """{(picked SET, number): (default SET, number)}: the way back, for builders that read a list already remapped."""
    return {v: k for k, v in load().items()}


# The two Star Trek rare groups in buylist.txt and whether each is in when the picker leaves it alone.
TREK_SETS = {'Star Trek rares and mythics': True, 'Star Trek precon rares and mythics': False}


def trek_status(st, deck, on):
    """The status a Trek-set line should carry: to get, or left out (the default phrase for each group)."""
    m = re.search(r'\((mythic|rare)(, reprint)?', st)
    kind = (m.group(1) + (m.group(2) or '')) if m else 'rare'
    if on:
        return 'to get (%s, yes)' % kind
    if TREK_SETS[deck]:
        return 'left out (%s, taken out on the art picker)' % kind
    return 'left out (%s, tap it in on the art picker)' % kind


def apply_trek(state):
    """Rewrite the Trek-set lines of buylist.txt from {"SET n": 1|0}; a key with no state goes back to its group's default."""
    path = os.path.join(ROOT, 'buylist.txt')
    lines, moved = open(path, encoding='utf-8').read().split('\n'), []
    for i, line in enumerate(lines):
        p = [x.strip() for x in line.split('|')]
        if len(p) < 6 or p[4] not in TREK_SETS:
            continue
        fx = re.search(r'\b([A-Z0-9]{2,5}) #(\w+)', p[2])
        key = '%s %s' % fx.groups() if fx else None
        on = bool(state[key]) if key in state else TREK_SETS[p[4]]
        st = trek_status(p[5], p[4], on)
        if st != p[5]:
            moved.append(('in ' if on else 'out') + ' ' + re.sub(r'\s*\(.*$', '', p[1]))
            lines[i] = ' | '.join(p[:5] + [st])
    open(path, 'w', encoding='utf-8', newline='\n').write('\n'.join(lines))
    return moved


def main():
    with urllib.request.urlopen(DB, timeout=60) as r:
        raw = json.load(r) or {}
    d = OrderedDict()
    for k in sorted(raw):
        v = raw[k] or {}
        if v.get('p') or v.get('f') or v.get('s') is not None:
            d[urllib.parse.unquote(k)] = {x: v[x] for x in ('p', 'f', 's') if v.get(x) or (x == 's' and v.get(x) is not None)}
    json.dump(d, open(PATH, 'w', encoding='utf-8', newline='\n'), indent=1, ensure_ascii=False)
    sw = [(k, v['p']) for k, v in d.items() if v.get('p')]
    fl = [(k, v['f']) for k, v in d.items() if v.get('f') and v['f'] != 'none']
    print(f'{len(sw)} printings swapped, {len(fl)} flagged')
    for k, p in sw:
        print(f'  {k} -> {p}')
    for k, f in fl:
        print(f'  flag {f}: {k}')
    moved = apply_trek({k: v['s'] for k, v in d.items() if 's' in v})
    print(f'Star Trek rare sets: {len(moved)} lines changed in buylist.txt')
    for m in moved:
        print('  ' + m)


if __name__ == '__main__':
    main()
