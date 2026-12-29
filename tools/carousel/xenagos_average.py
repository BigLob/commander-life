"""Build xenagos-average.html: EDHREC's average Xenagos, God of Revels deck, all 100 cards, to review (the user's ask, Dec 29, 2026).

The usual review format (review-template.html): two cards per row, scrolls down, Yes / Maybe / No. By card type, most played first in each,
basics last. Cards already in our own Xenagos deck (xenagos.html's Deck tab) say so. Two-card combos and Game Changers are chipped.
Run from the repo root:  python tools/carousel/xenagos_average.py
"""
import json, os, time, urllib.parse
import manacost
from boros_picks import get, prices, rec, cards, slug, EDH, ROOT, HERE, BASICS
CMD = 'Xenagos, God of Revels'
TYPES = ['Commander', 'Creature', 'Planeswalker', 'Artifact', 'Enchantment', 'Instant', 'Sorcery', 'Battle', 'Land']
front = lambda n: n.split(' // ')[0]
# Answers already saved to xenagos-selections.md: each browser drops these yeses once, on its next visit (newer answers stay)
SAVED = ('2026-12-29', ["Goreclaw, Terror of Qal Sisma", "Llanowar Elves", "Ghalta, Primal Hunger", "Anzrag, the Quake-Mole", "Goblin Anarchomancer", "Quartzwood Crasher", "Elvish Mystic", "Etali, Primal Storm", "Birds of Paradise", "Fanatic of Rhonas", "Ilharg, the Raze-Boar", "Ojer Kaslem, Deepest Growth", "Scourge of the Throne", "Bloodthirster", "Somberwald Sage", "Elder Gargaroth", "Pathbreaker Ibex"])

def ours():
    s = open(os.path.join(ROOT, 'xenagos.html'), encoding='utf-8').read()
    return {front(r['n']) for r in json.JSONDecoder().raw_decode(s[s.index('const ALL=') + len('const ALL='):])[0]}

def main():
    s = slug(CMD)
    page = get(f'{EDH}/commanders/{s}.json')['container']['json_dict']; decks = page['card']['num_decks']
    share = {}
    for l in page['cardlists']:
        for v in l['cardviews']: share.setdefault(v['name'], v['num_decks'] / v['potential_decks'])
    avg = get(f'{EDH}/average-decks/{s}.json')['deck']
    lst = [(CMD, 1, 'Commander')] + [(n, q, t) for t, cs in avg['cards'].items() for n, q in cs]
    size = sum(q for _, q, _ in lst); assert size == 100, size
    names = [n for n, _, _ in lst]; C = cards(names); prices(names); mine = ours()
    B = json.load(open(os.path.join(ROOT, 'brackets', 'lists.json'), encoding='utf-8'))
    GC = {front(n) for v in B['gameChangers'].values() for n in v}; have = {front(n) for n in names}
    combo = {}
    for c in B['twoCardCombos']:
        a, b = front(c['a']), front(c['b'])
        if {a, b} <= have: combo.setdefault(a, []).append(b); combo.setdefault(b, []).append(a)
    lst.sort(key=lambda x: (TYPES.index(x[2]), x[0] in BASICS, -share.get(x[0], 0)))
    ALL = []
    for n, q, t in lst:
        r = rec(n, C[n], q, [t]); f = front(n)
        r['y'] = ' · '.join(filter(None, [f'{q} copies' if q > 1 else '', 'In our Xenagos deck' if f in mine else '']))
        r['o'] = f'{decks:,} decks on EDHREC' if t == 'Commander' else f'in {share[n]:.0%} of Xenagos decks' if n in share else ''
        r['note'] = ' · '.join(filter(None, [r.get('note'), 'Game Changer' if f in GC else '', 'Two-card combo with ' + ', '.join(combo[f]) if f in combo else '']))
        r['u'] = 'https://scryfall.com/search?q=' + urllib.parse.quote(f'!"{n}"')
        ALL.append(r)
    t = open(os.path.join(HERE, 'review-template.html'), encoding='utf-8').read()
    js = lambda v: json.dumps(v, ensure_ascii=False, separators=(',', ':'))
    total = sum((r['p'] or 0) * r['q'] for r in ALL); today = time.strftime('%b %d, %Y').replace(' 0', ' ')
    for a, b in [("/*SLUG*/''", js('xenagos-average')), ("/*BACK*/''", js('links.html')), ('/*JOBS*/[]', '[]'), ('/*ALL*/[]', js(manacost.fill(ALL))),
                 ('let fav=read(KF)', "const SAVED=" + js(SAVED) + ";if(localStorage.getItem('xenagos-average-cleared')!=SAVED[0]){try{const f=read(KF);"
                  "SAVED[1].forEach(n=>delete f[n]);if(localStorage.getItem(KF)!=null)localStorage.setItem(KF,JSON.stringify(f));localStorage.setItem('xenagos-average-cleared',SAVED[0])}catch(e){}}\nlet fav=read(KF)"),
                 ('${ALL.filter(t[3]).length}', '${ALL.filter(t[3]).reduce((a,c)=>a+c.q,0)}'),  # copies, so the deck reads 100
                 ('  <h1>__TITLE__</h1>\n', f'  <h1>Xenagos: the average deck</h1>\n  <p class="sub">100 cards · ${total:,.0f} · <a href="https://edhrec.com/average-decks/{s}" target="_blank" rel="noopener">EDHREC\'s average</a> of {decks:,} decks, {today}</p>\n'),
                 ('__TITLE__', 'Xenagos: the average deck')]:
        assert t.count(a) == 1, (t.count(a), a); t = t.replace(a, b)
    open(os.path.join(ROOT, 'xenagos-average.html'), 'w', encoding='utf-8', newline='\n').write(t)
    print(len(ALL), 'tiles', size, 'cards', f'${total:.2f}', 'of', decks, 'decks; no price', [r['n'] for r in ALL if r['p'] is None])
    print('no share', [r['n'] for r in ALL if not r['o']], '\nnotes', [(r['n'], r['note']) for r in ALL if r['note']])
    print('ours', [(r['n']) for r in ALL if 'In our' in r['y']])

if __name__ == '__main__': main()
