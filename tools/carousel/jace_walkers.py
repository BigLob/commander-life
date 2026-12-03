"""Jace planeswalkers: a 100-card build of Jace, Multiverse Architect around Jace, Reality Sculptor's 0 (exile all but the
bottom card of each opponent's library once Jaces you control hold 25 or more loyalty counters), for the theme approver
(theme/review.html). The user's ask, Dec 3, 2026: "first tab is the 100 cards you're recommending, next tab is 15 more
cards to pick from, then PW, then GC, Tutor, Wincon, etc as normal".

It's an average-deck entry like Sheoldred (theme_avg.py): 'avg' holds the 100 (keys v:), 'more' the options (o:, 15, then 3 creatures the user asked for), and
theme_avg.extras() adds the PWs, Tutors, GCs and Wincons tabs against the 100. 'rec' tells the page these are Claude's
picks, not EDHREC's average deck. Each card's role is its group on the page; its why line shows in the zoom.

Numbers on the tiles are the share of EDHREC's Empower Jace theme decks for the commander that play the card
(json.edhrec.com/pages/commanders/jace-multiverse-architect/empower-jace.json, 148 decks on Dec 3, 2026), the closest
thing to "decks built this way". The picks were made by hand from that page, its Planeswalkers theme page and card text.

    python tools/carousel/jace_walkers.py          (set THEME_EXTRAS_CACHE on Windows; it defaults to /tmp)
    python tools/carousel/theme_picks.py --index
"""
import json, os, sys, time
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.join(HERE, '..', '..')
sys.path.insert(0, HERE)
from brew import get
import manacost
from theme_extras import cached
from theme_avg import extras
from theme_picks import front, typeline

SLUG, NAME, CMD, IDENT = 'jace-walkers', 'Jace planeswalkers', 'Jace, Multiverse Architect', 'wubr'
THEME = 'empower-jace'
BASICS = {'Plains', 'Island', 'Swamp', 'Mountain'}

