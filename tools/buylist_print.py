"""Write buylist-print.txt: the decks-and-singles buy list (buylist.txt) as one mass-entry list with a
printing on every line, "N Name (SET) number", most copies first. It's the list the print-and-cut proxy
PDFs pull their art from.

How each printing is picked (the user's rules, Dec 2, 2026):
- A printing named in a buylist.txt line ("TRK #286") is kept: the shock lands' Star Trek printings and
  the sell-list cards' own printings.
- A card for a Star Trek precon (its deck names Star Trek, the Borg, Federation, Klingon or Landing Party)
  takes a Star Trek printing where one exists.
- Everything else takes traditional art: a normal black- or white-bordered printing, no borderless,
  showcase, extended-art, full-art, etched, Secret Lair, promo or Universes Beyond crossover versions,
  modern frame first, newest first (best scans). Foil doesn't matter: the printer can't do foil.
- The Secret Lair Dandân deck is listed card by card at its own SLD printings (DANDAN below).
- A printing swapped on the art picker (art.html, art-picks.json from tools/art_picks.py) replaces the default.
Tokens stay off the print lists (the user, Dec 5, 2026): the Xenagos token lines are set aside, and TOKENS below is
only kept for proxy_master.py's tokens-print.txt. Lines marked got/bought/have/done/cut/set aside are skipped. Run from the repo root:  python tools/buylist_print.py
"""
import json, os, re, sys, time, urllib.parse, urllib.request
from collections import OrderedDict

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..')
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import art_picks
UA = {'User-Agent': 'commander-life-buylist/1.0', 'Accept': 'application/json'}

# Wizards' decklist for Secret Lair Dandân Deck (Mar 15, 2026), all SLD: (name, copies, collector number).
DANDAN = [('Dandân', 5, '2138'), ('Dandân', 5, '2139')] + [('Island', 5, n) for n in ('2144', '2145', '2146', '2147')] + [
    ('Memory Lapse', 8, '2142'), ('Accumulated Knowledge', 4, '2140'), ('Magical Hack', 2, '2141'),
    ('Mystic Sanctuary', 2, '2143')] + [(n, 2, str(c)) for c, n in enumerate((
        'Brainstorm', 'Capture of Jingzhou', 'Chart a Course', 'Control Magic', 'Crystal Spray', "Day's Undoing",
        'Mental Note', 'Metamorphose', 'Predict', 'Telling Time', 'Unsubstantiate', 'Halimar Depths',
        'Haunted Fengraf', 'Lonely Sandbar', 'Remote Isle', 'The Surgical Bay', 'Svyelunite Temple'), 2148)]

# The faces on xenagos-tokens.pdf (not printed with the proxies since Dec 5, 2026: tokens are set aside) (Scryfall ids, from IMG in tools/carousel/xenagos_tokens.py), with copies.
TOKENS = [('45364163-62b7-4641-b2c9-c2e46d61335c', 5), ('3db07715-d315-4361-8af5-ce68d20e6c08', 4),
          ('2853ba8b-650e-49e3-ab12-86b76e02743b', 1), ('8292126c-a7b4-40d3-8a08-f15dd871207d', 4),
          ('b68e816f-f9ac-435b-ad0b-ceedbe72447a', 1), ('a6ee0db9-ac89-4ab6-ac2e-8a7527d9ecbd', 1),
          ('ca8e8a9a-d673-4644-9eec-f4f549307d9b', 1), ('d16429cb-9b00-4411-9ffc-252b38ad0b8c', 1)]

TREK_DECK = re.compile(r'Star Trek|Borg|Federation|Klingon|Landing Party', re.I)
BAD_SET_TYPES = {'box', 'memorabilia', 'funny', 'token', 'promo', 'alchemy', 'treasure_chest', 'minigame',
                 'vanguard', 'planechase', 'archenemy'}
ODD_SETS = {'plst', 'sum', 'fbb', 'exp', 'mb1', 'mb2', 'ced', 'cei'}  # The List (stamped), Summer Magic, Foreign Black Border, Expeditions, Mystery Booster, Collectors'
ODD_FRAMES = {'showcase', 'extendedart', 'inverted', 'etched', 'colorshifted', 'textless', 'fullart'}


