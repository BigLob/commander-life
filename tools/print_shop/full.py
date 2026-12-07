import json, sys
from PIL import Image
from style import M, card, tl
from pick20 import pick
from build import scan, page, DPI
first = pick()
taken = {(d['set'], d['num'], d['name']) for _, d in first}
def face_idx(d):
    c = card(d); return next((i for i, f in enumerate(c.get('card_faces', [])) if f['name'] == d['name']), 0)
def key(d):
    c = card(d); front = tl(c).split('//')[0]
    if c.get('card_faces') and 'type_line' in c['card_faces'][0]: front = c['card_faces'][0]['type_line']
    land = 'Land' in front
    return (d['set'], land, c.get('cmc', 0) if not land else 0, c['card_faces'][0]['name'] if c.get('card_faces') and c['layout'] != 'split' else d['name'], face_idx(d))
seq = [(d, 1) for _, d in first]
for d in sorted(M['lines'], key=key):
    n = d['n'] - ((d['set'], d['num'], d['name']) in taken)
    if n > 0: seq.append((d, n))
order = []
for d, n in seq: order += [d] * n
print(len(order), 'pages')
with open('order.txt', 'w') as f:
    for i, d in enumerate(order, 1): f.write(f"{i}\t{d['name']} ({d['set']}) {d['num']}\n")
cache = {}
pages = []
for i, d in enumerate(order):
    k = (d['set'], d['num'], d['name'])
    if k not in cache:
        cache[k] = page(scan(d['name'], d['set'], d['num']))
        if i < 20: cache[k].save(f'first20-{i+1:02d}.png')
    pages.append(cache[k])
    if i % 50 == 0: print(i, flush=True)
pages[0].save(sys.argv[1], save_all=True, append_images=pages[1:], resolution=DPI, quality=92)
print('done')
