"""Land and ramp plans to review for the two five-color decks, Sisko and Thanos (the user's ask, Dec 28, 2026).

Sisko: its own page, sisko/mana.html (review-template.html). Thanos: tabs "Land plan" and "Ramp plan" patched into the one Thanos
page (the user wants a single Thanos page); a card already on that page keeps its answer. Rerun this after marvel_deck.py and
thanos_more.py. The 37s were picked with tools/carousel/mana_sim.py. Lists and why lines are by hand; prices, legality, Game
Changers and EDHREC shares are read on each run.
Run from the repo root:  python tools/carousel/mana_review.py
"""
import json, os, re, urllib.parse
import manacost
from boros_picks import get, prices, rec, cards, slug, EDH, ROOT, BASICS
HERE = os.path.dirname(os.path.abspath(__file__))

DUALS = [('Tundra', 'W U'), ('Underground Sea', 'U B'), ('Badlands', 'B R'), ('Taiga', 'R G'), ('Savannah', 'G W'),
         ('Scrubland', 'W B'), ('Volcanic Island', 'U R'), ('Bayou', 'B G'), ('Plateau', 'R W'), ('Tropical Island', 'G U')]
FETCH = [('Windswept Heath', 'Forest or Plains'), ('Flooded Strand', 'Plains or Island'), ('Polluted Delta', 'Island or Swamp'),
         ('Bloodstained Mire', 'Swamp or Mountain'), ('Wooded Foothills', 'Mountain or Forest'), ('Marsh Flats', 'Plains or Swamp'),
         ('Scalding Tarn', 'Island or Mountain'), ('Verdant Catacombs', 'Swamp or Forest'), ('Arid Mesa', 'Mountain or Plains'),
         ('Misty Rainforest', 'Forest or Island')]
dual = [(n, f'Two colors ({c}), always untapped, and most of the fetches can find it.') for n, c in DUALS]
fetch = [(n, f'Finds any {t} dual, so with all ten duals in the deck it gets any of the five colors. 1 life.') for n, t in FETCH]
ANY = [('Command Tower', 'Any color, no drawback.'), ('City of Brass', 'Any color. 1 damage each time you tap it.'),
       ('Mana Confluence', 'Any color. 1 life each time you tap it.'), ('Exotic Orchard', "Any color your opponents' lands make."),
       ('Reflecting Pool', 'Copies the colors of your other lands. Weak alone, any color with a couple of duals out.'),
       ('Starting Town', 'Untapped on turns 1 to 3. Any color for 1 life, or a free colorless.')]
# group -> (name, why); "plan" groups add up to the 37 lands
SISKO = {
 'Fetch lands': fetch, 'Dual lands': dual,
 'Any color': ANY + [('Forbidden Orchard', 'Any color, no life. Hands an opponent a 1/1 Spirit each time.')],
 'Officer lands': [(n, f'Already in the deck. From turn 3 it enters untapped, and with Sisko out its "choose one" makes an Officer. Taps for {c}.') for n, c in
    [('Federation Outpost', 'W'), ("Ni'Var Science Academy", 'U'), ('The Unicomplex', 'B'), ("Quark's Bar", 'R'), ('Q Continuum', 'G')]],
 'Bond land': [('Bountiful Promenade', 'Untapped G or W: Sisko on turn 2, ramp on turn 1.')],
 'Basics': [(n, 'One copy, for a fetch to find. The other copies come out.') for n in ('Plains', 'Island', 'Swamp', 'Forest')],
 'Ramp': [
  ("Nature's Lore", 'Finds any Forest dual, untapped: two mana back on the same turn.'),
  ('Three Visits', "A second Nature's Lore."),
  ('Farseek', 'Finds any of the ten duals, tapped.'),
  ('Arcane Signet', 'Any color for 2 mana. You already printed one; it sits out of the deck now.'),
  ('Cryptolith Rite', 'Every Officer token taps for any color.'),
  ('Enduring Vitality', 'Every Officer token taps for any color, on a 3/3 body that comes back.'),
  ('Stable Wormhole', 'Each attack makes a land that taps for any color. Triggers Felidar Retreat.'),
  ('Faeburrow Elder', 'Taps for one mana of each color you have out. Bigger with each color.')],
 'Ramp options': [
  ('Skyshroud Claim', 'Two Forest duals at once, both untapped.'),
  ('Dryad of the Ilysian Grove', 'Your lands tap for every color, plus an extra land each turn.'),
  ('Fellwar Stone', "Opponents' colors for 2 mana. You already printed one."),
  ('Ignoble Hierarch', 'Turn-1 mana: B, R or G.'),
  ("Jeska's Will", 'A dilemma: a burst of red mana or three cards, both with Sisko out.'),
  ('Smothering Tithe', 'A Treasure for most cards opponents draw.')],
 'Land options': [
  ('Boseiju, Who Endures', 'Green land that can also destroy an artifact, enchantment or nonbasic land. Best swap for the Forest.'),
  ('Undergrowth Stadium', 'Untapped B or G. Swap for the Swamp if you want fewer basics.'),
  ('Rejuvenating Springs', 'Untapped G or U. Swap for the Island.'),
  ('Spire Garden', 'Untapped R or G.')],
}
OUT = [('Haunted Ridge', 'tapped on turns 1 and 2'), ('Shipwreck Marsh', 'tapped on turns 1 and 2'), ('Overgrown Farmland', 'tapped on turns 1 and 2'),
       ('Eclipsed Steppe', 'tapped unless you have two basics, and the plan has only 4'), ('Turbulent Shore', 'tapped until opponents have eight lands'),
       ('Seething Landscape', 'finds a tapped basic'), ('Twisted Landscape', 'finds a tapped basic'),
       ('Shattered Landscape', 'finds a tapped basic'), ('Deceptive Landscape', 'finds a tapped basic'), ('Hall of Echoes', 'colorless only')]