def get(url, data=None):
    for wait in (5, 15, 30, 60, 120, 180):
        req = urllib.request.Request(url, data=json.dumps(data).encode() if data else None,
                                     headers={**UA, **({'Content-Type': 'application/json'} if data else {})})
        try:
            time.sleep(0.6)  # Scryfall's search allows about 2 calls a second
            with urllib.request.urlopen(req, timeout=60) as r:
                return json.load(r)
        except urllib.error.HTTPError as e:
            if e.code == 404:
                return None
            if e.code != 429:
                raise
            time.sleep(wait)
        except (TimeoutError, urllib.error.URLError, ConnectionError):
            time.sleep(wait)
    raise RuntimeError('Scryfall kept refusing: ' + url)


CACHE = os.environ.get('BUYLIST_PRINTS_CACHE')  # a json file that keeps each card's printings between runs
_cache = json.load(open(CACHE, encoding='utf-8')) if CACHE and os.path.exists(CACHE) else {}


def trim(out):
    """Paper printings only, with just the fields the builders use."""
    keep = ('name', 'set', 'set_name', 'set_type', 'collector_number', 'released_at', 'promo', 'full_art',
            'border_color', 'frame_effects', 'finishes', 'oversized', 'security_stamp', 'frame', 'highres_image', 'promo_types',
            'layout', 'legalities', 'illustration_id', 'id', 'card_faces', 'lang')
    out = [{k: p[k] for k in keep if k in p} for p in out if 'paper' in p.get('games', [])]
    for p in out:  # only whether each face has its own image (two-sided cards): the art picker builds image links from it
        if 'card_faces' in p:
            p['card_faces'] = [{'image': 'image_uris' in f} for f in p['card_faces']]
    return out


def warm(cards):
    """Fetch many cards' printings at once (15 cards a search instead of one), so prints() answers from memory."""
    need = list(dict.fromkeys(c['oracle_id'] for c in cards if c.get('oracle_id') and c['oracle_id'] not in _cache))
    for i in range(0, len(need), 15):
        ids, got = need[i:i + 15], []
        url = 'https://api.scryfall.com/cards/search?' + urllib.parse.urlencode(
            {'q': ' or '.join('oracleid:' + o for o in ids), 'unique': 'prints', 'order': 'released'})
        while url:
            page = get(url)
            got += page['data']
            url = page.get('next_page')
        for o in ids:
            _cache[o] = trim([p for p in got if (p.get('oracle_id') or p['card_faces'][0].get('oracle_id')) == o])
    if CACHE and need:
        json.dump(_cache, open(CACHE, 'w', encoding='utf-8'))


def prints(card):
    if card['oracle_id'] in _cache:
        return _cache[card['oracle_id']]
    out, url = [], card['prints_search_uri']
    while url:
        page = get(url)
        out += page['data']
        url = page.get('next_page')
    out = trim(out)
    if CACHE:
        _cache[card['oracle_id']] = out
        json.dump(_cache, open(CACHE, 'w', encoding='utf-8'))
    return out


# Cards with two physical sides. On every print and mass-entry list (the user, Dec 3, 2026) such a card never
# shows as "Front // Back": each side is printed as the front of its own proxy, so each side gets its own line
# under its own name, same set and number. Adventure-style cards (adventure, omen, prepare) are one card listed by
# the front name only, as TCGplayer lists them (the user, Dec 3, 2026). Split cards and Rooms keep "A // B".
TWO_SIDED = {'transform', 'modal_dfc', 'double_faced_token', 'reversible_card', 'art_series'}
FRONT_ONLY = {'adventure', 'prepare', 'omen'}


def sides(p):
    """The names to list for this printing: one per side for a two-sided card, the front for an adventure, else its name."""
    if ' // ' in p['name']:
        if p.get('layout') in TWO_SIDED:
            return p['name'].split(' // ')
        if p.get('layout') in FRONT_ONLY:
            return [p['name'].split(' // ')[0]]
    return [p['name']]


def traditional(p):
    return (p['set_type'] not in BAD_SET_TYPES and not p.get('promo') and not p.get('full_art')
            and p.get('border_color') in ('black', 'white') and not ODD_FRAMES & set(p.get('frame_effects', []))
            and p.get('finishes') != ['etched'] and not p.get('oversized') and p['set'] not in ODD_SETS)


def crossover(p):  # a Universes Beyond printing (Star Trek, Marvel, Final Fantasy...): its art is themed
    return 'universesbeyond' in p.get('promo_types', []) or p.get('security_stamp') == 'triangle'


