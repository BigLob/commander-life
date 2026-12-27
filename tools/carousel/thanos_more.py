"""Second round on the Thanos page (the user's ask, Dec 27, 2026): tabs "More picks" (the next most-played
non-Marvel nonland cards) and "More lands" (the next most-played non-Marvel lands plus one of each shock,
shocks pre-marked yes). Adds to the built page without rebuilding it, so the first round's cards and answers
stay. Rerunning marvel_deck.py drops these tabs: run this again after it. Run from the repo root."""
import json, os, re, urllib.parse
import manacost
from boros_picks import get, prices, rec, cards, slug, EDH, ROOT, BASICS
CMD = 'Thanos, the Mad Titan'
SHOCKS = ['Blood Crypt', 'Breeding Pool', 'Godless Shrine', 'Hallowed Fountain', 'Overgrown Tomb', 'Sacred Foundry',
          'Steam Vents', 'Stomping Ground', 'Temple Garden', 'Watery Grave']
MORE, LANDS = 30, 20
path = os.path.join(ROOT, 'thanos', f'{slug(CMD)}-marvel.html'); t = open(path, encoding='utf-8').read()
assert 'More picks' not in t, 'already added'
i = t.index(', ALL=', t.index('const SLUG=')) + 6; ALL, n = json.JSONDecoder().raw_decode(t[i:])
have = {r['n'] for r in ALL} | {r['n'].split(' // ')[0] for r in ALL}
page = get(f'{EDH}/commanders/{slug(CMD)}.json')['container']['json_dict']; decks = page['card']['num_decks']
P = {}; rocks = set()
for l in page['cardlists']:
    for v in l['cardviews']:
        P.setdefault(v['name'], v['num_decks'] / v['potential_decks'])
        if l['tag'] == 'manaartifacts': rocks.add(v['name'])
V = get(f'{EDH}/commanders/{slug(CMD)}/villains.json')['container']['json_dict']; vd = V['card']['num_decks']
Q = {v['name']: v['num_decks'] / vd for l in V['cardlists'] for v in l['cardviews']}
marvel = set(); url = 'https://api.scryfall.com/cards/search?q=' + urllib.parse.quote('(e:msh or e:msc or e:spm or e:spe or e:mar) game:paper')
while url: d = get(url); marvel |= {x for c in d['data'] for x in (c['name'], c['name'].split(' // ')[0])}; url = d.get('next_page')
ranked = sorted(P, key=lambda n: -P[n]) + sorted((n for n in Q if n not in P), key=lambda n: -Q[n])
ranked = [n for n in ranked if n not in have and n not in BASICS and n not in marvel]
C = cards(ranked + SHOCKS)
ranked = [n for n in ranked if C[n]['legalities']['commander'] == 'legal']
land = lambda n: 'Land' in C[n]['type_line'].split(' // ')[0]
new_shocks = [n for n in SHOCKS if n not in have]
lands = [n for n in ranked if land(n) and n not in SHOCKS][:LANDS]
spells = [n for n in ranked if not land(n) and n not in rocks][:MORE]
prices(new_shocks + lands + spells)
B = json.load(open(os.path.join(ROOT, 'brackets', 'lists.json'), encoding='utf-8')); GC = {x for v in B['gameChangers'].values() for x in v}
RAR = ['Mythic', 'Rare', 'Uncommon', 'Common']
new = []
for tab, names in (('More lands', new_shocks + lands), ('More picks', spells)):
    for name in names:
        c = C[name]; r = rec(name, c, 1, [tab, 'Land' if land(name) else c['type_line'].split(' — ')[0]])
        r['g'] = 'more'; r['rar'] = {'special': 'Mythic', 'bonus': 'Mythic'}.get(c['rarity'], c['rarity'].title())
        r['y'] = 'Shock land' if name in SHOCKS else tab
        sh = P.get(name, Q.get(name))
        r['o'] = '' if sh is None else f"in {sh * 100:.0f}% of {'Thanos' if name in P else str(vd) + ' Villains'} decks"
        r['u'] = 'https://scryfall.com/search?q=' + urllib.parse.quote(f'!"{name}"')
        if name in GC: r['gc'] = 1; r['note'] = ' · '.join(filter(None, [r.get('note'), 'Game Changer']))
        new.append((RAR.index(r['rar']), -(sh or 0), r))
new = [x[2] for x in sorted(new, key=lambda x: x[:2])]
everyone = {r['n'].split(' // ')[0] for r in ALL + new}
for c in B['twoCardCombos']:
    pair = {c['a'].split(' // ')[0], c['b'].split(' // ')[0]}
    if pair <= everyone:
        for r in new:
            if r['n'].split(' // ')[0] in pair:
                other = (pair - {r['n'].split(' // ')[0]}).pop(); r['note'] = ' · '.join(filter(None, [r.get('note'), 'Two-card combo with ' + other])); print('combo', r['n'], other)
def sub(a, b):
    global t
    assert t.count(a) == 1, (t.count(a), a); t = t.replace(a, b)
t = t[:i] + json.dumps(manacost.fill(ALL + new), ensure_ascii=False, separators=(',', ':')) + t[i + n:]
m = re.search(r'JOBS=(\[.*?\]), ALL=', t); jobs = json.loads(m[1]) + [['More picks', 'More picks'], ['More lands', 'More lands']]
t = t[:m.start(1)] + json.dumps(jobs, separators=(',', ':')) + t[m.end(1):]
sub("c=>c.k[0]==k]),", "c=>c.k[0]==k||(k=='More lands'&&SHOCKS.includes(c.n))]),")
sub('const $=id=>', f'const SHOCKS={json.dumps(SHOCKS)};\nconst $=id=>')
# Shocks start as yes, once: an answer already given wins, and a later change sticks
sub('draw();\n/* A phone with no answers', """draw();
function seed(){if(localStorage.getItem('thanos-shocks-seeded'))return;SHOCKS.forEach(n=>{if(!ans(n))fav[n]=1});
 try{localStorage.setItem(KF,JSON.stringify(fav));localStorage.setItem(KM,JSON.stringify(mark));localStorage.setItem('thanos-shocks-seeded','1')}catch(e){}draw()}
/* A phone with no answers""")
sub("if(localStorage.getItem(KF)==null&&localStorage.getItem(KM)==null)\n fetch(", "if(localStorage.getItem(KF)!=null||localStorage.getItem(KM)!=null)seed();else\n fetch(")
sub('draw()}}).catch(()=>{});', 'draw()}}).catch(()=>{}).then(seed);')
open(path, 'w', encoding='utf-8', newline='\n').write(t)
print('shocks added', new_shocks, '\nlands', len(lands), lands, '\nspells', len(spells), spells)
print('GC', [r['n'] for r in new if r.get('gc')], 'noprice', [r['n'] for r in new if r['p'] is None])
