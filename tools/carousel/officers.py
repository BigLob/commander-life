"""Build sisko/officers.html: every card that makes Officer tokens, then the 100 most-played dilemmas we don't have yet (the user's ask, Jan 1, 2027).

Officer makers: every Commander-legal card whose text creates an Officer token, Sisko himself left out. All of them show; ones already in the
Sisko deck or on a list say so and come last.
Dilemmas: modal cards (Scryfall's is:modal, which covers bullets, Spree, Tiered and the Seasons, and leaves out the Sieges), most played first by
EDHREC rank, leaving out anything in sisko/deck.md, on either print list, in later.txt, already answered on dilemmas.html, or in NO.
The usual review format (review-template.html). WHY and OFF are by hand; the build stops if a card has no line.
A yes that goes on a print list drops its card from the next rebuild and the next most-played card needs a line, so don't rebuild just to refresh prices.
Run from the repo root:  python tools/carousel/officers.py
"""
import html, json, os, re, time, urllib.parse
import manacost
from boros_picks import get, prices, rec, ROOT, HERE
MAKES, DIL = 'Makes Officers', 'Dilemmas'
R, O = 'Again and again', 'One time'
TOP = 100
NO = {"Archdruid's Charm", 'Return of the Wildspeaker'}  # said no on sisko/review.html (Dec 14, 2026)
RANDOM = {'Summon: Magus Sisters'}
SAID = {'Final Showdown'}  # a yes on sisko/review.html that never reached a list
OFF = {
 "M'Ress, Crew Coordinator": 'Two Officers for every land you play.',
 'Shuttlecraft Galileo': 'One per land. At 6 charge it flies, and its attack gives up to seven attackers flying.',
 'U.S.S. Enterprise-A, Free Spirit': 'Three when it enters. At 6 charge: flying and lifelink.',
 'U.S.S. Cerritos, Following Up': 'Two when it enters. Colorless. Flies at 6 charge.',
 'Worf, Son of Mogh': 'One on your second draw each turn. Your other Officers get +1/+1.',
 'Captain Janeway, Endgame': 'One, and a card, whenever your Officers connect.',
 'Excalbian Gamemaster': 'One per differently named land you control. Grows a creature each time one of yours dies.',
 'Georgiou, Terran Emperor': "Ten, each end step you're at 0 life or less. She keeps you from losing for it.",
 'Subspace Anomaly': 'A land. Cash it in for two, plus a land that taps for any color.',
 'MACO Strike Team': 'One whenever an opponent targets one of your creatures.',
 'Photosynthetic Physician': 'One, from your graveyard, for one green mana. Blocks flyers until then.',
 'Kobayashi Maru Scenario': 'Two, once. A dilemma every upkeep, but the fourth one loses you the game.',
 'Captain Jean-Luc Picard': 'One per creature or Spacecraft spell. Your other creatures get +1/+1.',
 'Captain James T. Kirk': 'Entering and attacking is a dilemma; one choice makes an Officer.',
 'Academy Instructor': 'One per noncreature spell.',
 'Make It So': 'One and two cards, or untap something and draw two. A dilemma.',
 'Impossible Choice': 'Its kill mode gives the two Officers to the creature\'s controller. A dilemma.',
}
WHY = {
 'Hullbreaker Horror': (R, 'Every spell you cast: bounce a spell, or bounce a permanent.'),
 'Red Elemental Blast': (O, 'Counter a blue spell, or destroy a blue permanent.'),
 'Pyroblast': (O, 'Counter a blue spell, or destroy a blue permanent.'),
 'Return the Favor': (O, 'Copy a spell or ability, change its target, or both.'),
 'Collective Resistance': (O, 'Any of three: destroy an artifact, destroy an enchantment, protect a creature.'),
 'Cankerbloom': (O, 'Sacrifice it: destroy an artifact, destroy an enchantment, or proliferate.'),
 'Restoration Magic': (O, 'Protect one permanent, protect it and gain 3, or protect everything and gain 6.'),
 'Three Steps Ahead': (O, 'Any of three: counter a spell, copy your artifact or creature, draw two and discard one.'),
 'Great Train Heist': (O, 'Any of three: untap and attack again, +1/+0 and first strike, Treasures for hits on one player.'),
 'Junji, the Midnight Sky': (O, "When it dies: opponents discard two and lose 2, or you take a creature from any graveyard."),
 'Silent Hallcreeper': (R, 'Unblockable. Each hit, a new one: two counters, a card, or become a copy of your creature.'),
 'Drown in the Loch': (O, "Counter a spell or destroy a creature, up to the size of its player's graveyard."),
 'Koma, Cosmos Serpent': (R, 'A 3/3 every upkeep. Sacrifice one: tap and lock a permanent, or make Koma indestructible.'),
 'Null Elemental Blast': (O, 'Counter a multicolored spell, or destroy a multicolored permanent. Costs real {C}.'),
 "Heliod's Intervention": (O, 'Destroy X artifacts and enchantments, or gain twice X life.'),
 'Aether Channeler': (O, 'When it enters: a 1/1 flyer, bounce a permanent, or a card.'),
 'Crux of Fate': (O, 'Destroy all Dragons, or everything that is not a Dragon.'),
 "Smuggler's Surprise": (O, 'Any of three: dig four cards deep, put in two creatures from hand, protect your big creatures.'),
 "Teval's Judgment": (R, 'Cards leave your graveyard: a card, a Treasure or a 2/2, each once a turn.'),
 'Origin of Metalbending': (O, 'Destroy an artifact or enchantment, or a counter and indestructible for your creature.'),
 'Sublime Epiphany': (O, 'Any of five: counter a spell, counter an ability, bounce, copy your creature, draw.'),
 'Lively Dirge': (O, 'Any card into your graveyard, return two cheap creatures, or both.'),
 'Grenzo, Havoc Raiser': (R, 'Each creature that hits a player: goad one of theirs, or take their top card to cast.'),
 'Flame of Anor': (O, 'Draw two, destroy an artifact, or 5 damage to a creature. Two of them with a Wizard.'),
 "Archmage's Charm": (O, 'Counter a spell, draw two, or steal a permanent that costs 1 or less.'),
 'Charming Prince': (O, 'When it enters: scry 2, 3 life, or blink another creature you own.'),
 'Ghalta and Mavren': (R, 'Every attack: one huge attacking Dinosaur, or a 1/1 lifelinker per other attacker.'),
 'Season of Gathering': (O, 'Five points: a counter (1), destroy all artifacts or all enchantments (2), draw by power (3).'),
 'Warping Wail': (O, 'Exile a tiny creature, counter a sorcery, or a 1/1 that gives mana. Costs real {C}.'),
 'Insidious Fungus': (O, 'Sacrifice it: destroy an artifact, destroy an enchantment, or a card and an extra land.'),
 "Kozilek's Command": (O, 'Two of four, all sized by X: mana tokens, scry and draw, exile a creature, exile graveyards. Costs real {C}.'),
 'Will of the Jeskai': (O, 'Everyone may take a new hand of five, or flashback for your graveyard. Both with a commander out.'),
 'Will of the Mardu': (O, "A 1/1 per creature one player has, or damage equal to your creature count. Both with a commander out."),
 'Dawn Charm': (O, 'Stop all combat damage, save a creature, or counter a spell aimed at you.'),
 'Perplexing Test': (O, 'Bounce every token, or every nontoken creature. The second leaves your Officers.'),
 'Silverback Elder': (R, 'Every creature spell: destroy an artifact or enchantment, dig for a land, or 4 life.'),
 'Drown in Dreams': (O, 'Draw X, or mill twice X. Both with a commander out.'),
 'Final Showdown': (O, 'Any of three: strip all abilities, make your creature indestructible, destroy all creatures.'),
 'Season of Weaving': (O, 'Five points: a card (1), copy your artifact or creature (2), bounce every nontoken (3).'),
 'Will of the Abzan': (O, 'Opponents lose their biggest creature and 3 life, or reanimate yours. Both with a commander out.'),
 'Titan of Industry': (O, 'When it enters, two of four: destroy an artifact or enchantment, 5 life, a 4/4, a shield counter.'),
 'Thirsting Roots': (O, 'Find a basic land, or proliferate.'),
 'Your Temple Is Under Attack': (O, 'Your creatures are indestructible, or you and an opponent draw two each.'),
 'Inscription of Abundance': (O, 'Two counters, life equal to your biggest power, or a fight. Any number when kicked.'),
 'Heritage Reclamation': (O, 'Destroy an artifact, destroy an enchantment, or exile a graveyard card and draw.'),
 'Bow of Nylea': (R, 'Once a turn: a counter, 2 damage to a flyer, 3 life, or bottom four graveyard cards. Attackers have deathtouch.'),
 'Eldrazi Confluence': (O, 'Three picks, repeats allowed: +3/-3, blink a permanent, a 1/1 that gives mana. Costs real {C}.'),
 'Kogla and Yidaro': (O, 'When it enters: trample and haste, or a fight.'),
 'Retreat to Kazandu': (R, 'Every land you play: a counter, or 2 life.'),
 'Pip-Boy 3000': (R, 'Each attack: draw and discard, a counter, or untap two lands.'),
 'Voracious Hydra': (O, 'When it enters: double its counters, or fight.'),
 'Twinferno': (O, 'Copy your next instant or sorcery, or give a creature double strike.'),
 'Will of the Sultai': (O, 'Return every land from your graveyard, or a counter per land you control. Both with a commander out.'),
 "Archenemy's Charm": (O, 'Exile a creature or planeswalker, get two back to hand, or two counters and lifelink.'),
 'Cosmogrand Zenith': (R, 'Your second spell each turn: two 1/1s, or a counter on your whole team.'),
 'Savage Beating': (O, 'Double strike for your team, or a second combat. Both for {1}{R} more.'),
 'Tooth and Nail': (O, 'Find two creatures, or put two into play from hand. Both for {2} more.'),
 'Thraben Charm': (O, 'Damage twice your creature count, destroy an enchantment, or exile graveyards.'),
 'Defend the Rider': (O, 'Protect one of your permanents, or make a 1/1 Pilot.'),
 'Power Conduit': (R, 'Once a turn, move a counter: a charge counter on an artifact, or +1/+1 on a creature. Charges Spacecraft.'),
 'Shambling Ghast': (O, 'When it dies: -1/-1 on a creature, or a Treasure.'),
 'Pick Your Poison': (O, 'Each opponent sacrifices an artifact, an enchantment, or a flyer.'),
 'The Mightstone and Weakstone': (O, 'When it enters: two cards, or -5/-5. Then it taps for two, artifacts only.'),
 'Collective Effort': (O, 'Any of three: destroy a big creature, destroy an enchantment, a counter on a whole team. Tap a creature per extra.'),
 'Parapet Thrasher': (R, 'Each Dragon hit, a new one each time: destroy an artifact, 4 to the others, or a card to play.'),
 'Tiller Engine': (R, 'Every land that enters tapped: untap it, or tap down a permanent.'),
 'Naya Charm': (O, "3 damage to a creature, return any graveyard card, or tap a player's whole team."),
 'Breeches, Eager Pillager': (R, 'Each attacking Pirate, a new one each time: a Treasure, stop a blocker, or a card to play.'),
 'Decisive Denial': (O, 'Your creature fights, or counter a noncreature spell unless they pay 3.'),
 'Merciless Eviction': (O, 'Exile all artifacts, all creatures, all enchantments or all planeswalkers.'),
 'Mob Rule': (O, 'Take every big creature, or every small one, and attack with them this turn.'),
 'Charming Scoundrel': (O, 'When it enters: discard and draw, a Treasure, or a Wicked Role.'),
 'See Double': (O, "Copy a spell, or copy a creature. Both if an opponent's graveyard has eight cards."),
 'Fire Magic': (O, 'Pay more for more: 1, 2 or 3 damage to every creature.'),
 'Final Act': (O, 'Any of five: destroy creatures, planeswalkers or battles, exile graveyards, strip opponents\' counters.'),
 'Amazing Acrobatics': (O, 'Counter a spell, tap two creatures, or both.'),
 'Will of the Temur': (O, 'Copy a permanent as a 4/4 flying Dragon, or draw by your highest cost. Both with a commander out.'),
 'The Spear of Leonidas': (R, 'Each attack: double strike, a 3/2 Horse, or discard two and draw two.'),
 'Astarion, the Decadent': (R, 'Every end step: double the life an opponent lost, or the life you gained.'),
 'Oltec Matterweaver': (R, 'Every creature spell: a 1/1 Gnome, or copy an artifact token.'),
 'Rootcast Apprenticeship': (O, 'Three picks, repeats allowed: two counters, copy a token, a 1/1, or an opponent loses an artifact.'),
 'Glorious Sunrise': (R, 'Every combat: +1/+1 and trample, a land that makes {G}{G}{G}, a card, or 3 life.'),
 "Airbender's Reversal": (O, 'Destroy an attacker, or airbend your own creature to save it.'),
 'Suplex': (O, '3 damage to a creature, or exile an artifact.'),
 'Witherbloom Charm': (O, 'Sacrifice something for two cards, 5 life, or destroy a permanent that costs 2 or less.'),
 'Kykar, Zephyr Awakener': (R, 'Every noncreature spell: blink your creature, or a 1/1 flyer.'),
 'Cathartic Pyre': (O, '3 damage to a creature or planeswalker, or trade two cards for two new ones.'),
 "Titania's Command": (O, 'Two of four: exile a graveyard, two lands into play, two 2/2s, two counters on your whole team.'),
 'Season of the Burrow': (O, 'Five points: a 1/1 (1), exile a permanent (2), return a cheap permanent (3).'),
 "Tifa's Limit Break": (O, "Pay more for more: +2/+2, double, or triple a creature's power and toughness."),
 'Destroy Evil': (O, 'Destroy a creature with toughness 4 or more, or an enchantment.'),
 'Kastral, the Windcrested': (R, 'When your Birds connect: put a Bird into play, a counter on each Bird, or a card.'),
 'Prismari Charm': (O, 'Surveil 2 and draw, 1 damage to two targets, or bounce a permanent.'),
 'Cayth, Famed Mechanist': (R, 'Once a turn: copy a token, or proliferate. Your nontoken creatures also make a 1/1 or get a counter.'),
 'Pawpatch Formation': (O, 'Destroy a flyer, destroy an enchantment, or a card and a Food.'),
 'Lost Jitte': (R, 'After a hit, a charge to spend: untap a land, stop a blocker, or a counter.'),
 'You Find Some Prisoners': (O, "Destroy an artifact, or take the best of an opponent's top three cards to play."),
 'Balor': (R, 'Attacks or dies, one each per opponent: draw three and discard three, lose an artifact, damage by hand size.'),
 'Summon: Magus Sisters': (R, 'Three turns, one of three at random: three counters, a shield and 3 life, or a fight.'),
 'Abzan Charm': (O, 'Exile a big creature, two cards for 2 life, or two counters.'),
}

