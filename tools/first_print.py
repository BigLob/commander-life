#!/usr/bin/env python3
"""first-print-list.txt and second-print-list.txt: the print lists (the user's ask, Dec 6, 2026). The first holds the
precons and the deck builds; the second (same day, the user's ask) Dandân, Twobert with its maybeboard, the Star Trek
rares and mythics and the land bank. Each is one paste-in list ("N Name (SET) number"), every card proxied, the cheap ones included (buying them real didn't save
much).

    python tools/first_print.py      (after buylist_print.py and proxy_batch.py; BUYLIST_PRINTS_CACHE=<file> reuses printings)

- Precons: buylist.txt's live lines for each deck in decks/decks.json, plus SA. Each precon's own lands
  ("Land bank: <deck>") are left out, with the shared land bank, the shock lands, the original duals, the Star Trek
  rare sets and the sell list.
- Deck builds: Sheoldred (buylist.txt), the Sisko proxy sheet (sisko_proxies.py's CARDS, Star Trek printings), FG
  proxies minus the SA box (proxy_master.gather), and Twobert, its maybeboard and Jace (the 100 and the extra picks)
  as proxy-batch.md lists them. Jace's buylist.txt lines are the same cards, so they're read from the batch only.
- Limit Break: the top 10 equipment on equipment/limit-break.html (the user's ask, Dec 6, 2026), one each.
- Archenemy schemes: taken off again the same day (the user, Dec 6, 2026): they're played from the phone's scheme flip
  board (archenemy-flip.html) instead of printed.
Second list:
- Next batch: buylist.txt's "Next batch: <deck>" lines, cards added by hand, earmarked for that deck.
- Dandân (old-school) and Twobert with its maybeboard, from proxy-batch.md.
- Star Trek rares and mythics: buylist.txt's live lines, minus any the art picker took out (its in/out taps, read live
  from tables/t7q2xm4k-art, before art_picks.py writes them into buylist.txt). The precon rares stay out unless tapped in.
- Land bank: every "Land bank: ..." line on buylist.txt (the shared color groups and each precon's own lands).
- Shock lands and original dual lands (the user, Dec 6, 2026): buylist.txt's lines, 10 of each.
Printings follow buylist_print.py's rules and the art picker's swaps. A two-sided card gets one line per side.
Since Dec 10, 2026 the first list has gone to the printer: it and first-print-groups.json are kept as sent in archive/,
and this script only rewrites second-print-list.txt."""
import json, os, re, sys
from collections import OrderedDict

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.join(HERE, '..')
sys.path.insert(0, HERE)
import buylist_print as BP
from proxy_master import gather

SKIP = re.compile(r'\b(got|bought|have|done|cut|set aside|left out)\b', re.I)
PRECONS = {d['name'] for d in json.load(open(os.path.join(ROOT, 'decks', 'decks.json'), encoding='utf-8')).values()} | {'SA'}
BATCH = {'Original Recipe Twobert': 'Twobert', 'Twobert maybeboard': 'Twobert', 'Powered Twobert': 'Twobert',
         'Secret Lair Dandân deck': 'Dandân',
         'Jace planeswalkers, the 100': 'Jace', 'Jace extra picks': 'Jace'}


SECOND = {'Next batch', 'Dandân', 'Twobert', 'Star Trek rares', 'Land bank', 'Shock lands', 'Original dual lands'}
TREK = {'Star Trek rares and mythics': True, 'Star Trek precon rares and mythics': False}  # each group's default


def section(deck):
    if deck.startswith('Next batch: '):  # added by hand for the next order; the deck it's for follows the colon
        return 'Next batch'
    if deck.startswith('Land bank: '):
        return 'Land bank'
    if deck in ('Shock lands', 'Original dual lands'):
        return deck
    if re.sub(r' \(.*\)$', '', deck) in PRECONS:
        return 'Precons'
    if deck == 'Sheoldred':
        return 'Sheoldred'
    if deck in TREK:
        return 'Star Trek rares'
    return None


def trek_taps():
    """The art picker's in/out taps on Trek-set cards: {"SET n": 1|0}. Empty if the table can't be reached."""
    import urllib.request
    try:
        with urllib.request.urlopen(BP.art_picks.DB, timeout=30) as r:
            raw = json.load(r) or {}
    except Exception as e:
        print('Art picker taps not read (%s): Trek groups at their defaults' % e)
        return {}
    return {k: v['s'] for k, v in raw.items() if isinstance(v, dict) and v.get('s') is not None}


