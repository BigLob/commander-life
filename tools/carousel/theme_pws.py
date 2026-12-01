#!/usr/bin/env python3
"""Planeswalkers for each theme deck (the user's ask, Dec 1, 2026): the planeswalkers already in the box, then the ones
most played in decks built this way, for theme/review.html's Planeswalkers tab and a section on theme/<slug>.html.

Ranking follows theme/method.md: the mean of the share of Archidekt decks "built this way" that play the card (the top
third of the commander's decks by on-theme card count, the same tests as theme_picks.py) and its share in EDHREC's
theme page for the commander. A planeswalker in fewer than 2 such decks and not on EDHREC's page is left out; the top PW_N are kept. Each one says
which theme test it passes, if any.

    python3 tools/carousel/theme_pws.py <slug> <decks.json>      (decks.json: archidekt.py's output for the commander)

theme_picks.py calls run() with its full Archidekt download. Run by hand, a smaller sample does:
    ARCHIDEKT_ORDERS=-updatedAt python3 tools/carousel/archidekt.py "<commander>" /tmp/theme-pw/<slug>-decks.json
(the most recently updated decks, up to 3,000 per search on Dec 1, 2026; that is what that run used).

Writes pws (suggestions), pws_in (the box's own, shown without buttons), box_pws (their names), pw_n and pw_nd into
theme/<slug>.json, and the section between <!--pws--> and <!--/pws--> on theme/<slug>.html (put there if missing,
where the old cuts section was).
"""
import html, json, os, re, sys
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.join(HERE, '..', '..')
sys.path.insert(0, HERE)
import manacost
from theme_picks import THEMES, get, oracle, typeline, front
from theme_extras import cached, search

PW_N = 15

