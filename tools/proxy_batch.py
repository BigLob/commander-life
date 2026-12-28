#!/usr/bin/env python3
"""The 500-card proxy batch (the user's ask, Dec 3, 2026): cards that only ever play with each other, so if the
printed stock feels different from real cards it never matters. Writes:

  proxy-batch.txt  one paste-in list for the printer, "N Name (SET) number", most copies first
  proxy-batch.md   the same cards by group, with counts and why each token has its number of copies

    python tools/proxy_batch.py        (BUYLIST_PRINTS_CACHE=<file> reuses buylist_print.py's printings cache)

Groups:
- Original Recipe Twobert, the 180-card mainboard (buylist-cubes.txt's yes lines) and its 30-card maybeboard (the
  maybe lines: the designer's bonus sheet; the user asked for it, Dec 3, 2026, as more fill-ins). A basic land station (BASICS of each; 0 since the user cut it, Dec 5, 2026), since the cube has
  none of its own and a proxy cube drafted with real basics would mix the two.
- Powered Twobert, its 180 (buylist-cubes.txt; the user, Dec 28, 2026), Power and all.
- The Secret Lair Dandân deck, 80 cards, at old-school art (the user's ask): each card's earliest printing in the
  1993 or 1997 frame, skipping Alpha and Beta (rounded corners) where a later printing has the same art, and the
  deck's own retro-frame Secret Lair printing for a card that never had an old frame. The 20 Islands take the four
  oldest old-frame Island arts, 5 each, as the box has four Island arts.
- Jace planeswalkers, the 100 (archive/theme/jace-walkers.json since Dec 10, 2026) without its basic lands (the user's ask), and the extra picks
  outside the 100 (buylist.txt's Jace lines not in the 100: more options, the Lands tab, Game Changers, wincons). The
  user wants the batch over 500 on purpose: some cards will end up bought as real cards, so the extras are fill-ins.
- Tokens for Twobert and for Jace, kept apart (both may be out at once). Set aside since Dec 5, 2026 (the user: tokens
  don't go on the proxy print list): proxy-batch.md still lists them, proxy-batch.txt doesn't. Copies per kind are set by hand in COPIES:
  how many its cards can make at once or over a couple of turns. Emblems are printed (Scryfall has a card for each).
Every other printing follows buylist_print.py's rules (traditional art, normal border, no Secret Lair or crossover).
"""
import json, os, re, sys
from collections import OrderedDict, defaultdict

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.join(HERE, '..')
sys.path.insert(0, HERE)
import buylist_print as BP

BASICS = 0  # of each basic for the Twobert land station (was 10; the user cut the station, Dec 5, 2026: 0 leaves it out)
BASIC_NAMES = ('Plains', 'Island', 'Swamp', 'Mountain', 'Forest')

# Copies per token kind, by group and token name (a name that two kinds share adds its power/toughness or color).
# Anything not listed gets 1.
COPIES = {
    'Powered Twobert': {},  # not counted yet: one of each kind
    'Twobert': {
        'Insect': 4,            # Hornet Queen makes four
        'Zombie': 4,            # Grave Titan: two when it enters, two each attack
        'Beast': 3,             # Garruk Wildspeaker makes one every turn; Thragtusk one more
        'Soldier': 3,           # Elspeth, Sun's Champion makes three
        'Spirit W': 4,          # Lingering Souls makes two, then two more on flashback; Tithe Taker, Occult Epiphany
        'Clue': 3,              # Tireless Tracker keeps making them; Thraben Inspector
        'Copy': 3,              # Gruff Triplets makes two; Kiki-Jiki, Sphinx, Earthshaker's eternalize
        'Elemental 1/1': 2,     # Seasoned Pyromancer makes two (Voice of Resurgence's X/X is the other Elemental)
        'Thopter': 2,           # Pia and Kiran Nalaar make two
        'Samurai': 2, 'Knight Ally': 2, 'Vampire': 2,  # a planeswalker that makes one each turn
        'Map': 2,               # Sentinel of the Nameless City, on entering and each attack
        'Treasure': 2,          # Fable of the Mirror-Breaker
        'Dragon': 2,            # Dragonmaster Outcast (maybeboard) makes one every upkeep
    },
    'Jace': {
        'Soldier': 5,           # Martial Coup, cast for X of 5 or more; Elspeth makes three
        'Illusion 1/1': 2,      # The Theorist, Jace Beleren makes one every turn
        'Illusion 2/2': 2,      # Jace, Cunning Castaway's -2
        'Treasure': 4,          # Smothering Tithe: one each time an opponent draws and doesn't pay
        'Kor Ally': 2,          # Oath of Gideon makes two
        'Insect': 2,            # Overlord of the Mistmoors makes two
        'Kobolds of Kher Keep': 2, 'Cadet': 2, 'Wizard': 2, 'Copy': 2, 'Map': 2,
    },
}


