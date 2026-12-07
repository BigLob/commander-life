#!/usr/bin/env python3
"""Build art-picker.html: every card on the proxy print lists, at the printing the rules picked, with every other
printing of it, so the user can QC the art before printing (the user's ask, Dec 5, 2026).

    python tools/art_picker.py      (BUYLIST_PRINTS_CACHE=<file> reuses buylist_print.py's printings cache)

Reads the print lists as built: proxy-master.txt (the buy list, the Dandân deck, the Sisko and FG proxies)
and proxy-batch.md (Twobert with its land station, Dandân at old-school art, Jace). Tokens are not on them (set aside,
Dec 5, 2026). One tile per default printing: a card the rules print two ways (a Star Trek printing for a Trek deck,
traditional elsewhere; Dandân's Secret Lair and old-school versions) gets a tile for each. Cards and cuts are settled
in the other carousels; this page only changes art. Picks and flags go to tables/t7q2xm4k-art (see art_picks.py),
then `python tools/art_picks.py` and the list builders put them on every list.
Two pages (the user, Dec 7, 2026: one just for the first printing, to confirm which cards go to the printer):
art-picker.html is exactly first-print-list.txt (first_print.py's first-print-groups.json: its cards, copies and
decks), and art-picker-rest.html is every other card. Both share the picks table, keyed on the rule's printing.
Run it after the list builders (first_print.py last) whenever buylist.txt or the batch changes."""
import json, os, re, sys, urllib.parse
from collections import OrderedDict, defaultdict

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.join(HERE, '..')
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, 'carousel'))
import buylist_print as BP
import art_picks
import manacost
from proxy_master import gather

CUT = 0.50  # buy_or_proxy.py's line: a buy-list card under it is bought as a real card, not proxied
TREK_SETS = {'TRK', 'TRC', 'TTRK', 'TTRC'}
LINE = re.compile(r'(.+?) \((\w+)\) (\S+)')
SKIP_TYPES = {'memorabilia', 'token', 'minigame', 'alchemy'}  # gold-bordered, tokens, digital leftovers: never the art


def tags(p):
    t = []
    if p.get('frame') in ('1993', '1997'):
        t.append('o')                                   # old frame
    if 'Star Trek' in p.get('set_name', ''):
        t.append('t')
    elif BP.crossover(p):
        t.append('u')                                   # another Universes Beyond crossover
    if p['set'] == 'sld':
        t.append('l')
    if p.get('border_color') == 'borderless':
        t.append('b')
    fe = set(p.get('frame_effects', []))
    if 'showcase' in fe:
        t.append('s')
    if 'extendedart' in fe:
        t.append('e')
    if p.get('full_art'):
        t.append('f')
    if p.get('finishes') == ['etched'] or 'etched' in fe:
        t.append('x')
    if p.get('promo'):
        t.append('p')
    if p.get('border_color') == 'white':
        t.append('w')
    if BP.traditional(p) and not BP.crossover(p):
        t.append('n')                                   # fits the "traditional art" rule
    return ''.join(t)


def is_land_group(g):
    return g in ('Shock lands', 'Original dual lands') or g.startswith('Land bank: ')


PRECONS = {d['name'] for d in json.load(open(os.path.join(ROOT, 'decks', 'decks.json'), encoding='utf-8')).values()} | {'SA'}  # SA is kept out of decks.json


def tier(g):
    """The print order for the first ~500 (the user, Dec 6, 2026: proxies can mix with real cards now, so the batch
    no longer prints apart): precon decks, then Dandân, then Star Trek, then Twobert, then everything else; land groups
    last of all (the user's ask the same day)."""
    if is_land_group(g):
        return 5
    if re.sub(r' \(.*\)$', '', g) in PRECONS:
        return 0
    if 'Dandân' in g:
        return 1
    if g.startswith(('Star Trek', 'Sisko')):
        return 2
    if 'Twobert' in g:
        return 3
    return 4