def pick(card, trek):
    ps = prints(card)
    if trek:
        st = [p for p in ps if 'Star Trek' in p['set_name']]
        st = [p for p in st if traditional(p) or crossover(p) and not p.get('promo') and p['border_color'] == 'black'
              and not ODD_FRAMES & set(p.get('frame_effects', []))] or st
        if st:
            return max(st, key=lambda p: p['released_at'])
    for pool in ([p for p in ps if traditional(p) and not crossover(p)],
                 [p for p in ps if traditional(p)], ps):
        if pool:
            modern = [p for p in pool if p.get('frame') in ('2015', '2003')] or pool
            return max(modern, key=lambda p: (p.get('highres_image', False), p['released_at']))


def main():
    want = []  # (name, copies, (set, number) or None, trek)
    dandan = False  # the Secret Lair copy is cut (Dec 6, 2026: only the old-school batch copy prints); its line says so
    for line in open(os.path.join(ROOT, 'buylist.txt'), encoding='utf-8'):
        p = [x.strip() for x in line.split('|')]
        if len(p) < 6 or not re.match(r'\d{4}-', p[0]) or re.search(r'\b(got|bought|have|done|cut|set aside|left out)\b', p[5], re.I):
            continue
        if 'Dandân Deck' in p[1]:
            dandan = True
            continue  # listed from DANDAN
        if 'token' in p[5]:
            continue
        name = re.sub(r'\s*\(.*\)$', '', p[1]).strip()
        m = re.search(r'\s+x(\d+)\b', name)
        name = re.sub(r'\s+x\d+\b.*$', '', name).strip()
        fixed = re.search(r'\b([A-Z0-9]{2,5}) #(\w+)', p[2])
        want.append((name, int(m.group(1)) if m else 1, fixed and (fixed.group(1).lower(), fixed.group(2)),
                     bool(TREK_DECK.search(p[4]))))
    if dandan:
        want += [(n, c, ('sld', num), False) for n, c, num in DANDAN]

    # Fixed printings in one batch; the rest by name, then their printings one card at a time.
    lines, illegal = OrderedDict(), set()
    def add(card, n):
        for side in sides(card):
            key = (side, card['set'].upper(), card['collector_number'])
            lines[key] = lines.get(key, 0) + n
        if card['layout'] not in ('token', 'emblem', 'double_faced_token') and \
                card.get('legalities', {}).get('commander') != 'legal':
            illegal.add(card['name'])
    fixed = [w for w in want if w[2]]
    for i in range(0, len(fixed), 75):
        got = get('https://api.scryfall.com/cards/collection',
                  {'identifiers': [{'set': s, 'collector_number': n} for _, _, (s, n), _ in fixed[i:i + 75]]})
        if got['not_found']:
            raise SystemExit('Not on Scryfall: %s' % got['not_found'])
        found = {(c['set'], c['collector_number']): c for c in got['data']}
        for name, n, sn, _ in fixed[i:i + 75]:
            add(found[sn], n)
    loose = [w for w in want if not w[2]]
    cards = {}
    for i in range(0, len(loose), 75):
        got = get('https://api.scryfall.com/cards/collection',
                  {'identifiers': [{'name': w[0].split(' // ')[0]} for w in loose[i:i + 75]]})
        if got['not_found']:
            raise SystemExit('Not on Scryfall: %s' % got['not_found'])
        for c in got['data']:
            cards[c['name'].lower()] = c
            cards[c['name'].split(' // ')[0].lower()] = c
    # A name that is also a card's back face (Sign in Blood is Scheming Silvertongue's adventure, Dec 6, 2026) can come
    # back as that card: ask for those by exact name.
    for name, _, _, _ in loose:
        k = name.split(' // ')[0].lower()
        if k not in cards:
            cards[k] = get('https://api.scryfall.com/cards/named?exact=' + urllib.parse.quote(name.split(' // ')[0]))
    for name, n, _, trek in loose:
        add(pick(cards[name.split(' // ')[0].lower()], trek), n)
    out = sorted(art_picks.remap(lines).items(), key=lambda kv: -kv[1])  # stable: same count keeps buylist.txt order
    with open(os.path.join(ROOT, 'buylist-print.txt'), 'w', encoding='utf-8', newline='\n') as f:
        f.write(''.join(f'{n} {name} ({s}) {num}\n' for (name, s, num), n in out))
    print(len(out), 'lines,', sum(lines.values()), 'copies')
    if illegal:
        print('Not Commander-legal:', ', '.join(sorted(illegal)))


if __name__ == '__main__':
    main()
