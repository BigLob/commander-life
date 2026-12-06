"""Build archenemy-schemes-proxies.html/.pdf: every Archenemy scheme except Archenemy: Nicol Bolas's own 20 (82),
as our own LANDSCAPE cards at regular card size (3.5 x 2.5 in; the user, Dec 6, 2026: like the real schemes but
much smaller, landscape, backs don't matter). Until Dec 6 this sheet was Scryfall's portrait scans shrunk to
2.5 x 3.5 (v1.114, in git history).

Each set looks different (SETS): frame colors, its Scryfall set symbol at the end of the type line, its name in the
footer; the promos have a foil-like sheen. Each card: name bar across the top, the scheme's art (Scryfall art_crop, nearly square) in a block on the left,
then on the right the type line ("Scheme", or "Ongoing scheme" in gold), the rules text with reminder text in
italics, the archenemy's taunt (flavor text) under a hairline, and a footer with set, number and artist.
Rules text shrinks card by card until it fits (fitAll() in the page; the PDF waits for body[data-fit]).
Page: US Letter turned landscape, 3 x 3 cards (10.5 x 7.5 in), so every cut line is at least 0.25 in inside
the paper's edge. Single-sided, no blank backs. Art loads from Scryfall's CDN.
Printings: Archenemy (OARC) first, then DCI promos, then Duskmourn Commander (DSC); one copy per name.
Run from the repo root:  python tools/carousel/scheme_proxies.py   (SCHEMES_CACHE=<file> reuses the download)
Then print the PDF:      python tools/carousel/scheme_proxies.py --pdf   (serves the repo on localhost)
And the card images:     python tools/carousel/scheme_proxies.py --art   (schemes-art/, for the print shop)
"""
import html, json, os, re, sys, urllib.request, urllib.parse

ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'))
OUT = 'archenemy-schemes-proxies'


def get(u):
    return urllib.request.urlopen(urllib.request.Request(u, headers={'User-Agent': 'commander-life/1.0', 'Accept': 'application/json'})).read()


def schemes():
    cache = os.environ.get('SCHEMES_CACHE')
    if cache and os.path.exists(cache):
        return json.load(open(cache, encoding='utf-8'))
    url = 'https://api.scryfall.com/cards/search?' + urllib.parse.urlencode({'q': 't:scheme', 'unique': 'prints', 'order': 'set'})
    data = []
    while url:
        d = json.loads(get(url))
        data += d['data']
        url = d.get('next_page')
    if cache:
        json.dump(data, open(cache, 'w', encoding='utf-8'))
    return data


def sym(s):
    t = s[1:-1]
    if t == 'T':
        return '<span class="ms">&#x21B7;</span>'
    return f'<span class="ms{" w" if len(t) > 1 else ""}">{html.escape(t)}</span>'


def symtext(s):
    out, last = [], 0
    for m in re.finditer(r'\{[^}]+\}', s):
        out += [html.escape(s[last:m.start()]), sym(m.group(0))]
        last = m.end()
    return ''.join(out) + html.escape(s[last:])


def rules(t):
    # reminder text in parentheses is italic, as printed
    return ''.join(f'<p>{re.sub(r"[(]([^()]*)[)]", r"<i>(\1)</i>", symtext(line))}</p>' for line in t.split('\n') if line)


# Each set has its own look (the user, Dec 6, 2026: tell the sets apart, the promos looking special): frame colors
# (.s-<key> in CSS), its set symbol from Scryfall at the end of the type line, as on a real card, and its name in
# the footer. The 5 DCI promos (2010, numbered 54 to 58 after the Archenemy set) get a foil-like sheen.
SETS = {
    'oarc': ('arc', 'Archenemy 2010', 'arc'),
    'dci': ('promo', '★ Promo 2010', 'dci'),
    'dsc': ('dsc', 'Duskmourn Commander 2024', 'dsc'),
}


def symbols():
    # Scryfall's set icons, inlined so CSS can color them (fill: currentColor)
    out = {}
    for key, _, icon in SETS.values():
        svg = get(f'https://svgs.scryfall.io/sets/{icon}.svg').decode('utf-8')
        svg = re.sub(r'<\?xml[^>]*>', '', svg)
        svg = re.sub(r'\sfill="[^"]*"', '', svg).replace('<svg ', '<svg fill="currentColor" aria-hidden="true" ', 1)
        out[key] = svg
    return out