def search(q):
    url = 'https://api.scryfall.com/cards/search?' + urllib.parse.urlencode({'q': q, 'order': 'edhrec'}); out = []
    while url:
        d = get(url); out += d['data']; url = d.get('next_page'); time.sleep(0.3)
    return out

def read(*p): return open(os.path.join(ROOT, *p), encoding='utf-8').read()

def main():
    front = lambda c: c['name'].split(' // ')[0]
    text = lambda c: '\n//\n'.join(f.get('oracle_text', '') for f in c.get('card_faces') or [c])
    deck = {re.sub(r' [{(].*', '', l[2:]) for l in read('sisko', 'deck.md').split('\n') if l.startswith('- ')}
    def printed(t): return {m[1].split(' // ')[0] for m in re.finditer(r'^\d+x? (.+?) \(\w+\) \S+$', t, re.M)}
    second, first = printed(read('second-print-list.txt')), printed(read('archive', 'first-print-list.txt'))
    later = {re.sub(r' \(.*', '', l.split('|')[1].strip()) for l in read('later.txt').split('\n') if re.match(r'\d{4}-', l)}
    t = read('dilemmas.html'); seen = {c['n'].split(' // ')[0] for c in json.JSONDecoder().raw_decode(t[t.index('ALL=[') + 4:])[0]}

    makers = [c for c in search('o:/creates? [^.]*officer creature token/ f:commander') if front(c) != 'Captain Benjamin Sisko']
    assert {front(c) for c in makers} == set(OFF), {front(c) for c in makers} ^ set(OFF)
    where = lambda n: 'In the Sisko deck' if n in deck else 'On the second print list' if n in second else 'On the later list' if n in later else ''
    makers.sort(key=lambda c: (front(c) in deck, front(c) in second, c.get('edhrec_rank') or 10**9))
    out = deck | second | first | later | seen | NO
    pool = [c for c in search('is:modal f:commander') if front(c) not in out]
    pool.sort(key=lambda c: c.get('edhrec_rank') or 10**9); pool = pool[:TOP]
    assert {front(c) for c in pool} == set(WHY), ('no line:', [front(c) for c in pool if front(c) not in WHY], 'not in the 100:', [n for n in WHY if n not in {front(c) for c in pool}])

    prices([c['name'] for c in makers + pool])
    B = json.loads(read('brackets', 'lists.json'))
    have = deck | {'Captain Benjamin Sisko', 'Riku of Many Paths'}; combo = {}
    for x in B['twoCardCombos']:
        a, b = x['a'].split(' // ')[0], x['b'].split(' // ')[0]
        for p, q in ((a, b), (b, a)):
            if q in have: combo.setdefault(p, []).append(q)
    ALL = []; dil = {c['name'] for c in search('is:modal o:officer f:commander')}
    for i, c in enumerate(makers + pool):
        n = front(c); off = i < len(makers)
        kind = (R if n in ('Kobayashi Maru Scenario', 'Captain James T. Kirk') else O if c['name'] in dil else '') if off else WHY[n][0]
        r = rec(c['name'], c, 1, [MAKES if off else DIL]); r['g'] = kind
        r['y'] = html.escape(OFF[n] if off else WHY[n][1])
        r['o'] = html.escape(' · '.join(x for x in ((where(n) or 'New') if off else f'#{i - len(makers) + 1} most played', 'You said yes on the Sisko review' if n in SAID else '', (f'Dilemma, {kind.lower()}' if off else kind) if kind else '') if x))
        r['x'] = html.escape(text(c), quote=False).replace('\n', '<br>')
        flags = [r.get('note'), 'Game Changer' if c.get('game_changer') else '', 'Two-card combo with ' + ', '.join(combo[n]) if n in combo else '',
                 'Picked at random, so it may not count as a dilemma' if n in RANDOM else '']
        if any(flags): r['note'] = ' · '.join(x for x in flags if x)
        ALL.append(r)
    t = open(os.path.join(HERE, 'review-template.html'), encoding='utf-8').read()
    js = lambda o: json.dumps(o, ensure_ascii=False, separators=(',', ':')).replace('</', '<\\/')
    today = time.strftime('%b %d, %Y').replace(' 0', ' '); title = 'Sisko: Officer makers and dilemmas'
    sub = (f'All {len(makers)} other cards that make Officers, then the {len(pool)} most-played dilemmas that aren\'t in the Sisko deck, on a print list or '
           f'the later list, or already answered. Price is the cheapest paper printing, {today}. Tap a card for its text.')
    for a, b in [("/*SLUG*/''", js('sisko-officers')), ("/*BACK*/''", js('../links.html')), ('/*JOBS*/[]', js([['Officers', MAKES], ['Dilemmas', DIL]])),
                 ('/*ALL*/[]', js(manacost.fill(ALL))),
                 ("lab,c=>c.k[0]==k]),\n", "lab,c=>c.k[0]==k]),\n ..." + js([R, O]) + ".map((g,i)=>[0,'g'+i,g,c=>c.g==g]),\n"),
                 ('  <h1>__TITLE__</h1>\n', f'  <h1>{title}</h1>\n  <p class="sub">{html.escape(sub)}</p>\n'),
                 ("innerHTML=(c.b?'Tap the card to turn it over. ':'')+", "innerHTML=(c.x?c.x+'<br><br>':'')+(c.b?'Tap the card to turn it over. ':'')+"),
                 ('.pair.all{margin-top:4px}\n', '.pair.all{margin-top:4px}\n/* Long names: cost and price drop to their own line instead of breaking a word */\n.nl{flex-wrap:wrap}.nl .nm{overflow-wrap:break-word}.nl .rt{margin-left:auto}\n#zoom img{max-height:58vh}#zoom p{overflow:auto;max-height:28vh}\n'),
                 ('__TITLE__', title)]:
        assert t.count(a) == 1, (t.count(a), a); t = t.replace(a, b)
    open(os.path.join(ROOT, 'sisko', 'officers.html'), 'w', encoding='utf-8', newline='\n').write(t)
    print(len(makers), 'makers,', len(pool), 'dilemmas; no price', [r['n'] for r in ALL if r['p'] is None], '; notes', [(r['n'], r['note']) for r in ALL if r.get('note')])
    for r in ALL[:len(makers)]: print(r['n'], '|', r['o'])

if __name__ == '__main__': main()