def main():
    want = []  # (section, name, copies, (set, number) or None, trek)
    taps = trek_taps()
    for line in open(os.path.join(ROOT, 'buylist.txt'), encoding='utf-8'):
        p = [x.strip() for x in line.split('|')]
        if len(p) < 6 or not re.match(r'\d{4}-', p[0]) or 'token' in p[5]:
            continue
        sec = section(p[4])
        if not sec:
            continue
        if sec == 'Star Trek rares':
            fx = re.search(r'\b([A-Z0-9]{2,5}) #(\w+)', p[2])
            key = '%s %s' % fx.groups() if fx else None
            if not (bool(taps[key]) if key in taps else TREK[p[4]]) or re.search(r'\b(got|bought|have|done|cut|set aside)\b', p[5], re.I):
                continue
        elif SKIP.search(p[5]):
            continue
        name = re.sub(r'\s*\(.*\)$', '', p[1]).strip()
        m = re.search(r'\s+x(\d+)\b', name)
        name = re.sub(r'\s+x\d+\b.*$', '', name).strip()
        fixed = re.search(r'\b([A-Z0-9]{2,5}) #(\w+)', p[2])
        want.append((sec, name, int(m.group(1)) if m else 1, fixed and (fixed.group(1).lower(), fixed.group(2)),
                     bool(BP.TREK_DECK.search(p[4])), p[4]))
    added, chat, inbox, sisko = gather()
    want += [('Sisko', n, 1, None, True, 'Sisko (proxy sheet)') for n in sisko]
    # FG prints only its 25 picks (brews/fg-print.txt, Dec 7, 2026), when that file exists.
    keep = os.path.join(ROOT, 'brews', 'fg-print.txt')
    keep = {l.split(' ', 1)[1].strip() for l in open(keep, encoding='utf-8') if l[:1].isdigit()} if os.path.exists(keep) else None
    want += [('FG', n, 1, None, False, 'FG (proxies)') for n in chat if n not in inbox and (keep is None or n in keep)]
    page = open(os.path.join(ROOT, 'archive', 'equipment', 'limit-break.html'), encoding='utf-8').read()
    top = sorted(json.loads(re.search(r'const ALL=(\[.*?\]);', page).group(1)), key=lambda c: c['r'])[:10]
    want += [('Limit Break equipment', c['n'], 1, None, False, 'Limit Break equipment') for c in top]

    lists = {1: OrderedDict(), 2: OrderedDict()}
    count = OrderedDict()
    groups = OrderedDict()  # first list only: (SET, number) of the rule's printing -> {names, copies, decks}, for the art picker
    def add(sec, key, n, grp):
        d = lists[2 if sec in SECOND else 1]
        d[key] = d.get(key, 0) + n
        count[sec] = count.get(sec, 0) + n
        if sec not in SECOND:
            g = groups.setdefault(key[1:], {'names': [], 'n': 0, 'g': []})
            if key[0] not in g['names']:
                g['names'].append(key[0])
            g['n'] = max(g['n'], d[key])  # copies per side: a two-sided card's sides each have a line
            if grp not in g['g']:
                g['g'].append(grp)

    fixed = [w for w in want if w[3]]
    for i in range(0, len(fixed), 75):
        got = BP.get('https://api.scryfall.com/cards/collection',
                     {'identifiers': [{'set': s, 'collector_number': n} for _, _, _, (s, n), _, _ in fixed[i:i + 75]]})
        if got['not_found']:
            raise SystemExit('Not on Scryfall: %s' % got['not_found'])
        found = {(c['set'], c['collector_number']): c for c in got['data']}
        for sec, _, n, sn, _, grp in fixed[i:i + 75]:
            c = found[sn]
            for side in BP.sides(c):
                add(sec, (side, c['set'].upper(), c['collector_number']), n, grp)
    loose = [w for w in want if not w[3]]
    cards = {}
    for i in range(0, len(loose), 75):
        got = BP.get('https://api.scryfall.com/cards/collection',
                     {'identifiers': [{'name': w[1].split(' // ')[0]} for w in loose[i:i + 75]]})
        for c in got['data']:
            cards[c['name'].lower()] = c
            cards[c['name'].split(' // ')[0].lower()] = c
    for sec, name, n, _, trek, grp in loose:
        k = name.split(' // ')[0].lower()
        if k not in cards:  # a name that is also another card's back face: ask by exact name
            import urllib.parse
            cards[k] = BP.get('https://api.scryfall.com/cards/named?exact=' + urllib.parse.quote(name.split(' // ')[0]))
        c = BP.pick(cards[k], trek)
        for side in BP.sides(c):
            add(sec, (side, c['set'].upper(), c['collector_number']), n, grp)

    # Twobert, Jace and Dandân as the batch lists them (sides already split, printings already picked).
    sec = grp = None
    back = BP.art_picks.original()  # the batch is already remapped: key the art picker's groups on the rule's printing
    for line in open(os.path.join(ROOT, 'proxy-batch.md'), encoding='utf-8'):
        if line.startswith('## '):
            sec = next((v for k, v in BATCH.items() if line[3:].startswith(k)), None)
            grp = re.sub(r':.*$', '', line[3:].strip())
            continue
        m = re.match(r'- (\d+) (.+)$', line.strip())
        if m and sec:  # a two-sided card is "Front (SET) n + Back (SET) n": a line for each side
            for name, s, num in re.findall(r'(.+?) \((\w+)\) (\S+?)(?: \+ |$)', m.group(2)):
                s, num = back.get((s, num), (s, num))
                add(sec, (name, s, num), int(m.group(1)), grp)

    for s, n in count.items():
        print(n, s, '(second list)' if s in SECOND else '')
    # The first list went to the printer (Dec 10, 2026) and is kept as sent in archive/; only the second is rewritten.
    for i, fn in ((2, 'second-print-list.txt'),):
        lines = BP.art_picks.remap(lists[i])
        out = sorted(lines.items(), key=lambda kv: -kv[1])
        open(os.path.join(ROOT, fn), 'w', encoding='utf-8', newline='\n').write(
            ''.join(f'{n} {name} ({s}) {num}\n' for (name, s, num), n in out))
        print(fn, len(out), 'lines,', sum(lines.values()), 'copies')


if __name__ == '__main__':
    main()