# (card, copies, role, why). Roles are the page's groups, in this order.
DECK = [
    ('Jace, Multiverse Architect', 1, 'Commander', 'A Jace in the command zone: its loyalty counts toward the 25, its +1 draws two, and opponents pay {2} or can\'t attack your Jaces.'),
    # The win and the Jaces that feed it: every Jace's loyalty counts toward Reality Sculptor's 25.
    ('Jace, Reality Sculptor', 1, 'Win: Jace', 'The plan: +1 empowers your Jace token, and at 25 loyalty among your Jaces its 0 leaves each opponent one card.'),
    ('Jace, the Mind Sculptor', 1, 'Win: Jace', 'A second library win: its −12 exiles a player\'s library. Its +2 climbs fast and its 0 draws three.'),
    ('Jace Beleren', 1, 'Win: Jace', 'The finisher after Sculptor\'s 0: +2 makes every player draw, and −1 makes one player draw. Each opponent has one card left.'),
    ('Jace, Memory Adept', 1, 'Win: Jace', 'Its −7 makes any number of players draw twenty: a win on its own once their libraries are gone.'),
    ('Jace\'s Archivist', 1, 'Win: Jace', 'Every player discards and redraws that many: after Sculptor\'s 0, anyone holding two or more cards draws out.'),
    ('The Theorist, Jace Beleren', 1, 'Jaces', 'Draws a card on each opponent\'s draw step and makes chump blockers with its +1. 76% of Empower Jace decks.'),
    ('Jace, Architect of Thought', 1, 'Jaces', 'Another Jace for the count; its +1 shrinks every attacker until your next turn.'),
    ('Jace, Unraveler of Secrets', 1, 'Jaces', 'A +1 that scries and draws every turn, and −2 bounces an attacker.'),
    ('Jace, Mirror Mage', 1, 'Jaces', 'Kicked, it brings a token copy: two Jaces for one card.'),
    ('Jace, Vryn\'s Prodigy', 1, 'Jaces', 'A two-drop looter that flips into a Jace planeswalker.'),
    # Empower: loyalty onto your Jace token (it makes one if you have none).
    ('Jace\'s Machinations', 1, 'Empower', 'Empower 8, and your Jaces activate at instant speed this turn: cast it at an opponent\'s end step, then reach 25 and use the 0.'),
    ('Protege\'s Awakening', 1, 'Empower', 'Empower 6 and draw a card.'),
    ('Vraska\'s Final Mercy', 1, 'Empower', 'Empower 6, or kill a creature or planeswalker for two mana.'),
    ('Way of the Mind Sculptor', 1, 'Empower', 'Empower 5, and you draw whenever a loyalty ability removes two or more counters.'),
    ('Way of the Cryomancer', 1, 'Empower', 'Empower 5 for three mana; your walkers can copy your next instant or sorcery.'),
    ('Way of the Mentor', 1, 'Empower', 'Empower 5 for three mana; lifegain adds loyalty to every planeswalker.'),
    ('Way of the Healer', 1, 'Empower', 'Empower 5; your walkers can make 2/2 Cadets to block.'),
    ('Way of the Deathbringer', 1, 'Empower', 'Empower 5 for three mana; your walkers can turn a creature into a 4/4.'),
    ('Way of the Warlord', 1, 'Empower', 'Empower 5; your walkers can shoot a creature and a player.'),
    ('Way of the Pyromancer', 1, 'Empower', 'Empower 2 on turn two, and every walker taps for {R} with a +1.'),
    ('Mindseeker Oculus', 1, 'Empower', 'Empower 4 on a three-mana body.'),
    ('Theorist\'s Proxy', 1, 'Empower', 'Flash, empower 3: add loyalty at the end of an opponent\'s turn.'),
    ('Sanctum Lurker', 1, 'Empower', 'Your walkers don\'t die at 0 loyalty, and each gets a +2 that pings every opponent. 74% of Empower Jace decks.'),
    ('Fatehold Charm', 1, 'Empower', 'From the box: draw and empower 2, or bounce a spell or attacker.'),
    ('Countersculpt', 1, 'Empower', 'A counterspell that also empowers 1.'),
    # More counters, or more uses of them.
    ('Deepglow Skate', 1, 'More loyalty', 'Doubles every counter on any permanents: one Skate can take the Jaces from 13 to 26.'),
    ('Lae\'zel, Vlaakith\'s Champion', 1, 'More loyalty', 'Every empower, +1 and proliferate puts one extra counter on.'),
    ('Spark Double', 1, 'More loyalty', 'A non-legendary copy of your best Jace with one extra loyalty.'),
    ('Flux Channeler', 1, 'More loyalty', 'Proliferates on every noncreature spell, which is most of this deck.'),
    ('Inexorable Tide', 1, 'More loyalty', 'Proliferates on every spell.'),
    ('Ripples of Potential', 1, 'More loyalty', 'Proliferate, then phase the walkers out to dodge a wrath or an attack.'),
    ('Tezzeret\'s Gambit', 1, 'More loyalty', 'Draw two and proliferate.'),
    ('Oath of Teferi', 1, 'More loyalty', 'Each walker activates twice a turn: +1 then the 0 in one turn.'),
    ('The Chain Veil', 1, 'More loyalty', 'Activate every walker again for {4}.'),
    # Other planeswalkers.
    ('Nicol Bolas, Dragon-God', 1, 'Planeswalkers', 'Has every other walker\'s abilities (Sculptor\'s 0 included, once your Jaces hold 25), and its −8 is its own win.'),
    ('Ajani Unrelenting', 1, 'Planeswalkers', 'Makes a 2/2 Cadet every time you activate any loyalty ability: a wall of blockers.'),
    ('Vraska, Betrayal\'s Sting', 1, 'Planeswalkers', 'Its 0 draws and proliferates every turn.'),
    ('Elspeth, Sun\'s Champion', 1, 'Planeswalkers', 'From the box: three soldiers a turn to guard the walkers, or a wrath of big creatures.'),
    ('Commodore Guff', 1, 'Planeswalkers', 'Adds a loyalty counter to another walker at each of your end steps; its −3 draws and burns for each walker.'),
    # Tutors.
    ('Loyal Tutor', 1, 'Tutors', 'One mana, instant: puts Reality Sculptor (or any walker) on top. 52% of Empower Jace decks.'),
    ('Call the Gatewatch', 1, 'Tutors', 'Any planeswalker to your hand.'),
    # Keeping the walkers alive.
    ('Teferi\'s Protection', 1, 'Protection', 'Game Changer: phases out everything through a wrath or an alpha strike on the walkers.'),
    ('Onakke Oathkeeper', 1, 'Protection', 'Attacking your walkers costs {1} per creature.'),
    ('Propaganda', 1, 'Protection', 'Attacking you or your walkers costs {2} per creature.'),
    ('Counterspell', 1, 'Protection', 'Stops the removal aimed at the Jace token.'),
    # Removal and wipes: a walker deck wants an empty board.
    ('Swords to Plowshares', 1, 'Removal', 'From the box.'),
    ('Path to Exile', 1, 'Removal', 'From the box.'),
    ('Despark', 1, 'Removal', 'From the box: exiles a big threat.'),
    ('Overwrite the Multiverse', 1, 'Wipes', 'Exiles every creature and empowers 1 for each: often the biggest empower in the deck.'),
    ('Sunfall', 1, 'Wipes', 'From the box: exiles every creature and leaves you an Incubator.'),
    ('Supreme Verdict', 1, 'Wipes', 'Can\'t be countered; your walkers stay.'),
    ('Martial Coup', 1, 'Wipes', 'From the box: at X=5, a wrath that leaves you five soldiers to guard the walkers.'),
    # Cards.
    ('Brainstorm', 1, 'Draw', 'From the box.'),
    ('Fact or Fiction', 1, 'Draw', 'From the box.'),
    ('Whirlwind of Thought', 1, 'Draw', 'From the box: draws on every noncreature spell, and most of the deck is.'),
    ('Jace\'s Triumph', 1, 'Draw', 'Draw three for three while you have a Jace out.'),
    # Mana.
    ('Sol Ring', 1, 'Ramp', 'From the box.'),
    ('Arcane Signet', 1, 'Ramp', 'From the box.'),
    ('Fellwar Stone', 1, 'Ramp', 'From the box.'),
    ('Talisman of Dominance', 1, 'Ramp', 'From the box: blue and black.'),
    ('Talisman of Progress', 1, 'Ramp', 'From the box: white and blue.'),
    ('Talisman of Creativity', 1, 'Ramp', 'From the box: blue and red.'),
    ('Talisman of Indulgence', 1, 'Ramp', 'From the box: black and red.'),
    ('Chromatic Lantern', 1, 'Ramp', 'From the box: every land taps for any color.'),
    ('Azorius Signet', 1, 'Ramp', 'From the box: the deck is mostly blue and white.'),
    # Lands: the box's, minus Path of Ancestry, the two Landscapes, Radiant Summit and Restless Spire, plus two utility lands.
    ('Theorist\'s Sanctum', 1, 'Lands', 'An Island that empowers 2 for {2}{U}; Islands also count for Reality Sculptor\'s +1.'),
    ('Karn\'s Bastion', 1, 'Lands', 'A land that proliferates for {4}.'),
    ('Command Tower', 1, 'Lands', 'From the box.'),
    ('Exotic Orchard', 1, 'Lands', 'From the box.'),
    ('Reflecting Pool', 1, 'Lands', 'From the box.'),
    ('Fabled Passage', 1, 'Lands', 'From the box: fetches an Island for Sculptor.'),
    ('Prairie Stream', 1, 'Lands', 'From the box: an Island for Sculptor\'s count.'),
    ('Glacial Fortress', 1, 'Lands', 'From the box.'),
    ('Drowned Catacomb', 1, 'Lands', 'From the box.'),
    ('Sulfur Falls', 1, 'Lands', 'From the box.'),
    ('Isolated Chapel', 1, 'Lands', 'From the box.'),
    ('Clifftop Retreat', 1, 'Lands', 'From the box.'),
    ('Underground River', 1, 'Lands', 'From the box.'),
    ('Shivan Reef', 1, 'Lands', 'From the box.'),
    ('Caves of Koilos', 1, 'Lands', 'From the box.'),
    ('Battlefield Forge', 1, 'Lands', 'From the box.'),
    ('Sulfurous Springs', 1, 'Lands', 'From the box.'),
    ('Mystic Gate', 1, 'Lands', 'From the box.'),
    ('Sunken Ruins', 1, 'Lands', 'From the box.'),
    ('Fetid Heath', 1, 'Lands', 'From the box.'),
    ('Turbulent Wetlands', 1, 'Lands', 'From the box.'),
    ('Turbulent Shore', 1, 'Lands', 'From the box.'),
    ('Turbulent Crater', 1, 'Lands', 'From the box.'),
    ('Restless Anchorage', 1, 'Lands', 'From the box.'),
    ('Kher Keep', 1, 'Lands', 'From the box.'),
    ('Island', 5, 'Lands', 'Five Islands: Reality Sculptor\'s +1 empowers one for each Island.'),
    ('Plains', 2, 'Lands', ''),
    ('Swamp', 1, 'Lands', ''),
    ('Mountain', 1, 'Lands', ''),
]

