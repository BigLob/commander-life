"""Build xenagos-walkers.html: ten planeswalkers for Xenagos, God of Revels to review (the user's ask, Dec 29, 2026), best first.

The usual review format (review-template.html). Picks and why lines by hand (PICKS); prices, legality and EDHREC's share are read on each run.
Run from the repo root:  python tools/carousel/xenagos_walkers.py
"""
import json, os, urllib.parse
import manacost
from boros_picks import get, prices, rec, cards, slug, EDH, ROOT, HERE
from xenagos_average import CMD, front, ours
TOP, MORE = 'Top five', 'Also good'
PICKS = [
 ('Minsc & Boo, Timeless Heroes', TOP, 'Makes a trample, haste Hamster and grows it. Can throw a huge creature for damage, and draws cards if it was a Hamster.'),
 ('Garruk, Primal Hunter', TOP, "Makes a 3/3, or draws cards equal to your biggest creature's power."),
 ('Domri, Anarch of Bolas', TOP, 'Ramp, +1/+0 for the team, and a fight for removal.'),
 ('Xenagos, the Reveler', TOP, 'Makes mana for each creature you have, which suits all your mana creatures.'),
 ('Jeska, Thrice Reborn', TOP, 'One creature deals triple combat damage to an opponent, after Xenagos has doubled its power.'),
 ('Garruk, Curse Breaker', MORE, 'Draws a card whenever a creature with power 4 or more enters. Untaps two lands.'),
 ("Vivien, Monsters' Advocate", MORE, 'Cast creatures off the top of your deck, and find a smaller one when you cast one.'),
 ('Garruk Wildspeaker', MORE, 'Untaps two lands right away. Later, the team gets +3/+3 and trample.'),
 ('Chandra, Flameshaper', MORE, 'Copies your best creature with haste each turn, or makes three mana.'),
 ('Garruk, Caller of Beasts', MORE, 'Digs five cards deep for creatures, or drops a green one for free.')]

def main():
    s = slug(CMD); page = get(f'{EDH}/commanders/{s}.json')['container']['json_dict']
    share = {v['name']: v['num_decks'] / v['potential_decks'] for l in page['cardlists'] for v in l['cardviews'] if v.get('potential_decks')}
    names = [p[0] for p in PICKS]; C = cards(names); prices(names); mine = ours()
    B = json.load(open(os.path.join(ROOT, 'brackets', 'lists.json'), encoding='utf-8')); GC = {front(n) for v in B['gameChangers'].values() for n in v}
    ALL = []
    for n, job, why in PICKS:
        r = rec(n, C[n], 1, [job])
        r['y'] = why; r['o'] = ' · '.join(filter(None, [f'in {share[n]:.0%} of Xenagos decks' if n in share else "not on EDHREC's Xenagos page", 'in our Xenagos deck' if front(n) in mine else '']))
        r['note'] = ' · '.join(filter(None, [r.get('note'), 'Game Changer' if front(n) in GC else '']))
        r['u'] = 'https://scryfall.com/search?q=' + urllib.parse.quote(f'!"{n}"'); ALL.append(r)
    t = open(os.path.join(HERE, 'review-template.html'), encoding='utf-8').read()
    js = lambda v: json.dumps(v, ensure_ascii=False, separators=(',', ':'))
    for a, b in [("/*SLUG*/''", js('xenagos-walkers')), ("/*BACK*/''", js('links.html')), ('/*JOBS*/[]', js([[TOP, TOP], [MORE, MORE]])), ('/*ALL*/[]', js(manacost.fill(ALL)))]:
        assert t.count(a) == 1, a; t = t.replace(a, b)
    open(os.path.join(ROOT, 'xenagos-walkers.html'), 'w', encoding='utf-8', newline='\n').write(t.replace('__TITLE__', 'Xenagos: planeswalkers to review'))
    for r in ALL: print(r['n'], r['mc'], r['p'], r['o'], r['note'])

if __name__ == '__main__': main()
