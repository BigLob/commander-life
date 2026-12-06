"""Build cutreview/<slug>.html: a cut review for the precons with the most picks on buylist.txt (the user's ask, Dec 4, 2026:
"for the top 5, build me a cut review carousel by deck with the selections I put. Don't show me any of the top 15 most added").

Each page holds that deck's yes and maybe picks from buylist.txt (its own lands are in the land bank section and stay out),
minus the 15 adds the approver picked for it (theme/<slug>.json's first 15 adds). So what's left is the extra adds from More
options, planeswalkers, tutors, Game Changers and wincons. Same carousel as cuts/ (cuts-template.html): Trash is shown as
Cut and Bench as Unsure; the marks sync to tables/t7q2xm4k-picks like every carousel's. Off-theme cards first (no tab's
entry passes one of the deck's theme tests), then maybes, then yeses, each in the approver's order.

Run from the repo root:  python tools/carousel/cut_review.py
"""
import manacost
import datetime, html, json, os, re, sys, urllib.parse
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.join(HERE, '..', '..')
sys.path.insert(0, HERE)
from make import get, record
OUT = os.path.join(ROOT, 'cutreview')

# (slug, deck name on buylist.txt): the five precons with the most non-land picks on Dec 4, 2026
DONE = [('eternal-might', 'Eternal Might'), ('living-energy', 'Living Energy'), ('draconic-destruction', 'Draconic Destruction'),
         ('silverquill-influence', 'Silverquill Influence'), ('grave-danger', 'Grave Danger')]
TABS = [('adds', 'Add'), ('pws', 'Planeswalker'), ('tutors', 'Tutor'), ('gcs', 'Game Changer'), ('wins', 'Wincon')]
KTABS = [('Off-theme', 'Off-theme'), ('Maybe', 'Maybe'), ('Adds', 'Add'), ('PWs', 'Planeswalker'), ('Tutors', 'Tutor'),
         ('GCs', 'Game Changer'), ('Wincons', 'Wincon')]
KIND = {'add': 'Add', 'planeswalker': 'Planeswalker', 'tutor': 'Tutor', 'game changer': 'Game Changer', 'wincon': 'Wincon'}

def picks(deck):
    """{name: (kinds, maybe?)} for the deck's lines on buylist.txt, lands (land bank section) left out."""
    out = {}
    for line in open(os.path.join(ROOT, 'buylist.txt'), encoding='utf-8'):
        p = [x.strip() for x in line.split('|')]
        if len(p) < 6 or not re.match(r'\d{4}-', p[0]) or p[4] != deck: continue
        m = re.search(r'\(([^()]*)\)\s*$', p[5])
        ks = [x.strip() for x in m.group(1).split(',')] if m else []
        out[re.sub(r'\s*\(.*$', '', p[1])] = ([KIND[k] for k in ks if k in KIND], 'maybe' in ks)
    return out

def scry(names):
    cards = {}
    for i in range(0, len(names), 75):
        d = json.loads(get('https://api.scryfall.com/cards/collection',
                           json.dumps({'identifiers': [{'name': n} for n in names[i:i + 75]]}).encode()))
        for c in d['data']:
            cards[c['name']] = c
            if c.get('card_faces'): cards[c['card_faces'][0]['name']] = c
        if d.get('not_found'): print('  not found:', d['not_found'])
    return cards

