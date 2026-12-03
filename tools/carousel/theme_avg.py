"""A commander's average deck and more options as an entry in Approve theme picks (Dec 1, 2026: Sheoldred moved there from
its own two carousels). Reads the card data out of the two pages boros_picks.py built, so rebuild those first for fresh
numbers, and writes theme/<slug>.json ('avg' and 'more' lists, plus the same pws, tutors, gcs and wins lists the precons
have, with the average deck standing in for the box; theme/review.html shows each as a tab).
    python3 tools/carousel/theme_avg.py
then  python3 tools/carousel/theme_picks.py --index

A deck the user has settled (Sheoldred, Dec 2, 2026: sheoldred/deck.txt, Archidekt's plain text) replaces the average
deck: every card in it is "in" with no buttons, and 'more' becomes every card on EDHREC's page for the commander that
isn't in it (the average-deck cards the user dropped come back as options), so the page is only what's left to pick.
"""
import json, os, re, sys, time
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.join(HERE, '..', '..')
sys.path.insert(0, HERE)
from brew import get
import manacost
from theme_extras import cached, search, tutor, gc_job, finisher, gist, WIN, FIN_N, top_lands
from theme_picks import front, typeline
# slug: (pages, name on the front screen, colors, the user's settled deck or None)
DECKS = {'sheoldred': ('sheoldred/sheoldred-the-apocalypse', 'Sheoldred', 'b', 'sheoldred/deck.txt')}
OPTIONS = 60   # with a settled deck: how many of EDHREC's most-played cards not in it to offer
TYPE_LISTS = {'Creatures', 'Instants', 'Sorceries', 'Utility Artifacts', 'Mana Artifacts', 'Enchantments', 'Planeswalkers',
              'Battles', 'Utility Lands', 'Lands'}   # EDHREC's lists by card type (not Top Cards, New Cards and the like)
BASICS = {'Plains', 'Island', 'Swamp', 'Mountain', 'Forest', 'Wastes'}

def page(path):
    t = open(os.path.join(ROOT, path), encoding='utf-8').read()
    grab = lambda name: json.JSONDecoder().raw_decode(t, re.search(r'(?:const|let|var)\s+%s\s*=\s*' % name, t).end())[0]
    return grab('CFG'), grab('ALL')

def extras(slug, ident, cmd, A, M, cut=frozenset()):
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
            if (n in deck) != inside or 'Basic' in typeline(c) or (n in cut and not inside): continue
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
    tl, slow = top_lands(ident, cmd, deck | set(cut), more)
    return {'top_lands': tl, 'lands_slow': slow, 'pws': pws, 'pws_in': rows(pw, walker, True), 'tutors': tutors, 'gcs': gcs, 'wins': sorted(alt + fin, key=lambda x: -x['e']),
            'box_tutors': inside(tq, lambda c: tutor(c, '')), 'box_gcs': inside(' is:gamechanger', gc_job),
            'box_wins': sorted(set(inside(aq, lambda c: 1)) | set(inside(fq, finisher))), 'cedn': cp.get('card', {}).get('num_decks', 0)}

def main():
    for slug, (base, name, ident, settled) in DECKS.items():
        cfg, avg = page(base + '-deck.html'); _, more = page(base + '-more.html')
        mine, cut = None, set()
        if settled:   # "1 Card Name" lines, # comments; "# cut: Card Name" for cards the user took out, never offered again
            mine = {}
            for l in open(os.path.join(ROOT, settled), encoding='utf-8'):
                if l.startswith('# cut:'): cut.add(l[6:].strip())
                elif l.strip() and not l.startswith('#'):
                    q, n = l.strip().split(' ', 1); mine[n] = int(q)
            cslug = re.sub(r'[^a-z0-9]+', '-', cfg['cmd'].lower().replace("'", '')).strip('-')
            cp = cached('edhrec-' + cslug, lambda: get(f'https://json.edhrec.com/pages/commanders/{cslug}.json'))['container']['json_dict']
            opts, seen = [], set(mine) | BASICS | cut
            for l in cp['cardlists']:
                if l['header'] not in TYPE_LISTS: continue
                for c in l['cardviews']:
                    n = front(c['name'])
                    if n in seen or not c.get('potential_decks'): continue
                    seen.add(n); opts.append({'n': n, 'job': l['header'], 'e': c['num_decks'] / c['potential_decks'], 'sy': c.get('synergy', 0)})
            opts = sorted(opts, key=lambda x: -x['e'])[:OPTIONS]
        found, names = {}, [r['n'] for r in avg + more] + (list(mine) + [x['n'] for x in opts] if mine else [])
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
        direction = 'Average deck and more options'
        if mine:
            # The settled deck stands in for the average deck (all in, no buttons), in the average deck's type order.
            def scry(n, **kw):
                c = found[n]; f = (c.get('card_faces') or [c])[0]; iu = c.get('image_uris') or f['image_uris']
                p = c.get('prices') or {}; usd = p.get('usd') or p.get('usd_foil')
                return {'n': n, 'img': iu['normal'], 'url': c['scryfall_uri'].split('?')[0], 'mc': manacost.mana(c), 'usd': float(usd) if usd else None,
                        'gc': bool(c.get('game_changer')), 'legal': c['legalities']['commander'] == 'legal', **kw}
            A = [dict(x, q=mine[x['n']], have=True) for x in A if x['n'] in mine]
            for n in mine:
                if n not in {x['n'] for x in A}:
                    A.append(scry(n, job=typeline(found[n]).split(' — ')[0].split()[-1], q=mine[n], e=None, sy=None, have=True))
            M = [scry(x['n'], job=x['job'], e=round(x['e'], 3), sy=round(x['sy'], 3)) for x in opts]
            direction = f'Your deck ({sum(mine.values())}) and options to fill it'
        out = {'slug': slug, 'name': name, 'cmd': cfg['cmd'], 'direction': direction, 'decks': cfg['decks'],
               'page': f'../{base}-deck.html', 'avg': A, 'more': M}
        if mine: out.update(set=True, size=sum(mine.values()))
        out.update(extras(slug, ident, cfg['cmd'], A, M, cut))
        out = manacost.fill_tree(out)
        json.dump(out, open(os.path.join(ROOT, 'theme', slug + '.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=0)
        print({k: len(out[k]) for k in ('pws', 'pws_in', 'tutors', 'gcs', 'wins', 'box_tutors', 'box_gcs', 'box_wins')})
        print(slug, len(A), 'average,', len(M), 'more;', 'GCs', [x['n'] for x in A + M if x['gc']], 'not legal', [x['n'] for x in A + M if not x['legal']])

if __name__ == '__main__':
    main()