def old_school(card, n_arts=1):
    """The card's earliest old-frame printings, one per art (n_arts of them), Alpha/Beta last."""
    ps = [p for p in BP.prints(card) if p.get('frame') in ('1993', '1997') and not p.get('oversized')
          and p['set'] not in BP.ODD_SETS and p['set_type'] not in ('token', 'memorabilia', 'funny')]
    if not ps:
        return None
    ps.sort(key=lambda p: (p['set'] in ('lea', 'leb'), p['released_at'], p['collector_number']))
    seen, out = set(), []
    for p in ps:
        art = p.get('illustration_id') or (p['set'], p['collector_number'])
        if art not in seen:
            seen.add(art)
            out.append(p)
    # Alpha/Beta-only arts sort last, so they're used only when no later printing has that art
    return out[:n_arts]


def by_name(names):
    cards = {}
    names = list(dict.fromkeys(names))
    for i in range(0, len(names), 75):
        got = BP.get('https://api.scryfall.com/cards/collection',
                     {'identifiers': [{'name': n.split(' // ')[0]} for n in names[i:i + 75]]})
        if got['not_found']:
            raise SystemExit('Not on Scryfall: %s' % got['not_found'])
        for c in got['data']:
            cards[c['name'].lower()] = c
            cards[c['name'].split(' // ')[0].lower()] = c
    return lambda n: cards[n.split(' // ')[0].lower()]


def twobert(answer='yes', cube='Original Recipe Twobert'):
    out = []
    for line in open(os.path.join(ROOT, 'buylist-cubes.txt'), encoding='utf-8'):
        p = [x.strip() for x in line.split('|')]
        if len(p) >= 6 and p[4] == cube and re.search(r'\b%s\)' % answer, p[5]):
            out.append(re.sub(r'\s*\((not )?Commander-legal\)$', '', p[1]))
    return out


def jace():
    d = json.load(open(os.path.join(ROOT, 'archive', 'theme', 'jace-walkers.json'), encoding='utf-8'))
    return [(c['n'], c.get('q', 1)) for c in d['avg'] if c['n'] not in BASIC_NAMES]


def jace_extra(hundred):
    """The Jace picks on buylist.txt outside the 100, in list order."""
    out = []
    for line in open(os.path.join(ROOT, 'buylist.txt'), encoding='utf-8'):
        p = [x.strip() for x in line.split('|')]
        if len(p) >= 6 and p[4] == 'Jace planeswalkers' and p[5].startswith('to get'):
            n = re.sub(r'\s*\((not )?Commander-legal\)$', '', p[1])
            if n not in hundred and n not in out:
                out.append(n)
    return out


TOK_CACHE = (BP.CACHE + '.tokens') if BP.CACHE else None
_tok = json.load(open(TOK_CACHE, encoding='utf-8')) if TOK_CACHE and os.path.exists(TOK_CACHE) else {}


