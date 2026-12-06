#!/usr/bin/env python3
"""The token check and the master proxy list (the user's ask, Dec 3, 2026).

    python tools/proxy_master.py        (BUYLIST_PRINTS_CACHE=<file> reuses buylist_print.py's printings cache)

1. tokens-added.md: every card we add that makes a token, by deck, and the tokens each deck needs. "Cards we add":
   everything on buylist.txt (decks and singles, not done) and buylist-real.txt, the whole Xenagos deck (xenagos.html's
   Deck tab, our own deck), the Sisko proxy sheet (sisko_proxies.py's CARDS) and Lenn's Chatterfang proxies
   (brews/chatterfang-lenn-proxies.txt). A card that comes stock in the precon it's for is left out (its tokens come in
   the box): for the Chatterfang proxies, that's the Squirreled Away box. A card's tokens come from Scryfall's all_parts
   (component "token": tokens, emblems, the Monarch and other markers). Copy effects (Scryfall's "Copy" helper, embalm
   and eternalize tokens named after the card, replicate, populate, "token that's a copy") make a token that's whatever
   it copies, so they're listed apart. A card whose text mentions a token but that has no token on Scryfall is listed
   under "Care about tokens but make none" (all read by hand: doublers, anthems, payoffs). An emblem Scryfall links
   no token for gets a line saying to write it on a blank card.
2. proxy-master.txt: one paste-in list for the proxy printer, "N Name (SET) number", most copies first: buylist-print.txt
   (the decks-and-singles buy list with its printings and the Dandân deck), the Sisko proxies (Star Trek printing where
   one exists) and Lenn's Chatterfang proxies (traditional art). Printings are picked by buylist_print.py's rules, then
   any swap from the art picker (art_picks.py). Lenn's Chatterfang proxies that are in the Squirreled Away box are left
   off (the user has the precon, Dec 3, 2026). **No tokens** (the user, Dec 5, 2026): they're set aside in tokens-print.txt.
3. tokens-print.txt: the tokens, set aside from the print list (Dec 5, 2026): the Xenagos sheet's faces and one copy of
   each token per deck that needs it, a token taking the printing Scryfall links from the card, one line per kind, most copies first, each with a short
   description after a dot, since two tokens can share a name (two 4/4 Angels, two 2/2 Zombies). A token that's on the
   custom full-color sheet (tokens-custom.pdf, tools/carousel/tokens_custom.py) gets a second dot: how many copies are
   custom cards and the art each uses (source card, artist, file in tokens-art/, crop), read from tokens-art/custom-art.json,
   so the final art pull starts from the art already picked (the user's ask, Dec 3, 2026).
Rerun buylist_print.py first when buylist.txt has changed.
"""
import ast, json, os, re, sys
from collections import OrderedDict, defaultdict

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.join(HERE, '..')
sys.path.insert(0, HERE)
import buylist_print as BP

COPY_TEXT = re.compile(r"replicate|populate|token that's a copy|tokens that are copies|token copy|copy becomes a token|"
                       r"copies become tokens|embalm|eternalize|encore|squad|myriad|create a copy", re.I)
TOKEN_TEXT = re.compile(r'\btokens?\b|\bthe monarch\b|\binitiative\b|\bemblem\b', re.I)


def rd(p):
    return open(os.path.join(ROOT, p), encoding='utf-8').read()


def deck_cards(page):
    s = rd(page)
    i = s.index('const ALL=') + len('const ALL=')
    return json.JSONDecoder().raw_decode(s[i:])[0]