# 15 more to pick from: (card, role, why)
MORE = [
    ('Ichormoon Gauntlet', 'More loyalty', 'Every walker gets a 0 that proliferates: 57% of Empower Jace decks. Left out of the 100 because it also gives a −12 extra turn, and the theme picks leave extra turns out.'),
    ('Jace, Wielder of Mysteries', 'Jaces', 'Another Jace; its +1 mills an opponent and draws.'),
    ('Jace, the Perfected Mind', 'Jaces', 'Another Jace; its −X mills three cards per counter.'),
    ('Jace Reawakened', 'Jaces', 'A two-mana Jace (not before your fourth turn) that loots or plots.'),
    ('Jace, Cunning Castaway', 'Jaces', "Its −5 makes two non-legendary copies of itself. Your combo pick: with Oath of Teferi or The Chain Veil, plus Nicol Bolas, Dragon-God or Lae'zel, it's a three-card infinite (Commander Spellbook), so it's out of the 100."),
    ('Tekuthal, Inquiry Dominus', 'More loyalty', 'Every proliferate happens twice.'),
    ('Oath of Gideon', 'More loyalty', 'Every walker enters with one extra loyalty, plus two blockers.'),
    ('Teferi\'s Talent', 'More loyalty', 'On a Jace: a loyalty counter every time you draw.'),
    ('Semester\'s End', 'Protection', 'Blinks your walkers out of a wrath or removal, back with one extra loyalty each.'),
    ('Comeuppance', 'Protection', 'Turns an attack on your walkers back on the attackers.'),
    ('Way of the Necromancer', 'Empower', 'Empower 2; each creature of yours that dies adds loyalty to every walker.'),
    ('Rewrite Regrets', 'Empower', 'Brings back a dead Jace and empowers 2.'),
    ('Plan for All Outcomes', 'Empower', 'From the box: empowers 1 on your first noncreature spell each turn.'),
    ('Aminatou, the Fateshifter', 'Planeswalkers', 'Card selection, and its −1 blinks a walker back at full loyalty.'),
    ('Worzel, the Protector', 'Planeswalkers', 'Finds a planeswalker in the top six, and its Cats add loyalty to every walker.'),
    # Added Dec 3, 2026 at the user's ask (worried about too few creatures): two big bodies from the box and a walker guard.
    ('Overlord of the Mistmoors', 'Creatures', 'From the box: two 2/1 flying blockers when it enters, and a 6/6 later.'),
    ('Archon of Cruelty', 'Creatures', 'From the box: whenever it enters or attacks, an opponent sacrifices a creature or planeswalker and you draw.'),
    ('Tomik, Orzhov Lawmage', 'Creatures', 'Only one creature can attack each of your planeswalkers each combat.'),
]