SISKO['Comes out'] = [(n, f'In the deck now: {w}. <b>Yes = cut it.</b>') for n, w in OUT]

THANOS = {
 'Land plan': {
  'Fetch lands': fetch, 'Dual lands': dual, 'Any color': ANY,
  'Any color, with Villains or legends': [
   ('Plaza of Heroes', 'Any color for a legendary spell, Thanos included, or a free colorless.'),
   ('Secluded Courtyard', 'Name Villain: any color for your Villains, or a free colorless.'),
   ('Unclaimed Territory', 'Name Villain: any color for your Villains, or a free colorless.')],
  'Pain lands (they make colorless)': [
   ('Caves of Koilos', "W or B for Thanos, or the colorless his power-up needs."),
   ('Battlefield Forge', 'R or W for Thanos, or the colorless his power-up needs.'),
   ('Sulfurous Springs', 'B or R for Thanos, or the colorless his power-up needs.'),
   ('Llanowar Wastes', 'B or G, or the colorless his power-up needs.'),
   ('Yavimaya Coast', 'G or U, or the colorless his power-up needs.')],
  'Basics': [(n, "One copy, so Cultivate and Kodama's Reach have something to find.") for n in ('Island', 'Swamp', 'Forest')]},
 'Ramp plan': {
  'Ramp': [
   ('Sol Ring', 'Two colorless: covers the power-up.'), ('Birds of Paradise', 'Any color from turn 1.'),
   ('Delighted Halfling', 'Any color for a legend, and it can not be countered; or a colorless for the power-up.'),
   ('Bloom Tender', 'With Thanos out, taps for R, W, B and G together.'),
   ("Nature's Lore", 'Finds any Forest dual, untapped.'), ('Farseek', 'Finds any of the ten duals, tapped.'),
   ('Arcane Signet', 'Any color for 2 mana.'),
   ('Talisman of Hierarchy', 'W or B, or a colorless for the power-up.'), ('Talisman of Conviction', 'R or W, or a colorless for the power-up.'),
   ('Talisman of Indulgence', 'B or R, or a colorless for the power-up.'),
   ('Chromatic Lantern', 'Every land taps for any color.'), ('Relic of Legends', 'Any color, and your legends tap for mana too.')],
  'Ramp options': [
   ('Skyshroud Claim', 'Two Forest duals at once, both untapped.'), ('Faeburrow Elder', 'Taps for one mana of each color you have out.'),
   ('Fellwar Stone', "Opponents' colors for 2 mana."), ('Mind Stone', 'A colorless for the power-up; cash it in for a card later.'),
   ('Timeless Lotus', 'All five colors at once, for 5 mana, entering tapped.'), ('Cultivate', 'Two basics; the plan has only three.')]},
}
size = lambda groups, names: sum(len(groups[g]) for g in names)
assert size(SISKO, ['Fetch lands', 'Dual lands', 'Any color', 'Officer lands', 'Bond land', 'Basics']) == 37
assert sum(map(len, THANOS['Land plan'].values())) == 37

js = lambda v: json.dumps(v, ensure_ascii=False, separators=(',', ':'))
B = json.load(open(os.path.join(ROOT, 'brackets', 'lists.json'), encoding='utf-8'))
GC = {x for v in B['gameChangers'].values() for x in v}

def shares(cmd):
    d = get(f'{EDH}/commanders/{slug(cmd)}.json')['container']['json_dict']
    return {v['name']: v['num_decks'] / v['potential_decks'] for l in d['cardlists'] for v in l['cardviews'] if v.get('potential_decks')}

def record(n, c, k, why, sh, who):
    r = rec(n, c, 1, k); r['y'] = why
    if n in BASICS: r['p'] = None
    r['o'] = f'in {sh[n] * 100:.0f}% of {who} decks' if n in sh else f"not on EDHREC's {who} page"
    r['u'] = 'https://scryfall.com/search?q=' + urllib.parse.quote(f'!"{n}"')
    if n in GC: r['gc'] = 1; r['note'] = ' · '.join(filter(None, [r.get('note'), 'Game Changer']))
    return r

def combos(new, have):
    for c in B['twoCardCombos']:
        p = {c['a'].split(' // ')[0], c['b'].split(' // ')[0]}
        if p <= new | have and p & new: print('  two-card combo:', p)

def sub(t, a, b):
    assert t.count(a) == 1, (t.count(a), a)
    return t.replace(a, b)

