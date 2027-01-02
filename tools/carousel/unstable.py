"""Build unstable.html: 12 example cards from Unstable, 3 per rarity, mythic down to common (the user's ask, Jan 2, 2027).

The usual review format (review-template.html). Picks are by hand, to show what the set is like: a line on each says the joke, and one Contraption
and a host with its augment half are in so its two odd mechanics show. Cards not Commander-legal get the red mark (all 12 are).
Run from the repo root:  python tools/carousel/unstable.py
"""
import html, json, os, re, time, urllib.parse
import manacost
from boros_picks import get, prices, rec, ROOT, HERE
GROUP = {'mythic': 'Mythics', 'rare': 'Rares', 'uncommon': 'Uncommons', 'common': 'Commons'}
PICKS = {  # collector number: the joke
    '136': 'His abilities come from a website, AskUrza.com, which picks one at random',
    '88': 'Its power is infinite',
    '74': 'Open a real booster pack mid-game and keep the creatures in it',
    '26': 'Your library becomes a creature as big as the cards left in it',
    '60': 'Can be in your hand and on the battlefield at the same time',
    '20': 'The rules that make you lose at 0 life, or your creatures die, stop applying to you',
    '31': 'The old Storm Crow joke, with storm',
    '9': 'Half a card: it combines with a host creature, like Adorable Kitten below',
    '184': 'A Contraption: it sits in its own side deck and makes Gnomes each time you crank it',
    '1': 'A host: an augment half, like Half-Kitten, Half- above, can attach to it',
    '8': 'The board game jail: its owner gets out by rolling doubles',
    '54a': 'Last strike: it deals its damage after everyone else',
}

def main():
    url = 'https://api.scryfall.com/cards/search?' + urllib.parse.urlencode({'q': 'e:ust', 'unique': 'prints'}); got = {}
    while url:
        d = get(url); time.sleep(0.3); url = d.get('next_page')
        got.update({c['collector_number']: c for c in d['data']})
    cards = [got[n] for n in PICKS]
    assert [c['rarity'] for c in cards] == [r for r in GROUP for _ in range(3)], [(c['name'], c['rarity']) for c in cards]
    prices([c['name'] for c in cards])
    ALL = []
    for c in cards:
        r = rec(c['name'], c, 1, [GROUP[c['rarity']]])
        r['y'] = html.escape(c['type_line']); r['o'] = html.escape(PICKS[c['collector_number']], quote=False)
        r['x'] = html.escape(c.get('oracle_text', ''), quote=False).replace('\n', '<br>')
        ALL.append(r)
    t = open(os.path.join(HERE, 'review-template.html'), encoding='utf-8').read()
    js = lambda o: json.dumps(o, ensure_ascii=False, separators=(',', ':')).replace('</', '<\\/')
    today = time.strftime('%b %d, %Y').replace(' 0', ' '); title = 'Unstable: 12 example cards'
    for a, b in [("/*SLUG*/''", js('unstable')), ("/*BACK*/''", js('links.html')), ('/*JOBS*/[]', js([[g, g] for g in GROUP.values()])),
                 ('/*ALL*/[]', js(manacost.fill(ALL))),
                 ('  <h1>__TITLE__</h1>\n', f'  <h1>{title}</h1>\n  <p class="sub">Three of each rarity, mythic down to common. Price is the cheapest paper printing, {today}. Tap a card for its text.</p>\n'),
                 ("innerHTML=(c.b?'Tap the card to turn it over. ':'')+", "innerHTML=(c.x?c.x+'<br><br>':'')+(c.b?'Tap the card to turn it over. ':'')+"),
                 ('.pair.all{margin-top:4px}\n', '.pair.all{margin-top:4px}\n/* Long names: cost and price drop to their own line instead of breaking a word */\n.nl{flex-wrap:wrap}.nl .nm{overflow-wrap:break-word}.nl .rt{margin-left:auto}\n#zoom img{max-height:58vh}#zoom p{overflow:auto;max-height:28vh}\n'),
                 ('__TITLE__', title)]:
        assert t.count(a) == 1, (t.count(a), a); t = t.replace(a, b)
    open(os.path.join(ROOT, 'unstable.html'), 'w', encoding='utf-8', newline='\n').write(t)
    for r in ALL: print(r['k'], r['n'], r['p'], r.get('mc'), r.get('note'))

if __name__ == '__main__': main()