def arrange(out, groups):
    """Order the groups by tier (stable inside a tier), show each card under its earliest group in that order (a card
    in a land group under that land group, so every land sits at the bottom), and sort the cards by section.
    Returns the groups in order."""
    groups = sorted(groups, key=tier)
    rank = {g: i for i, g in enumerate(groups)}
    # Within each section, legendary cards first (the user's ask, Dec 5, 2026), then by name.
    # A Trek-set card a precon wants shows under that precon (it prints there first) and a Trek shock land under the
    # lands; its ✕/＋ button goes with it, and the set's heading still counts the whole set.
    for x in out:  # a card's first group is the section it's shown under
        x['g'].sort(key=lambda g: (not is_land_group(g), rank[g]))
    out.sort(key=lambda x: (rank[x['g'][0]], x.get('rp', 0), not x['lg'], x['n']))
    return groups


def main():
    back = art_picks.original()
    tiles = OrderedDict()   # (SET, number) of the default printing -> info

    def tile(s, num):
        s, num = back.get((s, num), (s, num))
        return tiles.setdefault((s, num), {'names': [], 'M': 0, 'B': 0, 'groups': []})

    first = {tuple(r['k'].split(' ', 1)): r
             for r in json.load(open(os.path.join(ROOT, 'first-print-groups.json'), encoding='utf-8'))}
    for (s, num), r in first.items():  # the first list has cards the master list hasn't (Limit Break's equipment)
        tile(s, num)['names'].extend(r['names'])

    for line in open(os.path.join(ROOT, 'proxy-master.txt'), encoding='utf-8'):
        m = re.match(r'(\d+) (.+) \((\w+)\) (\S+)$', line.strip())
        if m:
            t = tile(m.group(3), m.group(4))
            t['names'].append(m.group(2))
            t['M'] = max(t['M'], int(m.group(1)))      # a two-sided card's sides have a line each: count it once

    section, batch_groups = None, []
    for line in open(os.path.join(ROOT, 'proxy-batch.md'), encoding='utf-8'):
        if line.startswith('## '):
            section = None if line.startswith('## Set aside') else re.sub(r':.*$', '', line[3:].strip())
            if section:
                batch_groups.append(section)
            continue
        m = re.match(r'- (\d+) (.+)$', line.strip())
        if section and m:
            body = re.sub(r' \(no old-frame printing.*$', '', m.group(2))
            for i, (name, s, num) in enumerate(LINE.findall(body)):
                t = tile(s, num)
                t['names'].append(name.lstrip('+ ').strip())
                if i == 0:
                    t['B'] += int(m.group(1))
                if section not in t['groups']:
                    t['groups'].append(section)

    # Who wants each name, for the master list's tiles: buy-list decks (with prices), Sisko, FG, Dandân.
    decks, prices, order = defaultdict(list), defaultdict(list), []
    named = defaultdict(list)  # a printing a line names ("TRK #392", the sell list's sold ones) -> that line's decks
    for line in open(os.path.join(ROOT, 'buylist.txt'), encoding='utf-8'):
        p = [x.strip() for x in line.split('|')]
        if len(p) < 6 or not re.match(r'\d{4}-', p[0]) or not p[5].lower().startswith('to get') or 'Dandân Deck' in p[1]:
            continue
        name = re.sub(r'\s+x\d+\b.*$', '', re.sub(r'\s*\(.*\)$', '', p[1])).strip()
        decks[name].append(p[4])
        fx = re.search(r'\b([A-Z0-9]{2,5}) #(\w+)', p[2])
        if fx and p[4] not in named[fx.groups()]:
            named[fx.groups()].append(p[4])
        if p[4] not in order:
            order.append(p[4])
        m = re.search(r'about \$([\d,]+\.\d+)', p[2])
        prices[name].append(float(m.group(1).replace(',', '')) if m else None)
    # The Star Trek rare groups (the user, Dec 5, 2026): every line, in or left out, gets a tile with an in/out button, so
    # a TRK card can be taken out and a precon (TRC) card tapped in. art_picks.py turns the taps into buy-list statuses.
    trek_usd = {}
    for line in open(os.path.join(ROOT, 'buylist.txt'), encoding='utf-8'):
        p = [x.strip() for x in line.split('|')]
        if len(p) < 6 or p[4] not in art_picks.TREK_SETS:
            continue
        fx = re.search(r'\b([A-Z0-9]{2,5}) #(\w+)', p[2])
        t = tile(*fx.groups())
        t['names'].append(re.sub(r'\s*\(.*$', '', p[1]))
        t['ts'] = [p[4], 1 if art_picks.TREK_SETS[p[4]] else 0]
        t['rp'] = 1 if 'reprint' in p[5] else 0
        if p[4] not in t['groups']:
            t['groups'].append(p[4])
        m = re.search(r'about \$([\d,]+\.\d+)', p[2])
        trek_usd[fx.groups()] = float(m.group(1).replace(',', '')) if m else None
    _, chat, inbox, sisko = gather()
    for n in sisko:
        decks[n].append('Sisko (proxy sheet)')
    for n in chat:
        if n not in inbox:
            decks[n].append("FG (proxies)")
    dandan = {('SLD', num) for _, _, num in BP.DANDAN}

    # The default printings' cards, 75 a request.
    keys = list(tiles)
    cards = {}
    for i in range(0, len(keys), 75):
        got = BP.get('https://api.scryfall.com/cards/collection',
                     {'identifiers': [{'set': s.lower(), 'collector_number': n} for s, n in keys[i:i + 75]]})
        if got['not_found']:
            print('Not on Scryfall:', got['not_found'])
        for c in got['data']:
            cards[(c['set'].upper(), c['collector_number'])] = c

    out, sets = [], {}
    for key, t in tiles.items():
        c = cards.get(key)
        if not c:
            continue
        full, front = c['name'], c['name'].split(' // ')[0]
        if t['M']:  # on the master list: name its decks
            want = decks.get(full) or decks.get(front) or []
            trek = key[0] in TREK_SETS
            mine = [d for d in want if bool(BP.TREK_DECK.search(d)) == trek] or want
            if key in named:  # a printing a line asked for by number belongs to that line's decks
                mine = named[key] + [d for d in mine if d not in named[key] and not any(
                    (s, n) != key and d in ds and s == key[0] for (s, n), ds in named.items())]
            if key in dandan:
                mine = ['Dandân deck (Secret Lair art)']
            for d in mine:
                if d not in t['groups']:
                    t['groups'].append(d)
            if not t['groups']:
                t['groups'].append('Other')
        pr = [x for x in prices.get(full, prices.get(front, [])) if x is not None]
        usd = min(pr) if pr else (float(c['prices']['usd']) if c.get('prices', {}).get('usd') else None)
        # Bought as a real card, not proxied: only on the master list through buy-list lines, every one under the line.
        real = (not t['B'] and pr and len(pr) == len(prices.get(full, prices.get(front, [])))
                and max(pr) < CUT and all(g in decks.get(full, decks.get(front, [])) for g in t['groups']))
        ps = [p for p in BP.prints(c) if p['set_type'] not in SKIP_TYPES and not p.get('oversized')
              and p.get('layout') != 'art_series']
        if not any((p['set'].upper(), p['collector_number']) == key for p in ps):
            ps.append({k: c.get(k) for k in ('name', 'set', 'set_name', 'set_type', 'collector_number', 'released_at',
                                             'frame', 'border_color', 'id', 'illustration_id')})
        dflt = next(p for p in ps if (p['set'].upper(), p['collector_number']) == key)
        rest = sorted((p for p in ps if p is not dflt), key=lambda p: p['released_at'], reverse=True)
        rest.sort(key=lambda p: not (BP.traditional(p) and not BP.crossover(p)))  # normal-art printings first, newest first
        arts = {}
        rows = []
        for p in [dflt] + rest:
            art = p.get('illustration_id') or p['id']
            arts.setdefault(art, len(arts))
            faces = p.get('card_faces') or []
            two = len(faces) > 1 and all(f.get('image', 'image_uris' in f) for f in faces)
            sets[p['set'].upper()] = p.get('set_name', '')
            rows.append([p['id'], p['set'].upper(), p['collector_number'], p['released_at'][:4], tags(p),
                         arts[art], 1 if two else 0])
        if t.get('ts') and not t['M'] and not t['B']:  # only on a Trek rare list: bought real if that line is under the cut
            real = trek_usd.get(key) is not None and trek_usd[key] < CUT
            usd = trek_usd.get(key) if trek_usd.get(key) is not None else usd
        extra = {'ts': t['ts'], 'rp': t['rp']} if t.get('ts') else {}
        out.append({**extra, 'k': '%s %s' % key, 'n': full, 'mc': manacost.mana(c), 'usd': usd, 'M': t['M'], 'B': t['B'],
                    'g': t['groups'], 'real': bool(real),
                    'lg': 'Legendary' in (c.get('type_line') or (c.get('card_faces') or [{}])[0].get('type_line', '')).split(' // ')[0],
                    'nl': c.get('legalities', {}).get('commander') != 'legal', 'p': rows})

    # Split: the first print list's cards, as that list prints them (every one proxied, its copies, its decks), and the rest.
    one = []
    for x in out:
        r = first.get(tuple(x['k'].split(' ', 1)))
        if r:
            one.append({**{k: v for k, v in x.items() if k not in ('ts', 'rp')}, 'M': r['n'], 'B': 0, 'real': False,
                        'g': list(r['g'])})
    out = [x for x in out if tuple(x['k'].split(' ', 1)) not in first]
    missing = set(first) - {tuple(x['k'].split(' ', 1)) for x in one}
    if missing:
        print('First list cards with no tile:', sorted(missing))
    g1 = arrange(one, list(OrderedDict.fromkeys(g for r in first.values() for g in r['g'])))

    groups = batch_groups + [g for g in order if any(g in x['g'] for x in out) and g not in art_picks.TREK_SETS]
    groups += [g for g in ('Sisko (proxy sheet)', "FG (proxies)", 'Dandân deck (Secret Lair art)', 'Other',
                           *art_picks.TREK_SETS)
               if any(g in x['g'] for x in out)]
    groups = arrange(out, [g for g in OrderedDict.fromkeys(groups) if any(g in x['g'] for x in out)])
    tpl = open(os.path.join(HERE, 'art-picker-template.html'), encoding='utf-8').read()
    for fn, data in (('art-picker.html', {'page': 1, 'title': 'Art picker: first print', 'groups': g1, 'cards': one,
                                          'other': ['art-picker-rest.html', 'Everything else (art picker 2)']}),
                     ('art-picker-rest.html', {'page': 2, 'title': 'Art picker: everything else', 'groups': groups,
                                               'cards': out, 'other': ['art-picker.html', 'First print (art picker 1)']})):
        data.update(cut=CUT, sets=sets)
        html = tpl.replace('/*DATA*/null', json.dumps(data, ensure_ascii=False, separators=(',', ':'))).replace('/*MANAJS*/', manacost.JS)
        open(os.path.join(ROOT, fn), 'w', encoding='utf-8', newline='\n').write(html)
        print(fn, len(data['cards']), 'cards,', len(html) // 1024, 'KB')
    print(f"First print: {len(one)} cards, {sum(x['M'] * (2 if x['p'][0][6] else 1) for x in one)} copies")
    many = sum(1 for x in out if max(r[5] for r in x['p']) > 0)
    ts = [x for x in out if x.get('ts')]
    print(f"Star Trek rare sets: {sum(1 for x in ts if x['ts'][1])} in, {sum(1 for x in ts if not x['ts'][1])} out")
    live = [x for x in out if not x.get('ts') or x['ts'][1] or x['M'] or x['B']]
    print(f"{len(live)} cards in ({sum(1 for x in live if not x['real'])} proxied, {sum(1 for x in live if x['real'])} bought real), "
          f"{sum(1 for x in live if max(r[5] for r in x['p']) > 0)} with more than one art, {sum(len(x['p']) for x in out)} printings; {len(html) // 1024} KB")


if __name__ == '__main__':
    main()
