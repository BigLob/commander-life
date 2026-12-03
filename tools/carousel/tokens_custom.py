"""Build tokens-custom.html: custom-framed, full-color tokens for the tokens we still need, one deck at a time,
as double-sided print-and-cut cards (9 per US Letter sheet at 2.5 x 3.5 in). Each card pairs two kinds the SAME deck
needs (Dec 3, 2026, the user's ask: a 2-for-1 inside a deck, never across decks); a deck's odd one out gets the deck's
crest on its back. Art is Scryfall's art_crop for the token's printing (saved in tokens-art/), framed by our own design
(colors by the token's color, name bar, art window, type line, rules box, P/T plate, illustrator credit).
Pages run front, back, front, back; each back page is the front mirrored left to right (flip on the long edge).
Cards stay 0.25 in inside the paper's edge. The PDF is printed from http://localhost with Playwright.
Run from the repo root:  python3 tools/carousel/tokens_custom.py
"""
import html, json, os, re, subprocess, time, urllib.parse, urllib.request

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..')
ART = os.path.join(ROOT, 'tokens-art')
os.makedirs(ART, exist_ok=True)

# name -> (set, collector number): the printings on the master token list (tokens-print.txt)
T = {
    'Squirrel': ('tmh2', 11), 'Fish': ('tblb', 7), 'Spider': ('tdsc', 16), 'Pest': ('tsoc', 23), 'Saproling': ('tsoc', 18),
    'Angel': ('tdsc', 2), 'Angel (vigilance)': ('tmh1', 2), 'Spirit (flying)': ('tcmr', 3), 'Bird': ('tgk2', 1),
    'Monster': ('twoe', 15), 'Sorcerer': ('twoe', 15), 'Soldier': ('tdmu', 4),
    'Zombie': ('tmic', 5), 'Zombie Rogue': ('totj', 15), 'Zombie (decayed)': ('tmid', 5), 'Zombie (blue)': ('tvow', 5),
    'Plant': ('tecc', 5), 'Zombie (white)': ('tdrc', 3), 'Spirit (red-white)': ('tlci', 14), 'Spirit': ('tneo', 2),
    'Construct': ('tmh2', 16), 'Aetherborn': ('tm3c', 9), 'Golem': ('tmh3', 32), 'Myr': ('tsoc', 8),
    'Survivor': ('tc18', 12), 'Kobolds': ('tfrc', 10), 'Kor Ally': ('tcmm', 64), 'Insect': ('tfrc', 2),
}
CREST = 'crest'
# (deck, deck art key or None, [(front, back), ...]); the back CREST means the deck's crest
DECKS = [
    ('Squirreled Away', 'name:Chatterfang, Squirrel General', [('Squirrel', 'Fish')]),
    ("Lenn's Chatterfang", 'name:Camellia, the Seedmiser', [('Squirrel', 'Fish'), ('Spider', 'Pest'), ('Saproling', CREST)]),
    ('First Flight', 'uw', [('Angel', 'Angel (vigilance)'), ('Spirit (flying)', 'Bird')]),
    ('Silverquill Influence', 'sq', [('Monster', 'Sorcerer'), ('Angel', CREST)]),
    ('Token Triumph', 'gw', [('Angel (vigilance)', 'Soldier')]),
    ('Eternal Might', 'em', [('Zombie', 'Zombie Rogue'), ('Zombie (decayed)', CREST)]),
    ('Grave Danger', 'bu', [('Zombie', 'Zombie (blue)'), ('Zombie (decayed)', CREST)]),
    ('Landing Party', 'sp', [('Plant', 'Zombie')]),
    ('Lorehold Spirit', 'lh', [('Zombie (white)', 'Spirit (red-white)'), ('Spirit', 'Construct')]),
    ('Living Energy', 'le', [('Aetherborn', 'Golem'), ('Myr', CREST)]),
    ('Chaos Incarnate', 'rb', [('Survivor', CREST)]),
    ('Jace planeswalkers', 'name:Jace, Multiverse Architect', [('Kobolds', 'Kor Ally'), ('Insect', CREST)]),
    ('We Are the Borg', 'bq', [('Construct', CREST)]),
    ('Sheoldred', 'name:Sheoldred, the Apocalypse', [('Construct', CREST)]),
]

def get(url, dest=None):
    for i in range(5):
        try:
            req = urllib.request.Request(url, headers={'User-Agent': 'commander-life-tokens', 'Accept': '*/*'})
            data = urllib.request.urlopen(req, timeout=60).read()
            if dest:
                open(dest, 'wb').write(data)
            return data
        except Exception as e:
            time.sleep(2 + i * 2)
            err = e
    raise err