def build(slug, deck, today):
    J = json.load(open(os.path.join(ROOT, 'theme', slug + '.json'), encoding='utf-8'))
    top = {x['n'] for x in J['adds'][:15]}
    P = picks(deck)
    keep = {n: v for n, v in P.items() if n not in top}
    order, info, fits = {}, {}, {}
    for t, _ in TABS:   # the approver's order: adds by score, then the other tabs
        for x in J.get(t) or []:
            order.setdefault(x['n'], len(order)); info.setdefault(x['n'], x)
            # On-theme if any tab's entry passes one of the deck's theme tests (adds: theme True; other tabs: the test's name)
            fits[x['n']] = fits.get(x['n'], False) or bool(x.get('theme'))
    # Off-theme first, then maybes, then yeses (the user's ask, Dec 4, 2026); the approver's order inside each group
    grp = lambda n: 0 if not fits.get(n) else 1 if keep[n][1] else 2
    names = sorted(keep, key=lambda n: (grp(n), order.get(n, 9999), n))
    cards = scry(names)
    ALL = []
    for n in names:
        c = cards.get(n)
        if not c: print('  missing', n); continue
        ks, maybe = keep[n]
        x = info.get(n, {})
        r = record(1, c)
        off = not fits.get(n)
        r.update(k=ks + (['Maybe'] if maybe else ['Yes']) + (['Off-theme'] if off else []), r=len(ALL) + 1, x=0,
                 o=' · '.join(filter(None, ['<b>Off-theme</b>' if off else '', 'Maybe' if maybe else 'Yes', ', '.join(ks), x.get('job') if x.get('job') != 'Off-theme' else '',
                                            ('Fits: ' + x['theme']) if isinstance(x.get('theme'), str) else ''])),
                 u=x.get('url') or 'https://scryfall.com/search?q=' + urllib.parse.quote(f'!"{n}"'))
        ALL.append(r)
    n, mb, off = len(ALL), sum(1 for r in ALL if 'Maybe' in r['k']), sum(1 for r in ALL if 'Off-theme' in r['k'])
    gone = sorted(top & set(P))
    srcs = (f'<p><b>What this is:</b> every card you said yes or maybe to for {html.escape(deck)} in Approve theme picks '
            f'(as logged on the buy list, {today:%b} {today.day}, {today.year}), minus the 15 adds the approver picked for it, '
            f'so only the extras are here: more add options, planeswalkers, tutors, Game Changers and wincons. '
            f'The deck\'s lands are in the land bank and aren\'t shown. Off-theme cards come first (they pass none of the deck\'s theme tests), then maybes, then yeses. Tap <b>Cut</b> to take a card off, '
            f'<b>Unsure</b> to set it aside; what\'s left on the Deck tab stays. Your marks are saved to the shared table.</p>'
            f'<p>Left out as part of the picked 15 ({len(gone)}): {html.escape(", ".join(gone))}.</p>')
    render(slug, deck, ALL, srcs, f'{n} picks beyond the 15 · {off} off-theme · {mb} maybe · off-theme first, then maybes, then yeses',
           KTABS, '<option value="">Off-theme, maybes, yeses</option>')
    print(f'{deck}: {n} cards ({off} off-theme, {mb} maybe), {len(gone)} of the picked 15 left out')
    return deck, slug, n, mb, off, [[r['n'], int('Maybe' in r['k']), int('Off-theme' in r['k'])] for r in ALL]