def token(uri):
    if 'layout' not in _tok.get(uri, {}):  # layout tells a two-sided token (BP.sides); older cache entries lack it
        t = BP.get(uri)
        _tok[uri] = {k: t[k] for k in ('id', 'name', 'type_line', 'power', 'toughness', 'colors', 'oracle_text',
                                       'set', 'collector_number', 'layout') if k in t}
        if TOK_CACHE:
            json.dump(_tok, open(TOK_CACHE, 'w', encoding='utf-8'))
    return _tok[uri]


def kind_key(t):
    pt = '%s/%s' % (t.get('power'), t.get('toughness')) if 'power' in t else ''
    return (t['name'], t['type_line'], pt, ''.join(t.get('colors') or []), t.get('oracle_text', ''))


def tokens(group, cards):
    """{kind: [token printings]} and {kind: [maker names]} for the cards of one group."""
    prints, makers = defaultdict(list), defaultdict(list)
    for c in cards:
        for part in c.get('all_parts', []):
            if part['name'] == c['name'] or not (part['component'] == 'token' or 'Emblem' in part['type_line']):
                continue  # emblems are linked as combo pieces, not tokens
            t = token(part['uri'])
            prints[kind_key(t)].append(t)
            if c['name'] not in makers[kind_key(t)]:
                makers[kind_key(t)].append(c['name'])
    return prints, makers


def label(k, kinds):
    """The COPIES key for a kind: its name, plus P/T or color when another kind shares the name."""
    same = [o for o in kinds if o[0] == k[0]]
    if len(same) == 1:
        return k[0]
    if len({o[2] for o in same}) == len(same):
        return '%s %s' % (k[0], k[2])
    return '%s %s' % (k[0], k[3] or 'C')


