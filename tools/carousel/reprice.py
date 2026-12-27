"""Refresh only the prices on pages built by boros_picks.py; the card lists, shares and marks stay as they are.
(Until Dec 26, 2026 prices were looked up with !"name" alone, which also matches a card with that name on its other half:
"Grave Researcher // Reanimate" priced Reanimate.)
Run from the repo root:  python tools/carousel/reprice.py boros/*.html sheoldred/*.html thanos/*.html
"""
import glob, json, re, sys, time
from boros_picks import prices, cheapest

files = sorted({f for a in sys.argv[1:] for f in glob.glob(a)})
pages = {}
for f in files:
    t = open(f, encoding='utf-8', newline='').read()
    i = re.search(r'ALL\s*=\s*\[\{', t).end() - 2
    A, n = json.JSONDecoder().raw_decode(t[i:])
    pages[f] = (t, i, n, A)
prices([c['n'] for p in pages.values() for c in p[3]])
today = time.strftime('%b %d %Y').replace(' 0', ' ')
for f, (t, i, n, A) in pages.items():
    old = sum((c['p'] or 0) * c['q'] for c in A); moved = []
    for c in A:
        p = cheapest(c['n'])
        if p is None and c['p'] is not None: print('  no price now, kept the old one:', c['n']); continue
        if p != c['p']: moved.append((c['n'], c['p'], p))
        c['p'] = p
    new = sum((c['p'] or 0) * c['q'] for c in A)
    head, tail = t[:i], t[i + n:]
    def fix(s):
        s = re.sub(r'(cards · )\$[\d,]+( in singles)', lambda m: f'{m[1]}${new:,.0f}{m[2]}', s)
        return re.sub(r'(cheapest paper printing on Scryfall)(, checked \w+ \d+ \d+)?\.', rf'\1, checked {today}.', s)
    open(f, 'w', encoding='utf-8', newline='').write(fix(head) + json.dumps(A, ensure_ascii=False, separators=(',', ':')) + fix(tail))
    print(f, f'${old:.2f} -> ${new:.2f}', len(moved), 'changed; biggest:', sorted(moved, key=lambda m: -abs((m[2] or 0) - (m[1] or 0)))[:6])
