#!/usr/bin/env python3
"""first-print-list.txt: the first print list (the user's ask, Dec 6, 2026). It holds the precons, the deck builds and
Dandân in one paste-in list ("N Name (SET) number"), every card proxied, the cheap ones included (buying them real didn't save
much).

    python tools/first_print.py      (after buylist_print.py and proxy_batch.py; BUYLIST_PRINTS_CACHE=<file> reuses printings)

- Precons: buylist.txt's live lines for each deck in decks/decks.json, plus SA. Each precon's own lands
  ("Land bank: <deck>") are left out, with the shared land bank, the shock lands, the original duals, the Star Trek
  rare sets and the sell list.
- Deck builds: Sheoldred (buylist.txt), the Sisko proxy sheet (sisko_proxies.py's CARDS, Star Trek printings), FG
  proxies minus the SA box (proxy_master.gather), and Twobert, its maybeboard and Jace (the 100 and the extra picks)
  as proxy-batch.md lists them. Jace's buylist.txt lines are the same cards, so they're read from the batch only.
- Dandân: the old-school deck from proxy-batch.md.
- Limit Break: the top 10 equipment on equipment/limit-break.html (the user's ask, Dec 6, 2026), one each.
Printings follow buylist_print.py's rules and the art picker's swaps. A two-sided card gets one line per side."""
import json, os, re, sys
from collections import OrderedDict

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.join(HERE, '..')
sys.path.insert(0, HERE)
import buylist_print as BP
from proxy_master import gather

SKIP = re.compile(r'\b(got|bought|have|done|cut|set aside|left out)\b', re.I)
PRECONS = {d['name'] for d in json.load(open(os.path.join(ROOT, 'decks', 'decks.json'), encoding='utf-8')).values()} | {'SA'}
BATCH = {'Original Recipe Twobert': 'Twobert', 'Twobert maybeboard': 'Twobert', 'Secret Lair Dandân deck': 'Dandân',
         'Jace planeswalkers, the 100': 'Jace', 'Jace extra picks': 'Jace'}


def section(deck):
    if re.sub(r' \(.*\)$', '', deck) in PRECONS:
        return 'Precons'
    if deck == 'Sheoldred':
        return 'Sheoldred'
    return None


def main():
    want = []  # (section, name, copies, (set, number) or None, trek)
    for line in open(os.path.join(ROOT, 'buylist.txt'), encoding='utf-8'):
        p = [x.strip() for x in line.split('|')]
        if len(p) < 6 or not re.match(r'\d{4}-', p[0]) or SKIP.search(p[5]) or 'token' in p[5]:
            continue
        sec = section(p[4])
        if not sec:
            continue
        name = re.sub(r'\s*\(.*\)$', '', p[1]).strip()
        m = re.search(r'\s+x(\d+)\b', name)
        name = re.sub(r'\s+x\d+\b.*$', '', name).strip()
        fixed = re.search(r'\b([A-Z0-9]{2,5}) #(\w+)', p[2])
        want.append((sec, name, int(m.group(1)) if m else 1, fixed and (fixed.group(1).lower(), fixed.group(2)),
                     bool(BP.TREK_DECK.search(p[4]))))
    added, chat, inbox, sisko = gather()
    want += [('Sisko', n, 1, None, True) for n in sisko]
    want += [('FG', n, 1, None, False) for n in chat if n not in inbox]
    page = open(os.path.join(ROOT, 'equipment', 'limit-break.html'), encoding='utf-8').read()
    top = sorted(json.loads(re.search(r'const ALL=(\[.*?\]);', page).group(1)), key=lambda c: c['r'])[:10]
    want += [('Limit Break equipment', c['n'], 1, None, False) for c in top]

    lines, count = OrderedDict(), OrderedDict()
    def add(sec, key, n):
        lines[key] = lines.get(key, 0) + n
        count[sec] = count.get(sec, 0) + n

    fixed = [w for w in want if w[3]]
    for i in range(0, len(fixed), 75):
        got = BP.get('https://api.scryfall.com/cards/collection',
                     {'identifiers': [{'set': s, 'collector_number': n} for *_, (s, n), _ in fixed[i:i + 75]]})
        if got['not_found']:
            raise SystemExit('Not on Scryfall: %s' % got['not_found'])
        found = {(c['set'], c['collector_number']): c for c in got['data']}
        for sec, _, n, sn, _ in fixed[i:i + 75]:
            c = found[sn]
            for side in BP.sides(c):
                add(sec, (side, c['set'].upper(), c['collector_number']), n)
    loose = [w for w in want if not w[3]]
    cards = {}
    for i in range(0, len(loose), 75):
        got = BP.get('https://api.scryfall.com/cards/collection',
                     {'identifiers': [{'name': w[1].split(' // ')[0]} for w in loose[i:i + 75]]})
        for c in got['data']:
            cards[c['name'].lower()] = c
            cards[c['name'].split(' // ')[0].lower()] = c
    for sec, name, n, _, trek in loose:
        k = name.split(' // ')[0].lower()
        if k not in cards:  # a name that is also another card's back face: ask by exact name
            import urllib.parse
            cards[k] = BP.get('https://api.scryfall.com/cards/named?exact=' + urllib.parse.quote(name.split(' // ')[0]))
        c = BP.pick(cards[k], trek)
        for side in BP.sides(c):
            add(sec, (side, c['set'].upper(), c['collector_number']), n)

    # Twobert, Jace and Dandân as the batch lists them (sides already split, printings already picked).
    sec = None
    for line in open(os.path.join(ROOT, 'proxy-batch.md'), encoding='utf-8'):
        if line.startswith('## '):
            sec = next((v for k, v in BATCH.items() if line[3:].startswith(k)), None)
            continue
        m = re.match(r'- (\d+) (.+) \((\w+)\) (\S+)$', line.strip())
        if m and sec:
            add(sec, (m.group(2), m.group(3), m.group(4)), int(m.group(1)))

    lines = BP.art_picks.remap(lines)
    out = sorted(lines.items(), key=lambda kv: -kv[1])
    open(os.path.join(ROOT, 'first-print-list.txt'), 'w', encoding='utf-8', newline='\n').write(
        ''.join(f'{n} {name} ({s}) {num}\n' for (name, s, num), n in out))
    for s, n in count.items():
        print(n, s)
    print(len(out), 'lines,', sum(lines.values()), 'copies')


if __name__ == '__main__':
    main()
