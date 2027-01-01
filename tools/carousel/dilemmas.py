"""Build dilemmas.html: every dilemma card in the precons we own (the user's ask, Jan 1, 2027), the Sisko deck left out.

A dilemma is Star Trek's word for choosing modes: "You face a dilemma as you choose one or more modes for a spell or ability." So this is every
modal card (a bulleted list of modes in its rules text) in the boxes as sold. Not modes, so left out (NOT_MODAL): cards that only name a word as
they enter (the Sieges). Naming a color, a creature type or a target, and voting, aren't modes either and have no bullets.
The usual review format (review-template.html): two per row, scrolls down, Yes / Maybe / No; tabs by how often it happens, by precon, by card type.
Decks come from decks/<slug>.html, plus MTGJSON for the two precons with no page there. SA is left off (see Discretion in CLAUDE.md).
WHY is by hand; the build stops if a modal card has no line.
Run from the repo root:  python tools/carousel/dilemmas.py
"""
import html, json, os, time
import manacost
from boros_picks import get, prices, rec, ROOT, HERE
NO_PAGE = [('Food and Fellowship', 'FoodAndFellowship_LTC'), ('Limit Break', 'LimitBreakFinalFantasyVii_FIC')]
NOT_MODAL = {'Frontier Siege', 'Windcrag Siege'}
R, O = 'Again and again', 'One time'
WHY = {
 'Elder Gargaroth': (R, 'Every attack or block: a 3/3 Beast, 3 life or a card.'),
 'Felidar Retreat': (R, 'Every land you play: a 2/2 Cat Beast, or a counter and vigilance for the team.'),
 'SOLDIER Military Program': (R, 'Every combat: a 1/1 Soldier or counters on two Soldiers. Both with a commander out.'),
 'Shadrix Silverquill': (R, 'Every combat, two of three, each for a different player: a 2/1 flyer, a card, or counters for a team.'),
 'Tectonic Giant': (R, 'Each attack, or when an opponent targets it: 3 damage to each opponent, or a card from your top two.'),
 'Umaro, Raging Yeti': (R, 'Every combat, one of three at random: pump the team, a new hand of four, or 5 damage.'),
 'Aetheric Amplifier': (R, '{4} and tap: double the counters on one permanent, or the counters you have. Also a mana rock.'),
 'Lobelia, Defender of Bag End': (R, 'Tap and sacrifice an artifact: play a stolen card free, or drain each opponent for 2.'),
 'Reconnaissance Partition': (R, 'Twice: a basic land onto the battlefield, or a card.'),
 'Austere Command': (O, 'Two of four: wipe artifacts, enchantments, small creatures or big creatures.'),
 'Cryptic Command': (O, 'Two of four: counter a spell, bounce a permanent, tap their creatures, draw a card.'),
 'Abrade': (O, '3 damage to a creature, or destroy an artifact.'),
 'Rakdos Charm': (O, "Exile a graveyard, destroy an artifact, or make each creature hit its own controller for 1."),
 'Valorous Stance': (O, 'Make a creature indestructible, or destroy one with toughness 4 or more.'),
 'Fiery Confluence': (O, 'Three picks, repeats allowed: 1 to each creature, 2 to each opponent, destroy an artifact.'),
 'Return to Nature': (O, 'Destroy an artifact, destroy an enchantment, or exile a card from a graveyard.'),
 'Rip Apart': (O, '3 damage to a creature or planeswalker, or destroy an artifact or enchantment.'),
 'Lorehold Charm': (O, 'Opponents each sacrifice an artifact, return a cheap artifact or creature, or pump the team.'),
 'Atsushi, the Blazing Sky': (O, 'When it dies: two cards to play, or three Treasures.'),
 'Ao, the Dawn Sky': (O, 'When it dies: put cheap permanents from your top seven into play, or two counters on your whole team.'),
 'Cleansing Nova': (O, 'Destroy all creatures, or all artifacts and enchantments.'),
 'Crush Contraband': (O, 'Exile an artifact, an enchantment or both.'),
 'Clan Defiance': (O, 'X damage to a flyer, a ground creature, a player, or all three.'),
 'Profane Command': (O, 'Two of four, all sized by X: drain a player, return a creature, shrink a creature, give fear.'),
 "Cloud's Limit Break": (O, 'Pay more for more: destroy one tapped creature, one per opponent, or all of them.'),
 'Collective Override': (O, 'For each attacking creature, a 1/1 Borg or a card. Both with a commander out.'),
 'Fatehold Charm': (O, 'Draw and empower Jace 2, bounce a spell or creature, or give your creatures +1/+2.'),
 'Phoenix Down': (O, 'Return a creature that costs 4 or less, or exile a Skeleton, Spirit or Zombie.'),
 'Venser, Fervent Forger': (O, "When it enters: copy an opponent's spell twice, or make two hasty copies of their permanent."),
}
FLAG = {'Umaro, Raging Yeti': 'Picked at random, so it may not count as a dilemma'}

