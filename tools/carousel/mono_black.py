"""Build mono-black.html: the 50 most-played mono-black commanders on EDHREC, to review (the user's ask, Dec 29, 2026).

The usual review format (review-template.html): two per row, scrolls down, Yes / Maybe / No. Most played first, with a tab per play style.
Each has a hand-written style and gameplay line in SYN (read from the card's text); a new entrant with none stops the build.
Commander-legal and exactly mono-black only. Run from the repo root:  python tools/carousel/mono_black.py
"""
import json, os, sys, time
from concurrent.futures import ThreadPoolExecutor
import manacost
from boros_picks import get, prices, rec, cards, EDH, ROOT, HERE
TOP = 50
front = lambda n: n.split(' // ')[0]
STYLES = ['Sacrifice', 'Discard and theft', 'Rats and Zombies', 'Reanimator', 'Life', 'Shrink and control', 'Attack', 'Combo and artifacts']
S, D, Z, R, L, C, A, X = STYLES
SYN = {
 "Sephiroth, Fabled SOLDIER": (S, "Every other creature that dies drains an opponent for 1. The fourth death in a turn flips him into a 5/5 flyer and makes the drain a permanent emblem."),
 "K'rrik, Son of Yawgmoth": (X, "Pay 2 life in place of any black mana, so big spells come out turns early. He grows with each black spell, and lifelink pays some of it back."),
 "Marrow-Gnawer": (Z, "Rats are hard to block. Tap and sacrifice one Rat to make as many as you have, close to doubling the swarm every turn."),
 "Tergrid, God of Fright": (D, "Whatever opponents discard or sacrifice comes to your side. Strong and hard on the table: edicts and discard become theft. The back face is an artifact that drains or strips one player."),
 "Sheoldred, the Apocalypse": (L, "You gain 2 for each card you draw and opponents lose 2 for each of theirs. Any draw spell is a life swing, and making everyone draw hurts."),
 "Tinybones, Bauble Burglar": (D, "Cards opponents discard are yours to play on your turn with any mana. For four mana he makes each opponent discard."),
 "Ghoulcaller Gisa": (Z, "Sacrifice a creature to make 2/2 Zombies equal to its power. Feed her one huge creature for an instant army."),
 "Braids, Arisen Nightmare": (S, "Each end step, sacrifice something: every opponent matches it, or loses 2 life and you draw. Cheap tokens keep it going."),
 "Imotekh the Stormlord": (X, "Two 2/2 Necrons whenever artifacts leave your graveyard. Loop artifacts in and out, then pump one attacker each combat."),
 "Shirei, Shizo's Caretaker": (S, "Your creatures with power 1 or less come back at the end of the turn they die. Sacrifice the same small ones every turn. All of it depends on Shirei staying in play."),
 "Ayara, First of Locthwain": (S, "Each black creature you play drains every opponent for 1, and she turns spare ones into cards. Wants lots of cheap creatures and tokens."),
 "Yawgmoth, Thran Physician": (S, "Pay 1 life and sacrifice a creature to draw a card and shrink something. Card engine, removal and combo piece in one."),
 "Karumonix, the Rat King": (Z, "All your Rats give poison when they connect, and he digs five cards deep for more Rats. Wins by ten poison, not damage."),
 "Syr Konrad, the Grim": (S, "Creatures dying, being milled or leaving your graveyard each ping every opponent for 1. Mass mill and board wipes become burn."),
 "Maha, Its Feathers Night": (C, "Opponents' creatures have base toughness 1, so any -1/-1 effect wipes their boards. Also a 6/5 flying trampler."),
 "Rat King, Verminister": (Z, "Two mana. Makes a Rat and grows on each turn you lose a permanent; sacrifice three Rats to return a creature and every copy of it, so it loves Rat Colony."),
 "Gisa, the Hellraiser": (Z, "Target an opponent or their things once a turn for two Zombies. Zombies and Skeletons get +1/+1 and menace, so removal builds your army."),
 "Gonti, Night Minister": (D, "Anyone's creature that hits one of your opponents steals a card from them, and casting stolen cards makes Treasure. Pushes the table to attack each other."),
 "Vincent Valentine": (A, "Grows by the power of each opposing creature that dies, then can turn into a lifelinking trampler. Removal makes your commander a threat."),
 "Massacre Girl, Known Killer": (C, "Your creatures deal damage as -1/-1 counters, and you draw when opponents' creatures die from shrinking. Removal that refills your hand."),
 "Liliana, Heretical Healer": (R, "Lose a nontoken creature and she flips into a planeswalker that makes everyone discard and brings creatures back."),
 "Avacyn, Angel of Horror": (R, "Eight mana for an 8/8 deathtouch flyer. She and your nontoken creatures come back whenever they die, so wipes and sacrifices cost you little."),
 "Gwenom, Remorseless": (X, "Attack, then play cards off the top of your deck, paying life instead of mana. Lifelink helps cover the bill. Long, explosive turns."),
 "Xu-Ifit, Osteoharmonist": (R, "Tap to return any creature from your graveyard, but with no abilities. Best with huge bodies that have a drawback; three mana, starts next turn."),
 "Vito, Thorn of the Dusk Rose": (L, "Life you gain is life an opponent loses. One big lifegain spell can finish a player, and he can give your whole team lifelink."),
 "Tinybones, Trinket Thief": (D, "Draw at the end of any turn an opponent discarded. Empty their hands, then six mana costs each empty-handed player 10 life."),
 "Zenos yae Galvus": (A, "Shrinks every creature but himself and one you choose. When that one leaves play he becomes an 8/8 flyer who picks a rival: if that player loses, you win."),
 "Ardyn, the Usurper": (R, "Each of your combats, exile a creature from any graveyard for a 5/5 Demon copy with menace, lifelink and haste. Eight mana, but takes over fast."),
 "Super Shredder": (A, "Two mana with menace. Gets a counter every time any other permanent leaves play, anyone's, so tokens and Treasures make him big quickly."),
 "Rev, Tithe Extractor": (D, "Connect with a creature to get a Treasure and steal the top card of that player's deck. Hands an attacker deathtouch each combat."),
 "Gix, Yawgmoth Praetor": (A, "Any creature that hits one of your opponents can draw its controller a card for 1 life. Cheap evasive attackers fill your hand; late, discard cards to cast theirs free."),
 "Ashcoat of the Shadow Swarm": (Z, "When he attacks or blocks, your other Rats get +1/+1 for each Rat you have. Refills by milling and returning two Rats each turn."),
 "Phage the Untouchable": (A, "If she hits a player, they're out of the game. But unless you cast her from your hand, you lose, so as a commander she needs a workaround before you cast her."),
 "Skithiryx, the Blight Dragon": (A, "A flying infect Dragon with haste for one black: ten poison kills, so a few pumps end a player in one or two hits. Can regenerate."),
 "Valgavoth, Terror Eater": (D, "A nine-mana 9/9 flying lifelinker. Opponents' cards headed to their graveyards are exiled for you to play, paid with life."),
 "Zul Ashur, Lich Lord": (Z, "Two mana. Tap to cast a Zombie from your graveyard each turn, so your best Zombie never stays dead."),
 "Baron Helmut Zemo": (R, "Black spells help fill your graveyard. Attack with him and cash in fifteen black mana symbols there to cast up to three copies free."),
 "Horobi, Death's Wail": (C, "Any creature that gets targeted is destroyed, yours too. Every cheap targeting ability becomes removal."),
 "The Ghoul, Gunslinger": (Z, "Your nontoken Zombies and Mutants leave rad counters when they die, milling and hurting a player; aim them at yourself for Treasure."),
 "Ashnod, Flesh Mechanist": (X, "One mana with deathtouch. Attack and sacrifice a creature for ramp, then turn dead creatures into 3/3 artifact Zombies."),
 "Maralen of the Mornsong": (X, "Nobody draws. Each player pays 3 life on their turn to fetch any card instead, so opponents search first. Needs a fast win or a lock."),
 "Trazyn the Infinite": (X, "Has every activated ability of the artifacts in your graveyard. Fill it with mana rocks and he taps for them all, a short step from infinite mana."),
 "Acererak the Archlich": (X, "Goes back to your hand and enters a dungeon each time until you finish Tomb of Annihilation. Make him cost nothing and he loops forever."),
 "Fumulus, the Infestation": (S, "Any player sacrificing a nontoken creature gives you a flying Insect, and your attacking Insects drain 1 each. Edicts build your air force."),
 "Tinybones, the Pickpocket": (D, "One mana with deathtouch. Connect to cast a permanent out of that player's graveyard with any mana."),
 "Endrek Sahr, Master Breeder": (S, "Each creature spell makes 1/1 Thrulls equal to its cost. Keep sacrificing them: at seven Thrulls you lose him."),
 "Varragoth, Bloodsky Sire": (X, "Attack and pay two to put any card from your deck on top. A tutor in the command zone every turn he survives combat."),
 "Mikaeus, the Unhallowed": (X, "Your other non-Humans get +1/+1 and come back once when they die. Known for infinite loops with creatures that ping or remove counters."),
 "Massacre Girl": (C, "A board wipe on legs: everything gets -1/-1, and each death shrinks the rest again. Small tokens set off the chain."),
 "Moseo, Vein's New Dean": (L, "Gain life on your turn to bring back a creature costing up to that much. Three mana, flies, and brings a Pest that gains life."),
}
OURS = {'Sheoldred, the Apocalypse': 'We have a settled deck for this one'}  # sheoldred/deck.txt

