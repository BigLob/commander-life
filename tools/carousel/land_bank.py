#!/usr/bin/env python3
"""lands/bank.json: the land bank's card pool (the user's ask, Dec 1, 2026).

The land bank is one shared set of nonbasic lands per color group, proxied once and borrowed by any deck in those
colors, instead of land picks per deck. lands/bank.html shows each group's lands one at a time to swipe (yes, maybe,
no); the answers live on the shared table (tables/t7q2xm4k-landbank/<group>/<card>), and buylist.html lists the yeses
and maybes under "Land bank: <group>".

Groups: each land goes in exactly one, by the colors it helps with (its color identity, or for a fetch the basic types
it finds): a color pair, a single color, three or more colors, any color (Command Tower, Exotic Orchard...) or
colorless utility. Only groups that fit one of our decks are kept (Sisko is five colors, so that's all of them).
Within a group, lands come most played first (Scryfall's EDHREC rank), cut to TOP[kind]; any land the user said yes or
maybe to in the old per-deck land picks (Approve theme picks, l: keys) stays in even past the cut, marked.

Rules: Commander-legal only, and never shock lands or lands that always enter tapped (the Nov 22, 2026 rule; the
test is theme_picks.py's slow_land(), copied below so this script doesn't load that one's setup).

    python3 tools/carousel/land_bank.py            (LANDS_CACHE=<file> reuses lands.py's Scryfall download)
"""
import collections, datetime, glob, json, os, re, sys, urllib.parse, urllib.request
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import lands as L

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..')
THEME_DB = 'https://commander-life-39708-default-rtdb.firebaseio.com/tables/t7q2xm4k-theme.json'
# Kinds the user cut from the bank (Dec 2, 2026): fetch lands (Fabled Passage too), fast lands, pathways, filter, battle
# and pain lands. Dropped after the TOP cut, so nothing moves up to take their place.
CUT_JOBS = {'Fetch land', 'Budget fetch', 'Fast land', 'Pathway', 'Filter land', 'Battle land', 'Pain land'}
TOP = {'pair': 12, 'mono': 8, 'multi': 8, 'any': 12, 'none': 16}
PAIRS = {'WU': 'Azorius', 'UB': 'Dimir', 'BR': 'Rakdos', 'RG': 'Gruul', 'WG': 'Selesnya',
         'WB': 'Orzhov', 'UR': 'Izzet', 'BG': 'Golgari', 'WR': 'Boros', 'UG': 'Simic'}
COLOR = dict(zip('WUBRG', ['White', 'Blue', 'Black', 'Red', 'Green']))
# Decks that aren't precons in decks.json but get played: (name, commander)
EXTRA = [('Xenagos group hug', 'Xenagos, God of Revels'), ('Sisko', 'Captain Benjamin Sisko'),
         ('SA', 'Chatterfang, Squirrel General')]

def slow_land(c):
    """Shock lands and lands that always enter tapped (same test as theme_picks.py's slow_land)."""
    t = (c.get('oracle_text') or (c.get('card_faces') or [{}])[0].get('oracle_text', '')).replace('enters the battlefield', 'enters')
    if re.search(r"you may pay 2 life\. If you don.t, (?:it|this land) enters tapped", t): return True
    if re.search(r'sacrifice this land: search[^.]*onto the battlefield tapped', t, re.I) and 'untap' not in t: return True
    # Brokers Hideout and its cycle: sacrificed as it enters to fetch a basic tapped, so they play like a tapped land.
    if re.search(r'When this land enters, sacrifice it[^.]*\.[^.]*onto the battlefield tapped', t) and 'untap' not in t: return True
    return any(re.search(r'\benters tapped\b', x) and not re.search(r'\bunless\b|\bif\b|^\s*(?:If|As)\b', x)
               for x in re.split(r'(?<=\.)\s+|\n', t))

def order(s): return ''.join(x for x in 'WUBRG' if x in s)
def pair_key(s):
    for k in PAIRS:
        if set(k) == set(s): return k

