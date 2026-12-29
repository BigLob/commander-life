"""Build lands/types.html: every kind of land, one tile per kind whatever its colors, to approve (the user's ask, Dec 29, 2026).

The user restarted lands: earlier calls on duals, shocks, fetches and the rest don't count here, so nothing is pre-marked and nothing is left out for
them. A cycle (the ten shocks) is one tile showing its most-played land; a land that's one of a kind (Command Tower) is its own tile.
The usual review format (review-template.html). Kinds, members and lines by hand in KINDS, checked against Scryfall on each run (names, legality,
tapped or not). Run from the repo root:  python tools/carousel/land_types.py
"""
import json, os, sys, time, urllib.parse
import manacost
from boros_picks import prices, rec, cards, ROOT, HERE
from land_bank import slow_land
T1, T2, T3, T4, T5, T6 = 'Two colors', 'Two colors, tapped', 'Three colors', 'Any color', 'One color', 'Utility'
PAIRS = 'every color pair'
# (kind, tab, lands (most played first is shown), which colors, what it does)
KINDS = [
 ('Original duals', T1, "Underground Sea|Volcanic Island|Tundra|Tropical Island|Scrubland|Badlands|Bayou|Taiga|Plateau|Savannah", PAIRS, 'Untapped, two basic types, no drawback.'),
 ('Fetch lands', T1, "Polluted Delta|Flooded Strand|Misty Rainforest|Bloodstained Mire|Windswept Heath|Wooded Foothills|Verdant Catacombs|Scalding Tarn|Marsh Flats|Arid Mesa", PAIRS, 'Pay 1 life and sacrifice it: find a land with either basic type. Finds original duals and shocks, so it can fetch other colors too.'),
 ('Shock lands', T1, "Watery Grave|Godless Shrine|Hallowed Fountain|Breeding Pool|Steam Vents|Blood Crypt|Stomping Ground|Overgrown Tomb|Sacred Foundry|Temple Garden", PAIRS, 'Two basic types. Pay 2 life or it enters tapped.'),
 ('Bond lands', T1, "Morphic Pool|Rejuvenating Springs|Training Center|Vault of Champions|Spectator Seating|Luxury Suite|Sea of Clouds|Bountiful Promenade|Undergrowth Stadium|Spire Garden", PAIRS, 'Untapped with two or more opponents.'),
 ('Verges', T1, "Blazemire Verge|Gloomlake Verge|Floodfarm Verge|Hushwood Verge|Thornspire Verge|Bleachbone Verge|Riverpyre Verge|Sunbillow Verge|Wastewood Verge|Willowrush Verge", PAIRS, 'Always untapped. One color right away, the second once you control a matching basic type.'),
 ('Check lands', T1, "Clifftop Retreat|Dragonskull Summit|Isolated Chapel|Glacial Fortress|Drowned Catacomb|Rootbound Crag|Sunpetal Grove|Sulfur Falls|Woodland Cemetery|Hinterland Harbor", PAIRS, 'Untapped if you control a land with either basic type.'),
 ('Slow lands', T1, "Dreamroot Cascade|Stormcarved Coast|Shipwreck Marsh|Deserted Beach|Haunted Ridge|Rockfall Vale|Overgrown Farmland|Shattered Sanctum|Deathcap Glade|Sundown Pass", PAIRS, 'Untapped if you control two or more other lands: good from turn three on.'),
 ('Fast lands', T1, "Blackcleave Cliffs|Seachrome Coast|Concealed Courtyard|Darkslick Shores|Copperline Gorge|Razorverge Thicket|Spirebluff Canal|Blooming Marsh|Inspiring Vantage|Botanical Sanctum", PAIRS, 'Untapped if you control two or fewer other lands: good early, tapped later.'),
 ('Pain lands', T1, "Shivan Reef|Battlefield Forge|Caves of Koilos|Adarkar Wastes|Underground River|Sulfurous Springs|Karplusan Forest|Brushland|Llanowar Wastes|Yavimaya Coast", PAIRS, 'Always untapped. Colorless mana is free; colored mana costs you 1 damage.'),
 ('Battle lands', T1, "Sunken Hollow|Cinder Glade|Smoldering Marsh|Prairie Stream|Canopy Vista|Radiant Summit|Sodden Verdure|Vernal Fen|Scorched Geyser|Eclipsed Steppe", PAIRS, 'Two basic types. Untapped if you control two or more basic lands.'),
 ('Snarls and reveal lands', T1, "Foreboding Ruins|Port Town|Fortified Village|Choked Estuary|Game Trail|Shineshadow Snarl|Frostboil Snarl|Necroblossom Snarl|Furycalm Snarl|Vineglimmer Snarl", PAIRS, 'Untapped if you show a matching basic type from your hand.'),
 ('Pathways', T1, "Clearwater Pathway|Brightclimb Pathway|Blightstep Pathway|Hengegate Pathway|Cragcrown Pathway|Branchloft Pathway|Riverglide Pathway|Darkbore Pathway|Needleverge Pathway|Barkchannel Pathway", PAIRS, 'Always untapped, but you pick one of its two colors when you play it. Two-sided.'),
 ('Filter lands', T1, "Rugged Prairie|Cascade Bluffs|Flooded Grove|Mystic Gate|Sunken Ruins|Graven Cairns|Fire-Lit Thicket|Wooded Bastion|Fetid Heath|Twilight Mire", PAIRS, 'Always untapped. Makes colorless, or turns one mana of either color into two in any mix.'),
 ('Signet lands', T1, "Darkwater Catacombs|Skycloud Expanse|Sungrass Prairie|Shadowblood Ridge|Mossfire Valley|Overflowing Basin|Viridescent Bog|Ferrous Lake|Desolate Mire|Sunscorched Divide", PAIRS, 'Always untapped. Pay 1 and tap for one of each color; makes nothing by itself.'),
 ('Horizon lands', T1, "Fiery Islet|Waterlogged Grove|Sunbaked Canyon|Silent Clearing|Nurturing Peatland|Horizon Canopy", 'six color pairs', 'Always untapped. Pay 1 life for each colored mana; sacrifice it later to draw a card.'),
 ('Tainted lands', T1, "Tainted Wood|Tainted Field|Tainted Peak|Tainted Isle", 'black with each other color', 'Always untapped. Makes colorless, and both colors once you control a Swamp.'),
 ('Surveil lands', T2, "Undercity Sewers|Underground Mortuary|Hedge Maze|Meticulous Archive|Raucous Theater|Commercial District|Lush Portico|Shadowy Backstreet|Thundering Falls|Elegant Parlor", PAIRS, 'Two basic types, and you surveil 1.'),
 ('Bounce lands', T2, "Simic Growth Chamber|Golgari Rot Farm|Dimir Aqueduct|Orzhov Basilica|Izzet Boilerworks|Gruul Turf|Azorius Chancery|Boros Garrison|Rakdos Carnarium|Selesnya Sanctuary", PAIRS, 'Return a land to your hand, then tap for both colors at once.'),
 ('Scry lands', T2, "Temple of Epiphany|Temple of Silence|Temple of Enlightenment|Temple of Deceit|Temple of Malice|Temple of Abandon|Temple of Plenty|Temple of Malady|Temple of Triumph|Temple of Mystery", PAIRS, 'You scry 1.'),
 ('Cycling duals', T2, "Sheltered Thicket|Canyon Slough|Irrigated Farmland|Fetid Pools|Scattered Groves|Glittering Massif|Rain-Slicked Copse|Festering Thicket|Coastal Peak|Umbral Expanse", PAIRS, 'Two basic types. Pay 2 to trade it for a new card.'),
 ('Restless creature lands', T2, "Restless Anchorage|Restless Cottage|Restless Spire|Restless Reef|Restless Ridgeline|Restless Fortress|Restless Bivouac|Restless Prairie|Restless Vents|Restless Vinestalk", PAIRS, 'Turns into a creature that attacks, with a bonus each time.'),
 ('Gain lands', T2, "Scoured Barrens|Jungle Hollow|Bloodfell Caves|Tranquil Cove|Dismal Backwater|Rugged Highlands|Blossoming Sands|Swiftwater Cliffs|Wind-Scarred Crag|Thornwood Falls", PAIRS, 'You gain 1 life.'),
 ('Guildgates', T2, "Simic Guildgate|Golgari Guildgate|Izzet Guildgate|Dimir Guildgate|Boros Guildgate|Orzhov Guildgate|Rakdos Guildgate|Selesnya Guildgate|Azorius Guildgate|Gruul Guildgate", PAIRS, 'Nothing extra. Only for decks that count Gates.'),
 ('Triomes', T3, "Ketria Triome|Jetmir's Garden|Spara's Headquarters|Zagoth Triome|Raffine's Tower|Xander's Lounge|Raugrin Triome|Indatha Triome|Savai Triome|Ziatora's Proving Ground", 'every three-color group', 'Three basic types, so fetches find it. Pay 3 to trade it for a new card.'),
 ('Tri-lands', T3, "Jungle Shrine|Arcane Sanctum|Crumbling Necropolis|Mystic Monastery|Nomad Outpost|Opulent Palace|Frontier Bivouac|Seaside Citadel|Savage Lands|Sandsteppe Citadel", 'every three-color group', 'Three colors, nothing else.'),
 ('Command Tower', T4, "Command Tower", '', "Untapped, any of your commander's colors. In almost every precon already."),
 ('Exotic Orchard', T4, "Exotic Orchard", '', "Untapped. Any color your opponents' lands could make."),
 ('City of Brass and Mana Confluence', T4, "City of Brass|Mana Confluence", '', 'Untapped, any color, but it costs you 1 life each time.'),
 ('Reflecting Pool', T4, "Reflecting Pool", '', 'Untapped. Any type of mana your other lands could make.'),
 ('Creature-type lands', T4, "Cavern of Souls|Secluded Courtyard|Unclaimed Territory", '', 'Untapped. Any color for creatures of one type you name. Cavern also stops them being countered.'),
 ('Three Tree City', T4, "Three Tree City", '', 'Name a creature type: makes one color of mana for each of those creatures you have.'),
 ('Plaza of Heroes', T4, "Plaza of Heroes", '', 'Untapped. Any color for legendary spells, and it can protect a legendary creature.'),
 ('Gemstone Caverns', T4, "Gemstone Caverns", '', "Can start in play if you don't go first, then makes any color. Colorless otherwise."),
 ('Prismatic Vista and Fabled Passage', T4, "Fabled Passage|Prismatic Vista", '', 'Sacrifice it to find any basic. Vista costs 1 life; Passage finds it untapped once you have four lands.'),
 ('Evolving Wilds', T4, "Evolving Wilds|Terramorphic Expanse", '', 'Sacrifice it to find any basic, which enters tapped.'),
 ('Thriving lands', T4, "Thriving Isle|Thriving Heath|Thriving Grove|Thriving Bluff|Thriving Moor", 'one for each color', 'One set color plus one you choose.'),
 ('Channel lands', T5, "Boseiju, Who Endures|Otawara, Soaring City|Takenuma, Abandoned Mire|Eiganjo, Seat of the Empire|Sokenzan, Crucible of Defiance", 'one for each color', 'Untapped, or discard it for a spell: removal, a bounce, a creature back, damage or two Spirits.'),
 ('Spell lands', T5, "Sink into Stupor|Fell the Profane|Malakir Rebirth|Witch Enchanter|Bala Ged Recovery|Disciple of Freyalise|Valakut Awakening|Pinnacle Monk", 'every color; the most played shown', 'A spell on the front, a land on the back. Counts as whichever you need. Two-sided.'),
 ('Artifact lands', T5, "Seat of the Synod|Great Furnace|Ancient Den|Vault of Whispers|Tree of Tales", 'one for each color', 'Untapped, one color, and it counts as an artifact.'),
 ('Castles', T5, "Castle Ardenvale|Castle Garenbrig|Castle Locthwain|Castle Vantress|Castle Embereth", 'one for each color', 'Untapped if you control the matching basic type. Each has a small ability for spare mana.'),
 ('Hideaway lands', T5, "Mosswort Bridge|Windbrisk Heights|Spinerock Knoll|Howltooth Hollow|Shelldock Isle", 'one for each color', 'Hides a card from the top of your deck, cast free later if you meet its condition.'),
 ('Cycling lands', T5, "Forgotten Cave|Barren Moor|Tranquil Thicket|Lonely Sandbar|Secluded Steppe", 'one for each color', 'One color. Pay one mana to trade it for a new card.'),
 ('Urborg and Yavimaya', T5, "Urborg, Tomb of Yawgmoth|Yavimaya, Cradle of Growth", 'black, green', "Makes every land a Swamp (or a Forest) too, opponents' included."),
 ('Big mana lands', T5, "Cabal Coffers|Gaea's Cradle|Serra's Sanctum|Nykthos, Shrine to Nyx", 'black, green, white, any', 'Huge mana if you have enough Swamps, creatures, enchantments or colored symbols in play.'),
 ('Phyrexian Tower', T5, "Phyrexian Tower", 'black', 'Untapped. Sacrifice a creature for two black mana.'),
 ('Fast colorless mana', T6, "Ancient Tomb|Temple of the False God", '', 'Two colorless from one land. Tomb costs you 2 damage each time; Temple needs five lands in play.'),
 ('Reliquary Tower', T6, "Reliquary Tower", '', 'No maximum hand size.'),
 ("Rogue's Passage", T6, "Rogue's Passage", '', 'Pay 4: a creature can\'t be blocked this turn.'),
 ('Card-draw lands', T6, "War Room|Bonders' Enclave|Geier Reach Sanitarium", '', "Turns spare mana into cards."),
 ('Graveyard hate', T6, "Bojuka Bog|Scavenger Grounds", 'black, colorless', "Exiles graveyards. Bog enters tapped and hits one player; Grounds hits everyone's."),
 ('Land removal', T6, "Strip Mine|Ghost Quarter|Field of Ruin|Wasteland|Demolition Field", '', "Destroys an opponent's land. Answers lands like Gaea's Cradle."),
 ('Artifact helpers', T6, "Buried Ruin|Inventors' Fair|Urza's Saga|Darksteel Citadel", '', 'Finds artifacts, brings them back or is one.'),
 ("Karn's Bastion", T6, "Karn's Bastion", '', 'Pay 4: proliferate.'),
 ('High Market', T6, "High Market", '', 'Sacrifice a creature: gain 1 life.'),
 ('Command Beacon', T6, "Command Beacon", '', 'Sacrifice it to put your commander in your hand, skipping the extra cost.'),
 ('Token lands', T6, "Field of the Dead|Fountainport|Westvale Abbey", '', 'Makes creatures. Field of the Dead needs seven differently named lands.'),
 ('Myriad Landscape', T6, "Myriad Landscape", '', 'Pay 2 and sacrifice it: find two basics of the same type.'),
]
front = lambda n: n.split(' // ')[0]

