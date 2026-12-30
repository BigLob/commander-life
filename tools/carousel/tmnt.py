"""Build tmnt.html: every mythic, then every rare, from the Teenage Mutant Ninja Turtles sets (the user's ask, Dec 30, 2026).

The usual review format (review-template.html): two per row, scrolls down, Yes / Maybe / No. Main set (tmt), Eternal (tmc: the Commander deck
and the rest) and Source Material (pza), one tile per card. A card's rarity is its regular printing's (the lowest collector number): some rares
also have mythic showcase versions, and those stay rares. Inside each rarity, most played first (Scryfall's EDHREC rank).
Tiles show the regular printing and the cheapest paper price of any printing; the rules text is in the zoom.
Run from the repo root:  python tools/carousel/tmnt.py
"""
import collections, html, json, os, re, time, urllib.parse
import manacost
from boros_picks import get, prices, rec, ROOT, HERE
SETS = {'tmt': 'Main set', 'tmc': 'Eternal', 'pza': 'Source Material'}
GROUP = {'mythic': 'Mythics', 'rare': 'Rares'}

def main():
    q = '(' + ' or '.join('e:' + s for s in SETS) + ') r>=rare game:paper'
    url = 'https://api.scryfall.com/cards/search?' + urllib.parse.urlencode({'q': q, 'unique': 'prints'})
    base = {}
    while url:
        d = get(url); time.sleep(0.3); url = d.get('next_page')
        for c in d['data']:
            key = (list(SETS).index(c['set']), int(re.sub(r'\D', '', c['collector_number'])))
            if c['name'] not in base or key < base[c['name']][0]: base[c['name']] = (key, c)
    prints = [c for _, c in base.values()]
    prices([c['name'] for c in prints])
    gc = json.load(open(os.path.join(ROOT, 'brackets', 'lists.json'), encoding='utf-8'))
    gc = set(json.dumps(gc['gameChangers'], ensure_ascii=False).split('"'))
    prints.sort(key=lambda c: (list(GROUP).index(c['rarity']), c.get('edhrec_rank') or 10**9, c['name']))
    ALL = []
    for c in prints:
        r = rec(c['name'], c, 1, [GROUP[c['rarity']]])
        text = '\n//\n'.join(f.get('oracle_text', '') for f in c['card_faces']) if c.get('card_faces') else c.get('oracle_text', '')
        r['y'] = html.escape(c['type_line'])
        r['o'] = f"{c['rarity'].capitalize()} · {SETS[c['set']]}" + (' · Reprint' if c.get('reprint') else '') + (' · Game Changer' if c['name'] in gc else '')
        r['sv'] = c['set']; r['x'] = html.escape(text, quote=False).replace('\n', '<br>')
        ALL.append(r)
    t = open(os.path.join(HERE, 'review-template.html'), encoding='utf-8').read()
    js = lambda o: json.dumps(o, ensure_ascii=False, separators=(',', ':')).replace('</', '<\\/')
    today = time.strftime('%b %d, %Y').replace(' 0', ' '); n = collections.Counter(r['k'][0] for r in ALL)
    title = 'TMNT: every mythic and rare'
    for a, b in [("/*SLUG*/''", js('tmnt')), ("/*BACK*/''", js('links.html')), ('/*JOBS*/[]', js([[g, g] for g in GROUP.values()])),
                 ('/*ALL*/[]', js(manacost.fill(ALL))),
                 ("lab,c=>c.k[0]==k]),\n", "lab,c=>c.k[0]==k]),\n ..." + js([[k, v] for k, v in SETS.items()]) + ".map(([s,lab])=>[0,'s'+s,lab,c=>c.sv==s]),\n"),
                 ('  <h1>__TITLE__</h1>\n', f'  <h1>{title}</h1>\n  <p class="sub">{n["Mythics"]} mythics, then {n["Rares"]} rares, most played first in each. Price is the cheapest paper printing, {today}. Tap a card for its text.</p>\n'),
                 # rules text in the zoom, which scrolls when the text is long
                 ("innerHTML=(c.b?'Tap the card to turn it over. ':'')+", "innerHTML=(c.x?c.x+'<br><br>':'')+(c.b?'Tap the card to turn it over. ':'')+"),
                 ('.pair.all{margin-top:4px}\n', '.pair.all{margin-top:4px}\n/* Long names: cost and price drop to their own line instead of breaking a word */\n.nl{flex-wrap:wrap}.nl .nm{overflow-wrap:break-word}.nl .rt{margin-left:auto}\n#zoom img{max-height:58vh}#zoom p{overflow:auto;max-height:28vh}\n'),
                 ('__TITLE__', title)]:
        assert t.count(a) == 1, (t.count(a), a); t = t.replace(a, b)
    open(os.path.join(ROOT, 'tmnt.html'), 'w', encoding='utf-8', newline='\n').write(t)
    print(len(ALL), dict(n), collections.Counter(r['sv'] for r in ALL), 'GC', [r['n'] for r in ALL if 'Game Changer' in r['o']])
    print('no price', [r['n'] for r in ALL if r['p'] is None], 'notes', [(r['n'], r['note']) for r in ALL if r.get('note')], 'no mana', [r['n'] for r in ALL if not r.get('mc') and 'Land' not in r['t']])

if __name__ == '__main__': main()
