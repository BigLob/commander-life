"""Builds precons/index.html: every released Commander precon we don't own, by set, newest set first, one per row, with Yes / Maybe / No.

Decks, commanders, colors and mana values: MTGJSON. Sealed price: TCGplayer market price (tcgcsv.com's daily copy).
How each plays: tools/carousel/precon_text.py, by hand; the build stops if a deck has none.
Owned decks are read from buying-guide.md's "Decks we own" table, so rerun this after buying one.
Collector's Editions and Commander Anthology reprints aren't listed apart from the original deck.
Run from the repo root:  python tools/carousel/precons.py      (PRECONS_CACHE=<folder> reuses the downloads)
"""
import datetime, html, json, os, re, tempfile, time, urllib.parse, urllib.request
from concurrent.futures import ThreadPoolExecutor
from make import HIDDEN
from precon_text import PLAY

HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.join(HERE, '..', '..')
CACHE = os.environ.get('PRECONS_CACHE') or tempfile.mkdtemp(prefix='precons-')
os.makedirs(CACHE, exist_ok=True)
MIN_PRICE = 50   # decks sealed for less aren't rows, only bullets at the top (the user's ask, Dec 28, 2026)
SKIP_SETS = {'CM2', 'CMA'}  # Commander Anthology I and II: reprints of whole decks
# MTGJSON set code: (name shown, TCGplayer group)
SETS = {
 'FDC': ('Foundations Commander', 23814), 'FRC': ('Reality Fracture', 24689), 'SLD': ('Secret Lair', 'Secret Lair Drop Series'),
 'TRC': ('Star Trek', 24770), 'MSC': ('Marvel Super Heroes', 24554), 'SOC': ('Secrets of Strixhaven', 24602),
 'TMC': ('Teenage Mutant Ninja Turtles', 24496), 'ECC': ('Lorwyn Eclipsed', 24464), 'EOC': ('Edge of Eternities', 24236),
 'FIC': ('Final Fantasy', 24220), 'TDC': ('Tarkir: Dragonstorm', 24234), 'DRC': ('Aetherdrift', 23929), 'DSC': ('Duskmourn', 23551),
 'BLC': ('Bloomburrow', 23448), 'M3C': ('Modern Horizons 3', 23445), 'OTC': ('Outlaws of Thunder Junction', 23440),
 'PIP': ('Fallout', 'Universes Beyond: Fallout'), 'MKC': ('Murders at Karlov Manor', 23363), 'LCC': ('Lost Caverns of Ixalan', 23316),
 'WHO': ('Doctor Who', 'Universes Beyond: Doctor Who'), 'WOC': ('Wilds of Eldraine', 23164), 'CMM': ('Commander Masters', 23020),
 'LTC': ('Tales of Middle-earth', 23071), 'MOC': ('March of the Machine', 22979), 'ONC': ('Phyrexia: All Will Be One', 17685),
 'SCD': ('Starter Commander Decks', 17662), 'BRC': ("The Brothers' War", 3159),
 '40K': ('Warhammer 40,000', 'Universes Beyond: Warhammer 40,000'), 'DMC': ('Dominaria United', 3140),
 'CLB': ("Battle for Baldur's Gate", 3047), 'NCC': ('Streets of New Capenna', 3031), 'NEC': ('Kamigawa: Neon Dynasty', 2967),
 'VOC': ('Innistrad: Crimson Vow', 2900), 'MIC': ('Innistrad: Midnight Hunt', 2893), 'AFC': ('Adventures in the Forgotten Realms', 2870),
 'C21': ('Commander 2021 (Strixhaven)', 2801), 'KHC': ('Kaldheim', 2766), 'CMR': ('Commander Legends', 2708),
 'ZNC': ('Zendikar Rising', 2716), 'C20': ('Commander 2020 (Ikoria)', 2634), 'C19': ('Commander 2019', 2481),
 'C18': ('Commander 2018', 2251), 'C17': ('Commander 2017', 2009), 'C16': ('Commander 2016', 1792), 'C15': ('Commander 2015', 1673),
 'C14': ('Commander 2014', 1476), 'C13': ('Commander 2013', 1164), 'CMD': ('Commander (2011)', 25)}

def get(url, name):
    p = os.path.join(CACHE, name)
    if not os.path.exists(p):
        for i in range(4):
            try:
                b = urllib.request.urlopen(urllib.request.Request(url, headers={'User-Agent': 'precon-page/1.0'}), timeout=60).read(); break
            except Exception:
                if i == 3: raise
                time.sleep(2 ** i)
        open(p, 'wb').write(b)
    return json.load(open(p, encoding='utf-8'))