def main():
    KN = [k[0] for k in KINDS]; assert len(KN) == len(set(KN))
    names = list(dict.fromkeys(n for k in KINDS for n in k[2].split('|'))); C = cards(names)
    miss = [n for n in names if n not in C]
    if miss: sys.exit(f'Not on Scryfall: {miss}')
    first = [k[2].split('|')[0] for k in KINDS]; prices(first)
    GC = {front(n) for v in json.load(open(os.path.join(ROOT, 'brackets', 'lists.json'), encoding='utf-8'))['gameChangers'].values() for n in v}
    ALL = []
    for kind, tab, lands, colors, line in KINDS:
        L = lands.split('|'); c = C[L[0]]; r = rec(L[0], c, 1, [tab]); r['n'] = kind; r['y'] = line
        r['o'] = '<br>'.join(filter(None, [f'{len(L)} lands{": " + colors if colors else ""}' if len(L) > 1 else colors, f'Shown: {L[0]}' if L[0] != kind else '']))
        bad = [n for n in L if C[n]['legalities']['commander'] != 'legal']; gc = [n for n in L if n in GC]
        tapped = [n for n in L if slow_land(C[n])] if kind != 'Shock lands' else []
        r['note'] = ' · '.join(filter(None, ['Not Commander-legal: ' + ', '.join(bad) if bad else '', 'Enters or finds tapped' if len(tapped) == len(L) else '',
                                             ('Game Changer' if len(L) == 1 else 'Game Changer: ' + ', '.join(gc)) if gc else '']))
        r['u'] = 'https://scryfall.com/search?q=' + urllib.parse.quote(' or '.join(f'!"{n}"' for n in L)); ALL.append(r)
        print(kind, len(L), '| tapped', len(tapped), '|', r['note'], '|', '' if len(L) != 10 or tab == T3 else len({frozenset(x for x in (C[n].get('produced_mana') or C[n]['color_identity']) if x != 'C') for n in L}), '|', (c.get('oracle_text') or ' // '.join(f.get('oracle_text', '') for f in c.get('card_faces', []))).replace('\n', ' / ')[:230])
    t = open(os.path.join(HERE, 'review-template.html'), encoding='utf-8').read()
    js = lambda v: json.dumps(v, ensure_ascii=False, separators=(',', ':')); title = 'Land types to approve'
    for a, b in [("/*SLUG*/''", js('land-types')), ("/*BACK*/''", js('../links.html')), ('/*JOBS*/[]', js([[x, x] for x in (T1, T2, T3, T4, T5, T6)])), ('/*ALL*/[]', js(ALL)),
                 ('.filter(t=>ALL.some(t[3]))', '.filter(()=>false)'),  # all lands, so no card-type tabs
                 ('  <h1>__TITLE__</h1>\n', f'  <h1>{title}</h1>\n  <p class="sub">{len(ALL)} kinds of land, one tile each whatever the colors. A fresh start: no earlier answers count. The price is for the land shown.</p>\n'),
                 ('.pair.all{margin-top:4px}\n', '.pair.all{margin-top:4px}\n/* Long names: price drops to its own line instead of breaking a word */\n.nl{flex-wrap:wrap}.nl .nm{overflow-wrap:break-word}.nl .rt{margin-left:auto}\n'),
                 ('__TITLE__', title)]:
        assert t.count(a) == 1, (t.count(a), a); t = t.replace(a, b)
    open(os.path.join(ROOT, 'lands', 'types.html'), 'w', encoding='utf-8', newline='\n').write(t)
    print(len(ALL), 'kinds,', len(names), 'lands; no price', [r['n'] for r in ALL if r['p'] is None])

if __name__ == '__main__': main()
