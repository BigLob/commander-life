"""Build ninja/index.html: a Ninja deck carousel in black and white (the user's ask, Nov 29, 2026).
  Commanders tab: every Commander-legal legendary Ninja whose color identity fits in white-black (Scryfall `is:commander id<=wb t:ninja`),
                  the three white-black ones first, then mono-black and mono-white; TMNT cards ahead of the rest in each group, then by EDHREC deck count.
  Builds tab:     Dark Leo & Shredder as the commander. EDHREC's average deck merged with its four biggest theme builds (BUILDS),
                  each card chipped with the builds that play it (the Kind filter picks one build). Order: the commander, the cards the user
                  named (NOTED, added even if no build plays them), then TMNT cards, then the rest; inside each, cards in more builds first, then by share.
TMNT = first printed in the Teenage Mutant Ninja Turtles set, its Eternal deck cards or Source Material (`(e:tmt or e:tmc or e:pza) not:reprint`).
Commander lines (SYN) and noted-card lines (NOTED) are hand-written from each card's text: add one for any new commander.
Same carousel as boros/ and treasure/ (cuts-template.html). Run from the repo root:  python3 tools/carousel/ninja.py
"""
import manacost
import datetime, html, json, os, sys, time, urllib.parse
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.join(HERE, '..', '..')
sys.path.insert(0, HERE)
from brew import get
from boros_picks import cards, rec, slug
OUT = os.path.join(ROOT, 'ninja')
CMD = 'Dark Leo & Shredder'
EDH = 'https://json.edhrec.com/pages'
BUILDS = [('', 'Average deck'), ('ninjas', 'Ninjas build'), ('tokens', 'Tokens build'), ('aggro', 'Aggro build'), ('sneak', 'Sneak build')]
CMD_Q = 'is:commander id<=wb t:ninja'
TMNT_Q = '(e:tmt or e:tmc or e:pza) not:reprint'
BASICS = ('Plains', 'Island', 'Swamp', 'Mountain', 'Forest', 'Wastes')
NOTED = {
 "Leader's Talent": 'Counters every attack, 2 life when a creature with a counter leaves (sneak bounces count), and at level 3 a counter on the team for every spell.',
 'Leonardo, Leader in Blue': 'A one-drop that attacks early, then sneaks back in for +2/+0 to the whole team. First strike on demand.',
 'Leonardo, Big Brother': 'Sneaks in for {W} and hits for 1 plus your creature count. Wide token boards make him a finisher.',
 "The Last Ronin's Technique": 'Three 1/1 Ninja Turtle tokens, attacking if sneaked in for {1}{W}. With Dark Leo & Shredder they have deathtouch and count toward five Ninjas.',
 'The Ooze': 'Colorless. Graveyard hate that makes a Mutagen each tap, and creatures with counters (Leader\'s Talent) leave Mutagens behind.',
}
SYN = {
 'Dark Leo & Shredder': 'Ninja go-wide. Sneaks in for {W}{B}, attacking Ninjas get deathtouch, and each hit makes a 1/1 Ninja; at five Ninjas the player hit loses half their life.',
 'Karai, Future of the Foot': 'Recursion on hit. Each hit returns a creature card to hand, or straight to the battlefield if she was sneaked in.',
 'Koya, Death from Above': 'Flying removal. Exiles a creature when it enters; pay {3}{B} at end step and it stays gone.',
 "Nashi, Moon Sage's Scion": 'Ninjutsu theft. Each hit exiles every library\'s top card, and you cast one by paying life instead of mana.',
 'Ink-Eyes, Servant of Oni': 'Ninjutsu reanimator. Each hit steals a creature from that player\'s graveyard, and it regenerates.',
 'Super Shredder': 'Menace that grows. A counter whenever any other permanent leaves, so sneak bounces, removal and sacrifices feed it.',
 'Shredder, Shadow Master': 'Attacks everyone. A copy hits each other opponent, and each one that connects takes half that player\'s life.',
 'Shark Shredder, Killer Clone': 'First-strike reanimator. Each hit puts a creature from that player\'s graveyard onto your battlefield, attacking.',
 'Splinter, the Mentor': 'Mutagen engine. Every nontoken creature leaving makes a Mutagen (a +1/+1 counter), and sneak bounces count. Has Character select partner.',
 'Splinter, Hamato Yoshi': 'Ninja lord. Sneaks in for {B} and gives other Ninjas +1/+1, with menace.',
 'Oroku Saki, Shredder Rising': 'Card draw on hit. Sneaks in for {1}{B} and draws a card each time he connects.',
 'Shredder, Unrelenting': 'Deathtouch beater. A 6/4 that gives another creature deathtouch when it enters or attacks.',
 'Elektra, Daughter of the Hand': 'Removal on a body. Sneaks in and kills an opponent\'s creature with power 3 or less.',
 'Lita, Little Orphan Amphibian': 'Go-wide value. Each creature entering grows Lita, makes Food or scries, one of each a turn.',
 'Leonardo, Cutting Edge': 'Lifegain. Sneaks in for {W} with lifelink and grows each time you gain life.',
 'Leonardo, Sewer Samurai': 'Double strike, and recasts 1-power or 1-toughness creatures from the graveyard each turn.',
 'Leonardo, Big Brother': 'Go wide. Sneaks in for {W} and gets +1/+0 for each other creature you control.',
 "April O'Neil, Kunoichi Trainee": 'Evasive two-drop. Scry 2, and big creatures can\'t block her.',
 'Leonardo, Leader in Blue': 'Team pump. A one-drop that sneaks back in to give the team +2/+0, first strike for {1}{W}.',
 'Splinter, Aging Champion': 'Removal and draw. Kills a tapped creature when it enters; you and another player draw when it leaves.',
 'Leonardo, Worldly Warrior': 'Go-wide finisher. Costs one less per creature, with double strike.',
 'Splinter & Leo, Father & Son': 'Politics. Hand any player a 2/2 Mutant and counters on their team, or keep both for yourself.',
 'Jennika, Bad Apple Big Sister': 'Value body. A 3/3 plus a 2/2 Mutant, or cycles for a Plains.',
}

