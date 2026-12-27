"""Thanos, the Mad Titan built only from cards with a Marvel printing, plus two bonus tabs (the user's ask, Dec 27, 2026):
  Deck      100 cards, all printed in a Marvel set, in the card-type split of EDHREC's average Thanos deck, most played first within each type
  Out of set  the 25 most-played cards with no Marvel printing, in the same split (basics aside; mana artifacts have their own tab)
  Mana      the 15 most-played mana artifacts not already in the deck, Marvel or not
Shares are EDHREC's. Its page stops at 50 lands, so land slots it can't fill come from its Villains page for Thanos (labelled on the card).
(Archidekt was tried for those and rate-limited hard, Dec 27, 2026.)
The only Thanos page since Dec 27, 2026 (the user: too many carousels, consolidate, mythics first, yes and no buttons): the usual review format
(review-template.html), every tab sorted mythic, rare, uncommon, common, then most played, basics last. Rarity is the printing shown.
Writes thanos/thanos-the-mad-titan-marvel.html. Run from the repo root:  python tools/carousel/marvel_deck.py
MARVEL_CACHE=<file> keeps the Scryfall and Villains-page downloads between runs. Prices alone: reprice.py.
"""
import html, json, os, time, urllib.parse
import manacost
from boros_picks import get, prices, rec, cards, slug, EDH, ROOT, HERE, BASICS
CMD = 'Thanos, the Mad Titan'
SETS = {'msh': 'Marvel Super Heroes', 'msc': 'Marvel Super Heroes Commander', 'spm': "Marvel's Spider-Man", 'spe': "Marvel's Spider-Man Eternal", 'mar': 'Marvel Universe'}
OUTSIDE, MANA = 25, 15
TYPES = ['Creature', 'Instant', 'Sorcery', 'Artifact', 'Enchantment', 'Planeswalker', 'Battle', 'Land']
kind = lambda c: 'Land' if 'Land' in c['type_line'].split(' // ')[0] else next(t for t in TYPES if t in c['type_line'].split(' // ')[0])

def marvel():
    url = 'https://api.scryfall.com/cards/search?unique=prints&q=' + urllib.parse.quote('(' + ' or '.join('e:' + s for s in SETS) + ') game:paper'); out = []
    while url: d = get(url); out += d['data']; url = d.get('next_page'); time.sleep(0.6)
    return out

def villains():
    """Lands on EDHREC's Villains page for the commander (the theme this deck lands on), which reaches further down than the main page."""
    j = get(f'{EDH}/commanders/{slug(CMD)}/villains.json')['container']['json_dict']
    return {'decks': j['card']['num_decks'], 'n': {v['name']: v['num_decks'] for l in j['cardlists'] if l['tag'] in ('lands', 'utilitylands') for v in l['cardviews']}}

def plain(c):
    """House rule for art: a normal-bordered printing first, then the main set, then the lowest number."""
    fancy = c.get('promo') or c['border_color'] != 'black' or c.get('full_art') or set(c.get('frame_effects') or []) & {'showcase', 'extendedart', 'inverted'}
    return (bool(fancy), list(SETS).index(c['set']), int(''.join(x for x in c['collector_number'] if x.isdigit()) or 0))

def split(total, by):
    """Largest-remainder split of total slots across the types in by."""
    s = sum(by.values()); raw = {t: total * v / s for t, v in by.items()}; out = {t: int(v) for t, v in raw.items()}
    for t in sorted(raw, key=lambda t: out[t] - raw[t])[:total - sum(out.values())]: out[t] += 1
    return out

cache = os.environ.get('MARVEL_CACHE')
if cache and os.path.exists(cache): D = json.load(open(cache, encoding='utf-8'))
else:
    D = {'cards': marvel(), 'vill': villains()}
    if cache: json.dump(D, open(cache, 'w', encoding='utf-8'))
M = {}
for c in sorted(D['cards'], key=plain, reverse=True): M[c['name']] = M[c['name'].split(' // ')[0]] = c
A = D['vill']; s = slug(CMD)
page = get(f'{EDH}/commanders/{s}.json')['container']['json_dict']; decks = page['card']['num_decks']; avg = get(f'{EDH}/average-decks/{s}.json')
P = {}; rocks = set()
for l in page['cardlists']:
    for v in l['cardviews']:
        P.setdefault(v['name'], (v['num_decks'] / v['potential_decks'], v['synergy']))
        if l['tag'] == 'manaartifacts': rocks.add(v['name'])
