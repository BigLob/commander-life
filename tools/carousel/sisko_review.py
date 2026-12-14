"""Build sisko/review.html: every card shortlisted for the Captain Benjamin Sisko deck on Dec 14, 2026, to review (the user's ask).

Six jobs, each a tab: finishers, board clears and removal (modal cards, so each cast is a dilemma), cards that make the 1/1 red
Officers, token doublers, and cards that make other creatures count as Officers; more tabs by card type and by answer. The user's usual review format (review-template.html): two cards
per row, one page scrolling top to bottom, Yes / Maybe / No (the first version swiped left to right, and the user said no). The lists and why lines are by hand (PICKS); prices, legality and EDHREC's Sisko share are
read on each run. Nothing here is in sisko/deck.md (the script stops if a pick is).
Run from the repo root:  python tools/carousel/sisko_review.py
"""
import manacost
import json, os, re, sys, urllib.parse
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.join(HERE, '..', '..')
sys.path.insert(0, HERE)
from make import get, record
from cut_review import scry

FIN, CLR, REM, OFF, DBL, TYP = 'Finisher', 'Board clear', 'Removal', 'Makes Officers', 'Token doubler', 'Counts as Officers'
JOBS = [('Finishers', FIN), ('Clears', CLR), ('Removal', REM), ('Officers', OFF), ('Doublers', DBL), ('Like Maskwood', TYP)]
M = 'Modal'
# job -> (name, extra tags, why), best first
PICKS = {
 FIN: [
  ("Akroma's Will", [M], 'With Sisko out, both modes: flying, double strike, lifelink, indestructible, protection from all colors.'),
  ('Savage Beating', [M], 'Double strike or a second combat; both for 7 mana.'),
  ('Boros Charm', [M], '4 to the face, double strike, or your board survives a wipe.'),
  ("Caesar, Legion's Emperor", [M], 'On attack, sacrifice a creature and choose two: one hits an opponent for your token count.'),
  ('Return of the Wildspeaker', [M], '+3/+3 to non-Humans, Officer tokens included, or a big draw.')],
 CLR: [
  ('Austere Command', [M], 'Kill creatures costing 4 or more. Sisko and the Officers live.'),
  ('Split Up', [M], 'Attack first, then destroy every untapped creature.'),
  ('Farewell', [M], 'Exiles everything you name, yours too.'),
  ('Final Showdown', [M], 'Instant wipe for 6 mana; 1 more saves one of your creatures.'),
  ('Perplexing Test', [M], 'Instant. Bounces every nontoken creature; the Officers stay.')],
 REM: [
  ('Abrade', [M], '3 damage to a creature, or destroy an artifact.'),
  ('Untimely Malfunction', [M], 'Destroy an artifact, redirect a spell, or stop two blockers.'),
  ("Sheoldred's Edict", [M], 'Each opponent sacrifices, so hexproof does not help them.'),
  ('Rakdos Charm', [M], 'Destroy an artifact, exile a graveyard, or punish a token player.'),
  ("Archdruid's Charm", [M], 'Removal, or find any creature or land.'),
  ('Casualties of War', [M], 'Up to five things destroyed, one of each type.')],
 OFF: [
  ('Worf, Son of Mogh', [], 'One on your second draw each turn. Other Officers get +1/+1.'),
  ('Captain Janeway, Endgame', [], 'One, and a card, when your Officers connect.'),
  ("M'Ress, Crew Coordinator", [], 'Two per land.'),
  ('Shuttlecraft Galileo', [], 'One per land. At 6 charge, gives up to seven attackers flying.'),
  ('U.S.S. Enterprise-A, Free Spirit', [], 'Three when it enters.'),
  ('Excalbian Gamemaster', [], 'One per differently named land you control.'),
  ('Subspace Anomaly', [], 'Land. Cash it in for two and a land that taps for any color.'),
  ('U.S.S. Cerritos, Following Up', [], 'Two when it enters.'),
  ('Kobayashi Maru Scenario', [M], 'Two, once; the fourth upkeep loses you the game. <b>Two-card combo</b> with Rules of Acquisition in your deck: not for Bracket 3.'),
  ('Georgiou, Terran Emperor', [], 'Ten, once you are at 0 life or less.'),
  ('MACO Strike Team', [], 'One when an opponent targets your creature.'),
  ('Photosynthetic Physician', [], 'One, from the graveyard for 1 green mana.')],
 DBL: [
  ('Anointed Procession', [], 'Doubles every token.'),
  ('Parallel Lives', [], 'Doubles every token.'),
  ('Doubling Season', [], 'Doubles tokens and counters. Our rule: needs a strong planeswalker too (Elspeth, here).'),
  ('Mondrak, Glory Dominus', [], 'Doubles every token. Can make itself indestructible.'),
  ('Renewed Solidarity', [], 'Name Officer: at your end step, copies each Officer token made this turn. Let Sisko resolve first.'),
  ('Ojer Taq, Deepest Foundation', [], 'Triples creature tokens. Comes back as a land when it dies.'),
  ('Exalted Sunborn', [], 'Doubles every token. Warp it for 2 mana to cover one turn, Sisko\'s end step included.'),
  ('Elspeth, Storm Slayer', [], 'Doubles every token. Also makes Soldiers, gives the team flying, and removes a creature.'),
  ('Adrix and Nev, Twincasters', [], 'Doubles every token, with ward 2.'),
  ('Second Harvest', [], 'Instant: copies every token you have.'),
  ('Chatterfang, Squirrel General', [], 'A 1/1 Squirrel beside every token.'),
  ('Queen Allenal of Ruadach', [], 'One extra 1/1 Soldier each time you make creature tokens.'),
 ],
 # Dec 14, 2026, the user's ask: more like Maskwood Nexus (every creature counts as an Officer)
 TYP: [
  ('Maskwood Nexus', [], 'All your creatures are Officers, and it makes a 2/2 each turn.'),
  ('Arcane Adaptation', [], 'Name Officer: all your creatures are Officers. The cheapest that always works.'),
  ('Leyline of Transformation', [], 'Same as Arcane Adaptation for 1 more, but free if it is in your opening hand.'),
  ('Xenograft', [], 'Name Officer: all your creatures are Officers. 5 mana.'),
  ('Mirror Entity', [], 'Pay X: your whole team is X/X and every creature type this turn. A finisher too. X=0 kills your team.'),
  ('Roaming Throne', [], 'Name Officer: triggers of your other Officers happen twice, Sisko\'s end step included.'),
  ('Springleaf Parade', [], 'Makes X 1/1s that count as Officers, and every creature token you have taps for any color.'),
  ('Black Market Connections', [M], 'A dilemma every turn; one mode makes a 3/2 that counts as an Officer.'),
  ('Metallic Mimic', [], 'Name Officer: it is one, and each other Officer enters with a +1/+1 counter.'),
  ('Adaptive Automaton', [], 'Name Officer: it is one, and your other Officers get +1/+1.'),
  ('Rukarumel, Biologist', [], 'Name Officer: your nontoken creatures are Officers. Tokens are left out.')],
}

