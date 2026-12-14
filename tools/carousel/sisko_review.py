"""Build sisko/review.html: every card shortlisted for the Captain Benjamin Sisko deck on Dec 14, 2026, to review (the user's ask).

Five jobs, each a tab: finishers, board clears and removal (modal cards, so each cast is a dilemma), cards that make the 1/1 red
Officers, and token doublers. A second row of tabs is by card type. Standard carousel (cuts-template.html, Fav, Bench and Trash)
with the sleek top from cut_review.py. The lists and why lines are by hand (PICKS); prices, legality and EDHREC's Sisko share are
read on each run. Nothing here is in sisko/deck.md (the script stops if a pick is).
Run from the repo root:  python tools/carousel/sisko_review.py
"""
import manacost
import html, json, os, re, sys, urllib.parse
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.join(HERE, '..', '..')
sys.path.insert(0, HERE)
from make import get, record
from cut_review import scry

FIN, CLR, REM, OFF, DBL = 'Finisher', 'Board clear', 'Removal', 'Makes Officers', 'Token doubler'
JOBS = [('Finishers', FIN), ('Clears', CLR), ('Removal', REM), ('Officers', OFF), ('Doublers', DBL)]
# Second row: label, and the index into the template's TYPES list
TYPES = [('Creatures', 0), ('Walkers', 1), ('Artifacts', 2), ('Enchantments', 3), ('Instants', 4), ('Sorceries', 5), ('Lands', 6)]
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
  ('Exalted Sunborn', [], 'Doubles every token. Its warp cost is only 2 mana: it covers one turn, Sisko\'s end step included.'),
  ('Elspeth, Storm Slayer', [], 'Doubles every token. Also makes Soldiers, gives the team flying, and removes a creature.'),
  ('Adrix and Nev, Twincasters', [], 'Doubles every token, with ward 2.'),
  ('Second Harvest', [], 'Instant: copies every token you have.'),
  ('Chatterfang, Squirrel General', [], 'A 1/1 Squirrel beside every token.'),
  ('Queen Allenal of Ruadach', [], 'One extra 1/1 Soldier each time you make creature tokens.'),
  ('Maskwood Nexus', [], 'Not a doubler: all your creatures count as Officers, and it makes a 2/2 each turn.')],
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
                     o=' · '.join([f'<b>{job}</b>'] + tags + [f'in {round(s * 100)}% of Sisko decks' if s else "not on EDHREC's Sisko page"]),
                     u='https://scryfall.com/search?q=' + urllib.parse.quote(f'!"{n}"'))
            ALL.append(r)
    cfg = {'slug': 'sisko-review', 'deck': 'Sisko: cards to review', 'set': '', 'cmd': '', 'alt': '', 'decks': len(ALL),
           'edh': '', 'srcs': '', 'sub': f'{len(ALL)} cards'}
    t = open(os.path.join(HERE, 'cuts-template.html'), encoding='utf-8').read()
    t, k = re.subn(r'function why\(c\)\{return `.*?`\}',
        lambda m: 'function why(c){return `<p class="why">${c.y}</p><p class="cite">${c.o} · <a href="${c.u}" target="_blank" rel="noopener">card text</a></p>`}',
        t, count=1, flags=re.S)
    assert k == 1
    jobs = [(f'j{i}', lab, kw) for i, (lab, kw) in enumerate(JOBS)]
    kinds = [(f't{i}', lab, i) for lab, i in TYPES if any(first_type(r['t']) == i for r in ALL)]
    btn = lambda v, lab: f'<button data-v="{v}" aria-pressed="false">{lab}</button>'
    old_seg = re.search(r'<div class="seg" id="seg">.*?</div>\n<div class="bar">', t).group(0)
    for a, b in [
        # Two scrolling rows: what a card is for (with Sort & filter beside it), then card types and the marks
        (old_seg, '<div id="seg"><div class="top"><div class="seg"><button data-v="deck" aria-pressed="true">All</button>'
                  + ''.join(btn(v, lab) for v, lab, _ in jobs) + '</div></div><div class="seg">' + ''.join(btn(v, lab) for v, lab, _ in kinds)
                  + btn('fav', 'Fav') + btn('bench', 'Bench') + btn('trash', 'Trash') + '</div></div>\n<div class="bar">'),
        ("const TABS={deck:'Deck',", "const TABS={deck:'All'," + ''.join(f"{v}:'{lab}'," for v, lab, _ in jobs + kinds)),
        ("if(k=='deck')return ALL.filter(c=>!mark[c.n]);", "if(k=='deck')return ALL.filter(c=>!mark[c.n]);"
         + ''.join(f"if(k=='{v}')return ALL.filter(c=>!mark[c.n]&&c.k.includes({json.dumps(kw)}));" for v, _, kw in jobs)
         + ''.join(f"if(k=='{v}')return ALL.filter(c=>!mark[c.n]&&typeOf(c)=={i});" for v, _, i in kinds)),
        ("const home='Deck'", "const home='All'"),
        # Size the cards again once the tabs have their counts and fonts: the first pass measures before that
        ("\nrender();\n", "\nrender();fit();document.fonts.ready.then(()=>{fit();upd()});\n"),
        ('<option value="">Most cut first</option>', '<option value="">By job, best first</option>'),
        ('(tr.clientHeight-165)', '(tr.clientHeight-200)'),  # the why line needs more room under the card
        ('id="back" href="./"', 'id="back" href="../links.html"'),
        ('</style>\n<header>', 'header,.srcs,#favtot{display:none}\n#seg{padding-top:max(8px,env(safe-area-inset-top,0px))}'
         '.seg{flex-wrap:nowrap;overflow-x:auto;scrollbar-width:none;padding-block:0 6px}.seg::-webkit-scrollbar{display:none}.seg button{flex:none}\n'
         '@media (orientation:landscape) and (max-height:560px){#seg{grid-area:1/1;min-width:0;max-width:calc(100vw - 170px)}#seg .seg{padding-block:0 4px}}\n</style>\n<header>')]:
        assert t.count(a) == 1, (t.count(a), a)
        t = t.replace(a, b)
    t = (t.replace('__TITLE__', 'Sisko: cards to review').replace('/*CFG*/null', json.dumps(cfg, ensure_ascii=False))
          .replace('/*ALL*/[]', json.dumps(manacost.fill(ALL), ensure_ascii=False, separators=(',', ':'))))
    open(os.path.join(ROOT, 'sisko', 'review.html'), 'w', encoding='utf-8', newline='\n').write(t)
    # Bracket 3 check: no two-card combos among the picks and the deck
    have = set(names) | {re.sub(r' [{(].*', '', l[2:]) for l in deck.split('\n') if l.startswith('- ')} | {'Captain Benjamin Sisko', 'Riku of Many Paths'}
    B = json.load(open(os.path.join(ROOT, 'brackets', 'lists.json'), encoding='utf-8'))
    for c in B['twoCardCombos']:
        if {c['a'].split(' // ')[0], c['b'].split(' // ')[0]} <= have: print('  combo:', c['a'], '+', c['b'], '|', c['r'])
    print(len(ALL), 'cards;', {j: len(l) for j, l in PICKS.items()}, '; notes:', [(r['n'], r['note']) for r in ALL if r.get('note')],
          f'; ${sum(r["p"] or 0 for r in ALL):.2f}')

def first_type(t):
    """The template's typeOf(): the first of its TYPES found in the type line."""
    for i, w in enumerate(['Creature', 'Planeswalker', 'Artifact', 'Enchantment', 'Instant', 'Sorcery', 'Land']):
        if w in t: return i
    return 99

if __name__ == '__main__': main()
