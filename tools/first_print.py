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
Printings: best() (the deck's own set, then borderless), else buylist_print.py's rules, then the art picker's swaps. A two-sided card gets one line per side.
The art picker (art-picker-rest.html) is built in the same run from the same rows (the user, Dec 28, 2026: it shows only
this list and stays live to it), so the two can't drift: rerun this after any change to buylist.txt or proxy-batch.md.
Picks are per deck (art_picks.choice) and read live from the shared table.
Since Dec 10, 2026 the first list has gone to the printer: it and first-print-groups.json are kept as sent in archive/,
and this script only rewrites second-print-list.txt."""
import json, os, random, re, sys, urllib.parse
from collections import OrderedDict

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.join(HERE, '..')
sys.path.insert(0, HERE)
import buylist_print as BP
import art_picker

SKIP = re.compile(r'\b(got|bought|have|done|cut|set aside|left out)\b', re.I)
PRECONS = {d['name'] for d in json.load(open(os.path.join(ROOT, 'decks', 'decks.json'), encoding='utf-8')).values()} | {'SA'}
BATCH = {'Original Recipe Twobert': 'Twobert', 'Twobert maybeboard': 'Twobert', 'Powered Twobert': 'Twobert',
         'Secret Lair Dandân deck': 'Dandân',
         'Jace planeswalkers, the 100': 'Jace', 'Jace extra picks': 'Jace'}


SECOND = {'Next batch', 'Dandân', 'Twobert', 'Star Trek rares', 'Land bank', 'Shock lands', 'Original dual lands'}
TREK = {'Star Trek rares and mythics': True, 'Star Trek precon rares and mythics': False}  # each group's default


# Each deck's own sets (the user, Dec 30, 2026): a card earmarked for a deck defaults to a printing from them where one exists,
# the main set and its Commander set before a bonus sheet. By the precon's product, or by name for decks not in decks.json.
PRODUCT_SETS = {'Star Trek Commander': ('trk trc', ''), 'Aetherdrift Commander': ('dft drc', ''), 'Final Fantasy Commander': ('fin fic', 'fca'),
                'Starter Commander Decks': ('scd', ''), 'Secrets of Strixhaven Commander': ('sos soc', 'soa'),
                'Reality Fracture Commander': ('fra frc', ''), 'Bloomburrow Commander': ('blb blc', '')}
NAME_SETS = {'Limit Break': ('fin fic', 'fca'), 'Food and Fellowship': ('ltr ltc', ''), 'TMNT': ('tmt tmc', 'pza'),
             'Captain Benjamin Sisko': ('trk trc', ''), 'Xenagos': ('ths bng jou', ''), 'FG': ('blb blc', '')}
SPARES = {'Next batch: Mana artifacts', 'Next batch: Staples'}  # staples for any deck: each copy a random art


def deck_sets():
    """{deck: (its sets, its bonus sheets)}"""
    out = dict(NAME_SETS)
    decks = [(d['name'], d['product']) for d in json.load(open(os.path.join(ROOT, 'decks', 'decks.json'), encoding='utf-8')).values()]
    cfg = re.search(r'CFG=(\{.*?\});', open(os.path.join(ROOT, 'decks', 'sa.html'), encoding='utf-8').read())
    decks.append(('SA', json.loads(cfg.group(1))['set']))
    for name, product in decks:
        out[name] = PRODUCT_SETS[re.sub(r' \(\d+\)$', '', product)]
    return {k: tuple(x.split() for x in v) for k, v in out.items()}


def print_key(p):
    return '%s %s' % (p['set'].upper(), p['collector_number'])


def best(ps, sets, was, tab, no_text):
    """A card's default printing (the user, Dec 30, 2026): from the deck's own sets where there is one, borderless before plain;
    else a Secret Lair borderless, then any borderless. None: no such printing, so the card keeps the art it had.
    The last build's printing (was) stays if it fits the same step. A printing the user picked by hand stays too, unless
    the deck's own set has the card and the pick isn't from it."""
    fam = [c for codes in sets for c in codes]
    ours = [p for p in ps if p['set'] in fam]
    by = {print_key(p): p for p in ps}
    liked = {v['p'] for v in tab.values() if v.get('p')}
    for k in was:
        picked = tab.get(k, {}).get('p') or (k if k in liked else None)
        if picked in by and k in by and (not ours or by[picked] in ours):
            return by[k]  # its own key stays, so the pick still applies
    # Stamped and serialized printings (a letter or star in the number), textless ones, ones with the card on both sides and
    # ones flagged on the picker are never a default.
    open_art = [p for p in ps if p['border_color'] == 'borderless' and p['collector_number'].isdigit() and p['id'] not in no_text
                and p.get('lang', 'en') == 'en' and p.get('highres_image') and not p.get('oversized')
                and p.get('layout') != 'reversible_card' and p['set'] not in BP.ODD_SETS
                and p['set_type'] not in art_picker.SKIP_TYPES | {'funny'} and p.get('finishes') != ['etched']
                and tab.get(print_key(p), {}).get('f') in (None, 'none')]
    steps = [[p for p in open_art if p in ours]]
    for codes in sets:
        pool = [p for p in ps if p['set'] in codes]
        steps.append([p for p in pool if not p.get('promo') and p['border_color'] == 'black' and not p.get('full_art')
                      and p.get('finishes') != ['etched'] and not BP.ODD_FRAMES & set(p.get('frame_effects', []))] or pool)
    if not ours:
        steps += [[p for p in open_art if p['set_name'].startswith('Secret Lair')], open_art]
    for pool in steps:
        if pool:  # the card's own Magic art before a crossover's, then the newest
            return (next((p for p in pool if print_key(p) in was), None)
                    or max(pool, key=lambda p: (p in ours or not BP.crossover(p), not p.get('promo'), p.get('highres_image', False), p['released_at'])))


def wordless(cards):
    """The ids of these cards' printings with no rules text on them."""
    out = set()
    for i in range(0, len(cards), 15):  # Scryfall refuses a longer search
        q = '(%s) is:textless' % ' or '.join('oracleid:' + c['oracle_id'] for c in cards[i:i + 15])
        got = BP.get('https://api.scryfall.com/cards/search?' + urllib.parse.urlencode({'q': q, 'unique': 'prints'}))
        out |= {p['id'] for p in (got or {'data': []})['data']}
    return out


def spread(name, ps, n, was, tab, no_text):
    """[(printing, copies)] for n copies of a staple on random art: every different art once, then the same arts in other
    frames, then repeats. was ({"SET number": copies}, the last build's) is kept, so a rebuild never reshuffles art the user has
    looked at. A printing the older picks swapped or flagged stays out,
    and so do stamped, serialized and foil-only printings (a letter or star in the number),
    ones with no rules text (no_text) and ones with a second side."""
    ps = [p for p in ps if p['name'] == name and p['id'] not in no_text and p.get('lang', 'en') == 'en' and p.get('highres_image') and not p.get('oversized')
          and p['border_color'] in ('black', 'white', 'borderless') and p['set_type'] not in art_picker.SKIP_TYPES | {'funny'}
          and p['set'] not in BP.ODD_SETS and p['collector_number'].isdigit() and p.get('finishes') != ['etched']]
    by = {print_key(p): p for p in ps}
    if sum(was.values()) == n and set(was) <= set(by) and (len(was) > 1 or len(by) == 1):
        return [(by[k], c) for k, c in was.items()]
    ps = [p for p in ps if not (tab.get(print_key(p), {}).get('p') or tab.get(print_key(p), {}).get('f'))] or ps
    rnd = random.Random(name)
    rnd.shuffle(ps)
    liked = {v['p'] for v in tab.values() if v.get('p')}
    # Of two alike, the one the user has picked before, then the one without a promo stamp.
    ps.sort(key=lambda p: (print_key(p) not in liked, bool(p.get('promo'))))
    arts, looks, first, rest = set(), set(), [], []
    for p in ps:
        art = p.get('illustration_id')
        look = (art, p['border_color'], p.get('frame'), tuple(sorted(p.get('frame_effects', []))), p.get('full_art'))
        if art not in arts:
            first.append(p)
        elif look not in looks:
            rest.append(p)
        arts.add(art)
        looks.add(look)
    rnd.shuffle(first)
    use = (first + rest)[:n]
    return [(p, n // len(use) + (i < n % len(use))) for i, p in enumerate(use)]


def print_deck(group):
    """The deck a group prints under: a deck's hand-added cards and its land bank are one deck."""
    return re.sub(r'^(Next batch|Land bank): ', '', group)


def deck_order(deck, banks):
    """Our own decks, the precons, Dandân, Star Trek, the cubes, the spares, and SA at the bottom of the box.
    banks: the decks with a land bank, which are the precons."""
    tier = (6 if deck in ('SA', 'FG') else 5 if deck in ('Mana artifacts', 'Staples') else 4 if 'Twobert' in deck
            else 3 if deck.startswith('Star Trek') else 2 if 'Dandân' in deck
            else 1 if deck in banks else 0)
    return tier, '' if tier == 4 else deck  # the cubes keep their own order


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


def previous():
    """{(deck, card name): {"SET number": copies}}: the rule's printing (a staple's printings) each card had on the last build. It's kept, so a new
    printing on Scryfall never swaps art the user has already looked at and left alone (delete the file to pick afresh)."""
    path = os.path.join(ROOT, art_picker.DATA)
    if not os.path.exists(path):
        return {}
    d = json.load(open(path, encoding='utf-8'))
    out = {}
    for c in d['cards']:
        out.setdefault((c['g'], c['n'].split(' // ')[0]), {})[c['o']] = c['c']
    return out


def main():
    want = []  # (section, name, copies, (set, number) or None, trek)
    tab = BP.art_picks.table()
    taps = {k: v['s'] for k, v in tab.items() if v.get('s') is not None}  # the picker's in/out taps on Trek-set cards
    kept, out_keys = previous(), {}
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
            if re.search(r'\b(got|bought|have|done|cut|set aside)\b', p[5], re.I):
                continue
            # Out of the set: not on the list, but the picker keeps it behind a chip so it can be tapped back in.
            if not (bool(taps[key]) if key in taps else TREK[p[4]]):
                out_keys[(p[4], key)] = True
        elif SKIP.search(p[5]):
            continue
        name = re.sub(r'\s*\(.*\)$', '', p[1]).strip()
        m = re.search(r'\s+x(\d+)\b', name)
        name = re.sub(r'\s+x\d+\b.*$', '', name).strip()
        fixed = re.search(r'\b([A-Z0-9]{2,5}) #(\w+)', p[2])
        want.append((sec, name, int(m.group(1)) if m else 1, fixed and (fixed.group(1).lower(), fixed.group(2)),
                     bool(BP.TREK_DECK.search(p[4])), p[4]))
    count = OrderedDict()
    rows = OrderedDict()  # (deck, "SET number" of the rule's printing) -> {side name: copies}: the second list, card by card
    def add(sec, key, n, grp):
        if sec not in SECOND:  # the first list is printed
            return
        k = (grp, '%s %s' % key[1:])
        side = rows.setdefault(k, OrderedDict())
        side[key[0]] = side.get(key[0], 0) + n
        if k not in out_keys:
            count[sec] = count.get(sec, 0) + n

    own = deck_sets()
    fixed = [w for w in want if w[3]]
    for i in range(0, len(fixed), 75):
        got = BP.get('https://api.scryfall.com/cards/collection',
                     {'identifiers': [{'set': s, 'collector_number': n} for _, _, _, (s, n), _, _ in fixed[i:i + 75]]})
        if got['not_found']:
            raise SystemExit('Not on Scryfall: %s' % got['not_found'])
        found = {(c['set'], c['collector_number']): c for c in got['data']}
        BP.warm([found[w[3]] for w in fixed[i:i + 75] if w[0] == 'Next batch'])
        for sec, _, n, sn, _, grp in fixed[i:i + 75]:
            c = found[sn]
            if sec == 'Next batch':  # the Star Trek rares stay as named: their in/out taps are keyed on that printing
                was = kept.get((grp, c['name'].split(' // ')[0])) or {print_key(c): n}
                c = best(BP.prints(c), own.get(print_deck(grp), ()), was, tab, wordless([c])) or c
            for side in BP.sides(c):
                add(sec, (side, c['set'].upper(), c['collector_number']), n, grp)
    loose = [w for w in want if not w[3] and w[0] in SECOND]
    cards = {}
    for i in range(0, len(loose), 75):
        got = BP.get('https://api.scryfall.com/cards/collection',
                     {'identifiers': [{'name': w[1].split(' // ')[0]} for w in loose[i:i + 75]]})
        for c in got['data']:
            cards[c['name'].lower()] = c
            cards[c['name'].split(' // ')[0].lower()] = c
    BP.warm(cards.values())
    no_text = wordless(list({cards[w[1].lower()]['oracle_id']: cards[w[1].lower()] for w in loose if w[1].lower() in cards}.values()))
    for sec, name, n, _, trek, grp in loose:
        k = name.split(' // ')[0].lower()
        if k not in cards:  # a name that is also another card's back face: ask by exact name
            cards[k] = BP.get('https://api.scryfall.com/cards/named?exact=' + urllib.parse.quote(name.split(' // ')[0]))
        ps = BP.prints(cards[k])
        was = kept.get((grp, cards[k]['name'].split(' // ')[0]), {})
        if grp in SPARES:
            use = spread(cards[k]['name'], ps, n, was, tab, no_text)
        else:
            deck = re.sub(r' \(.*\)$', '', print_deck(grp))
            old = next((p for p in ps if print_key(p) in was), None) or BP.pick(cards[k], trek)
            use = [(best(ps, own.get(deck, ()), {print_key(old): n}, tab, no_text) or old, n)]
        for c, m in use:
            for side in BP.sides(c):
                add(sec, (side, c['set'].upper(), c['collector_number']), m, grp)

    # Twobert and Dandân as the batch lists them (sides already split, at the rule's printings). The cubes take the borderless
    # default; Dandân keeps its old-school art (the user's ask).
    sec = grp = None
    batch = []
    for line in open(os.path.join(ROOT, 'proxy-batch.md'), encoding='utf-8'):
        if line.startswith('## '):
            sec = next((v for k, v in BATCH.items() if line[3:].startswith(k)), None)
            grp = re.sub(r':.*$', '', line[3:].strip())
            continue
        m = re.match(r'- (\d+) (.+)$', line.strip())
        if m and sec:  # a two-sided card is "Front (SET) n + Back (SET) n": a line for each side
            batch.append((sec, grp, int(m.group(1)), re.findall(r'(.+?) \((\w+)\) (\S+?)(?: \+ |$)', m.group(2))))
    cube = {}
    keys = list(OrderedDict.fromkeys((f[0][1].lower(), f[0][2]) for sec, _, _, f in batch if sec == 'Twobert'))
    for i in range(0, len(keys), 75):
        got = BP.get('https://api.scryfall.com/cards/collection',
                     {'identifiers': [{'set': s, 'collector_number': n} for s, n in keys[i:i + 75]]})
        cube.update({print_key(c): c for c in got['data']})
    BP.warm(cube.values())
    no_text = wordless(list({c['oracle_id']: c for c in cube.values() if c.get('oracle_id')}.values()))
    for sec, grp, n, faces in batch:
        s, num = faces[0][1:]
        c = cube.get('%s %s' % (s.upper(), num))
        if c and c.get('oracle_id'):
            ps = BP.prints(c)
            was = kept.get((grp, c['name'].split(' // ')[0])) or {print_key(c): n}
            c = best(ps, (), was, tab, no_text) or next((p for p in ps if print_key(p) in was), c)
            s, num = c['set'].upper(), c['collector_number']
        for name, _, _ in faces:
            add(sec, (name, s, num), n, grp)

    for s, n in count.items():
        print(n, s)
    # The first list went to the printer (Dec 10, 2026) and is kept as sent in archive/; only the second is rewritten.
    # The picker's tiles first: they carry each card's key on the picks table.
    decks = OrderedDict()  # deck -> {(name, set, number): copies}
    for t in art_picker.build(rows, out_keys):
        if (t['g'], t['o']) in out_keys:
            continue
        s, num = (BP.art_picks.choice(tab, t['k'], t['o'], 'p') or t['o']).split(' ', 1)
        for name, n in rows[(t['g'], t['o'])].items():
            lines = decks.setdefault(print_deck(t['g']), OrderedDict())
            lines[(name, s, num)] = lines.get((name, s, num), 0) + n
    # Grouped by deck (the user, Dec 30, 2026), so the box comes back from the shop sorted: a "# deck: N cards" line, then
    # its cards; a card in several decks has a line in each.
    banks = {print_deck(g) for g, _ in rows if g.startswith('Land bank: ')}
    out = sorted(decks.items(), key=lambda kv: deck_order(kv[0], banks))
    open(os.path.join(ROOT, 'second-print-list.txt'), 'w', encoding='utf-8', newline='\n').write(
        '\n'.join(f'# {deck}: {sum(lines.values())} cards\n'
                  + ''.join(f'{n} {name} ({s}) {num}\n' for (name, s, num), n in lines.items()) for deck, lines in out))
    print('second-print-list.txt', sum(len(l) for _, l in out), 'lines,', sum(sum(l.values()) for _, l in out), 'copies,', len(out), 'groups')


if __name__ == '__main__':
    main()