def main():
    paste = OrderedDict()   # (name, SET, number) -> copies
    md = []

    picks = BP.art_picks.load()

    def put(p, n, printed=True):  # a two-sided card is two proxies, one line per side (buylist_print.sides)
        sn = picks.get((p['set'].upper(), p['collector_number']), (p['set'].upper(), p['collector_number']))  # art picker swap
        sides = BP.sides(p)
        for key in [(side,) + sn for side in sides]:
            if printed:  # tokens are set aside (the user, Dec 5, 2026): listed in the .md, never in proxy-batch.txt
                paste[key] = paste.get(key, 0) + n
        # The .md keeps the rule's printing: first_print.py reads it and puts each deck's own art picks on top.
        return ' + '.join('%s (%s) %s' % (side, p['set'].upper(), p['collector_number']) for side in sides)

    # Twobert and its land station
    tb, tm = twobert(), twobert('maybe')
    tp = twobert(cube='Powered Twobert')
    card = by_name(tb + tm + tp + list(BASIC_NAMES))
    md += ['## Original Recipe Twobert: %d cards' % len(tb), '']
    md += ['- 1 %s' % put(BP.pick(card(n), False), 1) for n in tb]
    md += ['', '## Twobert maybeboard (bonus sheet): %d cards' % len(tm), '']
    md += ['- 1 %s' % put(BP.pick(card(n), False), 1) for n in tm]
    md += ['', '## Powered Twobert: %d cards' % len(tp), '']
    md += ['- 1 %s' % put(BP.pick(card(n), False), 1) for n in tp]
    if BASICS:
        md += ['', '## Twobert basic land station: %d cards (%d of each)' % (BASICS * 5, BASICS), '']
        md += ['- %d %s' % (BASICS, put(BP.pick(card(n), False), BASICS)) for n in BASIC_NAMES]

    # Dandân, old-school art
    dcard = by_name([n for n, _, _ in BP.DANDAN])
    counts = OrderedDict()
    for n, c, num in BP.DANDAN:
        counts[n] = counts.get(n, 0) + c
    md += ['', '## Secret Lair Dandân deck, old-school art: %d cards' % sum(counts.values()), '']
    for n, c in counts.items():
        if n == 'Island':
            arts = old_school(dcard(n), 4)
            for p in arts:
                md.append('- %d %s' % (c // len(arts), put(p, c // len(arts))))
            continue
        p = old_school(dcard(n))
        if p:
            md.append('- %d %s' % (c, put(p[0], c)))
        else:  # never printed in an old frame: the box's own retro-frame printing
            sld = [num for m, _, num in BP.DANDAN if m == n][0]
            p = BP.get('https://api.scryfall.com/cards/sld/' + sld)
            md.append('- %d %s (no old-frame printing exists; this is the box\'s %s printing)'
                      % (c, put(p, c), 'retro-frame' if p.get('frame') in ('1993', '1997') else p.get('frame') + '-frame'))

    # Jace, no basics
    jc = jace()
    jx = jace_extra({n for n, _ in jc} | set(BASIC_NAMES))
    jcard = by_name([n for n, _ in jc] + jx)
    md += ['', '## Jace planeswalkers, the 100 without basic lands: %d cards' % sum(q for _, q in jc), '']
    md += ['- %d %s' % (q, put(BP.pick(jcard(n), False), q)) for n, q in jc]
    md += ['', '## Jace extra picks outside the 100 (fill-ins): %d cards' % len(jx), '']
    md += ['- 1 %s' % put(BP.pick(jcard(n), False), 1) for n in jx]

    # Tokens
    for group, names, look in (('Twobert', tb + tm, card), ('Jace', [n for n, _ in jc] + jx, jcard),
                               ('Powered Twobert', tp, card)):
        prints, makers = tokens(group, [look(n) for n in names])
        kinds = list(prints)
        rows = []
        for k in kinds:
            lab = label(k, kinds)
            n = COPIES[group].get(lab, 1)
            ids = defaultdict(int)
            for t in prints[k]:
                ids[t['id']] += 1
            best = max(prints[k], key=lambda t: ids[t['id']])   # the printing linked most
            rows.append((n, lab, put(best, n, printed=False), makers[k]))
        rows.sort(key=lambda r: (-r[0], r[1]))
        unused = set(COPIES[group]) - {r[1] for r in rows}
        if unused:
            raise SystemExit('COPIES names no token here (%s): %s; kinds: %s' % (group, ', '.join(sorted(unused)), [r[1] for r in rows]))
        md += ['', '## Set aside, not printed: %s tokens: %d tokens, %d kinds' % (group, sum(r[0] for r in rows), len(rows)), '',
               'Tokens stay off the proxy print list (the user, Dec 5, 2026); kept here so the counts are ready when they\'re made.', '']
        md += ['- %d %s · from %s' % (n, p, ', '.join(m)) for n, lab, p, m in rows]

    total = sum(paste.values())
    out = sorted(paste.items(), key=lambda kv: -kv[1])
    with open(os.path.join(ROOT, 'proxy-batch.txt'), 'w', encoding='utf-8', newline='\n') as f:
        f.write(''.join(f'{n} {name} ({s}) {num}\n' for (name, s, num), n in out))
    head = ['# Proxy batch: cards that only play with each other', '',
            'Built by `python tools/proxy_batch.py` (Dec 3, 2026). **%d cards** in all, %d lines in `proxy-batch.txt` '
            '(the paste-in list for the printer). Groups never mix with real cards: the two Twobert cubes (Original Recipe and Powered; no basics: '
            'cut Dec 5, 2026), the Dandân deck and the Jace deck (real basics; everything else proxied). Their tokens are set aside, '
            'listed at the end but not in the paste-in list (the user, Dec 5, 2026).' % (total, len(out)), '',
            'Built over 500 on purpose (some cards will end up bought as real cards, so the Jace extra picks and the '
            'Twobert maybeboard are fill-ins); with the tokens set aside it is %d.' % total, '']
    with open(os.path.join(ROOT, 'proxy-batch.md'), 'w', encoding='utf-8', newline='\n') as f:
        f.write('\n'.join(head + md) + '\n')
    print(total, 'cards,', len(out), 'lines')


if __name__ == '__main__':
    main()
