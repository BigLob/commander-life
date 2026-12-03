"""Build archenemy-schemes-proxies.html/.pdf: every Archenemy scheme except Archenemy: Nicol Bolas's own 20,
shrunk from oversized (3.5 x 5 in) to regular card size (2.5 x 3.5 in), 9 per US Letter page, blank backs.
Printings: Archenemy (OARC) first, then DCI promos, then Duskmourn Commander (DSC); one copy per name.
Scryfall 'large' scans. Run from the repo root:  python3 tools/carousel/scheme_proxies.py
The PDF is printed with Playwright (Letter, no margins); print at 100%, flip on the long edge.
"""
import html, json, os, urllib.request, urllib.parse
ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..')
def get(u):
    return json.load(urllib.request.urlopen(urllib.request.Request(u, headers={'User-Agent': 'commander-life/1.0', 'Accept': 'application/json'})))
data = get('https://api.scryfall.com/cards/search?' + urllib.parse.urlencode({'q': 't:scheme', 'unique': 'prints', 'order': 'set'}))['data']
bolas = {c['name'] for c in data if c['set'] == 'oe01'}
rank = {'oarc': 0, 'dci': 1, 'dsc': 2}
pick = {}
for c in data:
    if c['set'] in rank and c['name'] not in bolas and (c['name'] not in pick or rank[c['set']] < rank[pick[c['name']]['set']]):
        pick[c['name']] = c
cards = sorted(pick.values(), key=lambda c: (rank[c['set']], c['name']))
imgs = [c['image_uris']['large'] for c in cards]
pages = []
for i in range(0, len(imgs), 9):
    p = imgs[i:i + 9]
    pages.append(''.join(f'<img src="{html.escape(u)}" alt="">' for u in p))
body = ''.join(f'<section class="pg">{p}</section><section class="pg blank"></section>' for p in pages)
open(os.path.join(ROOT, 'archenemy-schemes-proxies.html'), 'w').write(f'''<!doctype html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Archenemy Scheme Proxies</title>
<style>
@page{{size:letter;margin:0}}
html{{background:#ccc}}body{{margin:0}}
.pg{{width:8.5in;height:11in;box-sizing:border-box;padding:.25in .5in;background:#fff;margin:16px auto;display:grid;
  grid-template-columns:repeat(3,2.5in);grid-template-rows:repeat(3,3.5in);align-content:start;break-after:page}}
.pg img{{width:2.5in;height:3.5in;object-fit:contain;background:#fff;display:block;outline:.5px solid #999;outline-offset:-.25px}}
@media print{{html{{background:#fff}}.pg{{margin:0}}.pg:last-child{{break-after:auto}}}}
</style></head><body>{body}</body></html>''')
open(os.path.join(ROOT, 'archenemy-schemes-proxies.txt'), 'w').write(''.join(f"1 {c['name']} ({c['set'].upper()}) {c['collector_number'].rstrip('★')}\n" for c in cards))
print(len(cards), 'schemes,', len(pages), 'sheets')
