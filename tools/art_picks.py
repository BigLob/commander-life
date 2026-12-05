#!/usr/bin/env python3
"""Art picks from the picker page (art.html, the user's ask, Dec 5, 2026).

The picker shows every card on the print lists at the printing the rules chose, and lets the user swap any of them
for another printing (other art) or flag it. Picks live on the shared table, tables/t7q2xm4k-art/<key>, one key per
default printing ("SET number", %-escaped): {"p": "SET number" (the chosen printing, absent = keep the default),
"f": "scan" | "custom" | "other" (a flag), "at": ms}. A set code and collector number name one physical printing, so
the override is keyed on the default printing alone and works the same on every list that prints it.

    python tools/art_picks.py          # read the table, write art-picks.json, print what changed

Then rerun the list builders (buylist_print.py, proxy_master.py, proxxied_list.py, proxy_batch.py): each one calls
remap() on its output, so a picked printing replaces the default on every line (both sides of a two-sided card)."""
import json, os, urllib.parse, urllib.request
from collections import OrderedDict

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..')
PATH = os.path.join(ROOT, 'art-picks.json')
DB = 'https://commander-life-39708-default-rtdb.firebaseio.com/tables/t7q2xm4k-art.json'


def load():
    """{(SET, number): (SET, number)} for every swapped printing."""
    if not os.path.exists(PATH):
        return {}
    d = json.load(open(PATH, encoding='utf-8'))
    return {tuple(k.split(' ', 1)): tuple(v['p'].split(' ', 1)) for k, v in d.items() if v.get('p')}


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


def main():
    with urllib.request.urlopen(DB, timeout=60) as r:
        raw = json.load(r) or {}
    d = OrderedDict()
    for k in sorted(raw):
        v = raw[k] or {}
        if v.get('p') or v.get('f'):
            d[urllib.parse.unquote(k)] = {x: v[x] for x in ('p', 'f') if v.get(x)}
    json.dump(d, open(PATH, 'w', encoding='utf-8', newline='\n'), indent=1, ensure_ascii=False)
    sw = [(k, v['p']) for k, v in d.items() if v.get('p')]
    fl = [(k, v['f']) for k, v in d.items() if v.get('f')]
    print(f'{len(sw)} printings swapped, {len(fl)} flagged')
    for k, p in sw:
        print(f'  {k} -> {p}')
    for k, f in fl:
        print(f'  flag {f}: {k}')


if __name__ == '__main__':
    main()
