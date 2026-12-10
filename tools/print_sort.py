"""Sorting sheet for print list 1: which deck each card goes back to.

The printer sends the 604 cards back in one jumbled box. This writes first-print-sort.html (and, with --pdf,
first-print-sort.pdf): part 1 looks a card up by name and says which pile it goes on; part 2 is a checklist per
pile, to see that each one is complete.

Reads archive/first-print-groups.json (each card at the rule's printing, its copies and decks: one copy per deck)
and archive/first-print-list.txt (what was actually sent). The art picks (art-picks.json) swapped some printings, so
each card's set is the one in the box, and a card sent in two printings (Sol Ring, Arcane Signet, Path to Exile) says
which printing goes to which deck.

    python tools/print_sort.py [--pdf]
"""
import html
import json
import os
import re
import sys
import unicodedata

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import art_picks  # noqa: E402

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..')
OUT = os.path.join(ROOT, 'first-print-sort.html')

# Each pile: the group name in first-print-groups.json, and what the sheet calls it. In this order.
PILES = [
    ('First Flight', 'First Flight'),
    ('Grave Danger', 'Grave Danger'),
    ('Chaos Incarnate', 'Chaos Incarnate'),
    ('Draconic Destruction', 'Draconic Destruction'),
    ('Token Triumph', 'Token Triumph'),
    ('Silverquill Influence', 'Silverquill Influence'),
    ('Living Energy', 'Living Energy'),
    ('Eternal Might', 'Eternal Might'),
    ('Revival Trance (Terra)', 'Revival Trance'),
    ('We Are the Borg', 'We Are the Borg'),
    ('Federation Fleet', 'Federation Fleet'),
    ('Landing Party', 'Landing Party'),
    ('Klingon Fury', 'Klingon Fury'),
    ('Multiverse Reforged', 'Multiverse Reforged'),
    ('Sheoldred', 'Sheoldred'),
    ('Jace planeswalkers, the 100 without basic lands', 'Jace: the 100'),
    ('Jace extra picks outside the 100 (fill-ins)', 'Jace: extras'),
    ('Sisko (proxy sheet)', 'Sisko'),
    ('FG (proxies)', 'FG'),
    ('Limit Break equipment', 'Equipment'),
]


def fold(s):
    """Sort key: accents dropped, case ignored (Dandân next to Dandan, Æther with Aether)."""
    s = s.replace('Æ', 'Ae').replace('æ', 'ae')
    return unicodedata.normalize('NFKD', s).encode('ascii', 'ignore').decode().lower()


def load():
    groups = json.load(open(os.path.join(ROOT, 'archive', 'first-print-groups.json'), encoding='utf-8'))
    sent = {}
    for line in open(os.path.join(ROOT, 'archive', 'first-print-list.txt'), encoding='utf-8'):
        m = re.match(r'(\d+) (.+) \((\w+)\) (\S+)$', line.strip())
        if m:
            sent[(m[2], m[3], m[4])] = int(m[1])
    picks = art_picks.load()
    known = {g for g, _ in PILES}
    cards = []  # one per card, as in the groups file: {names, set, num, piles}
    left = dict(sent)
    for e in groups:
        s, num = picks.get(tuple(e['k'].split(' ', 1)), tuple(e['k'].split(' ', 1)))
        for n in e['names']:
            key = (n, s, num)
            if key not in sent:
                raise SystemExit('Not on the sent list: %s (%s) %s' % key)
            left[key] -= e['n']
        unknown = [g for g in e['g'] if g not in known]
        if unknown:
            raise SystemExit('No pile for %s' % unknown)
        if e['n'] != len(e['g']):
            raise SystemExit('%s: %d copies for %d decks' % (e['names'][0], e['n'], len(e['g'])))
        cards.append({'names': e['names'], 'set': s, 'num': num, 'piles': e['g']})
    off = {k: v for k, v in left.items() if v}
    if off:
        raise SystemExit('Copies that don\'t add up to the sent list: %s' % off)
    return cards, sum(sent.values())