def main():
    v = get(f'{EDH}/commanders/mono-black.json')['container']['json_dict']['cardlists'][0]['cardviews']
    v = sorted(v, key=lambda x: -x['num_decks'])[:TOP + 15]; K = cards([x['name'] for x in v])
    keep = lambda c: c['color_identity'] == ['B'] and c['legalities']['commander'] == 'legal'
    print('dropped', [x['name'] for x in v if not keep(K[x['name']])]); v = [x for x in v if keep(K[x['name']])][:TOP]; assert len(v) == TOP
    miss = [x['name'] for x in v if front(x['name']) not in SYN]
    if miss: sys.exit(f'Add a SYN line for: {miss}')
    with ThreadPoolExecutor(4) as ex:
        tags = list(ex.map(lambda x: [t['value'] for t in (get(f"{EDH}/commanders/{x['slug']}.json").get('panels', {}).get('taglinks') or [])[:3]], v))
    prices([x['name'] for x in v])
    B = json.load(open(os.path.join(ROOT, 'brackets', 'lists.json'), encoding='utf-8')); GC = {front(n) for l in B['gameChangers'].values() for n in l}
    ALL = []
    for i, (x, tg) in enumerate(zip(v, tags), 1):
        n = x['name']; f = front(n); r = rec(n, K[n], 1, [SYN[f][0]]); r['y'] = SYN[f][1]
        r['o'] = f"#{i} · {x['num_decks']:,} decks" + (f"<br>{', '.join(tg)}" if tg else '') + (f'<br>{OURS[f]}' if f in OURS else '')
        r['note'] = ' · '.join(filter(None, [r.get('note'), 'Game Changer' if f in GC else ''])); ALL.append(r)
    t = open(os.path.join(HERE, 'review-template.html'), encoding='utf-8').read()
    js = lambda o: json.dumps(o, ensure_ascii=False, separators=(',', ':')); today = time.strftime('%b %d, %Y').replace(' 0', ' ')
    title = 'Mono-black commanders: the top 50'
    for a, b in [("/*SLUG*/''", js('mono-black')), ("/*BACK*/''", js('links.html')), ('/*JOBS*/[]', js([[s, s] for s in STYLES])), ('/*ALL*/[]', js(manacost.fill(ALL))),
                 ('.filter(t=>ALL.some(t[3]))', '.filter(()=>false)'),  # all creatures, so no card-type tabs
                 ("c.k[0]!=last?", 'false?'),  # one list by popularity: styles are tabs, not headings
                 ('  <h1>__TITLE__</h1>\n', f'  <h1>{title}</h1>\n  <p class="sub">Most played first, by decks on <a href="https://edhrec.com/commanders/mono-black" target="_blank" rel="noopener">EDHREC</a>, {today}. Under each: its place, its decks and what players most build it as.</p>\n'),
                 ('.pair.all{margin-top:4px}\n', '.pair.all{margin-top:4px}\n/* Long commander names: cost and price drop to their own line instead of breaking a word */\n.nl{flex-wrap:wrap}.nl .nm{overflow-wrap:break-word}.nl .rt{margin-left:auto}\n'),
                 ('__TITLE__', title)]:
        assert t.count(a) == 1, (t.count(a), a); t = t.replace(a, b)
    open(os.path.join(ROOT, 'mono-black.html'), 'w', encoding='utf-8', newline='\n').write(t)
    print(len(ALL), 'no price', [r['n'] for r in ALL if r['p'] is None], 'no tags', [r['n'] for r in ALL if '<br>' not in r['o']], 'notes', [(r['n'], r['note']) for r in ALL if r['note']])
    print({s: sum(r['k'][0] == s for r in ALL) for s in STYLES}, 'no mana', [r['n'] for r in ALL if not r.get('mc')])

if __name__ == '__main__': main()