ranked = sorted((n for n in P if n not in BASICS), key=lambda n: -P[n][0])
C = cards(ranked); C.update({n: M[n] for n in ranked if n in M})
legal = lambda c: c['legalities']['commander'] == 'legal'
ranked = [n for n in ranked if legal(C[n])]
# the deck: EDHREC's own type counts for Thanos (99 cards), its basics as they are
want = {t: avg.get(t.lower(), 0) for t in TYPES}; basics = [(n, q) for n, q in avg['deck']['cards']['Land'] if n in BASICS]
want['Land'] -= sum(q for _, q in basics)
assert sum(want.values()) + sum(q for _, q in basics) == 99, want
mine = [n for n in ranked if n in M and n != CMD]; deck = {}; spare = 0; fill = []
for t in TYPES:
    got = [n for n in mine if kind(C[n]) == t][:want[t]]; deck[t] = got; gap = want[t] - len(got)
    if t == 'Land' and gap:
        fill = [n for n in sorted(A['n'], key=lambda n: (-A['n'][n], n)) if n in M and kind(M[n]) == 'Land' and n not in P and n not in BASICS and legal(M[n])][:gap]
        assert len(fill) == gap; got += fill; gap = 0
    spare += gap
    if gap: print('no Marvel card for', gap, t)
picked = {n for v in deck.values() for n in v}
extra = [n for n in mine if n not in picked and kind(C[n]) != 'Land'][:spare]  # no Marvel planeswalker exists: its slot goes to the most played card left
for n in extra: deck[kind(C[n])].append(n); picked.add(n)
share = split(OUTSIDE, {t: want[t] for t in TYPES if want[t]})
outside = {t: [n for n in ranked if n not in M and n not in rocks and kind(C[n]) == t][:k] for t, k in share.items()}
mana = [n for n in ranked if n in rocks and n not in picked][:MANA]
assert sum(map(len, outside.values())) == OUTSIDE and len(mana) == MANA
for n in fill: C[n] = M[n]
for n in (CMD, *BASICS[:5]): C[n] = M[n]
prices([CMD, *picked, *mana, *(n for v in outside.values() for n in v)])
B = json.load(open(os.path.join(ROOT, 'brackets', 'lists.json'), encoding='utf-8')); GC = {n for v in B['gameChangers'].values() for n in v}
ALL = []
RARITY = {'mythic': 'Mythic', 'special': 'Mythic', 'bonus': 'Mythic', 'rare': 'Rare', 'uncommon': 'Uncommon', 'common': 'Common'}
def add(n, g, k, q=1):
    c = C[n]; r = rec(n, c, q, [k]); r['g'] = g; r['rar'] = 'Basic lands' if n in BASICS else RARITY[c['rarity']]
    if n in M: r['k'].append(SETS[c['set']])
    if n in P: r['e'] = [round(P[n][0], 3), round(P[n][1], 3)]
    if n in fill: r['a'] = round(A['n'][n] / A['decks'], 3)
    if n in GC: r['gc'] = 1; r['k'].append('Game Changer')
    ALL.append(r)
add(CMD, 'deck', 'Commander')
for t in TYPES:
    for n in sorted(deck[t], key=lambda n: -P[n][0] if n in P else 1 - A['n'][n] / A['decks']): add(n, 'deck', t)
for n, q in basics: add(n, 'deck', 'Land', q)
for t in TYPES:
    for n in outside.get(t, []): add(n, 'out', t)
for n in mana: add(n, 'mana', 'Mana artifact')
size = sum(r['q'] for r in ALL if r['g'] == 'deck'); assert size == 100, size
total = sum((r['p'] or 0) * r['q'] for r in ALL if r['g'] == 'deck')
names = {g: {r['n'].split(' // ')[0] for r in ALL if r['g'] == g} for g in ('deck', 'out', 'mana')}; every = set().union(*names.values())
combos = [(c['a'], c['b'], c['r']) for c in B['twoCardCombos'] if {c['a'].split(' // ')[0], c['b'].split(' // ')[0]} <= every]
gcs = {g: sorted(names[g] & GC) for g in names}
esc = html.escape; count = lambda d: ', '.join(f'{len(v)} {t.lower()}{"s" if len(v) != 1 and t != "Sorcery" else ""}'.replace('sorcery', 'sorceries' if len(v) != 1 else 'sorcery') for t, v in d.items() if v)
today = time.strftime('%b %d %Y').replace(' 0', ' '); edh = f'https://edhrec.com/commanders/{s}'
srcs = (f'<p><b>Deck:</b> the most-played cards on EDHREC\'s <a href="{edh}" target="_blank" rel="noopener">Thanos page</a> ({decks:,} decks, pulled {today}) that have a printing in {", ".join(esc(x) for x in SETS.values())}. '
        f'Card types follow EDHREC\'s <a href="https://edhrec.com/average-decks/{s}" target="_blank" rel="noopener">average Thanos deck</a>: {count(deck)}, plus its {sum(q for _, q in basics)} basics and Thanos. '
        + (f'Marvel has no planeswalker, so that slot went to the next most-played card, {esc(", ".join(extra))}. ' if extra else '')
        + (f'EDHREC lists only its top lands, so the last {len(fill)} come from its <a href="{edh}/villains" target="_blank" rel="noopener">Villains page</a> for Thanos ({A["decks"]} decks), marked on the card.' if fill else '') + '</p>'
        f'<p><b>Out of set:</b> the {OUTSIDE} most-played cards with no Marvel printing, in the same proportions with basics left out: {count(outside)}. Mana artifacts are in their own tab.</p>'
        f'<p><b>Mana:</b> the {MANA} most-played mana artifacts not already in the deck, Marvel or not.</p>'
        f'<p><b>Bracket check</b> ({B["snapshot"]} lists): Game Changers in the deck: {esc(", ".join(gcs["deck"]) or "none")}; in the bonus tabs: {esc(", ".join(gcs["out"] + gcs["mana"]) or "none")}. Bracket 3 allows 3. '
        + ('Two-card combos: ' + '; '.join(esc(f'{a} + {b}') for a, b, _ in combos) + '.' if combos else 'No two-card combos in the deck or with the bonus cards.') + '</p>'
        '<p><b>Prices</b> are the cheapest paper printing on Scryfall.</p>')
