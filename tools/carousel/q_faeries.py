"""Build q-faeries.html: a blue Faerie deck led by Q, Your Illustrious Host, to review (the user's ask, Dec 30, 2026).

A recommended 100 (Bracket 3), then two groups of options. Every spell in the 100 but Q is blue (some blue plus another color) or colorless.
Picks and why lines by hand (DECK, MORE); prices, legality, Game Changers, two-card combos and EDHREC's share are read on each run.
The usual review format (review-template.html), with a tab for the 100 alone and counts in copies, so the 100 reads 100.
Run from the repo root:  python tools/carousel/q_faeries.py
"""
import json, os, re, time, urllib.parse
import manacost
from boros_picks import get, prices, rec, cards, slug, EDH, ROOT, HERE, BASICS
CMD = 'Q, Your Illustrious Host'
front = lambda n: n.split(' // ')[0]
SLOW = re.compile(r'enters(?: the battlefield)? tapped\.', re.I)  # house rule: no land that always enters tapped
DECK = {
 'Commander': [(CMD, 'Tap three untapped Faeries: flip to your next nonland card and cast it free. New Faeries can do it right away, and you can do it again for every three.')],
 'Faeries': [
  ('Cloud of Faeries', 'Free: it untaps two lands when it enters.'),
  ('Faerie Seer', 'One mana, and scry 2 sets up the next flip.'),
  ('Spellstutter Sprite', 'Counters a spell. Bigger with each Faerie.'),
  ('Faerie Mastermind', 'Draws when an opponent draws their second card in a turn.'),
  ('Obyra, Dreaming Duelist', 'Each other Faerie entering costs each opponent 1 life, tokens too.'),
  ('Scion of Oona', 'Flash. +1/+1 for the other Faeries, and they can\'t be targeted.'),
  ('Tegwyll, Duke of Splendor', '+1/+1 for the other Faeries, and a card when one dies.'),
  ('Vendilion Clique', "Flash. Takes the best card out of a player's hand."),
  ('Brazen Borrower', 'Bounces a problem, then comes back as a 3/1 flyer.'),
  ("Talion's Messenger", 'Draws, then discards, each time Faeries attack. Grows one of them.'),
  ('Glen Elendra Archmage', 'Counters two noncreature spells.'),
  ('High Fae Trickster', "Everything has flash, so you can play it all on opponents' turns."),
  ('Faerie Artisans', "Copies each creature an opponent plays, one at a time."),
  ('Malleable Impostor', "Copies an opponent's best creature, and it's still a Faerie."),
  ('Sower of Temptation', "Takes an opponent's best creature while it stays out."),
  ('Faerie Harbinger', 'Flash. Puts any Faerie on top of your deck, so Q casts it free.'),
  ('Talion, the Kindly Lord', 'Name a number: opponents lose 2 life and you draw when they hit it.'),
  ('Glen Elendra Liege', '+1/+1 for blue and +1/+1 for black. Oona\'s and Maralen\'s bodies get both.'),
  ('Archmage of Echoes', 'Copies every Faerie you cast, including ones Q flips.'),
  ('Kellan, the Kid', 'Each free cast off Q lets you play a permanent of equal or lower cost from your hand, also free.'),
  ('Maralen, Fae Ascendant', "One free spell each turn from the top of an opponent's deck.")],
 'Token makers': [
  ('Mischievous Mystic', 'A 1/1 Faerie on your second draw each turn.'),
  ('Data, Professor of Humanities', 'Two Faeries on your second draw each turn. In most Q decks.'),
  ('Alela, Cunning Conqueror', "A Faerie for your first spell on each opponent's turn."),
  ('Alela, Artful Provocateur', 'A Faerie for every artifact or enchantment you cast.'),
  ('Faebloom Trick', 'Two Faeries at instant speed, and it taps a creature.'),
  ('Faerie Formation', 'Four mana: a Faerie and a card, as often as you can pay.'),
  ('Oona, Queen of the Fae', 'Your mana sink. Big mana makes a swarm.'),
  ('Shadow Puppeteers', 'Three Faeries in one card, so one more flip. Attackers can become 4/4s.'),
  ('Notorious Throng', 'A Faerie for each damage dealt to opponents this turn. For its Rogue cost, also an extra turn, the only one in the deck.'),
  ("Glen Elendra's Answer", "Counters everything opponents have waiting, and makes a Faerie for each."),
  ('Faerie Slumber Party', 'Bounces every creature, yours too, then hands you up to six Faeries.')],
 'Big flips': [
  ('Agent of Treachery', 'Steals the best permanent on the table.'),
  ('Consecrated Sphinx', 'Two cards each time an opponent draws one.'),
  ("Mind's Dilation", "A free spell off an opponent's deck on most turns."),
  ("Aminatou's Augury", 'Eight cards deep, and one free spell of each type.'),
  ('Portal to Phyrexia', 'Each opponent sacrifices three creatures. Then you get one from any graveyard each turn.')],
 'Q engine': [
  ('Murkfiend Liege', "Untaps your blue Faeries on every other player's turn, so Q flips on each turn. Also +1/+1."),
  ('Maskwood Nexus', 'Every creature you control is a Faerie, Q included.'),
  ("Sensei's Divining Top", 'Look at the top three and set what Q hits.'),
  ('Scroll Rack', 'Puts the big spells stuck in your hand on top for Q.'),
  ('Brainstorm', 'Draw three, then put a big spell on top for Q.'),
  ('Ponder', 'Sets the top three, or shuffles them away.')],
 'Draw and anthems': [
  ('Kindred Discovery', 'A card for every Faerie that enters or attacks.'),
  ('Reconnaissance Mission', 'A card for each creature that connects. Yours all fly.'),
  ('Distant Melody', 'A card for each Faerie.'),
  ('Skullclamp', 'One mana turns a 1/1 token into two cards.'),
  ('Favorable Winds', '+1/+1 for all your flyers, for two mana.')],
 'Answers': [
  ('Counterspell', 'Counters anything.'),
  ('Spell Stutter', 'Counters unless they pay 2, plus 1 for each Faerie.'),
  ('Swan Song', 'One mana against an instant, sorcery or enchantment.'),
  ('Rapid Hybridization', 'One mana to destroy a creature. Its owner gets a 3/3.'),
  ('Cyclonic Rift', "Cast with overload, it clears opponents' boards. A free cast off Q only bounces one."),
  ('Raise the Palisade', 'Name Faerie: every other creature goes home. So does Q, without Maskwood Nexus.')],
 'Mana': [
  ('Maraleaf Pixie', 'A Faerie that taps for green or blue.'),
  ('Pixie Illusionist', 'A one-mana Faerie that turns a land into any basic type, to fix for Q.'),
  ('Sol Ring', 'Two mana for one.'),
  ('Arcane Signet', "Any of Q's five colors."),
  ('Fellwar Stone', "Any color opponents' lands make."),
  ('Chromatic Lantern', 'Every land taps for any color, so Q is always castable.'),
  ('Firdoch Core', "Any color. It's every type, so it also counts as a Faerie to tap for Q."),
  ('Patchwork Banner', 'Any color, and +1/+1 for Faeries.')],
 'Lands': [
  ('Command Tower', 'Any color.'), ('City of Brass', 'Any color. 1 damage each time.'), ('Mana Confluence', 'Any color. 1 life each time.'),
  ('Exotic Orchard', "Any color opponents' lands make."), ('Reflecting Pool', 'Copies the colors of your other lands.'),
  ('Starting Town', 'Untapped on turns 1 to 3. Any color for 1 life.'),
  ('Plaza of Heroes', 'Any color for Q and your other legends.'),
  ('Cascading Cataracts', "Five mana becomes one of each color: exactly Q's cost."),
  ('Secluded Courtyard', 'Any color for Faerie creatures and their abilities. Not for Q.'),
  ('Cavern of Souls', "Any color for Faerie creatures, and they can't be countered. Not for Q."),
  ('Eclipsed Realms', 'Any color for Faerie spells and abilities. Not for Q.'),
  ('Three Tree City', 'One mana for each Faerie creature you have.'),
  ('Secluded Glen', 'Blue or black, untapped if you show a Faerie.'),
  ('Tundra', 'White or blue. Any of the four fetches can find it.'), ('Underground Sea', 'Blue or black. Any of the four fetches can find it.'),
  ('Volcanic Island', 'Blue or red. Any of the four fetches can find it.'), ('Tropical Island', 'Green or blue. Any of the four fetches can find it.'),
  ('Flooded Strand', 'Finds any of the four duals. Shuffles after Brainstorm.'), ('Polluted Delta', 'Finds any of the four duals. Shuffles after Brainstorm.'),
  ('Scalding Tarn', 'Finds any of the four duals. Shuffles after Brainstorm.'), ('Misty Rainforest', 'Finds any of the four duals. Shuffles after Brainstorm.'),
  ('Otawara, Soaring City', 'Blue land that can bounce something instead.'),
  ('Mutavault', 'Every creature type for one mana, so a spare Faerie to tap.'),
  ('Island', 'Most of the deck is blue.', 14)]}