def gather():
    """[(deck, name)] for every card we add, and the Chatterfang proxies found in the Squirreled Away box."""
    out, dandan = [], False
    for f in ('buylist.txt', 'buylist-real.txt'):
        for line in rd(f).splitlines():
            p = [x.strip() for x in line.split('|')]
            if len(p) < 6 or not re.match(r'\d{4}-', p[0]) or re.search(r'\b(got|bought|have|done|cut|set aside|left out)\b', p[5], re.I):
                continue
            if 'Dandân Deck' in p[1]:
                dandan = True
                continue  # listed card by card below (only while its line is live; cut Dec 6, 2026)
            if 'token' in p[5]:
                continue  # the Xenagos token faces themselves
            name = re.sub(r'\s+x\d+\b.*$', '', re.sub(r'\s*\(.*\)$', '', p[1])).strip()
            out.append((p[4], name))
    # A precon's own lands sit in buylist.txt's land bank section as "Land bank: <deck>" (Dec 4, 2026): count them
    # with their deck, so its tokens aren't asked for twice. The shared bank's groups ("Land bank: Azorius ...") stay.
    named = {d for d, _ in out}
    out = [(d[11:] if d.startswith('Land bank: ') and d[11:] in named else d, n) for d, n in out]
    if dandan:
        out += [('Dandân (two-player format)', n) for n in dict.fromkeys(n for n, _, _ in BP.DANDAN)]
    out += [('Xenagos (group hug)', r['n']) for r in deck_cards('xenagos.html')]
    s = rd('tools/carousel/sisko_proxies.py')
    i = s.index('CARDS = [') + len('CARDS = ')
    sisko = ast.literal_eval(s[i:s.index(']', i) + 1])
    out += [('Sisko (proxy sheet)', n) for n in sisko]
    box = {r['n'] for r in deck_cards('decks/squirreled-away.html')}
    chat, inbox = [], []
    for line in rd('brews/chatterfang-lenn-proxies.txt').splitlines():
        m = re.match(r'(\d+) (.+)$', line)
        if m and not line.endswith('.'):  # the header's "92 cards. Bracket 3 only: ..." line isn't a card
            n = m.group(2).strip()
            chat.append(n)
            if n in box:
                inbox.append(n)
            else:
                out.append(("Lenn's Chatterfang (proxies)", n))
    return out, chat, inbox, sisko


def text(c):
    return ' // '.join(f.get('oracle_text', '') for f in c['card_faces']) if c.get('card_faces') else c.get('oracle_text', '')


def stats(t):
    """'1/1 green Squirrel creature' style label for a token."""
    tl = t.get('type_line', '')
    if 'Emblem' in tl:
        return t['name']
    cols = {'W': 'white', 'U': 'blue', 'B': 'black', 'R': 'red', 'G': 'green'}
    col = ' and '.join(cols[c] for c in t.get('colors', [])) or 'colorless'
    pt = f"{t['power']}/{t['toughness']} " if 'power' in t else ''
    kw = ', '.join(t.get('keywords', []))
    return f"{pt}{col} {t['name']} ({tl.replace('Token ', '')}{', ' + kw.lower() if kw else ''})"


def short(t):
    """'4/4 white flying, vigilance Angel creature': enough to tell two tokens of one name apart."""
    if 'Emblem' in t.get('type_line', ''):
        return 'emblem'
    cols = {'W': 'white', 'U': 'blue', 'B': 'black', 'R': 'red', 'G': 'green'}
    col = ' and '.join(cols[c] for c in t.get('colors', [])) or 'colorless'
    pt = f"{t['power']}/{t['toughness']} " if 'power' in t else ''
    kw = ', '.join(k.lower() for k in t.get('keywords', []))
    ty = t.get('type_line', '').replace('Token ', '').split(' — ')[0].lower()
    return f"{pt}{col} {ty}{', ' + kw if kw else ''}"