def quotes(t):
    # Curly quotes as printed, and Scryfall's *word* (a word set in roman inside italic flavor) as roman.
    t = re.sub(r'(^|[\s(—-])"', '\\1\u201c', t).replace('"', '\u201d')
    t = re.sub(r"(^|[\s(—-])'", '\\1\u2018', t).replace("'", '\u2019')
    t = html.escape(t, quote=False)
    return re.sub(r'\*([^*]+)\*', r'<span class="rm">\1</span>', t).replace('\n', '<br>')


def face(c, i, n, syms):
    key, label, _ = SETS[c['set']]
    ongoing = c['type_line'].startswith('Ongoing')
    flavor = c.get('flavor_text', '')
    fl = f'<p class="fl">{quotes(flavor)}</p>' if flavor else ''
    num = c['collector_number'].rstrip('★')
    return (f'<div class="card s-{key}{" on" if ongoing else ""}" data-id="{c["set"].upper()}-{num}">'
            f'<div class="nm"><span>{html.escape(c["name"])}</span></div>'
            f'<div class="art" style="background-image:url({html.escape(c["image_uris"]["art_crop"])})"></div>'
            f'<div class="side"><div class="ty"><span>{"Ongoing scheme" if ongoing else "Scheme"}</span><span class="sym">{syms[key]}</span></div>'
            f'<div class="tx"><div class="in">{rules(c["oracle_text"])}{fl}</div></div></div>'
            f'<div class="ft"><span><b>{label}</b> · {c["set"].upper()} {num} · {i}/{n}</span><span>Art: {html.escape(c.get("artist", ""))}</span></div></div>')