def build():
    cards, total = load()
    label = dict(PILES)
    pnum = {g: i + 1 for i, (g, _) in enumerate(PILES)}

    def chip(g):
        return '<span class="p"><b>%d</b> %s</span>' % (pnum[g], html.escape(label[g]))

    # Part 1: every physical card by name. A two-sided card's back is its own card in the box.
    rows = []
    for c in cards:
        front = c['names'][0]
        for i, n in enumerate(c['names']):
            note = ' <i>(back of %s)</i>' % html.escape(front) if i else ''
            rows.append((fold(n), n, '<div class="r"><span class="n">%s%s <small>%s</small></span>'
                         '<span class="ps">%s%s</span></div>' % (
                             html.escape(n), note, c['set'],
                             '<span class="x">%d×</span>' % len(c['piles']) if len(c['piles']) > 1 else '',
                             ''.join(chip(g) for g in sorted(c['piles'], key=pnum.get)))))
    rows.sort()
    look, letter = [], None
    for k, n, r in rows:
        first = k[:1].upper() if k[:1].isalpha() else '#'
        if first != letter:
            letter = first
            look.append('<div class="L">%s</div>' % letter)
        look.append(r)

    # Part 2: a checklist per pile, every card in it once (a two-sided card is two cards in the box).
    piles = []
    for g, _ in PILES:
        mine = sorted((c for c in cards if g in c['piles']), key=lambda c: fold(c['names'][0]))
        n_cards = sum(len(c['names']) for c in mine)
        items = ''.join('<div class="c"><span class="bx"></span>%s <small>%s</small>%s</div>' % (
            ' / '.join(html.escape(n) for n in c['names']), c['set'],
            ' <i>(2 cards)</i>' if len(c['names']) > 1 else '') for c in mine)
        piles.append('<section class="pile"><h3><b>%d</b> %s <span>%d cards</span></h3><div class="cols">%s</div></section>'
                     % (pnum[g], html.escape(label[g]), n_cards, items))

    counts = ''.join('<li><b>%d</b> %s <span>%d</span></li>' % (
        pnum[g], html.escape(label[g]), sum(len(c['names']) for c in cards if g in c['piles'])) for g, _ in PILES)

    page = TEMPLATE.replace('{{TOTAL}}', str(total)).replace('{{NPILES}}', str(len(PILES))) \
        .replace('{{COUNTS}}', counts).replace('{{LOOKUP}}', '\n'.join(look)).replace('{{PILES}}', '\n'.join(piles))
    with open(OUT, 'w', encoding='utf-8', newline='\n') as f:
        f.write(page)
    print('%s: %d cards, %d lookup lines, %d piles' % (OUT, total, len(rows), len(PILES)))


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
<title>Sorting the first print</title>
<!-- app-board-link: the installed app has no address bar, so every page links the board's manifest (installing from here still opens the board) and, inside the app, shows a Board button back to it. -->
<link rel="manifest" href="/commander-life/app/manifest.json">
<script>addEventListener('DOMContentLoaded',function(){if(!(matchMedia('(display-mode: fullscreen), (display-mode: standalone)').matches||navigator.standalone))return;var a=document.createElement('a');a.href='/commander-life/';a.textContent='\u{1F0CF} Board';a.setAttribute('style','position:fixed;left:12px;bottom:max(12px,env(safe-area-inset-bottom));z-index:9999;padding:9px 14px;border-radius:999px;background:#0c0e11;color:#f3e3b0;border:1px solid #c9a24a;font:600 15px system-ui,sans-serif;text-decoration:none;box-shadow:0 2px 10px rgba(0,0,0,.5)');document.body.appendChild(a)})</script>
<style>
  @page { size: Letter; margin: 0.45in 0.45in 0.5in; }
  * { box-sizing: border-box; }
  body { font: 10pt/1.3 Arial, Helvetica, sans-serif; color: #111; margin: 0 auto; max-width: 8in; padding: 12px; }
  h1 { font-size: 20pt; margin: 0 0 4px; }
  h2 { font-size: 15pt; margin: 18px 0 6px; border-bottom: 2px solid #111; padding-bottom: 2px; }
  p { margin: 4px 0; }
  .how { font-size: 10.5pt; }
  ol.k { columns: 3; list-style: none; padding: 0; margin: 8px 0; font-size: 10pt; }
  ol.k li { padding: 1px 0; break-inside: avoid; }
  ol.k span { color: #555; }
  b { font-weight: 700; }
  .p b, ol.k li > b, .pile h3 b { display: inline-block; min-width: 1.6em; padding: 0 3px; margin-right: 3px; border: 1.2px solid #111;
    border-radius: 3px; text-align: center; font-size: .9em; }
  .look { columns: 2; column-gap: 22px; column-rule: 1px solid #ccc; }
  .L { font-weight: 700; font-size: 12pt; margin: 6px 0 2px; border-bottom: 1px solid #999; break-after: avoid; }
  .r { break-inside: avoid; padding: 2px 0; border-bottom: 1px dotted #ccc; display: flex; flex-wrap: wrap; justify-content: space-between; column-gap: 8px; }
  .n { font-weight: 600; }
  .n small, .c small { color: #777; font-weight: 400; font-size: 8pt; }
  .n i, .c i { font-weight: 400; color: #555; font-size: 8.5pt; }
  .ps { margin-left: auto; text-align: right; font-size: 9pt; }
  .p { white-space: nowrap; margin-left: 8px; }
  .x { font-weight: 700; margin-right: 6px; }
  .pile { break-inside: auto; margin-top: 14px; }
  .pile h3 { font-size: 13pt; margin: 0 0 4px; break-after: avoid; }
  .pile h3 span { font-weight: 400; font-size: 10pt; color: #555; }
  .cols { columns: 3; column-gap: 16px; }
  .c { break-inside: avoid; font-size: 9.5pt; padding: 1.5px 0; }
  .bx { display: inline-block; width: 10px; height: 10px; border: 1.2px solid #111; margin-right: 5px; vertical-align: -1px; }
  .part2 { break-before: page; }
  @media screen and (max-width: 600px) { .look, .cols, ol.k { columns: 1; } }
</style>
</head>
<body>
<h1>Sorting the first print</h1>
<p class="how">The {{TOTAL}} cards we sent to the printer on Dec 10, 2026, sorted back into {{NPILES}} piles. Lay out a spot for
each pile and label it with its number. Pick up a card, look up its name in part 1 (A to Z) and put it on the pile it
names. A card with a number like <b>3×</b> came in that many copies: one goes on each pile listed. A two-sided card
came as two separate cards (front and back); each side is listed under its own name. Then check each pile against
part 2.</p>
<ol class="k">{{COUNTS}}</ol>
<h2>Part 1: look up a card</h2>
<div class="look">
{{LOOKUP}}
</div>
<div class="part2">
<h2>Part 2: check each pile</h2>
<p>The small letters after a name are the card's set code, printed at the bottom of the card. A two-sided card is listed once,
front / back, and counts as 2 cards.</p>
{{PILES}}
</div>
</body>
</html>
'''

if __name__ == '__main__':
    build()
    if '--pdf' in sys.argv:
        pdf()