def main():
    deck = open(os.path.join(ROOT, 'sisko', 'deck.md'), encoding='utf-8').read()
    names = [p[0] for l in PICKS.values() for p in l]
    assert len(names) == len(set(names)), 'a pick is listed twice'
    assert not [n for n in names if re.search(r'^- ' + re.escape(n) + r'( [{(]|$)', deck, re.M)], 'already in the deck'
    ed = json.loads(get('https://json.edhrec.com/pages/commanders/captain-benjamin-sisko.json'))['container']['json_dict']
    share = {c['name']: c['num_decks'] / c['potential_decks'] for l in ed['cardlists'] for c in l['cardviews'] if c.get('potential_decks')}
    cards = scry(names)
    ALL = []
    for job, rows in PICKS.items():
        for n, tags, why in rows:
            c = cards[n]
            r = record(1, c)  # flags "Not Commander-legal" itself (house rule)
            gc = bool(c.get('game_changer'))
            if gc: r['note'] = ' · '.join(filter(None, [r.get('note'), 'Game Changer']))
            s = share.get(n, share.get(c['name']))
            r.update(k=[job] + tags + (['Game Changer'] if gc else []), r=len(ALL) + 1, x=0, y=why,
                     o=' · '.join([job] + tags + [f'in {round(s * 100)}% of Sisko decks' if s else "not on EDHREC's Sisko page"]),
                     u='https://scryfall.com/search?q=' + urllib.parse.quote(f'!"{n}"'))
            ALL.append(r)
    t = open(os.path.join(HERE, 'review-template.html'), encoding='utf-8').read()
    js = lambda v: json.dumps(v, ensure_ascii=False, separators=(',', ':'))
    for a, b in [("/*SLUG*/''", js('sisko-review')), ("/*BACK*/''", js('../links.html')), ('/*JOBS*/[]', js(JOBS)),
                 ('/*ALL*/[]', js(manacost.fill(ALL)))]:
        assert t.count(a) == 1, a
        t = t.replace(a, b)
    t = t.replace('__TITLE__', 'Sisko: cards to review')
    open(os.path.join(ROOT, 'sisko', 'review.html'), 'w', encoding='utf-8', newline='\n').write(t)
    # Bracket 3 check: no two-card combos among the picks and the deck
    have = set(names) | {re.sub(r' [{(].*', '', l[2:]) for l in deck.split('\n') if l.startswith('- ')} | {'Captain Benjamin Sisko', 'Riku of Many Paths'}
    B = json.load(open(os.path.join(ROOT, 'brackets', 'lists.json'), encoding='utf-8'))
    for c in B['twoCardCombos']:
        if {c['a'].split(' // ')[0], c['b'].split(' // ')[0]} <= have: print('  combo:', c['a'], '+', c['b'], '|', c['r'])
    print(len(ALL), 'cards;', {j: len(l) for j, l in PICKS.items()}, '; notes:', [(r['n'], r['note']) for r in ALL if r.get('note')],
          f'; ${sum(r["p"] or 0 for r in ALL):.2f}')

if __name__ == '__main__': main()
