"""Build ramp/artifacts.html: colorless mana and ramp artifacts to review (the user's ask, Dec 28, 2026):
the shortlist from the 50 most played, plus the next 100.

Every Commander-legal nonland artifact with a colorless identity that makes mana, puts lands onto the battlefield or makes spells
cheaper, in Scryfall's EDHREC order (most played first). The usual review format (review-template.html): scrolls down, Yes / Maybe / No.
Permanent Fast Mana Game Changers (brackets/lists.json) are marked, since Bracket 3 can't run them.
Run from the repo root:  python tools/carousel/mana_artifacts.py
"""
import manacost
import json, os, re, sys, urllib.parse
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.join(HERE, '..', '..')
sys.path.insert(0, HERE)
from make import get, record

# Dec 28, 2026: the user's Yes marks on the first 50 are the shortlist; the other 35 came off and the next 100 went in
SHORT = ['Sol Ring', 'Arcane Signet', 'Fellwar Stone', 'Thought Vessel', 'Mind Stone', "Commander's Sphere", 'Lotus Petal', 'Chromatic Lantern',
         "Ashnod's Altar", 'Thran Dynamo', 'Patchwork Banner', 'Decanter of Endless Water', 'Gilded Lotus', 'Monument to Endurance', 'Caged Sun']
FIRST, N = 50, 150  # ranks shown: the shortlist from the first 50, then 51 to 150
ROCK, BODY, LAND, CUT = 'Mana rock', 'Mana creature', 'Land ramp', 'Cost cutter'
KEPT = 'Shortlist'
JOBS = [('Rocks', ROCK), ('Mana creatures', BODY), ('Lands', LAND), ('Cheaper', CUT), ('Shortlist', KEPT)]

def job(c):
    faces = c.get('card_faces') or [c]
    text = re.sub(r'\([^)]*\)', '', '\n'.join(f.get('oracle_text', '') for f in faces))  # reminder text out
    low = text.lower()
    low = low.replace('would create', 'would')
    mana = re.search(r'\badds? (\{|one |two |three |x |an amount|mana|that much)', low) or re.search(r'(?<!would )create[^.]*treasure token', low)
    land = (re.search(r'search[^.]*library for[^.]*(land|plains|forest|wastes)[^.]*card', low) and 'onto the battlefield' in low) \
        or re.search(r'put (a|up to \w+) land cards? from your hand onto the battlefield', low)
    cut = re.search(r'(spells?|abilities)[^.\n]*costs? \{[0-9x]\} less', re.sub(r'this spell costs[^.]*', '', low))  # not its own discount
    if mana: return BODY if 'Creature' in c['type_line'] else ROCK
    if land: return LAND
    if cut: return CUT

def top():
    url = ('https://api.scryfall.com/cards/search?order=edhrec&q=' +
           urllib.parse.quote('t:artifact -t:land id=c legal:commander game:paper'))
    out = []
    while url and len(out) < N:
        page = json.loads(get(url))
        for c in page['data']:
            j = job(c)
            if j and len(out) < N: out.append((c, j))
        url = page.get('next_page')
    return out

def main():
    B = json.load(open(os.path.join(ROOT, 'brackets', 'lists.json'), encoding='utf-8'))
    gcs = B['gameChangers']
    fast, every = set(gcs['Permanent Fast Mana']), {n for l in gcs.values() for n in l}
    ALL = []
    for rank, (c, j) in enumerate(top(), 1):
        n = c['name']
        if rank <= FIRST and n not in SHORT: continue
        if n in SHORT: j = KEPT
        r = record(1, c)
        note = 'Game Changer: not for Bracket 3 (fast mana)' if n in fast else 'Game Changer' if n in every else ''
        if note: r['note'] = ' · '.join(filter(None, [r.get('note'), note]))
        text = '\n'.join(f.get('oracle_text', '') for f in (c.get('card_faces') or [c]))
        why = re.sub(r'\([^)]*\)', '', text).strip().replace('&', '&amp;').replace('<', '&lt;').replace('\n', '<br>')
        r.update(k=[j], r=rank, x=0, y=why, o=f'#{rank} most played · {j}',
                 u='https://scryfall.com/search?q=' + urllib.parse.quote(f'!"{n}"'))
        ALL.append(r)
    assert sum(r['k'][0] == KEPT for r in ALL) == len(SHORT), 'a shortlisted card is missing'
    order = [k for _, k in JOBS]
    ALL.sort(key=lambda r: (order.index(r['k'][0]), r['r']))
    t = open(os.path.join(HERE, 'review-template.html'), encoding='utf-8').read()
    js = lambda v: json.dumps(v, ensure_ascii=False, separators=(',', ':'))
    for a, b in [("/*SLUG*/''", js('mana-artifacts-review')), ("/*BACK*/''", js('../links.html')), ('/*JOBS*/[]', js(JOBS)),
                 ('/*ALL*/[]', js(manacost.fill(ALL)))]:
        assert t.count(a) == 1, a
        t = t.replace(a, b)
    t = t.replace('__TITLE__', 'Mana artifacts')
    os.makedirs(os.path.join(ROOT, 'ramp'), exist_ok=True)
    open(os.path.join(ROOT, 'ramp', 'artifacts.html'), 'w', encoding='utf-8', newline='\n').write(t)
    for r in sorted(ALL, key=lambda r: r['r']): print(r['r'], r['n'], '|', r['k'][0], '|', r.get('note') or '')

if __name__ == '__main__': main()
