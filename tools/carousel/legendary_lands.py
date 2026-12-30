"""Build lands/legendary.html: every legendary land in Magic, to review (the user's ask, Dec 30, 2026: "just legendary lands. Like all of them").

A card counts when any one of its faces is both legendary and a land, so cards that flip into a legendary land are in (Growing Rites of Itlimoc) and
lands that flip into a legendary creature are not (Westvale Abbey). The user asked for all, so the banned, Un-set, playtest and promo ones are in too, chipped and
in their own tab. Usual review format (review-template.html), most played first in each group. Group and line by hand in SYN, read from the card's text;
a new land with none stops the build. Run from the repo root:  python tools/carousel/legendary_lands.py
"""
import json, os, sys, time, urllib.parse
import manacost
from boros_picks import get, prices, rec, ROOT, HERE
from land_bank import slow_land
front = lambda n: n.split(' // ')[0]
JOBS = ['Mana', 'Cards', 'Graveyard', 'Creatures', 'Removal and damage', 'Tokens', 'Flips into a land', 'Not legal']
M, D, G, C, R, K, F, N = JOBS
SYN = {
 "Urborg, Tomb of Yawgmoth": (M, "Every land is also a Swamp, everyone's included. Makes black by being a Swamp itself."),
 "Yavimaya, Cradle of Growth": (M, "Every land is also a Forest, everyone's included. Makes green by being a Forest itself."),
 "Nykthos, Shrine to Nyx": (M, "Pay 2: mana of one color for each of that color's symbols among your permanents. Best in one or two colors."),
 "Gemstone Caverns": (M, "Can start in play if you don't go first, then makes any color. Colorless otherwise."),
 "Three Tree City": (M, "Name a creature type. Pay 2: one color of mana for each of those creatures you have."),
 "Phyrexian Tower": (M, "Colorless, or sacrifice a creature for two black."),
 "Gaea's Cradle": (M, "One green for each creature you have. Nothing with an empty board."),
 "Serra's Sanctum": (M, "One white for each enchantment you have. Nothing without them."),
 "The Grey Havens": (M, "Scry 1 on entering. Colorless, or any color found among legendary creatures in your graveyard."),
 "Mount Doom": (M, "Pay 1 life for black or red. Can ping every opponent for 1, or sacrifice itself and a legendary artifact to destroy all but two creatures."),
 "Baldur's Gate": (M, "Pay 2: one color of mana for each other Gate you have. Only for Gate decks."),
 "Eye of Ugin": (M, "Makes no mana. Colorless Eldrazi cost 2 less, and for 7 it finds a colorless creature."),
 "Untaidake, the Cloud Keeper": (M, "Pay 2 life for two colorless, for legendary spells only."),
 "Gallifrey Council Chamber": (M, "Surveil 1 on entering. Colorless, or any color for Time Lords and Aliens."),
 "Starfleet Academy": (M, "Pay 5: one color of mana for each creature type among your non-Borg creatures."),
 "Teferi's Isle": (M, "Two blue from one land, but it phases out every other turn."),
 "Flagstones of Trokair": (M, "White mana. When it goes to the graveyard, it finds a Plains, so land destruction costs you nothing."),
 "Boseiju, Who Shelters All": (M, "Pay 2 life for colorless; an instant or sorcery cast with it can't be countered."),
 "Hall of the Bandit Lord": (M, "Pay 3 life for colorless; a creature cast with it gains haste."),
 "Paliano, the High City": (M, "Makes only colors chosen while drafting it, so outside a draft it makes no mana."),
 "Inventors' Fair": (D, "With three artifacts: gain 1 life each upkeep, or pay 4 and sacrifice it to find any artifact."),
 "Minas Tirith": (D, "White. Pay 2 to draw a card on a turn you attacked with two or more creatures. Enters tapped without a legendary creature."),
 "Geier Reach Sanitarium": (D, "Pay 2: every player draws a card, then discards one."),
 "Mikokoro, Center of the Sea": (D, "Pay 2: every player draws a card."),
 "Rivendell": (D, "Blue. Pay 2 to scry 2 while you have a legendary creature. Enters tapped without a legendary creature."),
 "Trenzalore Clocktower": (D, "Blue, and it counts each tap. After twelve, with a Time Lord, shuffle hand and graveyard in and draw seven."),
 "Havengul Laboratory": (D, "Pay 4 for a Clue. Sacrifice three Clues in a turn and it flips, returning a creature from your graveyard."),
 "Takenuma, Abandoned Mire": (G, "Black. Or discard it: mill three, then return a creature or planeswalker to your hand. Cheaper with legendary creatures."),
 "Academy Ruins": (G, "Pay 2: put an artifact from your graveyard on top of your deck."),
 "Hall of Heliod's Generosity": (G, "Pay 2: put an enchantment from your graveyard on top of your deck."),
 "Volrath's Stronghold": (G, "Pay 2: put a creature from your graveyard on top of your deck."),
 "Abstergo Entertainment": (G, "Turns 1 mana into any color. Pay 3 and exile it to return an artifact, legendary or Saga, then exile all graveyards."),
 "Minamo, School at Water's Edge": (C, "Blue. Pay 1 blue to untap any legendary permanent, your commander included."),
 "Shizo, Death's Storehouse": (C, "Black. Pay 1 black to give a legendary creature fear: only artifact or black creatures can block it."),
 "The Black Gate": (C, "Black. Pay 2: a creature can't be blocked by the player with the most life. Pay 3 life or it enters tapped."),
 "Minas Morgul, Dark Fortress": (C, "Black. Pay 4 to give a creature shadow for good, which makes it close to unblockable."),
 "Shinka, the Bloodsoaked Keep": (C, "Red. Pay 1 red to give a legendary creature first strike."),
 "Okina, Temple to the Grandfathers": (C, "Green. Pay 1 green to give a legendary creature +1/+1."),
 "Pendelhaven": (C, "Green, or tap to give a 1/1 creature +1/+2."),
 "Eiganjo Castle": (C, "White. Pay 1 white to prevent 2 damage to a legendary creature."),
 "Yavimaya Hollow": (C, "Pay 1 green to regenerate a creature, saving it from most destroy effects."),
 "Kor Haven": (C, "Pay 2: one attacking creature deals no combat damage this turn."),
 "Miren, the Moaning Well": (C, "Pay 3 and sacrifice a creature: gain life equal to its toughness."),
 "Oboro, Palace in the Clouds": (C, "Blue. Pay 1 to return it to your hand, so you never miss a land drop. Good with landfall."),
 "Urborg": (C, "Black, or tap to take first strike or swampwalk off a creature."),
 "Hammerheim": (C, "Red, or tap to take landwalk off a creature."),
 "Tolaria": (C, "Blue, or take banding off a creature during an upkeep."),
 "Boseiju, Who Endures": (R, "Green. Or discard it: destroy an opponent's artifact, enchantment or nonbasic land; they may find a land. Cheaper with legendary creatures."),
 "Otawara, Soaring City": (R, "Blue. Or discard it: return any nonland permanent but a battle to its owner's hand. Cheaper with legendary creatures."),
 "Eiganjo, Seat of the Empire": (R, "White. Or discard it: 4 damage to an attacking or blocking creature. Cheaper with legendary creatures."),
 "Shivan Gorge": (R, "Pay 3: 1 damage to each opponent."),
 "The Tabernacle at Pendrell Vale": (R, "Makes no mana. Every creature, yours too, dies each upkeep unless its controller pays 1."),
 "Rath's Edge": (R, "Pay 4 and sacrifice a land: 1 damage to anything."),
 "Keldon Necropolis": (R, "Pay 5 and sacrifice a creature: 2 damage to anything."),
 "Sokenzan, Crucible of Defiance": (K, "Red. Or discard it for two 1/1 Spirits with haste. Cheaper with legendary creatures."),
 "Mines of Moria": (K, "Red. Pay 4 and exile three cards from your graveyard for two Treasures. Enters tapped without a legendary creature."),
 "The Shire": (K, "Green. Pay 2 and tap a creature to make a Food. Enters tapped without a legendary creature."),
 "Dark Depths": (K, "Makes no mana. Remove ten counters at 3 mana each for a 20/20 flying, indestructible Marit Lage. Thespian's Stage skips the wait."),
 "Kher Keep": (K, "Pay 2 for a 0/1 Kobold every turn: blockers and sacrifice fodder."),
 "Barad-dûr": (K, "Black. On a turn a creature died, pay double X plus 1 to build an Orc Army by X. Enters tapped without a legendary creature."),
 "Gods' Eye, Gate to the Reikai": (K, "Colorless. Leaves a 1/1 Spirit when it goes to the graveyard."),
 "Tomb of Urami": (K, "Black, with 1 damage to you unless you have an Ogre. Sacrifice all your lands for a 5/5 flying Demon."),
 "Growing Rites of Itlimoc": (F, "Digs four cards for a creature. With four creatures at your end step it becomes a land that taps for one green per creature."),
 "Brass's Tunnel-Grinder": (F, "Swaps your hand for a new one plus a card. After three turns of permanents hitting your graveyard, a red land that gives permanent spells a free discover."),
 "Matzalantli, the Great Door": (F, "Draws and discards each turn. With four permanent types in your graveyard, pay 4: a land that taps for one mana per permanent card there."),
 "Thousand Moons Smithy": (F, "Makes a Gnome as big as your artifacts and creatures. Tap five of them and it becomes a white land that makes more Gnomes."),
 "Storm the Vault": (F, "A Treasure when your creatures connect. With five artifacts it becomes a land that taps for one blue per artifact."),
 "Legion's Landing": (F, "One mana for a 1/1 lifelinker. Attack with three creatures and it becomes a white land that makes more."),
 "Search for Azcanta": (F, "Surveil 1 each upkeep. With seven cards in your graveyard it becomes a blue land that digs four deep for a noncreature spell."),
 "Journey to Eternity": (F, "On a creature: when it dies it comes back, and this becomes an any-color land that returns creatures to play for 5."),
 "Tarrian's Journal": (F, "Sacrifice artifacts or creatures to draw. Discard your hand to flip it: a black land that lets you cast a creature from your graveyard each turn."),
 "The Everflowing Well": (F, "Mill two, draw two. With eight permanent cards in your graveyard it becomes a blue land that copies permanent spells onto your board for a turn."),
 "Welcome to . . .": (F, "Turns opponents' artifacts into Walls, makes a 3/3 Dinosaur, destroys the Walls, then becomes a land that taps for one green per Dinosaur."),
 "Hadana's Climb": (F, "A +1/+1 counter each combat. At three on one creature it becomes an any-color land that gives flying and doubles power."),
 "Arguel's Blood Fast": (F, "Pay 2 mana and 2 life to draw. At 5 life or less it becomes a black land that sacrifices creatures for life."),
 "Azor's Gateway": (F, "Draws and exiles. After five different mana values it becomes a land that taps for mana equal to your life total."),
 "Vance's Blasting Cannons": (F, "A card off the top to cast each turn. Cast three spells in a turn and it becomes a red land that deals 3 to anything."),
 "Profane Procession": (F, "Pay 5 to exile a creature. After three it becomes an any-color land that puts those creatures into play on your side."),
 "Path of Mettle": (F, "Pings creatures without haste, vigilance, first or double strike. Attack with two that have one and it becomes an any-color land that deals 2 to each opponent."),
 "Karakas": (N, "White, or tap to return any legendary creature to hand. Banned because it bounces commanders every turn."),
 "Tolarian Academy": (N, "One blue for each artifact you have. Banned for how fast it is."),
 "Chicago Loop": (N, "Event playtest card. Turns speed into mana, or pay 5 for a creature token."),
 "Fabled Path of Searo Point": (N, "Holiday promo. A Mountain that gives your creatures landwalk for one of each color."),
 "R&D's Secret Lair": (N, "Un-card. Cards are played exactly as printed, ignoring all rules updates."),
 "Rift": (N, "Playtest card. Start the game with it in play for one fewer card in hand."),
 "Southport Keep": (N, "Holiday promo. Makes both colors of a hybrid symbol you have, or becomes a 4/4 flying Dragon for 5."),
 "The Belligerent and Useless Island": (N, "Event playtest card. An Island that is also a Vehicle: crew 2, and it loots when it connects."),
 "The Bird Pool": (N, "Event playtest card. A flying Island Bird you pay 2 to play; with seven cards in hand it draws when tapped for mana."),
 "The Goblin Sparring Grounds": (N, "Event playtest card. Black or red; Goblin spells give experience, and it fights as a Goblin that size. Can be your commander."),
 "The Heron Moon": (N, "Playtest card. Exile opponents' cards; at thirteen it becomes a free copy of Emrakul, the Promised End."),
 "The Magical City, New": (N, "Event playtest card. White, blue or red; grows with legendary spells and can attack. Can be your commander."),
 "The Secret Lair": (N, "Holiday promo. Say the secret word for any color, scry 1 and 1 life."),
 "The Waffle Restaurant": (N, "Event playtest card. A commander for Food decks: give Foods away to draw cards and make Treasures."),
}
APPROVED = {"Urborg, Tomb of Yawgmoth", "Yavimaya, Cradle of Growth", "Three Tree City"}  # land-selections.md, Dec 29, 2026
COLOR = dict(W='White', U='Blue', B='Black', R='Red', G='Green')