norm = lambda s: re.sub(r'[^a-z0-9]+', '', s.lower())

def owned():
    """(names, MTGJSON files) of the decks in buying-guide.md's table, plus make.py's HIDDEN ones."""
    t = open(os.path.join(ROOT, 'buying-guide.md'), encoding='utf-8').read().split('## Decks we own')[1].split('\n## ')[0]
    names = {norm(r.split('|')[1]) for r in t.splitlines() if r.startswith('| ')} - {'deck'}
    return names, {h[5][1] for h in HIDDEN}

def sealed(code, groups):
    """[(normalized product name, product)] of a set's sealed products with a price."""
    g = SETS[code][1]
    gid = g if isinstance(g, int) else next(x['groupId'] for x in groups if x['name'] == g)
    price = {}
    for r in get(f'https://tcgcsv.com/tcgplayer/1/{gid}/prices', f'{gid}-prices.json')['results']:
        if r.get('marketPrice'): price.setdefault(r['productId'], r['marketPrice'])
    return [(norm(p['name']), p['productId'], p['url'], price[p['productId']])
            for p in get(f'https://tcgcsv.com/tcgplayer/1/{gid}/products', f'{gid}-products.json')['results']
            if p['productId'] in price and not any(e['name'] == 'Rarity' for e in p.get('extendedData', []))
            and re.search(r'deck|commander', p['name'], re.I)
            and not re.search(r'collector|\bkit\b|\bcase\b|display|set of|bundle|minimal packaging|game edition|premium edition|pack\b', p['name'], re.I)]

front = lambda c: c['name'].split(' // ')[0]
img = lambda c: (lambda i: f'https://cards.scryfall.io/normal/front/{i[0]}/{i[1]}/{i}.jpg')(c['identifiers']['scryfallId'])
colors = lambda *cs: ''.join(x for x in 'WUBRG' if any(x in c['colorIdentity'] for c in cs))
orlist = lambda L: L[0] if len(L) == 1 else ', '.join(L[:-1]) + ' or ' + L[-1]

def alternates(cmd, main):
    """(alternates, note): what else in the box can lead the whole deck, so a commander, or a legal pair, with all its colors.
    New cards first, then reprints. In the Doctor Who decks a Doctor is listed once with the companions that finish its colors."""
    full, mine = colors(*cmd), {c['name'] for c in cmd}
    pool = {c['name']: c for c in main if (c.get('leadershipSkills') or {}).get('commander') and c['name'] not in mine
            and c.get('legalities', {}).get('commander') == 'Legal'}
    pool = sorted(pool.values(), key=lambda c: bool(c.get('isReprint')))
    out = [{'n': [front(c)], 'i': [img(c)]} for c in pool if colors(c) == full]
    part = [c for c in pool if colors(c) != full]
    def pairs(a, b):
        ta, tb = a.get('text', ''), b.get('text', '')
        if re.search(r'^Partner with ' + re.escape(front(b)), ta, re.M): return True
        plain = lambda t: re.search(r'^Partner(?: \(|$)', t, re.M)
        return bool(plain(ta) and plain(tb))
    for i, a in enumerate(part):
        for b in part[i + 1:]:
            if pairs(a, b) and colors(a, b) == full: out.append({'n': [front(a), front(b)], 'i': [img(a), img(b)]})
    comp = [c for c in pool + cmd if "Doctor's companion" in c.get('text', '')]
    note = None
    for d in [c for c in pool + cmd if 'Time Lord' in c['type'] and 'Doctor' in c['subtypes']]:
        # Clara Oswald brings any one color
        fits = lambda c: colors(d, c) == full or ('choose a color' in c['text'] and len(colors(d)) == len(full) - 1)
        w = [front(c).split(',')[0] for c in comp if fits(c) and not (d in cmd and c in cmd)]
        if not w: continue
        if d in cmd: note = f'{front(d)} can also pair with {orlist(w)}.'
        else: out.append({'n': [front(d)], 'i': [img(d)], 'w': 'with ' + orlist(w)})
    return out, note

