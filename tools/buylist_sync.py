#!/usr/bin/env python3
"""Copies every yes and maybe from Approve theme picks (theme/review.html) into buylist.txt.

    python3 tools/buylist_sync.py [slug ...]

Final review (theme/final.html) is dropped (the user's call, Dec 3, 2026): a deck's answers go straight on the buy
list. Reads tables/t7q2xm4k-theme/<slug>/d from the shared table for each deck in theme/index.json (or the slugs
named) and appends a line per card not already logged for that deck: date | card (Commander-legal) | any printing,
about $X | proxy or real | deck | to get (<kinds>, yes|maybe). A card answered in several tabs (one answer per card)
is one line with every tab as a kind. Every deck's Lands tab (top_lands, 15) goes on whole, answered or not, unless
the land got a no (the user's call, Dec 3, 2026). Cuts (c:) and the retired land swaps (l:) are left out; so is a settled deck's
old Average deck tab (v: on an entry with "set"). Every card in the theme lists is Commander-legal (theme_picks.py and
theme_extras.py search legal:commander). A no given later doesn't take a line off: mark it or delete it by hand.
"""
import datetime, json, os, re, sys, urllib.request
ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..')
DB = 'https://commander-life-39708-default-rtdb.firebaseio.com/tables/t7q2xm4k-theme'
LOG = os.path.join(ROOT, 'buylist.txt')
KINDS = {'a': 'add', 'p': 'planeswalker', 't': 'tutor', 'g': 'game changer', 'w': 'wincon', 'L': 'land',
         'v': 'in the 100', 'o': 'more options'}

def get(url):
    with urllib.request.urlopen(urllib.request.Request(url, headers={'User-Agent': 'Mozilla/5.0'}), timeout=30) as r:
        return json.load(r)

dec = lambda k: re.sub(r'%([0-9A-F]{2})', lambda m: chr(int(m.group(1), 16)), k)

def main(only):
    log = open(LOG, encoding='utf-8').read()
    have = []
    for line in log.splitlines():
        p = [x.strip() for x in line.split('|')]
        if len(p) >= 6: have.append((re.sub(r'\s*\(.*$', '', p[1]), p[4]))
    # A deck's old lines may carry a longer label ("We Are the Borg (Star Trek)"), so match on the start.
    # A deck's own lands sit in the land bank section as "Land bank: <deck>" (moved Dec 4, 2026, the user's call).
    logged = lambda n, deck: any(h == n and any(d == x or d.startswith(x + ' (') for x in (deck, 'Land bank: ' + deck))
                                 for h, d in have)
    day = datetime.date.today().isoformat()
    add = []
    for d in json.load(open(os.path.join(ROOT, 'theme', 'index.json'), encoding='utf-8')):
        if not d.get('ready') or (only and d['slug'] not in only): continue
        J = json.load(open(os.path.join(ROOT, 'theme', d['slug'] + '.json'), encoding='utf-8'))
        info = {}
        for v in J.values():
            if isinstance(v, list):
                for x in v:
                    if isinstance(x, dict) and 'n' in x: info.setdefault(x['n'], x)
        cards = {}
        for k, v in (get(f'{DB}/{d["slug"]}/d.json') or {}).items():
            k = dec(k)
            if k[:2] == 'L:' and v == 'n': cards.setdefault(k[2:], {'a': 'n', 'k': [], 'no': True}); continue
            if v not in ('y', 'm') or k[:2] not in {p + ':' for p in KINDS}: continue
            if k[0] == 'v' and J.get('set'): continue
            n = k[2:]
            c = cards.setdefault(n, {'a': v, 'k': []})
            if v == 'y': c['a'] = 'y'
            if KINDS[k[0]] not in c['k']: c['k'].append(KINDS[k[0]])
        # Every deck's Lands tab goes on whole, answered or not (the user's call, Dec 3, 2026): the 15 most-played
        # nonbasic lands with the commander that aren't in the deck. A no on one still keeps it off.
        for x in J.get('top_lands') or []:
            c = cards.setdefault(x['n'], {'a': 'y', 'k': []})
            if 'land' not in c['k'] and not c.get('no'): c['k'].append('land')
            if c['a'] == 'm' and c['k'] == ['land']: c['a'] = 'y'
        rows = sorted(((n, c) for n, c in cards.items() if c['a'] != 'n' and not logged(n, d['name'])), key=lambda r: (r[1]['a'] != 'y', r[0]))
        if not rows: continue
        add.append(f'\n# {d["name"]}: every yes and maybe from Approve theme picks, added {day} (yes first, then maybe)')
        for n, c in rows:
            usd = (info.get(n) or {}).get('usd')
            price = f', about ${usd:.2f}' if usd else ''
            add.append(f'{day} | {n} (Commander-legal) | any printing{price} | proxy or real | {"Land bank: " if "land" in c["k"] else ""}{d["name"]} | '
                       f'to get ({", ".join(c["k"])}, {"yes" if c["a"] == "y" else "maybe"})')
        print(f'{d["name"]}: {len(rows)} new ({sum(c["a"] == "y" for _, c in rows)} yes)')
    if add:
        open(LOG, 'a', encoding='utf-8', newline='\n').write(('' if log.endswith('\n') else '\n') + '\n'.join(add) + '\n')
    else:
        print('nothing new')

if __name__ == '__main__':
    main(set(sys.argv[1:]))
