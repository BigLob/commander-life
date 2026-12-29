"""Build lands/review.html: every land printing on the second print list outside the cubes and the Star Trek set, to review (Dec 29, 2026, the user's ask).

The usual review format (review-template.html): two per row, scrolls down, Yes / Maybe / No. One tile and one answer per land, with every place it
prints (its shared pile, each deck's own copies, the ten-of-each shocks and duals) and the total. Lists: second-print-cards.json, so run it after
first_print.py. Nothing on the list changes from an answer by itself. Run from the repo root:  python tools/carousel/land_review.py
"""
import json, os, re, time
import manacost
from boros_picks import prices, rec, ROOT, HERE
from trek_rares import by_print, art_picks, load, front
from land_bank import slow_land
PAIR = {'WU': 'Azorius', 'UB': 'Dimir', 'BR': 'Rakdos', 'RG': 'Gruul', 'GW': 'Selesnya', 'WB': 'Orzhov', 'UR': 'Izzet', 'BG': 'Golgari', 'RW': 'Boros', 'GU': 'Simic'}
PAIR = {frozenset(k): v for k, v in PAIR.items()}
ONE = {'W': 'White', 'U': 'Blue', 'B': 'Black', 'R': 'Red', 'G': 'Green'}
BASIC = {'Plains': 'W', 'Island': 'U', 'Swamp': 'B', 'Mountain': 'R', 'Forest': 'G'}
JOBS = ['Two colors', 'One color', 'Three or more', 'Any color', 'Colorless', 'Shocks', 'Original duals']
HEADS = [f'{n} ({"-".join(ONE[x].lower() for x in "WUBRG" if x in k)})' for k, n in PAIR.items()] + list(ONE.values())

PILES = {**{h: 'One color' if h in ONE.values() else 'Two colors' for h in HEADS}, 'Three or more colors': 'Three or more', 'Any color': 'Any color', 'Colorless utility': 'Colorless'}

def kind(c, groups):
    """(tab, heading) for a land: by the colors it makes or fetches."""
    if 'Shock lands' in groups: return 'Shocks', 'Shock lands'
    if 'Original dual lands' in groups: return 'Original duals', 'Original dual lands'
    g = next((x[11:] for x in groups if x[11:] in PILES), None)  # its shared pile decides
    if g: return PILES[g], g
    ids = set(c['color_identity']); text = c.get('oracle_text') or ' '.join(f.get('oracle_text', '') for f in c.get('card_faces', []))
    if not ids:  # a fetch land counts as the basic types it finds
        m = re.search(r'search your library for an? ([^.]*?) card', text, re.I)
        ids = {v for k, v in BASIC.items() if m and k in m.group(1)}
    if len(ids) == 2: n = PAIR[frozenset(ids)]; return 'Two colors', next(h for h in HEADS if h.startswith(n))
    if len(ids) == 1: return 'One color', ONE[ids.pop()]
    if len(ids) > 2: return 'Three or more', 'Three or more colors'
    if len(set(c.get('produced_mana') or []) - {'C'}) == 5 or 'search your library for a basic land' in text.lower(): return 'Any color', 'Any color'
    return 'Colorless', 'Colorless utility'

def main():
    tab = art_picks.table(); lands = {}
    for c in load('second-print-cards.json')['cards']:
        if c['g'].startswith('Land bank: ') or c['g'] in ('Shock lands', 'Original dual lands'): lands.setdefault(c['n'], []).append(c)
    art = {n: art_picks.choice(tab, l[0]['k'], l[0]['o'], 'p') or l[0]['o'] for n, l in lands.items()}
    pic = by_print(sorted(set(art.values()))); prices(list(lands))
    GC = {front(n) for v in load('brackets', 'lists.json')['gameChangers'].values() for n in v}
    ALL = []; total = 0
    for n, l in lands.items():
        c = pic[art[n]]; job, head = kind(c, {x['g'] for x in l}); r = rec(n, c, 1, [job]); r['h'] = head
        sides = 2 if r.get('b') else 1; r['q'] = sum(x['c'] for x in l) * sides; total += r['q']
        shared = [x for x in l if x['g'] in ('Shock lands', 'Original dual lands') or x['g'][11:] in PILES]; decks = [x for x in l if x not in shared]
        assert all(x['c'] == 1 for x in decks), n
        r['y'] = '<br>'.join(filter(None, [f"Shared pile: {sum(x['c'] for x in shared)}" if shared else '',
                                           'Decks, 1 each: ' + ', '.join(x['g'][11:] for x in decks) if decks else '']))
        r['o'] = f"{r['q']} card{'s' * (r['q'] > 1)} to print" + (' (two-sided)' if sides == 2 else '') + (f"<br>#{c['edhrec_rank']:,} most played on EDHREC" if c.get('edhrec_rank') else '')
        tapped = job != 'Shocks' and slow_land(c)
        r['note'] = ' · '.join(filter(None, [r.get('note'), 'Game Changer' if front(n) in GC else '', 'Enters or fetches tapped' if tapped else '']))
        r['z'] = c.get('edhrec_rank') or 1e9; ALL.append(r)
    ALL.sort(key=lambda r: (JOBS.index(r['k'][0]), HEADS.index(r['h']) if r['h'] in HEADS else 0, r.pop('z')))
    t = open(os.path.join(HERE, 'review-template.html'), encoding='utf-8').read()
    js = lambda v: json.dumps(v, ensure_ascii=False, separators=(',', ':')); today = time.strftime('%b %d, %Y').replace(' 0', ' ')
    title = 'Lands on the second print list'
    for a, b in [("/*SLUG*/''", js('land-review')), ("/*BACK*/''", js('../links.html')), ('/*JOBS*/[]', js([[x, x] for x in JOBS])), ('/*ALL*/[]', js(manacost.fill(ALL))),
                 ('.filter(t=>ALL.some(t[3]))', '.filter(()=>false)'),  # all lands, so no card-type tabs
                 ("const h=c.k[0]!=last?`<p class=\"grp\">${E(c.k[0])}</p>`:'';last=c.k[0]", "const h=c.h!=last?`<p class=\"grp\">${E(c.h)}</p>`:'';last=c.h"),  # headings by color
                 ('  <h1>__TITLE__</h1>\n', f'  <h1>{title}</h1>\n  <p class="sub">{len(ALL)} lands, {total} cards ({today}). Yes keeps every copy, No takes the land off everywhere, once you tell Claude you are done. The cubes\' own lands and the Star Trek set\'s single copies aren\'t here.</p>\n'),
                 ('.pair.all{margin-top:4px}\n', '.pair.all{margin-top:4px}\n/* Long names: price drops to its own line instead of breaking a word */\n.nl{flex-wrap:wrap}.nl .nm{overflow-wrap:break-word}.nl .rt{margin-left:auto}\n'),
                 ('__TITLE__', title)]:
        assert t.count(a) == 1, (t.count(a), a); t = t.replace(a, b)
    open(os.path.join(ROOT, 'lands', 'review.html'), 'w', encoding='utf-8', newline='\n').write(t)
    print(len(ALL), 'lands,', total, 'cards; no price', [r['n'] for r in ALL if r['p'] is None])
    for j in JOBS: print(j, [(r['n']) for r in ALL if r['k'][0] == j])
    print('notes', [(r['n'], r['note']) for r in ALL if r['note']])

if __name__ == '__main__': main()
