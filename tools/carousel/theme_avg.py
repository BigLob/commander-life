"""A commander's average deck and more options as an entry in Approve theme picks (Dec 1, 2026: Sheoldred moved there from
its own two carousels). Reads the card data out of the two pages boros_picks.py built, so rebuild those first for fresh
numbers, and writes theme/<slug>.json ('avg' and 'more' lists, plus the same pws, tutors, gcs and wins lists the precons
have, with the average deck standing in for the box; theme/review.html shows each as a tab).
    python3 tools/carousel/theme_avg.py
then  python3 tools/carousel/theme_picks.py --index
"""
import json, os, re, sys, time
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.join(HERE, '..', '..')
sys.path.insert(0, HERE)
from brew import get
import manacost
from theme_extras import cached, search, tutor, gc_job, finisher, gist, WIN, FIN_N
from theme_picks import front, typeline
DECKS = {'sheoldred': ('sheoldred/sheoldred-the-apocalypse', 'Sheoldred', 'b')}  # slug: (pages, name on the front screen, colors)
BASICS = {'Plains', 'Island', 'Swamp', 'Mountain', 'Forest', 'Wastes'}

def page(path):
    t = open(os.path.join(ROOT, path), encoding='utf-8').read()
    grab = lambda name: json.JSONDecoder().raw_decode(t, re.search(r'(?:const|let|var)\s+%s\s*=\s*' % name, t).end())[0]
    return grab('CFG'), grab('ALL')

def extras(slug, ident, cmd, A, M):
    """Planeswalkers, tutors, Game Changers and wincons as in theme_extras.py / theme_pws.py. There's no precon or theme
    test here, so the average deck is what's "in", and every list is ranked by the share of all the commander's decks on
    EDHREC, then EDHREC's overall rank."""
    cslug = re.sub(r'[^a-z0-9]+', '-', cmd.lower().replace("'", '')).strip('-')
    cp = cached('edhrec-' + cslug, lambda: get(f'https://json.edhrec.com/pages/commanders/{cslug}.json'))['container']['json_dict']
    ed = {front(c['name']): c['num_decks'] / c['potential_decks'] for l in cp['cardlists'] for c in l['cardviews'] if c.get('potential_decks')}
    deck, more = {x['n'] for x in A}, {x['n'] for x in M}
    base = f'id<={ident} legal:commander game:paper'
    tq, aq = ' (o:"search your library" or o:transmute)', ' otag:alternate-win-condition'
    fq = ' (o:"additional combat" or o:"creatures you control" or o:"each opponent" or o:"opponent loses")'
    def rows(cards, job, inside=False):
        out = []
        for c in cards:
            n = front(c['name'])
            if (n in deck) != inside or 'Basic' in typeline(c): continue
            j = job(c)
            if j is None: continue
            f = (c.get('card_faces') or [c])[0]; iu = c.get('image_uris') or f['image_uris']
            p = c.get('prices') or {}; usd = p.get('usd') or p.get('usd_foil')
            out.append({'n': n, 'img': iu['normal'], 'url': c['scryfall_uri'].split('?')[0], 'job': j, 'e': round(ed.get(n, 0), 3),
                        'rank': c.get('edhrec_rank') or 10 ** 6, 'gc': bool(c.get('game_changer')), 'usd': float(usd) if usd else None,
                        'theme': None, 'pick': n in more, 'cmd': n == cmd})
        out.sort(key=lambda x: (-x['e'], x['rank']))
        for x in out: del x['rank']
        return out
    def walker(c):
        f = (c.get('card_faces') or [c])[0]; t = f.get('type_line') or typeline(c)
        loy = f.get('loyalty') or c.get('loyalty')
        return ' · '.join(x for x in (t.split(' — ')[-1] if '—' in t else '', f'loyalty {loy}' if loy else '') if x) or 'Planeswalker'
    pw = search(base + ' t:planeswalker')
    # a suggestion has to turn up on EDHREC's page for the commander, as theme_pws.py asks of its sources; top 15
    pws = [x for x in rows(pw, walker) if x['e'] > 0][:15]
    tutors = rows(search(base + tq), lambda c: tutor(c, ''))
    gcs = rows(search(base + ' is:gamechanger'), gc_job)
    alt = rows(search(base + aq), lambda c: 'Alt win: ' + WIN.get(front(c['name']), gist(c)))
    altn = {x['n'] for x in alt}
    fin = [x for x in rows(search(base + fq), lambda c: finisher(c) and 'Finisher: ' + finisher(c)) if x['n'] not in altn][:FIN_N]
    inside = lambda q, job: sorted(x['n'] for x in rows(search(base + q), job, True))
    return {'pws': pws, 'pws_in': rows(pw, walker, True), 'tutors': tutors, 'gcs': gcs, 'wins': sorted(alt + fin, key=lambda x: -x['e']),
            'box_tutors': inside(tq, lambda c: tutor(c, '')), 'box_gcs': inside(' is:gamechanger', gc_job),
            'box_wins': sorted(set(inside(aq, lambda c: 1)) | set(inside(fq, finisher))), 'cedn': cp.get('card', {}).get('num_decks', 0)}

def main():
    for slug, (base, name, ident) in DECKS.items():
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
        out.update(extras(slug, ident, cfg['cmd'], A, M))
        out = manacost.fill_tree(out)
        json.dump(out, open(os.path.join(ROOT, 'theme', slug + '.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=0)
        print({k: len(out[k]) for k in ('pws', 'pws_in', 'tutors', 'gcs', 'wins', 'box_tutors', 'box_gcs', 'box_wins')})
        print(slug, len(A), 'average,', len(M), 'more;', 'GCs', [x['n'] for x in A + M if x['gc']], 'not legal', [x['n'] for x in A + M if not x['legal']])

if __name__ == '__main__':
    main()