def sisko():
    names = [n for l in SISKO.values() for n, _ in l]; assert len(names) == len(set(names))
    deck = open(os.path.join(ROOT, 'sisko', 'deck.md'), encoding='utf-8').read()
    indeck = {re.sub(r' [{(].*', '', l[2:]).strip() for l in deck.split('\n') if l.startswith('- ')}
    assert not [n for g in ('Ramp', 'Ramp options', 'Land options') for n, _ in SISKO[g] if n in indeck], 'already in the deck'
    assert all(n in indeck for n, _ in SISKO['Comes out'] + SISKO['Officer lands'])
    C = cards(names); prices(names); sh = shares('Captain Benjamin Sisko')
    ALL = manacost.fill([record(n, C[n], [g], w, sh, 'Sisko') for g, l in SISKO.items() for n, w in l])
    combos(set(names), indeck | {'Captain Benjamin Sisko'})
    jobs = [['Fetches', 'Fetch lands'], ['Duals', 'Dual lands'], ['Any color', 'Any color'], ['Officer lands', 'Officer lands'], ['Bond', 'Bond land'],
            ['Basics', 'Basics'], ['Ramp', 'Ramp'], ['Ramp options', 'Ramp options'], ['Land options', 'Land options'], ['Comes out', 'Comes out']]
    t = open(os.path.join(HERE, 'review-template.html'), encoding='utf-8').read()
    for a, b in [("/*SLUG*/''", js('sisko-mana')), ("/*BACK*/''", js('../links.html')), ('/*JOBS*/[]', js(jobs)), ('/*ALL*/[]', js(ALL))]: t = sub(t, a, b)
    t = t.replace('__TITLE__', 'Sisko: 37 lands and ramp')
    # A basic is one copy of a card with no price worth showing
    t = sub(t, "v==null?'no price'", "v==null?''")
    open(os.path.join(ROOT, 'sisko', 'mana.html'), 'w', encoding='utf-8', newline='\n').write(t)
    report('Sisko', ALL)

def thanos():
    path = os.path.join(ROOT, 'thanos', 'thanos-the-mad-titan-marvel.html'); t = open(path, encoding='utf-8').read()
    assert 'const PLAN=' not in t, 'plan tabs already there: git checkout the page first'
    i = t.index(', ALL=', t.index('const SLUG=')) + 6; ALL, n = json.JSONDecoder().raw_decode(t[i:])
    have = {r['n'] for r in ALL}
    names = [x for g in THANOS.values() for l in g.values() for x, _ in l]; assert len(names) == len(set(names))
    new = [x for x in names if x not in have]
    C = cards(new); prices(new); sh = shares('Thanos, the Mad Titan')
    extra = []
    for tab, groups in THANOS.items():
        for l in groups.values():
            for x, w in l:
                if x in have: continue
                r = record(x, C[x], [tab], w, sh, 'Thanos'); r['g'] = 'more'
                r['rar'] = {'special': 'Mythic', 'bonus': 'Mythic'}.get(C[x]['rarity'], C[x]['rarity'].title()); extra.append(r)
    combos({r['n'] for r in extra}, {x.split(' // ')[0] for x in have})
    order = ['Mythic', 'Rare', 'Uncommon', 'Common']; extra.sort(key=lambda r: order.index(r['rar']))
    t = t[:i] + js(ALL + manacost.fill(extra)) + t[i + n:]
    m = re.search(r'JOBS=(\[.*?\]), ALL=', t); t = t[:m.start(1)] + js([[k, k] for k in THANOS] + json.loads(m[1])) + t[m.end(1):]
    # The plan tabs list cards from the whole page, in the plan's own groups and with its own why lines
    t = sub(t, 'const $=id=>', f'const PLAN={js(THANOS)};\nconst inPlan=(k,n)=>PLAN[k]&&Object.values(PLAN[k]).some(l=>l.some(x=>x[0]==n));\nconst $=id=>')
    t = sub(t, "c=>c.k[0]==k||(", "c=>PLAN[k]?inPlan(k,c.n):c.k[0]==k||(")
    # The old page holds several copies of each basic; the plan runs one
    t = sub(t, "${count(ALL.filter(t[3]))}", "${PLAN[t[2]]?ALL.filter(t[3]).length:count(ALL.filter(t[3]))}")
    t = sub(t, "function draw(){tabs();", """function draw(){tabs();const P=PLAN[(TABS.find(t=>t[1]==tab)||[])[2]];
 if(P){$('stage').innerHTML='<div class="pair all">'+Object.entries(P).map(([g,l])=>`<p class="grp">${E(g)} · ${l.length}</p>`+l.map(([n,y])=>tile({...ALL.find(c=>c.n==n),y})).join('')).join('')+'</div>';return}
 """)
    open(path, 'w', encoding='utf-8', newline='\n').write(t)
    report('Thanos (new to the page)', extra)

def report(who, L):
    print(who, len(L), 'cards; notes', [(r['n'], r['note']) for r in L if r.get('note')], '; no price', [r['n'] for r in L if r['p'] is None])

if __name__ == '__main__': sisko(); thanos()
