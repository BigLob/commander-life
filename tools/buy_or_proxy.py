#!/usr/bin/env python3
"""Buy or proxy: splits a buy list at a price cutoff and counts what's left to proxy (see printing.md).

    python3 tools/buy_or_proxy.py [cutoff] [file]      # defaults: 0.50, buylist.txt

Cards under the cutoff are bought; everything at or over it, and every line with no price, is proxied.
Counts copies ("Opt x2" is two) and images (one per line), and how many images need each number of copies,
which is what a print shop needs to quote. Prices are the "about $X" in each line (market, before shipping)."""
import collections, os, re, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
cut = float(sys.argv[1]) if len(sys.argv) > 1 else 0.50
path = os.path.join(ROOT, sys.argv[2] if len(sys.argv) > 2 else 'buylist.txt')

buy = [0, 0, 0.0]; proxy = [0, 0, 0.0]; unpriced = [0, 0]; per = collections.Counter()
for line in open(path, encoding='utf-8'):
    p = [x.strip() for x in line.split('|')]
    if len(p) < 6 or not re.match(r'\d{4}-', p[0]) or not p[5].lower().startswith('to get'): continue
    n = re.search(r' x(\d+)', p[1]); n = int(n.group(1)) if n else 1
    m = re.search(r'about \$([\d,]+\.\d+)', p[2]); usd = float(m.group(1).replace(',', '')) if m else None
    if usd is not None and usd < cut:
        buy[0] += n; buy[1] += 1; buy[2] += usd * n; continue
    proxy[0] += n; proxy[1] += 1; per[n] += 1
    if usd is None: unpriced[0] += n; unpriced[1] += 1
    else: proxy[2] += usd * n

print(f'{os.path.basename(path)}, cutoff ${cut:.2f}')
print(f'  buy:   {buy[0]} copies, {buy[1]} cards, about ${buy[2]:.0f} before shipping and tax')
print(f'  proxy: {proxy[0]} copies, {proxy[1]} images ({unpriced[0]} copies of {unpriced[1]} have no price;'
      f' the priced ones would cost about ${proxy[2]:.0f} as real cards)')
print('  copies per image: ' + ', '.join(f'{v} images x{k}' for k, v in sorted(per.items())))
