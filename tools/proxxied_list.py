#!/usr/bin/env python3
"""Write proxxied-list.txt: the proxy half of the buy list (buy_or_proxy.py's split: every card at or over the
cutoff, and every card with no price) as a list to paste into Proxxied's Proxy Builder (proxxied.com/app,
Decklist > Add Cards), "Nx Name (SET) number", with each card's printing taken from buylist-print.txt
(run tools/buylist_print.py first). Copies of the same printing from different decks are merged.

    python tools/proxxied_list.py [cutoff]      # default 0.50, like buy_or_proxy.py

The Secret Lair Dandan deck line expands to its 80 cards and the Xenagos token lines to their token faces,
as in buylist-print.txt."""
import collections, os, re, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
cut = float(sys.argv[1]) if len(sys.argv) > 1 else 0.50
TREK_DECK = re.compile(r'Star Trek|Borg|Federation|Klingon|Landing Party', re.I)
TREK_SETS = {'TRK', 'TRC', 'TTRK', 'TTRC'}

# buylist-print.txt: every printing chosen for each name, with its copies there.
printed = collections.defaultdict(list)
for line in open(os.path.join(ROOT, 'buylist-print.txt'), encoding='utf-8'):
    m = re.match(r'(\d+) (.+) \((\w+)\) (\S+)$', line.strip())
    if m:
        printed[m.group(2)].append((m.group(3), m.group(4), int(m.group(1))))
by_front = {n.split(' // ')[0]: n for n in printed}

out, missing = collections.OrderedDict(), []
dandan = tokens = False
DANDAN_NUMS = {str(n) for n in range(2138, 2165)}  # the Dandan deck's SLD collector numbers
TOKEN_SETS = {'TTDM', 'TECC', 'TMKC', 'TC21', 'T2XM', 'TTRC', 'TM14'}  # buylist_print.py's TOKENS faces
def add(name, s, num, n):
    out[(name, s, num)] = out.get((name, s, num), 0) + n

for line in open(os.path.join(ROOT, 'buylist.txt'), encoding='utf-8'):
    p = [x.strip() for x in line.split('|')]
    if len(p) < 6 or not re.match(r'\d{4}-', p[0]) or not p[5].lower().startswith('to get'):
        continue
    m = re.search(r'about \$([\d,]+\.\d+)', p[2])
    if m and float(m.group(1).replace(',', '')) < cut:
        continue  # bought, not proxied
    if 'Dandân Deck' in p[1]:
        dandan = True; continue  # its 80 cards are added below, from buylist-print.txt
    if 'token' in p[5]:
        tokens = True; continue  # the Xenagos token faces are added below, from buylist-print.txt
    name = re.sub(r'\s*\(.*\)$', '', p[1]).strip()
    c = re.search(r'\s+x(\d+)\b', name)
    n = int(c.group(1)) if c else 1
    name = re.sub(r'\s+x\d+\b.*$', '', name).strip()
    full = name if name in printed else by_front.get(name.split(' // ')[0])
    if not full:
        missing.append(name); continue
    ps = printed[full]
    fixed = re.search(r'\b([A-Z0-9]{2,5}) #(\w+)', p[2])
    pick = None
    if fixed:
        pick = next((q for q in ps if (q[0], q[1]) == (fixed.group(1), fixed.group(2))), None)
    if not pick and len(ps) > 1:
        trek = bool(TREK_DECK.search(p[4]))
        pick = next((q for q in ps if (q[0] in TREK_SETS) == trek), None)
    pick = pick or ps[0]
    add(full, pick[0], pick[1], n)

# The Dandan deck and the Xenagos token faces, as buylist-print.txt lists them.
for name, ps in printed.items():
    for s, num, n in ps:
        if dandan and s == 'SLD' and num in DANDAN_NUMS or tokens and s in TOKEN_SETS:
            add(name, s, num, n)

rows = sorted(out.items(), key=lambda kv: -kv[1])
with open(os.path.join(ROOT, 'proxxied-list.txt'), 'w', encoding='utf-8', newline='\n') as f:
    f.write(''.join(f'{n}x {name} ({s}) {num}\n' for (name, s, num), n in rows))
print(f'{len(rows)} lines, {sum(out.values())} copies')
if missing:
    print('Not in buylist-print.txt (rerun tools/buylist_print.py):', ', '.join(missing))