def main():
    decks = {}
    for s, d in json.load(open(os.path.join(ROOT, 'decks', 'decks.json'), encoding='utf-8')).items():
        t = open(os.path.join(ROOT, 'decks', s + '.html'), encoding='utf-8').read()
        decks[d['name']] = [c['n'] for c in json.JSONDecoder().raw_decode(t[t.index('const ALL=') + 10:])[0]]
    for name, f in NO_PAGE:
        d = get(f'https://mtgjson.com/api/v5/decks/{f}.json')['data']
        decks[name] = [c['name'] for c in d['commander'] + d['mainBoard']]
    names = sorted({n.split(' // ')[0] for v in decks.values() for n in v}); C = {}
    for i in range(0, len(names), 75):
        got = get('https://api.scryfall.com/cards/collection', json.dumps({'identifiers': [{'name': n} for n in names[i:i + 75]]}).encode())
        assert not got['not_found'], got['not_found']
        for c in got['data']: C[c['name']] = c
        time.sleep(0.2)
    text = lambda c: '\n//\n'.join(f.get('oracle_text', '') for f in c.get('card_faces') or [c])
    modal = [c for n, c in C.items() if '•' in text(c) and n not in NOT_MODAL]
    assert {c['name'] for c in modal} == set(WHY), {c['name'] for c in modal} ^ set(WHY)
    prices([c['name'] for c in modal])
    sisko = open(os.path.join(ROOT, 'sisko', 'deck.md'), encoding='utf-8').read()
    gc = set(json.dumps(json.load(open(os.path.join(ROOT, 'brackets', 'lists.json'), encoding='utf-8'))['gameChangers'], ensure_ascii=False).split('"'))
    modal.sort(key=lambda c: (WHY[c['name']][0] != R, c.get('edhrec_rank') or 10**9))
    ALL = []
    for c in modal:
        n = c['name']; r = rec(n, c, 1, [WHY[n][0]])
        r['d'] = [d for d, v in decks.items() if n in v]
        r['y'] = html.escape(WHY[n][1])
        r['o'] = html.escape(' · '.join(r['d'])) + (' · Game Changer' if n in gc else '') + (' · In our Sisko deck too' if f'\n- {n} ' in sisko else '')
        r['x'] = html.escape(text(c), quote=False).replace('\n', '<br>')
        if n in FLAG: r['note'] = ' · '.join(x for x in (r.get('note'), FLAG[n]) if x)
        ALL.append(r)
    none = [d for d in decks if not any(d in r['d'] for r in ALL)]
    t = open(os.path.join(HERE, 'review-template.html'), encoding='utf-8').read()
    js = lambda o: json.dumps(o, ensure_ascii=False, separators=(',', ':')).replace('</', '<\\/')
    today = time.strftime('%b %d, %Y').replace(' 0', ' '); title = 'Dilemma cards in our precons'
    tabs = [d for d in decks if d not in none]
    sub = (f'All {len(ALL)} cards that make you choose a mode, which is what facing a dilemma means. Boxes as sold, the Sisko deck left out. '
           f'None in {" or ".join(none)}. Most played first. Price is the cheapest paper printing, {today}. Tap a card for its text.')
    for a, b in [("/*SLUG*/''", js('dilemmas')), ("/*BACK*/''", js('links.html')), ('/*JOBS*/[]', js([[R, R], [O, O]])),
                 ('/*ALL*/[]', js(manacost.fill(ALL))),
                 ("lab,c=>c.k[0]==k]),\n", "lab,c=>c.k[0]==k]),\n ..." + js(tabs) + ".map((d,i)=>[1,'d'+i,d,c=>c.d.includes(d)]),\n"),
                 ('  <h1>__TITLE__</h1>\n', f'  <h1>{title}</h1>\n  <p class="sub">{html.escape(sub)}</p>\n'),
                 ("innerHTML=(c.b?'Tap the card to turn it over. ':'')+", "innerHTML=(c.x?c.x+'<br><br>':'')+(c.b?'Tap the card to turn it over. ':'')+"),
                 ('.pair.all{margin-top:4px}\n', '.pair.all{margin-top:4px}\n/* Long names: cost and price drop to their own line instead of breaking a word */\n.nl{flex-wrap:wrap}.nl .nm{overflow-wrap:break-word}.nl .rt{margin-left:auto}\n#zoom img{max-height:58vh}#zoom p{overflow:auto;max-height:28vh}\n'),
                 ('__TITLE__', title)]:
        assert t.count(a) == 1, (t.count(a), a); t = t.replace(a, b)
    open(os.path.join(ROOT, 'dilemmas.html'), 'w', encoding='utf-8', newline='\n').write(t)
    print(len(ALL), 'cards; none in', none, '; no price', [r['n'] for r in ALL if r['p'] is None], '; notes', [(r['n'], r['note']) for r in ALL if r.get('note')])
    for d in tabs: print(d, [r['n'] for r in ALL if d in r['d']])

if __name__ == '__main__': main()
