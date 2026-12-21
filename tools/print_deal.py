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
import json
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import print_sort  # noqa: E402

ROOT = print_sort.ROOT
OUT = os.path.join(ROOT, 'first-print-deal.html')
CALLER = os.path.join(ROOT, 'first-print-caller.html')
FG = 19  # FG's pile number: the caller says only the number, never the card
PER_SHEET = 15
STACK_ORDER = [14, 13, 12, 11, 10, 9, 8, 7, 6, 5, 4, 3, 2, 1, 15]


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

    # The stacks sit on top of each other in one pile of 604, counting down from 14 (the user, Dec 21, 2026: card 1 is
    # page 14, card 41 is page 13). After 13 the order is a guess (12 down to 1, then 15), so each stack's first card is
    # a checkpoint the user can check against.
    seq = []
    for s in STACK_ORDER:
        mine = [p for p in pages if (p[0] - 1) % PER_SHEET == s - 1]
        seq += [(i == 0, p) for i, p in enumerate(mine)]
    rows = []
    for n, (top, (_, k, g)) in enumerate(seq, 1):
        cls = ' class="ck"' if top and n > 1 else ''
        rows.append('<tr%s><td class="q">%d</td><td class="nm">%s%s</td><td class="pl"><b>%d</b></td></tr>' % (
            cls, n, '&#9654; ' if cls else '', html.escape(k[0]), pnum[g]))
    checks = [n for n, (top, _) in enumerate(seq, 1) if top and n > 1]
    counts = ''.join('<li><b>%d</b> %s <span>%d</span></li>' % (
        pnum[g], html.escape(label[g]), sum(1 for p in pages if p[2] == g)) for g, _ in print_sort.PILES)
    page = TEMPLATE.replace('{{TOTAL}}', str(total)).replace('{{COUNTS}}', counts) \
        .replace('{{ROWS}}', ''.join(rows)).replace('{{CHECKS}}', ', '.join(map(str, checks)))
    with open(OUT, 'w', encoding='utf-8', newline='\n') as f:
        f.write(page)
    print('%s: %d cards, checkpoints at %s' % (OUT, len(seq), checks))
    # The caller page (the user, Dec 21, 2026): reads the pile numbers aloud in order, with the card's name every 5th
    # card and at each checkpoint, so the cards can be dealt without reading the sheet. FG's card names are never in it.
    calls = [[k[0] if pnum[g] != FG else '', pnum[g], 1 if top else 0] for top, (_, k, g) in seq]
    piles = [label[g] for g, _ in print_sort.PILES]
    with open(CALLER, 'w', encoding='utf-8', newline='\n') as f:
        f.write(CALLER_TEMPLATE.replace('{{CARDS}}', json.dumps(calls, ensure_ascii=False))
                .replace('{{PILES}}', json.dumps(piles, ensure_ascii=False)))
    print('%s: %d cards' % (CALLER, len(calls)))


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
  @page { size: Letter; margin: 0.4in 0.4in 0.45in; }
  * { box-sizing: border-box; }
  body { font: 10pt/1.25 Arial, Helvetica, sans-serif; color: #111; margin: 0 auto; max-width: 8in; padding: 12px; }
  h1 { font-size: 20pt; margin: 0 0 4px; }
  p { margin: 4px 0; font-size: 11pt; }
  ol.k { columns: 4; list-style: none; padding: 0; margin: 8px 0 12px; font-size: 9.5pt; }
  ol.k li { padding: 1px 0; break-inside: avoid; }
  ol.k span { color: #555; }
  b { font-weight: 700; }
  ol.k b, .pl b { display: inline-block; min-width: 1.8em; padding: 0 3px; margin-right: 4px; border: 1.2px solid #111;
    border-radius: 3px; text-align: center; }
  .cols { columns: 2; column-gap: 24px; column-rule: 1px solid #ccc; }
  table { width: 100%; border-collapse: collapse; }
  tr { break-inside: avoid; }
  td { padding: 1px 4px; border-bottom: 1px dotted #bbb; font-size: 9.5pt; line-height: 1.25; }
  .q { width: 2.6em; color: #777; text-align: right; }
  .nm { font-weight: 600; }
  .pl { width: 3em; text-align: right; }
  .pl b { font-size: 10.5pt; }
  tr.ck td { background: #ffe9a8; border-top: 2px solid #111; }
</style>
</head>
<body>
<h1>Sorting the first print</h1>
<p>Lay out 20 spots numbered 1 to 20 (the names are below). Take cards off the top of the stack one at a time, find
that card's number on this list, and put it on the pile in the box beside it. Copies of one card can go on any of their piles.</p>
<p><b>Checkpoints:</b> the yellow lines (&#9654;, at cards {{CHECKS}}) are where the printer's stacks meet. If the card in
your hand doesn't match a yellow line, stop there and tell Claude its name.</p>
<ol class="k">{{COUNTS}}</ol>
<div class="cols"><table>{{ROWS}}</table></div>
</body>
</html>
'''

CALLER_TEMPLATE = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'print-caller-template.html'), encoding='utf-8').read()

if __name__ == '__main__':
    build()
    if '--pdf' in sys.argv:
        pdf()