def render(slug, deck, ALL, srcs, sub, ktabs, order_opt, out=None):
    n = len(ALL)
    cfg = {'slug': 'cutreview-' + slug, 'deck': f'{deck}: cut review', 'set': '', 'cmd': '', 'alt': '', 'decks': n,
           'edh': '', 'srcs': srcs, 'sub': sub}
    t = open(os.path.join(HERE, 'cuts-template.html'), encoding='utf-8').read()
    t, k = re.subn(r"function why\(c\)\{return `.*?`\}",
        lambda m: "function why(c){return `<p class=\"cite\">${c.o?c.o+'<br>':''}<a href=\"${c.u}\" target=\"_blank\" rel=\"noopener\">card text</a></p>`}",
        t, count=1, flags=re.S)
    assert k == 1
    # Trash reads as Cut and Bench as Unsure here; the stored mark names stay the template's, so syncing is unchanged.
    for a, b in [(">Bench</button>", ">Unsure</button>"), (">Trash</button>", ">Cut</button>"),
                 ("bench:'Bench',trash:'Trash'", "bench:'Unsure',trash:'Cut'"),
                 ('Use the Fav, Bench and Trash buttons', 'Use the Fav, Unsure and Cut buttons'),
                 ('<option value="">Most cut first</option>', order_opt)]:
        assert a in t, a
        t = t.replace(a, b)
    # Kind tabs after Deck (the user's ask, Dec 5, 2026: tabs for Game Changers, tutors, planeswalkers... to filter by), each the
    # Deck tab's cards (not cut or unsure) carrying that kind; a tab only shows when the deck has a card for it.
    kinds = [(f'k{i}', lab, kw) for i, (lab, kw) in enumerate(ktabs) if any(kw in r['k'] for r in ALL)]
    for a, b in [("const TABS={deck:'Deck',", "const TABS={deck:'Deck'," + ''.join(f"{v}:'{lab}'," for v, lab, _ in kinds)),
                 ("if(k=='deck')return ALL.filter(c=>!mark[c.n]);",
                  "if(k=='deck')return ALL.filter(c=>!mark[c.n]);" + ''.join(f"if(k=='{v}')return ALL.filter(c=>!mark[c.n]&&c.k.includes({json.dumps(kw)}));" for v, _, kw in kinds)),
                 ('<button data-v="deck" aria-pressed="true">Deck</button>',
                  '<button data-v="deck" aria-pressed="true">Deck</button>' + ''.join(f'<button data-v="{v}" aria-pressed="false">{lab}</button>' for v, lab, _ in kinds))]:
        assert a in t, a
        t = t.replace(a, b, 1)
    # Sleek top (the user, Dec 6, 2026, with a screenshot: "cut all the bullshit at the top"): no title, count line, sources
    # or Fav tab; the tabs scroll in one row with Sort & filter beside them.
    for a, b in [('<div class="seg" id="seg">', '<div class="top"><div class="seg" id="seg">'),
                 ('title="Favorites: count, their cost / whole deck cost"></span></div>', 'title="Favorites: count, their cost / whole deck cost"></span></div></div>'),
                 ('</style>\n<header>', 'header,.srcs,#favtot,.seg [data-v="fav"]{display:none}\n'
                  '.top{display:flex;align-items:center;gap:6px;padding-top:max(8px,env(safe-area-inset-top,0px))}'
                  '.top .seg{flex:1;flex-wrap:nowrap;overflow-x:auto;scrollbar-width:none;padding-block:0}.top .seg::-webkit-scrollbar{display:none}'
                  '.top .seg button{flex:none}.top .bar{padding:0;flex:none}\n'
                  '@media (orientation:landscape) and (max-height:560px){.top{grid-column:1/-1;grid-row:1;padding-block:8px 4px}}\n</style>\n<header>')]:
        assert a in t, a
        t = t.replace(a, b, 1)
    t = (t.replace('__TITLE__', html.escape(deck) + ': cut review').replace('/*CFG*/null', json.dumps(cfg, ensure_ascii=False))
          .replace('/*ALL*/[]', json.dumps(manacost.fill(ALL), ensure_ascii=False, separators=(',', ':'))))
    open(out or os.path.join(OUT, slug + '.html'), 'w', encoding='utf-8', newline='\n').write(t)

# Deck builds (the user's ask, Dec 6, 2026: the precons' review is done and cleared; Sheoldred, Jace and FG next).
# Every card the build prints, basics left out: its extra picks (outside the 100) first, then the 100.
BUILDS = [('sheoldred', 'Sheoldred', 'Sheoldred'), ('jace', 'Jace', 'Jace planeswalkers')]
BKIND = {'in the 100': 'In the 100', 'more options': 'Extra pick', 'land': 'Top land', 'planeswalker': 'Planeswalker',
         'tutor': 'Tutor', 'game changer': 'Game Changer', 'wincon': 'Wincon'}