CSS = '''@font-face{font-family:Matrix;src:url(fonts/Matrix-Bold.woff)}
@font-face{font-family:Plantin;src:url(fonts/Mplantin-text.woff);unicode-range:U+20-7E,U+A0-FF,U+152-153,U+2013-2014,U+2018-201E,U+2020-2022,U+2026,U+2122}
@page{size:11in 8.5in;margin:0}
*{box-sizing:border-box}
html{background:#888}body{margin:0;font-family:Plantin,Georgia,serif}
.note{font:14px system-ui;padding:10px 14px;background:#fff}
.pg{width:11in;height:8.5in;padding:.5in .25in;display:grid;grid-template-columns:repeat(3,3.5in);grid-template-rows:repeat(3,2.5in);
  background:#fff;margin:0 auto 10px;break-after:page}
.card{position:relative;width:3.5in;height:2.5in;overflow:hidden;outline:.5px solid #999;padding:.09in;color:#1d1712;
  background:radial-gradient(130% 120% at 30% 0,var(--f1),var(--f2));display:grid;gap:.05in;
  grid-template-columns:1.42in 1fr;grid-template-rows:.27in 1fr .1in;grid-template-areas:"nm nm" "art side" "ft ft";
  --f1:#3a2c24;--f2:#120d0b;--edge:#a98247;--n1:#3b2d22;--n2:#211812;--nt:#f4e6c6;--bar:#efe3c8;--bar2:#dccfb2;--sym:#c99a52;--ft:#cdbb98}
/* Archenemy 2010: warm bronze on brown-black */
/* Promo: violet-black with a silver edge and a foil-like sheen across the frame */
.s-promo{--f1:#3a2c5a;--f2:#0e0a18;--edge:#d3dae6;--n1:#3e3560;--n2:#1b1530;--nt:#f3f5fb;--bar:#f1f2f6;--bar2:#d4d8e2;--sym:#e9edf5;--ft:#c9cfe0;
  background:repeating-linear-gradient(118deg,#fff0 0 .18in,#ffffff14 .24in,#9fd8ff1c .3in,#ffc8f01a .36in,#fff0 .44in),radial-gradient(130% 120% at 30% 0,var(--f1),var(--f2))}
/* Duskmourn Commander: a light ash-grey frame with blood-red edges and a charcoal name bar (the user, Dec 6, 2026:
   the first try, murky green-black, was too close to Archenemy's brown, so this one is light where both others are dark) */
.s-dsc{--f1:#d3d5d6;--f2:#8a8e92;--edge:#8e2a22;--n1:#2c2f32;--n2:#131517;--nt:#efe9d6;--bar:#f3f1ea;--bar2:#d9d6cd;--sym:#1d1e20;--ft:#27292b}
.s-dsc .nm{box-shadow:inset 0 -2px 0 #a3241b}
.s-dsc .ty .sym svg{filter:none}
.s-dsc.on .ty{color:#8a5a06;border-bottom-color:#8a5a06}
.blank{background:#fff;outline:none}
.nm{grid-area:nm;background:linear-gradient(var(--n1),var(--n2));border:1px solid var(--edge);border-radius:.06in;display:flex;align-items:center;padding:0 .08in;overflow:hidden}
.nm span{font:.155in/1 Matrix,Georgia,serif;color:var(--nt);white-space:nowrap;transform-origin:left center}
.art{grid-area:art;border:1px solid var(--edge);border-radius:.03in;background-size:cover;background-position:50% 35%;background-repeat:no-repeat}
.side{grid-area:side;display:flex;flex-direction:column;gap:.04in;min-height:0}
.ty{display:flex;justify-content:space-between;align-items:center;height:.19in;font:.11in/1 Matrix,Georgia,serif;color:var(--edge);letter-spacing:.02em;padding:0 .02in .02in .03in;border-bottom:.7px solid var(--edge)}
.ty .sym{display:flex;align-items:center;height:.165in;color:var(--sym)}.ty .sym svg{height:100%;width:auto;max-width:.36in;filter:drop-shadow(0 0 .6px #000)}
/* ongoing: gold type line in every set */
.on .ty{color:#e8bd4c;border-bottom:1.2px solid #e8bd4c}
.tx{flex:1;min-height:0;background:linear-gradient(var(--bar),var(--bar2));border:.7px solid #0008;border-radius:.04in;padding:.05in .06in;overflow:hidden;display:flex;align-items:center}
.in{width:100%;font-size:var(--fs,7.5pt);line-height:1.2}
.in p{margin:0 0 .25em}.in p:last-child{margin-bottom:0}
.in i{font-style:italic;color:#4a3b2b}
.in .fl{font-style:italic;color:#4a3b2b;border-top:.5px solid #0004;padding-top:.3em;margin-top:.35em}
.in .rm{font-style:normal}
.ms{display:inline-block;min-width:1.15em;height:1.15em;line-height:1.05em;border:.6px solid #1d1712;border-radius:50%;text-align:center;font-size:.8em;vertical-align:.05em;margin:0 .05em}
.ms.w{border-radius:.6em;padding:0 .2em}
.ft{grid-area:ft;display:flex;justify-content:space-between;align-items:center;font:.062in/1 system-ui,sans-serif;color:var(--ft)}
.ft b{font-weight:600;color:var(--sym)}
/* ?one&bleed=0.125in: one card per tile with the frame run out past the trim (for schemes-art/ and the print shop) */
.one .note,.one .blank{display:none}
.one .pg{width:auto;height:auto;padding:20px;display:flex;flex-wrap:wrap;gap:20px;margin:0}
.one .card{width:calc(3.5in + 2*var(--bl,0in));height:calc(2.5in + 2*var(--bl,0in));padding:calc(.09in + var(--bl,0in));outline:none}
@media print{html{background:#fff}.note{display:none}.pg{margin:0}.pg:last-child{break-after:auto}}'''

JS = '''<script>
{const q=new URLSearchParams(location.search);if(q.has('one')){document.body.classList.add('one');document.body.style.setProperty('--bl',q.get('bleed')||'0in')}}
function fitAll(){
 document.querySelectorAll('.nm span').forEach(s=>{const w=s.parentElement.clientWidth-14;if(s.scrollWidth>w)s.style.transform='scaleX('+(w/s.scrollWidth)+')'});
 document.querySelectorAll('.tx').forEach(b=>{const i=b.firstElementChild;let s=8;i.style.setProperty('--fs',s+'pt');
  while(i.scrollHeight>b.clientHeight-6&&s>5.25){s-=.25;i.style.setProperty('--fs',s+'pt')}});
 document.body.dataset.fit=1}
(document.fonts?document.fonts.ready:Promise.resolve()).then(fitAll);
</script>'''