def main():
    assert sum(q for _, q, _, _ in DECK) == 100, sum(q for _, q, _, _ in DECK)
    names = [n for n, *_ in DECK] + [n for n, *_ in MORE]
    assert len(set(names)) == len(names), [n for n in names if names.count(n) > 1]
    tp = cached('edhrec-jma-' + THEME, lambda: get(f'https://json.edhrec.com/pages/commanders/jace-multiverse-architect/{THEME}.json'))['container']['json_dict']
    ed = {front(c['name']): c for l in tp['cardlists'] for c in l['cardviews'] if c.get('potential_decks')}
    found = {}
    for i in range(0, len(names), 75):
        j = get('https://api.scryfall.com/cards/collection', json.dumps({'identifiers': [{'name': n} for n in names[i:i + 75]]}).encode())
        for c in j['data']: found[c['name']] = found[front(c['name'])] = c
        assert not j.get('not_found'), j['not_found']
        time.sleep(0.15)
    def rec(n, role, why, **kw):
        c = found[n]; f = (c.get('card_faces') or [c])[0]; iu = c.get('image_uris') or f['image_uris']
        p = c.get('prices') or {}; usd = p.get('usd') or p.get('usd_foil')
        e = ed.get(n)
        return {'n': n, 'img': iu['normal'], 'url': c['scryfall_uri'].split('?')[0], 'mc': manacost.mana(c), 'usd': float(usd) if usd else None,
                'gc': bool(c.get('game_changer')), 'legal': c['legalities']['commander'] == 'legal', 'job': role, 'w': why,
                'e': round(e['num_decks'] / e['potential_decks'], 3) if e else None, 'sy': round(e.get('synergy', 0), 3) if e else None, **kw}
    A = [rec(n, role, why, q=q, have=role == 'Commander' or n in BASICS) for n, q, role, why in DECK]
    M = [rec(n, role, why) for n, role, why in MORE]
    out = {'slug': SLUG, 'name': NAME, 'cmd': CMD, 'rec': True, 'theme': 'Empower Jace',
           'direction': '25 loyalty among Jaces, then exile their libraries', 'decks': tp['card'].get('num_decks') or 148,
           'page': 'https://edhrec.com/commanders/jace-multiverse-architect/empower-jace', 'avg': A, 'more': M}
    out.update(extras(SLUG, IDENT, CMD, A, M))
    out = manacost.fill_tree(out)
    json.dump(out, open(os.path.join(ROOT, 'theme', SLUG + '.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=0)
    print({k: len(out[k]) for k in ('pws', 'pws_in', 'tutors', 'gcs', 'wins', 'box_tutors', 'box_gcs', 'box_wins')})
    print('GCs in the 100:', [x['n'] for x in A if x['gc']], '| options:', [x['n'] for x in M if x['gc']])
    print('not legal:', [x['n'] for x in A + M if not x['legal']])
    print('total $%.0f' % sum((x['usd'] or 0) * x['q'] for x in A), '| no price:', [x['n'] for x in A + M if x['usd'] is None])
    print('no EDHREC theme share:', [x['n'] for x in A + M if x['e'] is None and not x['have']])
    # Bracket 3: no two-card infinite, no extra turns or land denial (Commander Spellbook)
    body = {'main': [{'card': x['n'], 'quantity': x['q']} for x in A if x['n'] != CMD], 'commanders': [{'card': CMD, 'quantity': 1}]}
    combos = get('https://backend.commanderspellbook.com/find-my-combos', json.dumps(body).encode())['results']
    for cb in combos['included']:
        print('COMBO', [u['card']['name'] for u in cb['uses']], '->', [p['feature']['name'] for p in cb.get('produces', [])][:4])
    for cb in combos.get('almostIncluded', [])[:12]:
        print('  one away', [u['card']['name'] for u in cb['uses']], '->', [p['feature']['name'] for p in cb.get('produces', [])][:3])
    est = get('https://backend.commanderspellbook.com/estimate-bracket/', json.dumps(body).encode())
    print('bracket', {k: v for k, v in est.items() if k not in ('cards', 'combos', 'templates')})
    for c in est.get('cards', []):
        flags = [k for k, v in c.items() if v is True]
        if flags: print('  ', c['card']['name'], flags)

if __name__ == '__main__':
    main()