def search(q, order='edhrec'):
    out, url = [], 'https://api.scryfall.com/cards/search?q=' + urllib.parse.quote(q) + '&order=' + order
    while url:
        d = get(url); out += d['data']; url = d.get('next_page'); time.sleep(0.12)
    return out

def main():
    today = datetime.date.today(); day = f'{today:%b} {today.day}, {today.year}'
    tmnt = {c['name'] for c in search(TMNT_Q, 'name')}
    # Commanders tab
    cs = [c for c in search(CMD_Q) if c['legalities']['commander'] == 'legal']
    COM = []
    for c in cs:
        nm = c['name']
        try: n = get(f'{EDH}/commanders/{slug(nm)}.json')['container']['json_dict']['card']['num_decks']
        except Exception: n = 0
        time.sleep(0.1)
        ci = ''.join(c['color_identity'])
        grp = 'Black-white' if len(ci) == 2 else 'Mono-black' if ci == 'B' else 'Mono-white'
        r = rec(nm, c, 1, [grp] + (['TMNT'] if nm in tmnt else []))
        r.update(r=0, x=0, d=n, y=SYN.get(nm, ''), u=c['scryfall_uri'].split('?')[0], g=grp, cmd=1)
        COM.append(r)
    COM.sort(key=lambda r: (['Black-white', 'Mono-black', 'Mono-white'].index(r['g']), 'TMNT' not in r['k'], -r['d']))
    for i, r in enumerate(COM): r['r'] = i + 1
    missing = [r['n'] for r in COM if not r['y']]
    if missing: print('SYN needed for', missing)
    # Builds tab
    s = slug(CMD)
    page = get(f'{EDH}/commanders/{s}.json')['container']['json_dict']
    decks = page['card']['num_decks']
    stats = {}
    for l in page['cardlists']:
        for v in l['cardviews']: stats.setdefault(v['name'], (v['num_decks'] / v['potential_decks'], v['synergy']))
    inb, qty = {}, {}
    for key, label in BUILDS:
        avg = get(f'{EDH}/average-decks/{s}{"/" + key if key else ""}.json')['deck']
        for t, cl in avg['cards'].items():
            for n, q in cl:
                inb.setdefault(n, []).append(label); qty.setdefault(n, q)   # basics: the average deck's count when it has one
        time.sleep(0.1)
    names = [CMD] + list(NOTED) + [n for n in inb if n not in NOTED and n != CMD]
    found = cards(names)
    BLD = []
    for n in names:
        c = found[n]; b = [l for _, l in BUILDS] if n == CMD else inb.get(n, [])
        k = b + (['TMNT'] if n in tmnt else []) + (['Worth noting'] if n in NOTED else [])
        r = rec(n, c, qty.get(n, 1) if n in BASICS else 1, k)
        st = stats.get(n)
        r.update(bl=b, sh=round(100 * st[0]) if st else None, sy=round(100 * st[1]) if st else None, y=NOTED.get(n, ''), bld=1)
        if n == CMD: r.update(sh=100, sy=0)
        land = 2 if n in BASICS else 1 if 'Land' in c['type_line'] else 0
        grp = 0 if n == CMD else 1 if n in NOTED else 2 if n in tmnt else 3
        r['o'] = (grp, land, list(NOTED).index(n) if n in NOTED else 0, -len(b), -(st[0] if st else 0))
        BLD.append(r)
    BLD.sort(key=lambda r: r['o'])
    for r in BLD: del r['o']
    avg_total = sum((r['p'] or 0) * r['q'] for r in BLD if 'Average deck' in r['bl'])
    srcs = (f'<p><b>Commanders tab:</b> every Commander-legal legendary Ninja whose colors fit in a white-black deck (Scryfall search <code>{html.escape(CMD_Q)}</code>). '
            'The three white-black ones come first, then mono-black, then mono-white; TMNT cards lead each group, then the most EDHREC decks. '
            'The lines under each are our own summaries of the card\'s text.</p>'
            f'<p><b>Builds tab:</b> {html.escape(CMD)} as the commander. EDHREC\'s <a href="https://edhrec.com/average-decks/{s}" target="_blank" rel="noopener">average deck</a> '
            f'and its four biggest theme builds ({", ".join(l for k, l in BUILDS[1:])}), from {decks:,} decks, merged: each card says which builds play it, and the Kind filter shows one build at a time '
            '(pick Average deck for the 99 plus commander). Order: the commander, then the cards we flagged as worth noting (added even where no build plays them), '
            'then TMNT cards (first printed in the Teenage Mutant Ninja Turtles set, its Eternal decks or Source Material), then the rest; inside each, cards in more builds first, then the most played.</p>'
            f'<p>Read {day}. Shares and synergy are EDHREC\'s for {html.escape(CMD)}. Prices are the cheapest paper printing on Scryfall; the total under the tabs is the average deck\'s.</p>')
    cfg = {'slug': 'ninja', 'deck': 'Ninjas in black and white', 'set': 'Commander-legal', 'cmd': CMD, 'alt': '', 'decks': decks,
           'edh': f'https://edhrec.com/commanders/{s}', 'srcs': srcs,
           'sub': f'{len(COM)} Ninja commanders · {CMD} builds: {len(BLD)} cards from 5 EDHREC builds · average deck ${avg_total:,.0f}'}
    t = open(os.path.join(HERE, 'cuts-template.html'), encoding='utf-8').read()
    def sub(old, new):   # one spot in cuts-template.html; stop if the template has changed under us
        nonlocal t
        assert old in t, 'template changed: ' + old[:60]
        t = t.replace(old, new)
    sub('__TITLE__', 'Ninjas in black and white')
    sub('/*CFG*/null', json.dumps(cfg, ensure_ascii=False))
    sub('/*ALL*/[]', json.dumps(manacost.fill(COM), ensure_ascii=False, separators=(',', ':')))
    sub('const EVERY=ALL;', 'const BLD=' + json.dumps(manacost.fill(BLD), ensure_ascii=False, separators=(',', ':')) + ';const EVERY=ALL.concat(BLD);')
    sub('const DECK_TOTAL=ALL.reduce(', "const DECK_TOTAL=BLD.filter(c=>c.bl.includes('Average deck')).reduce(")
    sub("const TABS={deck:'Deck',", "const TABS={deck:'Commanders',build:'Builds',")
    sub("if(k=='deck')return ALL.filter(c=>!mark[c.n]);", "if(k=='deck')return ALL.filter(c=>!mark[c.n]);if(k=='build')return BLD.filter(c=>!mark[c.n]);")
    sub('<button data-v="deck" aria-pressed="true">Deck</button>', '<button data-v="deck" aria-pressed="true">Commanders</button><button data-v="build" aria-pressed="false">Builds</button>')
    sub('<option value="">Most cut first</option>', '<option value="">Our order</option>')
    sub('<label>Kind<select', '<label>Build or tag<select')
    sub("function btns(c){const home='Deck';", "function btns(c){const home=c.bld?'Builds':'Commanders';")
    sub("${c.n==CFG.cmd?' · commander':c.n==CFG.alt?' · alt commander':''}", "${c.bld&&c.n==CFG.cmd?' · commander':''}")
    sub('function why(c){return ',
        "const T=s=>`<p class=\"cite\" style=\"text-transform:none;letter-spacing:0\">${s}</p>`;"
        "function why(c){if(c.cmd)return `<p class=\"cite\"><b>#${c.r} · ${c.g}</b>${c.k.includes('TMNT')?' · TMNT':''} · ${c.d.toLocaleString('en-US')} decks on EDHREC · <a href=\"${c.u}\" target=\"_blank\" rel=\"noopener\">card text</a></p>`+T(c.y);"
        "if(c.bld)return `<p class=\"cite\"><b>${c.n==CFG.cmd?'Commander':c.y?'Worth noting':c.k.includes('TMNT')?'TMNT':c.bl.length+' of 5 builds'}</b>${c.sh!=null?` · in ${c.sh}% of decks · synergy ${c.sy>0?'+':''}${c.sy}%`:' · not on EDHREC\\'s list'} · <a href=\"${c.u}\" target=\"_blank\" rel=\"noopener\">card text</a></p>`"
        "+T(c.bl.length?'In: '+c.bl.join(', '):'In none of the 5 builds')+(c.y?T(c.y):'');return ")
    sub('id="back" href="./"', 'id="back" href="../links.html"')   # ninja/ has one page: Back goes to the table of contents
    os.makedirs(OUT, exist_ok=True)
    open(os.path.join(OUT, 'index.html'), 'w', encoding='utf-8', newline='\n').write(t)
    print(len(COM), 'commanders;', len(BLD), 'build cards; avg $%.0f' % avg_total)
    print('noted in builds:', {n: inb.get(n, []) for n in NOTED})
    print('no price:', [r['n'] for r in COM + BLD if r['p'] is None])
    print('first 25 of Builds:', [r['n'] for r in BLD[:25]])

main()
