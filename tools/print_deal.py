"""Deal sheet for print list 1: the box in the order it came back, each card with its pile.

The printer printed first-print-shop.pdf in page order, 15 cards to a sheet, cut the sheets and stacked each spot on
the sheet as its own stack (the user, Dec 21, 2026: one stack ran pages 14, 29, 44, 59, 74...). So stack s holds pages
s, s + 15, s + 30... top to bottom. This lists each stack card by card with the pile (deck) it goes on, so the stacks
can be dealt out without looking cards up. Piles and their numbers are print_sort.py's.

Reads archive/first-print-order.txt (every PDF page, written by tools/print_shop/full.py as order.txt) and what
print_sort.py reads. A card with several copies gives its piles to its copies in PDF order, lowest pile first.

    python tools/print_deal.py [--pdf]
"""
import html
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import print_sort  # noqa: E402

ROOT = print_sort.ROOT
OUT = os.path.join(ROOT, 'first-print-deal.html')
PER_SHEET = 15


def build():
    cards, total = print_sort.load()
    label = dict(print_sort.PILES)
    pnum = {g: i + 1 for i, (g, _) in enumerate(print_sort.PILES)}
    # (name, set, num) -> piles still to hand out, lowest first
    left = {}
    for c in cards:
        for n in c['names']:
            left[(n, c['set'], c['num'])] = sorted(c['piles'], key=pnum.get)
    pages = []
    for line in open(os.path.join(ROOT, 'archive', 'first-print-order.txt'), encoding='utf-8'):
        m = re.match(r'(\d+)\t(.+) \((\w+)\) (\S+)$', line.rstrip('\n'))
        if not m:
            continue
        key = (m[2], m[3], m[4])
        if not left.get(key):
            raise SystemExit('No pile left for page %s: %s (%s) %s' % ((m[1],) + key))
        pages.append((int(m[1]), key, left[key].pop(0)))
    rest = {k: v for k, v in left.items() if v}
    if rest or len(pages) != total:
        raise SystemExit('Pages and piles don\'t match: %d pages, %d cards, left %s' % (len(pages), total, rest))

    stacks = []
    for s in range(1, PER_SHEET + 1):
        mine = [p for p in pages if (p[0] - 1) % PER_SHEET == s - 1]
        first = mine[0][1][0]
        rows = ''.join('<tr><td class="q">%d</td><td class="nm">%s <small>%s</small></td><td class="pl"><b>%d</b> %s</td></tr>' % (
            i, html.escape(k[0]), k[1], pnum[g], html.escape(label[g])) for i, (_, k, g) in enumerate(mine, 1))
        stacks.append('<section class="st"><h2>Stack %d <span>%d cards · top card: %s</span></h2><table>%s</table></section>'
                      % (s, len(mine), html.escape(first), rows))
    counts = ''.join('<li><b>%d</b> %s <span>%d</span></li>' % (
        pnum[g], html.escape(label[g]), sum(1 for p in pages if p[2] == g)) for g, _ in print_sort.PILES)
    tops = ''.join('<li><b>%d</b> %s</li>' % (s, html.escape(next(p for p in pages if p[0] == s)[1][0]))
                   for s in range(1, PER_SHEET + 1))
    page = TEMPLATE.replace('{{TOTAL}}', str(total)).replace('{{NPILES}}', str(len(print_sort.PILES))) \
        .replace('{{COUNTS}}', counts).replace('{{TOPS}}', tops).replace('{{STACKS}}', '\n'.join(stacks))
    with open(OUT, 'w', encoding='utf-8', newline='\n') as f:
        f.write(page)
    print('%s: %d cards in %d stacks' % (OUT, len(pages), PER_SHEET))


def pdf():
    from playwright.sync_api import sync_playwright
    with sync_playwright() as p:
        b = p.chromium.launch()
        pg = b.new_page()
        pg.goto('file:///' + os.path.abspath(OUT).replace('\\', '/'))
        pg.pdf(path=OUT.replace('.html', '.pdf'), format='Letter', prefer_css_page_size=True, print_background=True)
        b.close()
    print('wrote', OUT.replace('.html', '.pdf'))


TEMPLATE = r'''<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Dealing the first print</title>
<!-- app-board-link: the installed app has no address bar, so every page links the board's manifest (installing from here still opens the board) and, inside the app, shows a Board button back to it. -->
<link rel="manifest" href="/commander-life/app/manifest.json">
<script>addEventListener('DOMContentLoaded',function(){if(!(matchMedia('(display-mode: fullscreen), (display-mode: standalone)').matches||navigator.standalone))return;var a=document.createElement('a');a.href='/commander-life/';a.textContent='\u{1F0CF} Board';a.setAttribute('style','position:fixed;left:12px;bottom:max(12px,env(safe-area-inset-bottom));z-index:9999;padding:9px 14px;border-radius:999px;background:#0c0e11;color:#f3e3b0;border:1px solid #c9a24a;font:600 15px system-ui,sans-serif;text-decoration:none;box-shadow:0 2px 10px rgba(0,0,0,.5)');document.body.appendChild(a)})</script>
<style>
  @page { size: Letter; margin: 0.45in 0.45in 0.5in; }
  * { box-sizing: border-box; }
  body { font: 10pt/1.3 Arial, Helvetica, sans-serif; color: #111; margin: 0 auto; max-width: 8in; padding: 12px; }
  h1 { font-size: 20pt; margin: 0 0 4px; }
  p { margin: 4px 0; font-size: 10.5pt; }
  h3 { font-size: 11pt; margin: 10px 0 2px; }
  ol.k { columns: 3; list-style: none; padding: 0; margin: 6px 0; font-size: 10pt; }
  ol.k li { padding: 1px 0; break-inside: avoid; }
  ol.k span { color: #555; }
  b { font-weight: 700; }
  ol.k b, .pl b { display: inline-block; min-width: 1.7em; padding: 0 3px; margin-right: 4px; border: 1.2px solid #111;
    border-radius: 3px; text-align: center; }
  .st { break-before: page; }
  .st h2 { font-size: 15pt; margin: 0 0 6px; border-bottom: 2px solid #111; padding-bottom: 2px; }
  .st h2 span { font-weight: 400; font-size: 10pt; color: #555; }
  table { width: 100%; border-collapse: collapse; }
  td { padding: 1px 4px; line-height: 1.2; border-bottom: 1px dotted #bbb; vertical-align: top; font-size: 9.5pt; }
  .q { width: 2.2em; color: #777; text-align: right; }
  .nm { font-weight: 600; }
  .nm small { color: #777; font-weight: 400; font-size: 8pt; }
  .pl { width: 40%; white-space: nowrap; }
  .pl b { font-size: 10pt; }
</style>
</head>
<body>
<h1>Dealing the first print</h1>
<p>The {{TOTAL}} cards came back printed in the PDF's order, 15 to a sheet, each spot on the sheet cut into its own stack.
Find each stack by its top card below. Take a stack, keep it face up as it came, and deal it from the top: each card
goes on the pile numbered beside it ({{NPILES}} piles, one per deck). Copies of the same card are given out in order,
so any copy can go on any of its piles. Then check each pile against part 2 of the sorting sheet.</p>
<h3>Stacks by top card</h3>
<ol class="k">{{TOPS}}</ol>
<h3>Piles, with how many cards each gets</h3>
<ol class="k">{{COUNTS}}</ol>
{{STACKS}}
</body>
</html>
'''

if __name__ == '__main__':
    build()
    if '--pdf' in sys.argv:
        pdf()