def build():
    data = schemes()
    bolas = {c['name'] for c in data if c['set'] == 'oe01'}
    rank = {'oarc': 0, 'dci': 1, 'dsc': 2}
    pick = {}
    for c in data:
        if c['set'] in rank and c['name'] not in bolas and (c['name'] not in pick or rank[c['set']] < rank[pick[c['name']]['set']]):
            pick[c['name']] = c
    cards = sorted(pick.values(), key=lambda c: (rank[c['set']], c['name']))
    n = len(cards)
    syms = symbols()
    faces = [face(c, i + 1, n, syms) for i, c in enumerate(cards)]
    pages = []
    for i in range(0, n, 9):
        p = faces[i:i + 9]
        pages.append('<section class="pg">' + ''.join(p) + '<div class="card blank"></div>' * (9 - len(p)) + '</section>')
    board = re.search(r'<!-- app-board-link.*?</script>', open(os.path.join(ROOT, 'xenagos-proxies.html'), encoding='utf-8').read(), re.S).group(0)
    page = f'''<!doctype html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Archenemy Scheme Proxies</title>
{board}
<style>{CSS}</style></head><body>
<div class="note">{n} schemes that aren't Nicol Bolas's, landscape at regular card size (3.5 × 2.5 in), 9 per Letter page turned sideways, {len(pages)} pages.
Print at 100% (Actual size), landscape, then cut on the outlines.</div>
{''.join(pages)}
{JS}</body></html>'''
    open(os.path.join(ROOT, OUT + '.html'), 'w', encoding='utf-8', newline='\n').write(page)
    open(os.path.join(ROOT, OUT + '.txt'), 'w', encoding='utf-8', newline='\n').write(
        ''.join(f"1 {c['name']} ({c['set'].upper()}) {c['collector_number'].rstrip('★')}\n" for c in cards))
    print(n, 'schemes,', len(pages), 'pages,', sum(1 for c in cards if c['type_line'].startswith('Ongoing')), 'ongoing')


ART = 'schemes-art'
BLEED = 0.125  # inches past the trim on each side: the usual print-shop bleed (Legacy Print Group's isn't known yet)
DPI = 300


def serve():
    import functools, http.server, threading
    h = functools.partial(http.server.SimpleHTTPRequestHandler, directory=ROOT)
    h.log_message = lambda *a: None
    srv = http.server.ThreadingHTTPServer(('127.0.0.1', 0), h)
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    return srv


def art():
    """schemes-art/<SET>-<number>.jpg: each finished card, landscape, 300 dpi, with BLEED of frame past the trim
    (3.75 x 2.75 in, 1125 x 825 px; the trim is the middle 3.5 x 2.5 in). The print file uses these for the schemes
    on first-print-list.txt. A portrait layout turns them 90 degrees."""
    from playwright.sync_api import sync_playwright
    out = os.path.join(ROOT, ART)
    os.makedirs(out, exist_ok=True)
    srv = serve()
    with sync_playwright() as p:
        b = p.chromium.launch()
        pg = b.new_page(device_scale_factor=DPI / 96, viewport={'width': 1400, 'height': 1000})
        pg.goto(f'http://127.0.0.1:{srv.server_address[1]}/{OUT}.html?one&bleed={BLEED}in', wait_until='networkidle')
        pg.wait_for_selector('body[data-fit]')
        cards = pg.query_selector_all('.card[data-id]')
        keep = set()
        for c in cards:
            f = c.get_attribute('data-id') + '.jpg'
            keep.add(f)
            c.screenshot(path=os.path.join(out, f), type='jpeg', quality=92)
        b.close()
    srv.shutdown()
    for f in os.listdir(out):
        if f.endswith('.jpg') and f not in keep:
            os.remove(os.path.join(out, f))
    print(len(keep), 'card images in', ART + '/')


def pdf():
    # Serve the repo over http so fonts/ loads (file:// blocks it), then print once every card's text fits.
    from playwright.sync_api import sync_playwright
    srv = serve()
    with sync_playwright() as p:
        b = p.chromium.launch()
        pg = b.new_page()
        pg.goto(f'http://127.0.0.1:{srv.server_address[1]}/{OUT}.html', wait_until='networkidle')
        pg.wait_for_selector('body[data-fit]')
        small = pg.evaluate("[...document.querySelectorAll('.in')].map(i=>[i.closest('.card').querySelector('.nm span').textContent, parseFloat(i.style.getPropertyValue('--fs'))]).filter(x=>x[1]<6.5)")
        over = pg.evaluate("[...document.querySelectorAll('.tx')].filter(b=>b.firstElementChild.scrollHeight>b.clientHeight).map(b=>b.closest('.card').querySelector('.nm span').textContent)")
        pg.pdf(path=os.path.join(ROOT, OUT + '.pdf'), width='11in', height='8.5in', print_background=True, prefer_css_page_size=True)
        b.close()
    srv.shutdown()
    print('smallest text:', small or 'all 6.5pt or more')
    print('overflowing:', over or 'none')


if __name__ == '__main__':
    art() if '--art' in sys.argv else pdf() if '--pdf' in sys.argv else build()