GROUPS = {'deck': 'Deck', 'out': 'Out of set', 'mana': 'Mana'}; ORDER = ['Mythic', 'Rare', 'Uncommon', 'Common', 'Basic lands']
pct = lambda v: f'{v * 100:.0f}%' if v >= .01 else '<1%'
played = lambda r: r['e'][0] if 'e' in r else r.get('a', 0)
ALL.sort(key=lambda r: (r['n'] != CMD, ORDER.index(r['rar']), list(GROUPS).index(r['g']), -played(r)))
for r in ALL:
    r['y'] = ' · '.join(filter(None, [r['k'][0], '' if r['g'] == 'deck' else GROUPS[r['g']] if r['g'] == 'out' else 'Bonus', f"{r['q']} copies" if r['q'] > 1 else '']))
    r['o'] = (f'{decks:,} decks' if r['n'] == CMD else f"in {pct(r['a'])} of {A['decks']} Villains decks" if 'a' in r else f"in {pct(r['e'][0])} of Thanos decks" if 'e' in r else '').replace('<', '&lt;')
    r['u'] = 'https://scryfall.com/search?q=' + urllib.parse.quote(f'!"{r["n"]}"')
    if r.get('gc'): r['note'] = ' · '.join(filter(None, [r.get('note'), 'Game Changer']))
    r['k'] = [GROUPS[r['g']]] + r['k']
t = open(os.path.join(HERE, 'review-template.html'), encoding='utf-8').read()
def sub(a, b):
    global t
    assert t.count(a) == 1, (t.count(a), a); t = t.replace(a, b)
js = lambda v: json.dumps(v, ensure_ascii=False, separators=(',', ':'))
sub("/*SLUG*/''", js(f'{s}-review')); sub("/*BACK*/''", js('../links.html')); sub('/*JOBS*/[]', js([[v, v] for v in GROUPS.values()])); sub('/*ALL*/[]', js(manacost.fill(ALL)))
sub("tab='all'", "tab='j0'")  # opens on the deck
sub("const h=c.k[0]!=last?`<p class=\"grp\">${E(c.k[0])}</p>`:'';last=c.k[0];", "const h=c.rar!=last?`<p class=\"grp\">${c.rar} · ${count(L.filter(x=>x.rar==c.rar))}</p>`:'';last=c.rar;")
sub('  <h1>__TITLE__</h1>\n', '  <h1>__TITLE__</h1>\n  <p class="sub" id="sum"></p>\n')
# Totals are added up on the page, so reprice.py only has to change the cards
sub("function tabs(){", "const cost=L=>'$'+Math.round(L.reduce((a,c)=>a+(c.p||0)*c.q,0)).toLocaleString('en-US'),count=L=>L.reduce((a,c)=>a+c.q,0);\nfunction tabs(){const Y=ALL.filter(c=>ans(c.n)=='y');$('sum').textContent='Deck '+cost(ALL.filter(c=>c.g=='deck'))+' · Yes so far: '+count(Y)+' cards, '+cost(Y);\n ")
sub('  <div id="stage"></div>\n', '  <div id="stage"></div>\n  <details class="why" style="margin-top:20px"><summary>Sources and how cards were chosen</summary>' + srcs + '</details>\n')
sub('${ALL.filter(t[3]).length}', '${count(ALL.filter(t[3]))}')  # copies, so the deck reads 100
t = t.replace('__TITLE__', 'Thanos: Marvel deck and bonus cards')
open(os.path.join(ROOT, 'thanos', f'{s}-marvel.html'), 'w', encoding='utf-8', newline='\n').write(t)
print(f'${total:.0f}', 'no price:', [r['n'] for r in ALL if r['p'] is None], '\nGC', gcs, '\ncombos', combos)
for r in ALL: print(r['rar'], r['g'], r['k'][1], r['q'], r['n'], r['s'], r['p'], r.get('e') or r.get('a'), r.get('note', ''))