def main():
    today = datetime.date.today().isoformat()
    names, files = owned()
    L = [d for d in get('https://mtgjson.com/api/v5/DeckList.json', 'DeckList.json')['data']
         if d['type'] == 'Commander Deck' and 'Collector' not in d['fileName'] and d['code'] not in SKIP_SETS and d['releaseDate'] <= today]
    short = lambda n: re.sub(r' \(.*\)$', '', n)   # "Limit Break (FINAL FANTASY VII)"
    total = len(L)
    L = [d for d in L if norm(short(d['name'])) not in names and d['fileName'] not in files]
    lost = [d['fileName'] for d in L if d['fileName'] not in PLAY] + [d['code'] for d in L if d['code'] not in SETS]
    if lost: raise SystemExit('Add to precon_text.py (or SETS): ' + ', '.join(lost))
    with ThreadPoolExecutor(6) as ex:
        list(ex.map(lambda d: get(f"https://mtgjson.com/api/v5/decks/{d['fileName']}.json", d['fileName'] + '.json'), L))
    groups = get('https://tcgcsv.com/tcgplayer/1/groups', 'groups.json')['results']
    prod = {c: sealed(c, groups) for c in {d['code'] for d in L}}
    # Grouped by set, newest set first, and newest first inside a set (the user's ask, Dec 28, 2026); a set's date is its newest deck's
    new = {}
    for d in L: new[d['code']] = max(new.get(d['code'], ''), d['releaseDate'])
    L.sort(key=lambda d: d['name']); L.sort(key=lambda d: d['releaseDate'], reverse=True); L.sort(key=lambda d: (new[d['code']], d['code']), reverse=True)
    out = []
    for d in L:
        j = get(None, d['fileName'] + '.json')['data']
        cards = j['commander'] + j['mainBoard']
        spells = [c for c in cards if 'Land' not in c['types']]
        n = short(d['name'])
        hit = [p for p in prod[d['code']] if norm(n) in p[0]]
        if len(hit) > 1: print('several products, first used:', n, [h[0] for h in hit])
        alt, note = alternates(j['commander'], j['mainBoard'])
        r = {'n': n, 's': SETS[d['code']][0], 'd': d['releaseDate'],
             'c': colors(*j['commander']),
             'm': round(sum(c['manaValue'] * c['count'] for c in spells) / sum(c['count'] for c in spells), 2),
             'p': round(hit[0][3]) if hit else None, 'u': hit[0][2] if hit else None,
             'cmd': [front(c) for c in j['commander']],
             'i': [img(c) for c in j['commander']], 'y': PLAY[d['fileName']], 'a': alt}
        if note: r['w'] = note
        bad = sorted({c['name'] for c in cards if c.get('legalities', {}).get('commander') != 'Legal'})
        if bad: r['note'] = 'Not Commander-legal: ' + ', '.join(bad)   # always flagged (house rule)
        out.append(r)
    assert len({r['n'] for r in out}) == len(out), 'two decks share a name; answers are kept by name'
    low = [r for r in out if r['p'] is not None and r['p'] < MIN_PRICE]
    out = [r for r in out if r not in low]
    find = lambda n: 'https://scryfall.com/search?q=' + urllib.parse.quote(f'!"{n}"')
    word = dict(W='White', U='Blue', B='Black', R='Red', G='Green', C='Colorless')
    pips = lambda c: ''.join(f'<img src="https://svgs.scryfall.io/card-symbols/{x}.svg" alt="{word[x]}">' for x in c or 'C')
    li = ''.join(f'<li><b>{html.escape(r["n"])}</b> <span class="mc">{pips(r["c"])}</span> <a href="{r["u"]}" target="_blank" rel="noopener">${r["p"]}</a><br>{html.escape(r["s"])} · '
                 + ' + '.join(f'<a href="{find(n)}" target="_blank" rel="noopener">{html.escape(n)}</a>' for n in r['cmd'])
                 + (f' <i>(one card in the box is n{html.escape(r["note"][1:])})</i>' if 'note' in r else '') + '</li>' for r in low)
    print(len(low), 'under the price floor')
    t = open(os.path.join(HERE, 'precons-template.html'), encoding='utf-8').read()
    day = datetime.date.today()
    t = (t.replace('__N__', str(len(out))).replace('__LOW__', li).replace('__NLOW__', str(len(low))).replace('__MIN__', str(MIN_PRICE)).replace('__DATE__', f'{day:%b} {day.day}, {day.year}')
          .replace('/*ALL*/[]', json.dumps(out, ensure_ascii=False, separators=(',', ':')).replace('</', '<\\/')))
    os.makedirs(os.path.join(ROOT, 'precons'), exist_ok=True)
    open(os.path.join(ROOT, 'precons', 'index.html'), 'w', encoding='utf-8', newline='\n').write(t)
    print('no alternate:', [r['n'] for r in out if not r['a']])
    print(f'{len(out)} decks ({total - len(out) - len(low)} owned left out); no price:', [r['n'] for r in out if r['p'] is None],
          '; flagged:', [(r['n'], r['note']) for r in out if 'note' in r])

if __name__ == '__main__': main()
