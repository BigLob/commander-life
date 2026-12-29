"""Build trek-rares.html: the Star Trek rares and mythics on the second print list, to approve (the user's ask, Dec 29, 2026).

The usual review format (review-template.html): two per row, scrolls down, Yes / Maybe / No. Mythics first, then rares, most played first in each.
The cards are buylist.txt's "Star Trek rares and mythics" group (every TRK rare and mythic) plus any precon card tapped in on the art picker.
A card already taken off the list there says so; one that also prints somewhere else, or came in the first print, names where.
Art is what will print: the art picker's choice, read live. Run from the repo root:  python tools/carousel/trek_rares.py
"""
import json, os, re, sys, time
import manacost
from boros_picks import get, prices, rec, ROOT, HERE
sys.path.insert(0, os.path.join(ROOT, 'tools'))
import art_picks
OUT_OF_SIGHT = re.compile(r'^(Land bank: )?(FG|SA)\b')  # CLAUDE.md, Discretion: never named on a page
front = lambda n: n.split(' // ')[0]
load = lambda *p: json.load(open(os.path.join(ROOT, *p), encoding='utf-8'))

def places(f, also):
    """Where else a card prints on this list; past three places, just how many copies."""
    l = also.get(f)
    if not l: return ''
    if len(l) > 3: return f'{sum(n for _, n in l)} more copies on this list (cubes and lands)'
    return 'Also on this list: ' + ', '.join(d + (f' ×{n}' if n > 1 else '') for d, n in l)

def by_print(keys):
    """{"SET n": card} for exact printings."""
    out = {}
    for i in range(0, len(keys), 75):
        ids = [dict(zip(('set', 'collector_number'), k.split(' ', 1))) for k in keys[i:i + 75]]
        r = get('https://api.scryfall.com/cards/collection', json.dumps({'identifiers': ids}).encode())
        assert not r['not_found'], r['not_found']
        out.update({f"{c['set'].upper()} {c['collector_number']}": c for c in r['data']}); time.sleep(0.2)
    return out

def main():
    tab = art_picks.table(); want = []
    for line in open(os.path.join(ROOT, 'buylist.txt'), encoding='utf-8'):
        p = [x.strip() for x in line.split('|')]
        if len(p) < 6 or p[4] not in art_picks.TREK_SETS: continue
        key = ' '.join(re.search(r'\b([A-Z0-9]{2,5}) #(\w+)', p[2]).groups()); s = tab.get(key, {}).get('s')
        on = art_picks.TREK_SETS[p[4]] if s is None else bool(s)
        if on or art_picks.TREK_SETS[p[4]]: want.append((key, p[4], on))
    base = by_print([k for k, _, _ in want])
    art = {k: art_picks.choice(tab, f"{g}|{front(base[k]['name'])}", k, 'p') or k for k, g, _ in want}
    pic = by_print(sorted(set(art.values())))
    also, first = {}, {}
    for c in load('second-print-cards.json')['cards']:
        if c['g'] not in art_picks.TREK_SETS and not OUT_OF_SIGHT.match(c['g']): also.setdefault(front(c['n']), []).append((c['g'].replace('Next batch: ', ''), c['c']))
    for c in load('archive', 'first-print-groups.json'):
        for n in c['names']: first.setdefault(front(n), []).extend(g for g in c['g'] if not OUT_OF_SIGHT.match(g))
    GC = {front(n) for v in load('brackets', 'lists.json')['gameChangers'].values() for n in v}
    prices([base[k]['name'] for k, _, _ in want])
    want.sort(key=lambda w: (base[w[0]]['rarity'] != 'mythic', base[w[0]].get('edhrec_rank') or 1e9, base[w[0]]['name']))
    ALL = []
    for k, g, on in want:
        c = base[k]; f = front(c['name']); r = rec(c['name'], pic[art[k]], 1, ['Mythics' if c['rarity'] == 'mythic' else 'Rares'])
        r['y'] = '<br>'.join(filter(None, [
            'From a Star Trek precon, tapped in' if g != 'Star Trek rares and mythics' else '',
            places(f, also),
            'In the first print: ' + ', '.join(dict.fromkeys(g.replace(' (proxy sheet)', '') for g in first[f])) if first.get(f) else '']))
        r['o'] = f"#{c['edhrec_rank']:,} most played on EDHREC" if c.get('edhrec_rank') else 'No play data yet'
        r['note'] = ' · '.join(filter(None, [r.get('note'), 'Game Changer' if f in GC else '', '' if on else 'Off the list now'])); ALL.append(r)
    t = open(os.path.join(HERE, 'review-template.html'), encoding='utf-8').read()
    js = lambda v: json.dumps(v, ensure_ascii=False, separators=(',', ':')); today = time.strftime('%b %d, %Y').replace(' 0', ' ')
    title = 'Star Trek rares and mythics'; on = sum(w[2] for w in want)
    for a, b in [("/*SLUG*/''", js('trek-rares')), ("/*BACK*/''", js('links.html')), ('/*JOBS*/[]', js([[x, x] for x in ('Mythics', 'Rares')])), ('/*ALL*/[]', js(manacost.fill(ALL))),
                 ('  <h1>__TITLE__</h1>\n', f'  <h1>{title}</h1>\n  <p class="sub">Yes prints it, No takes it off the second print list once you tell Claude you are done. {on} are on it now, one copy each ({today}).</p>\n'),
                 ('.pair.all{margin-top:4px}\n', '.pair.all{margin-top:4px}\n/* Long names: cost and price drop to their own line instead of breaking a word */\n.nl{flex-wrap:wrap}.nl .nm{overflow-wrap:break-word}.nl .rt{margin-left:auto}\n'),
                 ('__TITLE__', title)]:
        assert t.count(a) == 1, (t.count(a), a); t = t.replace(a, b)
    open(os.path.join(ROOT, 'trek-rares.html'), 'w', encoding='utf-8', newline='\n').write(t)
    print(len(ALL), 'cards,', on, 'on the list;', {k: sum(r['k'][0] == k for r in ALL) for k in ('Mythics', 'Rares')})
    print('no price', [r['n'] for r in ALL if r['p'] is None], 'duplicate names', len(ALL) - len({r['n'] for r in ALL}))
    print('notes', [(r['n'], r['note']) for r in ALL if r['note']]); print('elsewhere', [(r['n'], r['y']) for r in ALL if r['y']])
    print('no rank', sum('No play' in r['o'] for r in ALL), 'no mana', [r['n'] for r in ALL if not r.get('mc') and 'Land' not in r['t']])

if __name__ == '__main__': main()