BTABS = [('Extras', 'Extra'), ('The 100', 'In the 100'), ('Lands', 'Land'), ('PWs', 'Planeswalker'), ('Tutors', 'Tutor'),
         ('GCs', 'Game Changer'), ('Wincons', 'Wincon')]

def build_list(slug, deck, items, about, out=None):
    """items: [(name, kinds)] in order. Cards tagged In the 100 or Extra, plus Land for lands, and their kinds."""
    cards = scry([n for n, _ in items])
    ALL = []
    for nm, ks in items:
        c = cards.get(nm) or scry([nm]).get(nm)  # a batch can drop a card (Sign in Blood, Dec 6, 2026): ask again alone
        if not c: print('  missing', nm); continue
        r = record(1, c)
        if 'Basic Land' in r['t']: continue
        side = 'In the 100' if 'In the 100' in ks else 'Extra'
        ks = [k for k in ks if k not in ('In the 100', 'Extra pick')]
        r.update(k=[side] + ks + (['Land'] if 'Land' in r['t'] else []), r=len(ALL) + 1, x=0,
                 o=' · '.join(['<b>Extra pick</b>' if side == 'Extra' else 'In the 100'] + ks),
                 u='https://scryfall.com/search?q=' + urllib.parse.quote(f'!"{nm}"'))
        ALL.append(r)
    ALL.sort(key=lambda r: (r['k'][0] != 'Extra', r['r']))
    for i, r in enumerate(ALL): r['r'] = i + 1
    n, ex = len(ALL), sum(1 for r in ALL if r['k'][0] == 'Extra')
    if ex in (0, n):  # one list, no 100 (FG): no side tag or tab
        for r in ALL:
            r['k'] = r['k'][1:]; r['o'] = ' · '.join(r['o'].split(' · ')[1:])
    srcs = (f'<p><b>What this is:</b> {about} Basic lands are left out. Tap <b>Cut</b> to take a card off the print list, '
            f'<b>Unsure</b> to set it aside; what\'s left on the Deck tab stays.</p>')
    render(slug, deck, ALL, srcs, f'{n} cards · {ex} extra picks first, then the 100' if ex < n else f'{n} cards',
           BTABS, '<option value="">Extras first, then the 100</option>', out)
    print(f'{deck}: {n} cards ({ex} extra)')
    return deck, slug, n, 0, 0, [[r['n'], 0, 0] for r in ALL]

def buylist_items(deck):
    out = {}
    for line in open(os.path.join(ROOT, 'buylist.txt'), encoding='utf-8'):
        p = [x.strip() for x in line.split('|')]
        if len(p) < 6 or not re.match(r'\d{4}-', p[0]) or p[4] != deck: continue
        if re.search(r'\b(got|bought|have|done|cut|set aside|left out)\b', p[5], re.I) or 'token' in p[5]: continue
        m = re.search(r'\(([^()]*)\)\s*$', p[5])
        ks = [BKIND[k.strip()] for k in (m.group(1).split(',') if m else []) if k.strip() in BKIND]
        if 'In the 100' not in ks: ks = ['Extra pick'] + ks
        nm = re.sub(r'\s+x\d+\b.*$', '', re.sub(r'\s*\(.*$', '', p[1])).strip()
        out.setdefault(nm, []).extend(k for k in ks if k not in out.get(nm, []))
    return list(out.items())

