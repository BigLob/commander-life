"""Build equipment/limit-break.html: the 15 Equipment cards most played with Cloud, Ex-SOLDIER (the Limit Break precon,
Final Fantasy VII, from Final Fantasy Commander 2025) that aren't already in the box. The user's ask, Dec 5, 2026.

Source: EDHREC's commander page for Cloud (json.edhrec.com/pages/commanders/cloud-ex-soldier.json, every card played in at
least ~5% of Cloud decks), kept to Equipment, minus the box's own cards (MTGJSON's deck file), ranked by the share of Cloud
decks playing each. Under each card it also shows the share of decks built from the precon that add it, when EDHREC's
precon page (pages/precon/limit-break.json) lists it. Commander-legal only (house rule); any others are named on the page.
Same carousel as wincons/ (cuts-template.html, caption swapped). We don't own Limit Break (see buying-guide.md).
Run from the repo root:  python3 tools/carousel/equipment.py
"""
import manacost
import datetime, html, json, os, re, sys, urllib.parse
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.join(HERE, '..', '..')
sys.path.insert(0, HERE)
from make import get, record, scryfall
OUT = os.path.join(ROOT, 'equipment')
TOP = 15
SLUG, DECK, PRODUCT, CMD = 'limit-break', 'Limit Break', 'Final Fantasy Commander (2025)', 'Cloud, Ex-SOLDIER'
MTGJSON, EDH_CMD = 'LimitBreakFinalFantasyVii_FIC', 'cloud-ex-soldier'

def main():
    today = datetime.date.today()
    box = json.loads(get(f'https://mtgjson.com/api/v5/decks/{MTGJSON}.json'))['data']
    box = box['commander'] + box['mainBoard']
    own = {c['name'] for c in box}
    box_eq = sorted(c['name'] for c in box if 'Equipment' in c.get('type', ''))
    seen = {}
    for l in json.loads(get(f'https://json.edhrec.com/pages/commanders/{EDH_CMD}.json'))['container']['json_dict']['cardlists']:
        for c in l['cardviews']: seen.setdefault(c['name'], c)
    adds = {}
    for l in json.loads(get(f'https://json.edhrec.com/pages/precon/{SLUG}.json'))['container']['json_dict']['cardlists']:
        if 'Add' in l['header']:
            for c in l['cardviews']: adds[c['name']] = c
    pool = sorted((c for n, c in seen.items() if n not in own), key=lambda c: -c['num_decks'] / c['potential_decks'])
    cards = scryfall([(1, {'name': c['name']}, c['name']) for c in pool])
    decks = max(c['potential_decks'] for c in seen.values())
    ALL, illegal = [], []
    for a, (_, c) in zip(pool, cards):
        if 'Equipment' not in c['type_line']: continue
        if c.get('legalities', {}).get('commander') != 'legal':
            illegal.append(c['name']); continue
        if len(ALL) == TOP: break
        r = record(1, c)
        p = adds.get(c['name'])
        r.update(k=c.get('keywords', []), r=len(ALL) + 1, x=round(a['num_decks'] / a['potential_decks'], 3), d=a['potential_decks'],
                 y=round(p['num_decks'] / p['potential_decks'], 3) if p else None,
                 u='https://scryfall.com/search?q=' + urllib.parse.quote(f'!"{c["name"]}"'))
        ALL.append(r)
    page = f'https://edhrec.com/commanders/{EDH_CMD}'
    srcs = (f'<p><b>Source:</b> <a href="{page}" target="_blank" rel="noopener">EDHREC, {html.escape(CMD)} commander page</a>, read {today:%b} {today.day}, {today.year}: '
            f'every card played in at least about 5% of the {decks:,} Cloud decks EDHREC has found. Kept: Equipment not in the Limit Break box, sorted by the share of Cloud decks playing it. '
            f'"Added to the precon" is the share of decks built from the box that add the card, from <a href="https://edhrec.com/precon/{SLUG}" target="_blank" rel="noopener">EDHREC\'s Limit Break page</a>, where it lists it. '
            f'Card data and prices (cheapest paper printing) from Scryfall.</p>'
            f'<p><b>Already in the box</b> ({len(box_eq)}): {html.escape(", ".join(box_eq))}.</p>'
            + (f'<p><b>Left out, not Commander-legal:</b> {html.escape(", ".join(illegal))}.</p>' if illegal else ''))
    cfg = {'slug': 'equipment-' + SLUG, 'deck': f'{DECK}: top equipment', 'set': PRODUCT, 'cmd': CMD, 'alt': '', 'decks': decks, 'edh': page, 'srcs': srcs,
           'sub': f'{html.escape(PRODUCT)} · <b>{html.escape(CMD)}</b> · the {len(ALL)} Equipment most played with Cloud, not in the box'}
    t = open(os.path.join(HERE, 'cuts-template.html'), encoding='utf-8').read()
    t, k = re.subn(r"function why\(c\)\{return `.*?`\}",
        lambda m: ("function why(c){return `<p class=\"cite\"><b>#${c.r} equipment</b> · in ${pct(c.x)} of ${c.d.toLocaleString('en-US')} Cloud decks"
                   "${c.y!=null?' · added to '+pct(c.y)+' of precons':''} · <a href=\"${CFG.edh}\" target=\"_blank\" rel=\"noopener\">EDHREC</a> · "
                   "<a href=\"${c.u}\" target=\"_blank\" rel=\"noopener\">card text</a></p>`}"), t, count=1, flags=re.S)
    assert k == 1
    t = t.replace('>Most cut first<', '>Most played first<').replace('href="./">‹ Back', 'href="../links.html">‹ Back')
    t = (t.replace('__TITLE__', f'{DECK}: top equipment').replace('/*CFG*/null', json.dumps(cfg, ensure_ascii=False))
          .replace('/*ALL*/[]', json.dumps(manacost.fill(ALL), ensure_ascii=False, separators=(',', ':'))))
    os.makedirs(OUT, exist_ok=True)
    open(os.path.join(OUT, SLUG + '.html'), 'w', encoding='utf-8', newline='\n').write(t)
    print(len(ALL), 'of', decks, 'decks;', ', '.join(f'{c["n"]} {c["x"]:.0%}' for c in ALL), '| illegal:', illegal)

main()