def custom_notes():
    """(SET, number) -> ' · custom: ...' for the tokens on the custom sheet (tokens-art/custom-art.json)."""
    path = os.path.join(ROOT, 'tokens-art', 'custom-art.json')
    if not os.path.exists(path):
        return {}
    by = defaultdict(list)
    for e in json.load(open(path, encoding='utf-8')):
        by[tuple(e['printing'].split(' ', 1))].append(e)
    out = {}
    for k, es in by.items():
        n = sum(e['copies'] for e in es)  # Monster and Sorcerer: one token, two cards on the sheet
        arts = '; '.join((f"{e['token']}: " if len(es) > 1 else '') + f"art {e['art']} by {e['artist']}, {e['file']}, crop {e['crop']}" for e in es)
        out[k] = f" · custom card ×{n} on tokens-custom.pdf ({', '.join(dict.fromkeys(d for e in es for d in e['decks']))}): {arts}"
        for e in es:  # a two-sided token's sides get their own lines on tokens-print.txt, each with its own note
            out[k + (e['token'],)] = (f" · custom card ×{e['copies']} on tokens-custom.pdf ({', '.join(e['decks'])}): "
                                      f"art {e['art']} by {e['artist']}, {e['file']}, crop {e['crop']}")
    return out


def main():
    added, chat, inbox, sisko = gather()
    names = list(dict.fromkeys(n for _, n in added))
    cards = {}
    for i in range(0, len(names), 75):
        got = BP.get('https://api.scryfall.com/cards/collection', {'identifiers': [{'name': n.split(' // ')[0]} for n in names[i:i + 75]]})
        for c in got['data']:
            cards[c['name'].lower()] = c
            cards[c['name'].split(' // ')[0].lower()] = c
        if got['not_found']:
            print('Not on Scryfall:', got['not_found'])
    card = lambda n: cards.get(n.split(' // ')[0].lower())

    # Every token linked from those cards, fetched once for its stats.
    tid = OrderedDict()
    for n in names:
        c = card(n)
        for p in (c or {}).get('all_parts', []):
            if p['component'] == 'token' and p['name'] != 'Copy' and p['name'] != c['name']:
                tid[p['id']] = None
    ids = list(tid)
    for i in range(0, len(ids), 75):
        for t in BP.get('https://api.scryfall.com/cards/collection', {'identifiers': [{'id': x} for x in ids[i:i + 75]]})['data']:
            tid[t['id']] = t

    # One token per kind, not per printing: Scryfall links each card to its own set's token, so a deck can link five
    # printings of the same 1/1 green Squirrel. Same name, stats, colors, type and text = same token; it takes the
    # printing linked most often (ties: the first seen).
    links = defaultdict(int)
    for n in names:
        for p in (card(n) or {}).get('all_parts', []):
            if p['id'] in tid:
                links[p['id']] += 1
    kind = lambda t: (t['name'], t.get('power'), t.get('toughness'), tuple(t.get('colors', [])), t.get('type_line'), text(t))
    best = {}
    for i, t in tid.items():
        if t and (kind(t) not in best or links[i] > links[best[kind(t)]['id']]):
            best[kind(t)] = t
    for i, t in list(tid.items()):
        if t:
            tid[i] = best[kind(t)]

    decks = OrderedDict()  # deck ->{'cards': [(card, [tokens], copy?)], 'check': [card]}
    for deck, n in added:
        c = card(n)
        if not c:
            continue
        D = decks.setdefault(deck, {'cards': [], 'check': []})
        if any(x[0] == c['name'] for x in D['cards']) or c['name'] in D['check']:
            continue
        toks = [tid[p['id']] for p in c.get('all_parts', []) if p['component'] == 'token' and p['id'] in tid and tid[p['id']]]
        cp = any(p['component'] == 'token' and (p['name'] == 'Copy' or p['name'] == c['name']) for p in c.get('all_parts', [])) \
            or bool(COPY_TEXT.search(text(c)))
        if toks or cp:
            D['cards'].append((c['name'], toks, cp))
        elif re.search(r'emblem with', text(c)):
            # An emblem Scryfall links no token for (read Dec 3, 2026): any blank card with the text written on it.
            e = {'id': 'emblem:' + c['name'], 'name': c['name'].split(' // ')[0] + ' emblem', 'type_line': 'Emblem',
                 'set': 'none', 'collector_number': '(write it on a blank card)'}
            tid[e['id']] = e
            D['cards'].append((c['name'], [e], False))
        elif TOKEN_TEXT.search(text(c)):
            # Doublers, anthems and payoffs: they care about tokens and make none (all read by hand, Dec 3, 2026).
            D['check'].append(c['name'])

    # tokens-added.md
    L = ['# Tokens for the cards we add',
         '',
         'Built by `python tools/proxy_master.py`. Every card we add that makes a token, emblem or marker, by deck: '
         'everything on the buy list (theme picks and their 15 lands, Squirreled Away, singles, the land bank, the sell-list cards, real buys), '
         'the whole Xenagos deck, the Sisko proxy sheet and Lenn\'s Chatterfang proxies. Cards that come stock in the precon they\'re for are left out '
         '(their tokens come in the box). Tokens are Scryfall\'s links from each card. **Copy** means the token is a copy of something, so any card or a '
         'blank "Copy" token stands in. An emblem Scryfall has no token for says so: write it on any blank card. Under each deck, '
         '"Care about tokens but make none" lists the doublers, anthems and payoffs (each read by hand, Dec 3, 2026).',
         '']
    need = OrderedDict()  # (deck, token id) for the master list
    allt = defaultdict(set)
    total_cards = 0
    for deck, D in decks.items():
        if not D['cards'] and not D['check']:
            continue
        L.append(f'## {deck}')
        L.append('')
        if D['cards']:
            tk = OrderedDict()
            for _, toks, _ in D['cards']:
                for t in toks:
                    tk[t['id']] = t
            if tk:
                L.append('Tokens: ' + '; '.join(stats(t) for t in tk.values()) + '.')
                L.append('')
            L.append('| Card | Makes |')
            L.append('| --- | --- |')
            for nm, toks, cp in sorted(D['cards']):
                parts = list(dict.fromkeys(stats(t) for t in toks)) + (['Copy'] if cp else [])
                L.append(f'| {nm} | {"; ".join(parts)} |')
                total_cards += 1
            L.append('')
            for t in tk.values():
                need[(deck, t['id'])] = t
                allt[t['id']].add(deck)
        if D['check']:
            L.append('Care about tokens but make none: ' + '; '.join(sorted(D['check'])) + '.')
            L.append('')
    L += ['## Every token, and the decks that need it', '', '| Token | Printing | Decks |', '| --- | --- | --- |']
    for i in sorted(allt, key=lambda i: (-len(allt[i]), tid[i]['name'])):
        t = tid[i]
        L.append(f"| {stats(t)} | {t['set'].upper()} {t['collector_number']} | {len(allt[i])}: {', '.join(sorted(allt[i]))} |")
    L += ['', f"Squirreled Away box check: {len(inbox)} of Lenn's Chatterfang proxies ({len(chat)}) are in the Squirreled Away precon: "
          + (', '.join(inbox) or 'none') + '. They\'re off the master list and their tokens aren\'t counted above: the user has the precon (Dec 3, 2026).', '']
    open(os.path.join(ROOT, 'tokens-added.md'), 'w', encoding='utf-8', newline='\n').write('\n'.join(L))

    # proxy-master.txt
    lines = OrderedDict()
    for line in rd('buylist-print.txt').splitlines():
        m = re.match(r'(\d+) (.+) \((\w+)\) (\S+)$', line)
        if m:
            lines[(m.group(2), m.group(3), m.group(4))] = lines.get((m.group(2), m.group(3), m.group(4)), 0) + int(m.group(1))
    have = {k[0] for k in lines}
    two = {}  # full "Front // Back" name -> its sides, for two-sided cards (split into one line per side at the end)
    def add(c, n):
        k = (c['name'], c['set'].upper(), c['collector_number'])
        side = BP.sides(c)
        if side != [c['name']]:  # two-sided, or an adventure listed by its front
            two[c['name']] = side
        if c['name'] in have or side[0] in have:  # same card already on the list: add to its line, keep its printing
            x = next(x for x in lines if x[0] in (c['name'], side[0]))
            k = (c['name'], x[1], x[2])
        lines[k] = lines.get(k, 0) + n
    def split(d):  # each side of a two-sided card is its own proxy: one line per side (the user, Dec 3, 2026)
        out = OrderedDict()
        for (name, st, num), n in d.items():
            for side in two.get(name, [name]):
                out[(side, st, num)] = out.get((side, st, num), 0) + n
        return out
    # Lenn's Chatterfang proxies minus the cards in the Squirreled Away box (the user has that precon, Dec 3, 2026).
    more = [(n, True) for n in sisko] + [(n, False) for n in chat if n not in inbox]
    miss = [n for n, _ in more if not card(n)]
    for i in range(0, len(miss), 75):
        for c in BP.get('https://api.scryfall.com/cards/collection', {'identifiers': [{'name': n} for n in miss[i:i + 75]]})['data']:
            cards[c['name'].lower()] = c
    for n, trek in more:
        add(BP.pick(card(n), trek), 1)
    # Tokens merge by kind, not by name (a 4/4 flying Angel isn't a 4/4 flying vigilance Angel): the Xenagos sheet's
    # faces (buylist_print.TOKENS, already in buylist-print.txt) first, then one per deck that needs each kind.
    tokline, label, tlines = {}, {}, OrderedDict()
    xcopies = dict(BP.TOKENS)
    for t in BP.get('https://api.scryfall.com/cards/collection', {'identifiers': [{'id': x} for x, _ in BP.TOKENS]})['data']:
        key = (t['name'], t['set'].upper(), t['collector_number'])
        tokline[kind(t)] = key
        label[key] = short(t)
        tlines[key] = tlines.get(key, 0) + xcopies[t['id']]
        if BP.sides(t) != [t['name']]:
            two[t['name']] = BP.sides(t)
    ntok = 0
    for (deck, i), t in need.items():
        if deck.startswith('Xenagos') or i.startswith('emblem:'):
            continue  # its token sheet is counted above (BP.TOKENS); emblems go on a blank card
        key = tokline.setdefault(kind(t), (t['name'], t['set'].upper(), t['collector_number']))
        if BP.sides(t) != [t['name']]:
            two[t['name']] = BP.sides(t)
        label.setdefault(key, short(t))
        tlines[key] = tlines.get(key, 0) + 1
        ntok += 1
    lines = split(BP.art_picks.remap(lines))
    tlines = split(tlines)
    label = {(side, st, num): lab for (name, st, num), lab in label.items() for side in two.get(name, [name])}
    toks = sorted(((k, tlines[k]) for k in label if k in tlines), key=lambda kv: (-kv[1], kv[0][0]))
    custom = custom_notes()
    note = lambda name, st, num: custom.get((st, num, name), custom.get((st, num), ''))
    open(os.path.join(ROOT, 'tokens-print.txt'), 'w', encoding='utf-8', newline='\n').write(
        ''.join(f'{n} {name} ({st}) {num} · {label[(name, st, num)]}{note(name, st, num)}\n' for (name, st, num), n in toks))
    lost = [k for k in custom if len(k) == 2 and not any((st, num) == k for (_, st, num), _ in toks)]
    if lost:
        print('Custom tokens not on the master list:', lost)
    out = sorted(lines.items(), key=lambda kv: -kv[1])
    open(os.path.join(ROOT, 'proxy-master.txt'), 'w', encoding='utf-8', newline='\n').write(
        ''.join(f'{n} {name} ({s}) {num}\n' for (name, s, num), n in out))
    print(f'{total_cards} token-making cards in {sum(1 for D in decks.values() if D["cards"])} decks, {len(allt)} distinct tokens; '
          f'master list {len(out)} lines, {sum(lines.values())} copies; tokens set aside: {len(toks)} lines, {sum(n for _, n in toks)} copies; '
          f'Chatterfang proxies in the box: {len(inbox)} of {len(chat)}: {inbox}')


if __name__ == '__main__':
    main()