MORE = {
 'More blue': [
  ('Rhystic Study', 'Opponents pay 1 more or you draw.'),
  ('Reflections of Littjara', 'Name Faerie: every Faerie spell comes with a copy.'),
  ('Omniscience', 'The biggest flip: your whole hand is free.'),
  ('La Forge, Thoughtful as Ever', 'Makes Faeries for permanents you put counters on this turn. Needs counter cards.'),
  ('Jean-Luc, Mon Capitaine', 'Faeries enter with +1/+1 counters for each creature type you have.'),
  ('Improbable Alliance', 'A Faerie on your second draw each turn. Blue-red.'),
  ('Elminster', 'White-blue. Draws and scries, or exiles your top card for as many Faerie Dragons as it costs.'),
  ('Stolen by the Fae', 'Bounce a creature, make that many Faeries. Bad off Q, where X is 0.'),
  ('Feywild Visitor', 'Q makes a Faerie Dragon each time your nontoken creatures connect.'),
  ('Intruder Alarm', 'Every creature entering untaps your Faeries, so token makers keep Q going. Opponents get it too, and it can go infinite.'),
  ('Nymris, Oona\'s Trickster', "Digs two cards on your first spell each opponent's turn."),
  ('Mistbind Clique', "Taps all of a player's lands on their upkeep."),
  ('Glen Elendra Guardian', 'Flash. Counters a noncreature spell, but its caster draws.'),
  ('Halo Forager', "Casts an instant or sorcery from any graveyard."),
  ('Voracious Tome-Skimmer', "A card for 1 life when you cast on an opponent's turn."),
  ('Hypnotic Sprite', 'A counterspell, then a flyer.'),
  ('Sprite Noble', 'Taps to give your other flyers +1/+0.'),
  ('Coastal Piracy', 'A second Reconnaissance Mission.')],
 'Other colors': [
  ('Bitterblossom', 'Black. A Faerie every turn for 1 life, and the card itself is a Faerie to tap for Q. In most Q decks.'),
  ('Bitterbloom Bearer', 'Black. Bitterblossom as a flash creature.'),
  ('Troi, Winging It', 'White. A Faerie when an opponent draws on your turn.'),
  ('Worf, Still Not Merry', 'Red-white. A Faerie for each non-Faerie attacker.'),
  ('Ancient Gold Dragon', 'White. A hit makes up to 20 Faerie Dragons. A great flip.'),
  ('Drumbellower', "White. Untaps your creatures on each other player's turn, so Q flips every turn."),
  ('Seedborn Muse', "Green. Untaps everything on each other player's turn."),
  ('Faerie Bladecrafter', 'Black. Grows as Faeries connect, then drains the table.'),
  ("Oona's Blackguard", 'Black. Your other Rogues enter with a +1/+1 counter, black Faerie tokens included, and hits make opponents discard.'),
  ('Rankle, Master of Pranks', 'Black. Haste flyer: discard, draw or sacrifice when it hits.'),
  ('Kindred Dominance', 'Black. Name Faerie and destroy everything else.'),
  ('Bloom Tender', 'Green. Makes all five colors once Q is out.')]}