def index(rows):
    """The deck list. Its counts are worked out in the page from the user's Cut and Unsure marks (the user's ask, Dec 5, 2026:
    the numbers should match the cuts): this browser's marks first (what the carousel shows here), else the shared table's."""
    head = open(os.path.join(ROOT, 'links.html'), encoding='utf-8').read()
    head = head[:head.index('</style>') + len('</style>')].replace('<title>All Our Pages</title>', '<title>Cut review</title>')
    li = ''.join(f'<li><a href="{s}.html"><span class="i">✂️</span><span class="t">{html.escape(d)}</span>'
                 f'<span class="d" data-s="{s}">{n} cards</span><span class="go">›</span></a></li>'
                 for d, s, n, m, o, _ in rows)
    data = json.dumps({s: c for d, s, n, m, o, c in rows}, ensure_ascii=False, separators=(',', ':'))
    js = ('<script>\n/* Each deck\'s cards as [name, maybe, off-theme]; marks are pc-cutreview-<slug>-marks, {name: "trash" | "bench"} */\n'
          f'const CARDS={data};\n'
          """const DB='https://commander-life-39708-default-rtdb.firebaseio.com/tables/t7q2xm4k-picks/';
let shared={};  /* marks from the shared table: every carousel uploads all marks its browser holds, so take the newest copy */
const key=s=>'pc-cutreview-'+s+'-marks';
function marksOf(s){const l=localStorage.getItem(key(s));if(l!=null){try{return JSON.parse(l)}catch(e){}}return shared[s]||{}}
function paint(){let all=0,cutAll=0;
 for(const el of document.querySelectorAll('.d[data-s]')){const s=el.dataset.s,c=CARDS[s],mk=marksOf(s);
  let cut=0,uns=0,off=0,mb=0;for(const [n,m,o] of c){const k=mk[n];if(k=='trash')cut++;else if(k=='bench')uns++;else{off+=o;mb+=m}}
  const left=c.length-cut-uns;all+=c.length;cutAll+=cut;
  el.textContent=(cut||uns?`${left} left of ${c.length} · ${cut} cut`+(uns?` · ${uns} unsure`:''):`${c.length} cards`)}
 document.getElementById('tot').textContent=`Cut so far: ${cutAll} of ${all}.`}
async function pull(){try{const got=await Promise.all(Object.keys(CARDS).map(s=>
  fetch(DB+'commander-life_cutreview_'+s+'_html.json',{cache:'no-store'}).then(r=>r.ok?r.json():null).catch(()=>null)));
 const best={};for(const o of got){if(!o)continue;for(const s in CARDS){const v=o[key(s)];if(v!=null&&(!best[s]||(o.at||0)>best[s].at))best[s]={at:o.at||0,v}}}
 for(const s in best){try{shared[s]=JSON.parse(best[s].v)}catch(e){}}paint()}catch(e){}}
paint();pull();
addEventListener('pageshow',()=>{paint();pull()});  /* coming Back from a carousel shows its new cuts */
</script>\n""")
    body = ('</head><body>\n<h1>Cut review</h1>\n<p class="note">The deck builds on the first print list (the precons\' review is done). '
            'Cut what doesn\'t need printing. Counts follow your Cut and Unsure marks. <span id="tot"></span></p>\n<ul>' + li +
            '</ul>\n<p class="note"><a href="../links.html" style="display:inline;padding:0;color:var(--accent)">‹ All our pages</a></p>\n' + js + '</body></html>\n')
    open(os.path.join(OUT, 'index.html'), 'w', encoding='utf-8', newline='\n').write(head + body)

def main():
    os.makedirs(OUT, exist_ok=True)
    today = datetime.date.today()
    rows = [build_list(s, d, buylist_items(b), f'every card the {d} build puts on the first print list ({today:%b} {today.day}, {today.year}): '
                       'the extra picks outside the 100 first, then the 100.') for s, d, b in BUILDS]
    index(rows)
    # FG never goes on the site (discretion): its review is a private claude.ai artifact, written to the path given.
    if len(sys.argv) > 1:
        from proxy_master import gather
        _, chat, inbox, _ = gather()
        build_list('fg', 'FG', [(n, ['In the 100']) for n in chat if n not in inbox],
                   'every FG proxy on the first print list (the SA box\'s cards left out).', sys.argv[1])

if __name__ == '__main__':
    sys.path.insert(0, os.path.join(HERE, '..'))
    main()