def group_of(c):
    """(key, kind) of the one group a land goes in."""
    have = set(c['color_identity'])
    if L.cat(c) in ('Fetch lands', 'Budget fetches'):
        have |= {k for k, v in zip('WUBRG', L.BASICS) if re.search(r'\b' + v + r'\b', L.text(c))}
    pm = set(c.get('produced_mana', [])) - {'C'}
    if not have:
        lo = L.text(c).lower()
        if len(pm) >= 2 or 'any color' in lo or 'any type' in lo or re.search(r'search your library for a basic land', lo):
            return 'ANY', 'any'
        # Urborg and Yavimaya have no color identity but make one color: they belong with that color's decks.
        if len(pm) == 1: return order(pm), 'mono'
        return 'C', 'none'
    if len(have) == 1: return order(have), 'mono'
    if len(have) == 2: return pair_key(have), 'pair'
    return 'MULTI', 'multi'

def name_of(key, kind):
    if kind == 'pair': return f"{PAIRS[key]} ({COLOR[key[0]].lower()}-{COLOR[key[1]].lower()})"
    if kind == 'mono': return COLOR[key]
    return {'MULTI': 'Three or more colors', 'ANY': 'Any color', 'C': 'Colorless utility'}[key]

def ours():
    """name -> [deck name] for every nonbasic land in our precons. Like lands.py's ours(), but it skips decks/ pages
    that aren't deck carousels (angles.html, tokens.html) and reads them as UTF-8 (Windows' default codec chokes)."""
    out = collections.defaultdict(list)
    for f in sorted(glob.glob(os.path.join(ROOT, 'decks', '*.html'))):
        s = open(f, encoding='utf-8').read()
        cfg, data = re.search(r'const CFG=(\{.*?\});', s), re.search(r'const ALL=(\[.*?\]);\n', s)
        if not cfg or not data: continue
        for c in json.loads(data.group(1)):
            if 'Land' in c['t'] and 'Basic' not in c['t']: out[c['n']].append(json.loads(cfg.group(1))['deck'])
    return out

def label(c):
    """lands.py's category as a one-land label: 'Fetch lands' -> 'Fetch land'; the two utility bins -> 'Utility land'
    (lands.py files colored utility lands it can't place under 'Colorless utility')."""
    g = L.cat(c)
    if g in ('Colorless utility', 'Mono-color utility'): return 'Utility land'
    for a, b in (('Tribal lands', 'Typal land'), ('Sagas & town lands', 'Saga or town land'), ('Tri-lands & triomes', 'Tri-land'),
                 ('Other untapped duals', 'Untapped dual')):
        if g == a: return b
    return re.sub(r'\b(land|dual|Pathway|Snarl|Gate|maker)s\b', r'\1', g).replace('fetches', 'fetch')

def dec(k): return re.sub(r'%([0-9A-F]{2})', lambda m: chr(int(m.group(1), 16)), k)