def card(name):
    s, n = T[name]
    cache = os.path.join(ART, f'{s}{n}.json')
    if not os.path.exists(cache):
        open(cache, 'wb').write(get(f'https://api.scryfall.com/cards/{s}/{n}'))
        time.sleep(0.12)
    c = json.load(open(cache, encoding='utf-8'))
    f = c
    if c.get('card_faces'):  # Monster // Sorcerer: one scan of both Roles, so text comes from each face
        f = dict(c['card_faces'][1 if name == 'Sorcerer' else 0])
        f['image_uris'] = c.get('image_uris') or f.get('image_uris')
    key = f'{s}{n}' + ('b' if name == 'Sorcerer' else '')
    path = os.path.join(ART, key + '.jpg')
    if not os.path.exists(path) and not c.get('card_faces'):
        get(f['image_uris']['art_crop'], path)
        time.sleep(0.12)
    return {'role': bool(c.get('card_faces')), 'zoom': (s, n) in (('tmh1', 2), ('tgk2', 1)), 'key': key, 'name': f.get('name', c['name']), 'type': f.get('type_line', ''), 'text': f.get('oracle_text', ''),
            'pt': (f.get('power') + '/' + f.get('toughness')) if f.get('power') is not None else '',
            'colors': f.get('colors') or c.get('colors') or [], 'artist': f.get('artist', c.get('artist', '')),
            'set': s.upper(), 'num': n}

def theme(c):
    cols = c['colors']
    if len(cols) > 1: return 'gold'
    if cols: return {'W': 'w', 'U': 'u', 'B': 'b', 'R': 'r', 'G': 'g'}[cols[0]]
    return 'art' if 'Artifact' in c['type'] else 'c'

def rules(t):
    t = html.escape(t)
    t = re.sub(r'\(([^)]*)\)', r'<i>(\1)</i>', t)
    return t.replace('\n', '<br>')

def face(c, deck):
    if c == CREST: return None
    pt = f'<div class="pt">{c["pt"]}</div>' if c['pt'] else ''
    if c['role']:
        art = f'<div class="art role"><b>{html.escape(c["name"])}</b></div>'
    else:
        art = f'<div class="art{" zoom" if c["zoom"] else ""}" style="background-image:url(tokens-art/{c["key"]}.jpg)"></div>'
    ty = c['type'].replace('Token ', '')
    return (f'<div class="card t-{theme(c)}"><div class="nm"><span>{html.escape(c["name"])}</span></div>{art}'
            f'<div class="ty"><span>{html.escape(ty)}</span></div>'
            f'<div class="tx"><p>{rules(c["text"])}</p></div>{pt}'
            f'<div class="ft"><span>{html.escape(deck)}</span><span>Token{" · Art: " + html.escape(c["artist"]) if c["artist"] and not c["role"] else ""}</span></div></div>')

def named_art(cardname):
    slug = re.sub(r'\W+', '-', cardname.lower()).strip('-')
    path = os.path.join(ART, 'crest-' + slug + '.jpg')
    if not os.path.exists(path):
        c = json.loads(get('https://api.scryfall.com/cards/named?exact=' + urllib.parse.quote(cardname)))
        get((c.get('image_uris') or c['card_faces'][0]['image_uris'])['art_crop'], path)
    return 'tokens-art/crest-' + slug + '.jpg'

def crest(deck, key):
    if key and key.startswith('name:'): key = named_art(key[5:])
    bg = f'style="background-image:linear-gradient(#0008,#000c),url({key if '/' in key else 'art/' + key + '.jpg'})"' if key else ''
    return (f'<div class="card crest" {bg}><div class="ring"><b>{html.escape(deck)}</b><i>tokens</i></div></div>')

# one list of (front html, back html, deck)
cards = []
for deck, key, pairs in DECKS:
    for a, b in pairs:
        fa = card(a)
        fb = card(b) if b != CREST else CREST
        cards.append((face(fa, deck), face(fb, deck) if fb != CREST else crest(deck, key), deck, a, b))

def cell(h): return h or '<div class="card blank"></div>'
body = ''
sheets = [cards[i:i + 9] for i in range(0, len(cards), 9)]
for n, sheet in enumerate(sheets, 1):
    fr = [cell(c[0]) for c in sheet] + ['<div class="card blank"></div>'] * (9 - len(sheet))
    bk = [cell(c[1]) for c in sheet] + ['<div class="card blank"></div>'] * (9 - len(sheet))
    bk = [bk[r * 3 + 2 - c] for r in range(3) for c in range(3)]  # mirror each row: backs sit behind their fronts
    body += f'<section class="pg">{"".join(fr)}</section><section class="pg">{"".join(bk)}</section>'

board = re.search(r'<!-- app-board-link.*?</script>', open(os.path.join(ROOT, 'xenagos-proxies.html'), encoding='utf-8').read(), re.S).group(0)
css = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'tokens-custom.css'), encoding='utf-8').read()
page = f'''<!doctype html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Custom tokens</title>
{board}
<style>{css}</style></head><body>
<div class="note">Custom tokens for the kinds each deck still needs, {len(cards)} double-sided cards on {len(sheets)} sheets, front then back.
Print double-sided, flip on the long edge, at 100% (Actual size). Each card is a 2-for-1 inside one deck.</div>
{body}</body></html>'''
open(os.path.join(ROOT, 'tokens-custom.html'), 'w', encoding='utf-8').write(page)
print(len(cards), 'cards,', len(sheets), 'sheets')
for c in cards: print(c[2], '|', c[3], '/', c[4])