def main():
    page = get(f'{EDH}/commanders/{slug(CMD)}.json')['container']['json_dict']; decks = page['card']['num_decks']
    share = {}
    for l in page['cardlists']:
        for v in l['cardviews']:
            if v.get('potential_decks'): share.setdefault(front(v['name']), v['num_decks'] / v['potential_decks'])
    lst = [(p[0], p[1], p[2] if len(p) > 2 else 1, job, x) for x, D in ((0, DECK), (1, MORE)) for job, ps in D.items() for p in ps]
    names = [l[0] for l in lst]; assert len(set(names)) == len(names), [n for n in names if names.count(n) > 1]
    size = sum(l[2] for l in lst if not l[4]); assert size == 100, size
    C = cards(names); prices(names)
    B = json.load(open(os.path.join(ROOT, 'brackets', 'lists.json'), encoding='utf-8'))
    GC = {front(n) for v in B['gameChangers'].values() for n in v}; have = {front(l[0]) for l in lst if not l[4]}; every = {front(n) for n in names}
    combo = {}
    for c in B['twoCardCombos']:
        a, b = front(c['a']), front(c['b'])
        if {a, b} <= every and (a in have or b in have): combo.setdefault(a, []).append(b); combo.setdefault(b, []).append(a)
    ALL = []
    for n, why, q, job, x in lst:
        c = C[n]; r = rec(n, c, q, [job]); f = front(n)
        if 'Land' in c['type_line'] and SLOW.search(c.get('oracle_text', '')) : print('CHECK tapped land', n)
        r['y'] = (f'{q} copies. ' if q > 1 else '') + why
        r['o'] = f'{decks:,} decks on EDHREC' if n == CMD else f'in {share[f]:.0%} of Q decks' if f in share else '' if n in BASICS else "not on EDHREC's Q page"
        r['note'] = ' · '.join(filter(None, [r.get('note'), 'Game Changer' if f in GC else '', 'Two-card combo with ' + ', '.join(combo[f]) if f in combo else '']))
        r['u'] = 'https://scryfall.com/search?q=' + urllib.parse.quote(f'!"{n}"')
        if x: r['x'] = 1
        ALL.append(r)
    js = lambda v: json.dumps(v, ensure_ascii=False, separators=(',', ':'))
    total = sum((r['p'] or 0) * r['q'] for r in ALL if 'x' not in r); today = time.strftime('%b %d, %Y').replace(' 0', ' ')
    t = open(os.path.join(HERE, 'review-template.html'), encoding='utf-8').read()
    for a, b in [("/*SLUG*/''", js('q-faeries')), ("/*BACK*/''", js('links.html')), ('/*JOBS*/[]', js([[j, j] for j in [*DECK, *MORE] if j != 'Commander'])),
                 ('/*ALL*/[]', js(manacost.fill(ALL))),
                 ("[[0,'all','All',()=>true],", "[[0,'deck','The 100',c=>!c.x],[0,'all','All',()=>true],"), ("tab='all'", "tab='deck'"),
                 ('${ALL.filter(t[3]).length}', '${ALL.filter(t[3]).reduce((a,c)=>a+c.q,0)}'),  # copies, so the deck reads 100
                 ('  <h1>__TITLE__</h1>\n', f'  <h1>Q: blue Faeries</h1>\n  <p class="sub">100 cards · ${total:,.0f} as real cards · Bracket 3 · plus {sum(map(len, MORE.values()))} options · {today}</p>\n'),
                 ('__TITLE__', 'Q: blue Faeries to review')]:
        assert t.count(a) == 1, (t.count(a), a); t = t.replace(a, b)
    open(os.path.join(ROOT, 'q-faeries.html'), 'w', encoding='utf-8', newline='\n').write(t)
    print(len(ALL), 'tiles', f'${total:.2f}', decks, 'decks; no price', [r['n'] for r in ALL if r['p'] is None and r['n'] not in BASICS])
    print('notes', [(r['n'], r['note'], 'option' if 'x' in r else '') for r in ALL if r['note']])
    ET = {front(e['n']) for e in B['extraTurns']}; LD = {front(e['n']) for e in B['massLandDenial']}
    print('extra turns', ET & have, 'land denial', LD & have)
    # every spell in the 100 but Q should be blue or colorless
    for r in ALL:
        if 'x' not in r and r['n'] != CMD and 'Land' not in r['t'] and r['c'] and 'U' not in r['c']: print('NOT BLUE', r['n'], r['c'])
    print([(r['n'], r['p']) for r in ALL if 'x' not in r and (r['p'] or 0) > 40])

if __name__ == '__main__': main()
