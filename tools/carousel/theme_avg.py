"""A commander's average deck and more options as an entry in Approve theme picks (Dec 1, 2026: Sheoldred moved there from
its own two carousels). Reads the card data out of the two pages boros_picks.py built, so rebuild those first for fresh
numbers, and writes theme/<slug>.json ('avg' and 'more' lists; theme/review.html shows them as two tabs).
    python3 tools/carousel/theme_avg.py
then  python3 tools/carousel/theme_picks.py --index
"""
import json, os, re, sys, time
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.join(HERE, '..', '..')
sys.path.insert(0, HERE)
from brew import get
DECKS = {'sheoldred': ('sheoldred/sheoldred-the-apocalypse', 'Sheoldred')}  # slug: (pages, name on the front screen)
BASICS = {'Plains', 'Island', 'Swamp', 'Mountain', 'Forest', 'Wastes'}

def page(path):
    t = open(os.path.join(ROOT, path), encoding='utf-8').read()
    grab = lambda name: json.JSONDecoder().raw_decode(t, re.search(r'(?:const|let|var)\s+%s\s*=\s*' % name, t).end())[0]
    return grab('CFG'), grab('ALL')

def main():
    for slug, (base, name) in DECKS.items():
        cfg, avg = page(base + '-deck.html'); _, more = page(base + '-more.html')
        found, names = {}, [r['n'] for r in avg + more]
        for i in range(0, len(names), 75):
            j = get('https://api.scryfall.com/cards/collection', json.dumps({'identifiers': [{'name': n} for n in names[i:i + 75]]}).encode())
            for c in j['data']: found[c['name']] = found[c['name'].split(' // ')[0]] = c
            time.sleep(0.15)
        def rec(r, **kw):
            c = found[r['n']]
            return {'n': r['n'], 'img': r['i'], 'url': r['u'], 'mc': r.get('mc', ''), 'usd': r['p'], 'gc': bool(c.get('game_changer')),
                    'legal': c['legalities']['commander'] == 'legal', **kw}
        A = [rec(r, job=r['k'][0], q=r['q'], e=r['e'][0] if 'e' in r else None, sy=r['e'][1] if 'e' in r else None,
                 have=r['k'][0] == 'Commander' or r['n'] in BASICS) for r in avg]
        M = [rec(r, job=r['k'][0], e=r['sh'] / 100, sy=r['sy'] / 100) for r in more]
        assert sum(x['q'] for x in A) == 100
        out = {'slug': slug, 'name': name, 'cmd': cfg['cmd'], 'direction': 'Average deck and more options', 'decks': cfg['decks'],
               'page': f'../{base}-deck.html', 'avg': A, 'more': M}
        json.dump(out, open(os.path.join(ROOT, 'theme', slug + '.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=0)
        print(slug, len(A), 'average,', len(M), 'more;', 'GCs', [x['n'] for x in A + M if x['gc']], 'not legal', [x['n'] for x in A + M if not x['legal']])

if __name__ == '__main__':
    main()