def main():
    cache = os.environ.get('LANDS_CACHE')
    if cache and os.path.exists(cache):
        cards, prints = json.load(open(cache))
    else:
        cards, prints = L.search(L.Q, '&order=edhrec'), L.search(L.Q, '&unique=prints')
        if cache: json.dump([cards, prints], open(cache, 'w'))
    cheap = {}
    for p in prints:
        oid = p.get('oracle_id') or p['card_faces'][0]['oracle_id']
        v = p['prices'].get('usd') or p['prices'].get('usd_foil')
        if v and (oid not in cheap or float(v) < cheap[oid]): cheap[oid] = float(v)

    # Our decks' color identities, from their commanders on Scryfall.
    dj = json.load(open(os.path.join(ROOT, 'decks', 'decks.json')))
    decks = [(v['name'], v['cmd']) for v in dj.values() if v['name'] != 'SA'] + EXTRA
    # One /cards/collection call for every commander (one call per name ran into Scryfall's 429s).
    req = urllib.request.Request('https://api.scryfall.com/cards/collection', method='POST', headers={**L.UA, 'Content-Type': 'application/json'},
                                 data=json.dumps({'identifiers': [{'name': cmd} for _, cmd in decks]}).encode())
    got = {c['name']: set(c['color_identity']) for c in json.loads(urllib.request.urlopen(req, timeout=60).read())['data']}
    ident = {name: got[next(k for k in got if k == cmd or k.startswith(cmd + ' //'))] for name, cmd in decks}
    fits = lambda key, kind: [n for n, s in ident.items()
                              if (kind in ('any', 'none') and len(s) >= (2 if kind == 'any' else 0))
                              or (kind == 'multi' and len(s) >= 3) or (kind in ('pair', 'mono') and set(key) <= s)]

    # The old per-deck land answers (yes and maybe), and what's already in our boxes or on buylist.txt.
    try: remote = json.load(urllib.request.urlopen(THEME_DB, timeout=30)) or {}
    except Exception as e: print('no theme table:', e); remote = {}
    index = {d['slug']: d['name'] for d in json.load(open(next(p for p in (os.path.join(ROOT, 'theme', 'index.json'), os.path.join(ROOT, 'archive', 'theme', 'index.json')) if os.path.exists(p))))}
    prev = collections.defaultdict(list)
    for slug, node in remote.items():
        for k, v in ((node or {}).get('d') or {}).items():
            k = dec(k)
            if k.startswith('l:') and v in ('y', 'm'): prev[k[2:]].append((index.get(slug, slug), v))
    mine = ours()
    onlist = collections.defaultdict(list)
    for line in open(os.path.join(ROOT, 'buylist.txt'), encoding='utf-8'):
        p = [x.strip() for x in line.split('|')]
        # our decks only (SA and the like), not the cube lists or the sell list: those are other boxes
        if len(p) >= 6 and re.match(r'\d{4}-', p[0]) and '(land' in p[5] and any(p[4].startswith(n.split(' (')[0]) for n in ident):
            onlist[re.sub(r'\s*\(.*$', '', p[1])].append(p[4])

    groups = {}
    for c in cards:
        if c['legalities']['commander'] != 'legal' or slow_land(c): continue
        key, kind = group_of(c)
        g = groups.setdefault(key, {'key': key, 'kind': kind, 'name': name_of(key, kind), 'decks': fits(key, kind), 'cards': []})
        faces = c.get('card_faces') or []
        iu = c.get('image_uris') or faces[0]['image_uris']
        oid = c.get('oracle_id') or faces[0]['oracle_id']
        g['cards'].append({'n': c['name'], 'img': iu['normal'], 'url': c['scryfall_uri'].split('?')[0],
                           'usd': cheap.get(oid), 'job': label(c), 'r': c.get('edhrec_rank'),
                           'gc': bool(c.get('game_changer')), 'prev': [f"{d}{' (maybe)' if v == 'm' else ''}" for d, v in prev.get(c['name'], [])],
                           'own': mine.get(c['name'], []), 'buy': onlist.get(c['name'], [])})
    kinds = ['pair', 'mono', 'multi', 'any', 'none']
    out = []
    for g in sorted(groups.values(), key=lambda g: (kinds.index(g['kind']), list(PAIRS).index(g['key']) if g['kind'] == 'pair' else 'WUBRG'.find(g['key']))):
        if not g['decks']: continue
        g['cards'] = [x for i, x in enumerate(g['cards']) if i < TOP[g['kind']] or x['prev']]
        g['cards'] = [x for x in g['cards'] if x['job'] not in CUT_JOBS]
        out.append(g)
    json.dump({'date': datetime.date.today().isoformat(), 'groups': out},
              open(os.path.join(ROOT, 'lands', 'bank.json'), 'w', encoding='utf-8'), ensure_ascii=False, separators=(',', ':'))
    for g in out: print(f"{g['name']}: {len(g['cards'])} lands, fits {len(g['decks'])} decks")
    print(sum(len(g['cards']) for g in out), 'lands in', len(out), 'groups')

if __name__ == '__main__':
    main()