def run(slug, decks_path):
    T = THEMES[slug]
    jpath, hpath = (os.path.join(ROOT, 'theme', slug + ext) for ext in ('.json', '.html'))
    J = json.load(open(jpath, encoding='utf-8'))
    h = open(os.path.join(ROOT, 'decks', T.get('precon', slug) + '.html'), encoding='utf-8').read()
    box = {front(c['n']) for c in json.loads(re.search(r'const ALL=(\[.*?\]);\n', h, re.S).group(1))}
    cslug = re.sub(r'[^a-z0-9]+', '-', T['cmd'].lower().replace("'", '')).strip('-')

    # Every card in the colors, for the theme tests (same query as theme_picks.py's card pool).
    cards = {front(c['name']): c for c in search(f'id<={T["id"]} legal:commander game:paper')}
    def role(c):
        o, t = oracle(c).lower(), typeline(c)
        f = (c.get('card_faces') or [c])[0]
        if T.get('max_power') is not None and 'Creature' in f.get('type_line', t).split(' // ')[0]:
            m = re.match(r'\d+', f.get('power') or c.get('power') or '0')
            if m and int(m.group()) > T['max_power']: return 'off', None
        for r, label, ot, tt in T['tests']:
            if (ot is None or re.search(ot, o)) and (tt is None or re.search(tt, t)): return r, label
        return 'off', None

    # Archidekt decks with the commander, 98 to 102 cards, duplicates dropped; "built this way" is the top third by
    # on-theme (engine and piece) cards, as in theme_picks.py.
    seen, decks = set(), []
    for d in json.load(open(decks_path)):
        cs = [front(c) for c in d['cards']]
        if T['cmd'] not in cs or not 98 <= len(cs) <= 102: continue
        k = tuple(sorted(cs))
        if k in seen: continue
        seen.add(k); decks.append(set(cs))
    themed = {n for n, c in cards.items() if role(c)[0] in ('engine', 'piece')}
    score = [len(d & themed) for d in decks]
    cut_at = sorted(score)[len(score) * 2 // 3] if score else 0
    dirn = [d for d, s in zip(decks, score) if s >= cut_at]
    share = lambda n: sum(n in d for d in dirn) / len(dirn) if dirn else 0

    # EDHREC's theme page for the commander (share of theme decks).
    th = cached(f'edhrec-{cslug}-{T["edhrec_theme"]}', lambda: get(f'https://json.edhrec.com/pages/commanders/{cslug}/{T["edhrec_theme"]}.json'))
    ed = {front(c['name']): c['num_decks'] / c['potential_decks'] for l in th['container']['json_dict']['cardlists']
          for c in l['cardviews'] if c.get('potential_decks')}

    def row(c, inbox):
        n = front(c['name']); f = (c.get('card_faces') or [c])[0]
        iu = c.get('image_uris') or f['image_uris']
        p = c.get('prices') or {}; usd = p.get('usd') or p.get('usd_foil')
        sub = (f.get('type_line') or typeline(c)).split(' — ')[-1].split(' // ')[0] if '—' in typeline(c) else ''
        loy = f.get('loyalty') or c.get('loyalty')
        a, b = share(n), ed.get(n, 0)
        return {'n': n, 'img': iu['normal'], 'url': c['scryfall_uri'].split('?')[0],
                'job': ' · '.join(x for x in (sub, f'loyalty {loy}' if loy else '') if x) or 'Planeswalker',
                'a': round(a, 3), 'b': round(b, 3), 'gc': bool(c.get('game_changer')), 'usd': float(usd) if usd else None,
                'theme': role(c)[1], 'in': inbox, 'cmd': n == T['cmd'], '_s': (a + b) / 2, '_r': c.get('edhrec_rank') or 10 ** 6}
    pws = search(f'id<={T["id"]} legal:commander game:paper t:planeswalker')
    have = [row(c, True) for c in pws if front(c['name']) in box]
    sugg = sorted((row(c, False) for c in pws if front(c['name']) not in box), key=lambda x: (-x['_s'], x['_r']))
    # One deck alone isn't "used": a suggestion needs 2+ decks built this way or a place on EDHREC's theme page.
    sugg = [x for x in sugg if x['b'] > 0 or x['a'] * len(dirn) >= 1.5][:PW_N]
    have.sort(key=lambda x: (not x['cmd'], -x['_s'], x['_r']))
    for x in have + sugg: del x['_s'], x['_r']
    J.update({'pws': sugg, 'pws_in': have, 'box_pws': [x['n'] for x in have], 'pw_n': len(decks), 'pw_nd': len(dirn)})
    json.dump(manacost.fill_tree(J), open(jpath, 'w', encoding='utf-8'), separators=(',', ':'))
    patch_page(hpath, T, have, sugg, len(decks), len(dirn))
    print(f'{slug}: {len(decks)} decks, {len(dirn)} built this way; in the box: {", ".join(x["n"] for x in have) or "none"}')
    for x in sugg: print(f'   {x["n"]:<36} built this way {round(x["a"] * 100):>3}%  EDHREC theme {round(x["b"] * 100):>3}%  {x["theme"] or ""}')

def patch_page(path, T, have, sugg, n, nd):
    """The Planeswalkers section on theme/<slug>.html, and the cuts taken off it (they get their own carousel later)."""
    E = lambda s: html.escape(str(s), quote=True)
    pct = lambda v: '<1%' if 0 < v < 0.005 else f'{round(v * 100)}%'
    def tile(x):
        fit = f'Fits: {x["theme"]}' if x['theme'] else ''
        if x['in']:
            cap = f'<span class="r">{"Commander" if x["cmd"] else "In the box"} · {E(x["job"])}</span>' + (f'<span class="m">{E(fit)}</span>' if fit else '')
            z = f'{x["n"]}: already in the deck. {x["job"]}.' + (f' {fit}.' if fit else '')
        else:
            cap = (f'<span class="r">{E(x["job"])}</span><span class="m">Built this way {E(pct(x["a"]))} · EDHREC theme {E(pct(x["b"]))}</span>'
                   + (f'<span class="m">{E(fit)}</span>' if fit else '') + ('<span class="gc">Game Changer</span>' if x['gc'] else ''))
            z = (f'{x["n"]}: {x["job"]}. Played by {pct(x["a"])} of the {nd} Archidekt decks built this way, {pct(x["b"])} of EDHREC\'s '
                 f'{T["edhrec_theme"]} decks for {T["cmd"].split(",")[0]}.' + (f' {fit}.' if fit else ''))
        return (f'<figure class="ct"><button class="zb" type="button" data-z="{E(x["img"])}" data-s="{E(z)}" aria-label="Zoom {E(x["n"])}">'
                f'<img src="{E(x["img"].replace("/normal/", "/small/"))}" width="146" height="204" alt="{E(x["n"])}" loading="lazy" decoding="async" referrerpolicy="no-referrer"></button>'
                f'<figcaption><span class="nl"><a class="c" href="{E(x["url"])}" target="_blank" rel="noopener">{E(x["n"])}</a>'
                f'<span class="rt">{manacost.html(x.get("mc") or manacost.get(x["n"]))}'
                + (f'<span class="pr">${x["usd"]:.2f}</span>' if x.get('usd') else '') + f'</span></span>{cap}</figcaption></figure>')
    grid = lambda xs: '<div class="cards">' + ''.join(tile(x) for x in xs) + '</div>'
    sec = ('<!--pws--><h2>Planeswalkers</h2>'
           f'<h3>Already in the deck ({len(have)})</h3>' + (grid(have) if have else '<p class="check">None in the box.</p>')
           + f'<h3>Most played in decks built this way ({len(sugg)})</h3>'
           + f'<p class="check">Ranked like the adds: the mean of the share of {nd} Archidekt decks built this way (of {n} recent {T["cmd"].split(",")[0]} decks) and EDHREC\'s theme share. A planeswalker in fewer than 2 of those decks and not on EDHREC\'s page is left out.</p>'
           + (grid(sugg) if sugg else '<p class="check">No planeswalker turns up in decks built this way.</p>') + '<!--/pws-->')
    s = open(path, encoding='utf-8').read()
    if '<!--pws-->' in s:
        s = re.sub(r'(?s)<!--pws-->.*?<!--/pws-->', lambda m: sec, s)
    else:
        # Older pages: the cuts section goes, the planeswalkers take its place.
        s, k = re.subn(r'(?s)<h2>The 15 out</h2>.*?(?=<h2>)', lambda m: sec + '\n', s, count=1)
        if not k: s = s.replace('<h2>Bracket check</h2>', sec + '\n<h2>Bracket check</h2>', 1)
    s = re.sub(r'<li>Cuts: [^<]*</li>\n?', '', s)
    s = s.replace(': 15 in, 15 out</', ': 15 in</')
    open(path, 'w', encoding='utf-8').write(s)

if __name__ == '__main__':
    run(sys.argv[1], sys.argv[2])