def main():
    url = 'https://api.scryfall.com/cards/search?q=' + urllib.parse.quote('t:legendary t:land include:extras') + '&order=edhrec'; L = []
    while url: d = get(url); L += d['data']; url = d.get('next_page'); time.sleep(.2)
    both = lambda c: any('Legendary' in f['type_line'] and 'Land' in f['type_line'] for f in c.get('card_faces') or [c])
    print('left out:', [c['name'] for c in L if not both(c)]); L = [c for c in L if both(c)]
    miss = [c['name'] for c in L if front(c['name']) not in SYN]; gone = set(SYN) - {front(c['name']) for c in L}
    if miss or gone: sys.exit(f'Add a SYN line for: {miss}; not found: {gone}')
    prices([c['name'] for c in L])
    B = json.load(open(os.path.join(ROOT, 'brackets', 'lists.json'), encoding='utf-8')); GC = {front(n) for v in B['gameChangers'].values() for n in v}
    ALL = []
    for c in L:
        n = c['name']; f = front(n); job, line = SYN[f]; leg = c['legalities']['commander']; r = rec(n, c, 1, [job]); r['y'] = line
        assert (job == N) == (leg != 'legal'), (n, leg)
        r['id'] = ''.join(x for x in 'WUBRG' if x in c['color_identity']); rank = c.get('edhrec_rank')
        r['o'] = '<br>'.join(filter(None, [' and '.join(COLOR[x] for x in r['id']) if 0 < len(r['id']) < 5 else 'Five colors' if r['id'] else 'Fits any deck',
                                           f'#{rank:,} most-played card' if rank else '', 'Approved on the land types page' if f in APPROVED else '']))
        r['note'] = ' · '.join(filter(None, ['Not Commander-legal: banned' if leg == 'banned' else 'Not Commander-legal' if leg != 'legal' else '',
                                             'Game Changer' if f in GC else '', 'Enters tapped' if job != F and slow_land(c) else ''])); ALL.append(r)
    ALL.sort(key=lambda r: JOBS.index(r['k'][0]))  # stable, so most played first inside a group
    legal = sum(r['k'][0] != N for r in ALL)
    t = open(os.path.join(HERE, 'review-template.html'), encoding='utf-8').read()
    js = lambda v: json.dumps(v, ensure_ascii=False, separators=(',', ':')); title = 'Every legendary land'
    for a, b in [("/*SLUG*/''", js('legendary-lands')), ("/*BACK*/''", js('../links.html')), ('/*JOBS*/[]', js([[x, x] for x in JOBS])), ('/*ALL*/[]', js(manacost.fill(ALL))),
                 # second row of tabs: the colors a deck needs, in place of card types
                 ("...TYPES.map((t,i)=>[1,'t'+i,t[1],c=>typeOf(c)==i])", "...[['','Any deck'],['W','White'],['U','Blue'],['B','Black'],['R','Red'],['G','Green']].map(([k,l],i)=>[1,'t'+i,l,c=>c.id==k]).concat([[1,'t6','Two or more',c=>c.id.length>1]])"),
                 ('  <h1>__TITLE__</h1>\n', f'  <h1>{title}</h1>\n  <p class="sub">All {len(ALL)}: {legal} you can play in Commander and {len(ALL) - legal} you can\'t, marked in red. Most played first in each group. Tap a card to zoom.</p>\n'),
                 ('.pair.all{margin-top:4px}\n', '.pair.all{margin-top:4px}\n/* Long names: price drops to its own line instead of breaking a word */\n.nl{flex-wrap:wrap}.nl .nm{overflow-wrap:break-word}.nl .rt{margin-left:auto}\n'),
                 ('__TITLE__', title)]:
        assert t.count(a) == 1, (t.count(a), a); t = t.replace(a, b)
    open(os.path.join(ROOT, 'lands', 'legendary.html'), 'w', encoding='utf-8', newline='\n').write(t)
    print(len(ALL), 'lands,', legal, 'legal;', {j: sum(r['k'][0] == j for r in ALL) for j in JOBS}, '\nno price', [r['n'] for r in ALL if r['p'] is None], '\nnotes', [(r['n'], r['note']) for r in ALL if r['note']], '\ncosts', [(r['n'], r.get('mc')) for r in ALL if r.get('mc')])

if __name__ == '__main__': main()
