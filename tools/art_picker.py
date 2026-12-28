#!/usr/bin/env python3
"""Build the art picker, art-picker-rest.html and its data, second-print-cards.json: every card on the second print list, with
every other printing of it, so the user can check the art before printing.

    python tools/art_picker.py      (the same as python tools/first_print.py, which writes the list and calls build() here)

The user, Dec 28, 2026: the picker shows only what's on second-print-list.txt, stays live to it, and a pick changes the card
in that deck alone, so two decks can print the same card with different art. So there's one tile per deck and card, built
from the rows the list itself is written from; the page fetches the data file each time it's opened or returned to, so a
rebuilt list reaches a tab that's already open. Picks: tables/t7q2xm4k-art (keys in art_picks.py).
Star Trek rares that are out of the set aren't on the list: they come along marked "out", hidden behind a chip."""
import json, os, sys
from collections import Counter, OrderedDict

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.join(HERE, '..')
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, 'carousel'))
import buylist_print as BP
import art_picks
import manacost

DATA = 'second-print-cards.json'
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


def tier(g):
    """Section order: cards added for the next batch, Dandân, Star Trek, Twobert, then the land groups last."""
    if g in ('Shock lands', 'Original dual lands') or g.startswith('Land bank: '):
        return 5
    return 0 if g.startswith('Next batch') else 1 if 'Dandân' in g else 2 if g.startswith('Star Trek') else 3


def build(rows, out_keys):
    """rows: {(deck, "SET number"): {side name: copies}}. Writes the page and its data; returns the tiles."""
    keys = list(OrderedDict.fromkeys(k for _, k in rows))
    cards = {}
    for i in range(0, len(keys), 75):
        ids = [dict(zip(('set', 'collector_number'), k.split(' ', 1))) for k in keys[i:i + 75]]
        got = BP.get('https://api.scryfall.com/cards/collection',
                     {'identifiers': [{**x, 'set': x['set'].lower()} for x in ids]})
        if got['not_found']:
            raise SystemExit('Not on Scryfall: %s' % got['not_found'])
        for c in got['data']:
            cards['%s %s' % (c['set'].upper(), c['collector_number'])] = c
    BP.warm(cards.values())
    front = {k: c['name'].split(' // ')[0] for k, c in cards.items()}
    twice = Counter((g, front[k]) for g, k in rows)

    tiles, prints = [], {}
    for (g, k), side in rows.items():
        c = cards[k]
        oid = c.get('oracle_id') or c['card_faces'][0]['oracle_id']
        if oid not in prints:  # shared by every deck's tile of this card
            ps = [p for p in BP.prints({**c, 'oracle_id': oid}) if p['set_type'] not in SKIP_TYPES
                  and not p.get('oversized') and p.get('layout') != 'art_series']
            ps.sort(key=lambda p: p['released_at'], reverse=True)
            ps.sort(key=lambda p: not (BP.traditional(p) and not BP.crossover(p)))  # normal art first, newest first
            prints[oid] = [row(p) for p in ps]
        if not any(r[1] + ' ' + r[2] == k for r in prints[oid]):
            prints[oid].append(row(c))
        t = {'k': '%s|%s' % (g, front[k]) + ('|' + k if twice[(g, front[k])] > 1 else ''), 'o': k, 'g': g,
             'n': c['name'], 'c': max(side.values()), 'id': oid, 'mc': manacost.mana(c),
             'usd': float(c['prices']['usd']) if c.get('prices', {}).get('usd') else None,
             'lg': 'Legendary' in (c.get('type_line') or c['card_faces'][0].get('type_line', '')).split(' // ')[0],
             'nl': c.get('legalities', {}).get('commander') != 'legal'}
        if g in art_picks.TREK_SETS:
            t['ts'] = 1 if art_picks.TREK_SETS[g] else 0  # in or out when nobody has tapped it
        tiles.append(t)
    groups = sorted(OrderedDict.fromkeys(t['g'] for t in tiles), key=tier)
    rank = {g: i for i, g in enumerate(groups)}
    tiles.sort(key=lambda t: (rank[t['g']], not t['lg'], t['n']))  # legendary cards first in each section (Dec 5, 2026)

    data = json.dumps({'groups': groups, 'cards': tiles, 'prints': prints}, ensure_ascii=False, separators=(',', ':'))
    open(os.path.join(ROOT, DATA), 'w', encoding='utf-8', newline='\n').write(data)
    tpl = open(os.path.join(HERE, 'art-picker-template.html'), encoding='utf-8').read()
    open(os.path.join(ROOT, 'art-picker-rest.html'), 'w', encoding='utf-8', newline='\n').write(
        tpl.replace('/*MANAJS*/', manacost.JS))
    print('Art picker: %d cards on the list, %d Star Trek cards out, %d KB' % (len(rows) - len(out_keys), len(out_keys), len(data) // 1024))
    nl = sorted({t['n'] for t in tiles if t['nl'] and (t['g'], t['o']) not in out_keys})
    print('Scryfall says not Commander-legal:', ', '.join(nl) or 'none')
    return tiles


def row(p):
    """One printing for the page: [id, SET, number, year, tags, art id, two-sided]."""
    faces = p.get('card_faces') or []
    two = len(faces) > 1 and all(f.get('image', 'image_uris' in f) for f in faces)
    return [p['id'], p['set'].upper(), p['collector_number'], p['released_at'][:4], tags(p),
            p.get('illustration_id') or p['id'], 1 if two else 0]


if __name__ == '__main__':
    import first_print
    first_print.main()
