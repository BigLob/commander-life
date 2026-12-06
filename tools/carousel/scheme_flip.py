#!/usr/bin/env python3
"""archenemy-flip.html: a scheme flip board for the archenemy's phone (the user's ask, Dec 6, 2026).

The iPad runs Commander Life in AE mode for the life totals (Menu -> Schemes -> Our cards, so it shows no scheme button);
the archenemy's phone runs this page as the scheme deck: shuffle, tap Set in motion to flip the top scheme, ongoing ones
stay in play until abandoned, everything else goes to the bottom. The cards are the 82 we designed for print
(schemes-art/<SET>-<number>.jpg, from scheme_proxies.py --art), cropped to the trim and shrunk for phones into
archenemy-flip/. Nothing syncs: the deck lives in that phone's localStorage.

    python tools/carousel/scheme_flip.py      (rerun after scheme_proxies.py --art)
"""
import json, os, re
from PIL import Image

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..')
OUT = os.path.join(ROOT, 'archenemy-flip')
W = 900  # px wide on the phone; the print art is 1125 x 825 with 37.5 px of bleed each side
SETS = {'OARC': 'Archenemy 2010', 'DCI': 'Promos', 'DSC': 'Duskmourn Commander'}


def ongoing_names():
    """Names of ongoing schemes, from index.html's CARDS ([1, text] is ongoing)."""
    src = open(os.path.join(ROOT, 'index.html'), encoding='utf-8').read()
    return set(re.findall(r'^\s*"(.+?)": \[1, ', src, re.M))


def main():
    os.makedirs(OUT, exist_ok=True)
    on = ongoing_names()
    cards = []
    for line in open(os.path.join(ROOT, 'archenemy-schemes-proxies.txt'), encoding='utf-8'):
        m = re.match(r'(\d+) (.+) \((\w+)\) (\S+)$', line.strip())
        if not m:
            continue
        name, st, num = m.group(2), m.group(3), m.group(4)
        fid = f'{st}-{num}'
        im = Image.open(os.path.join(ROOT, 'schemes-art', fid + '.jpg')).convert('RGB')
        b = round(im.width * 0.125 / 3.75)  # the 1/8 in bleed
        im = im.crop((b, b, im.width - b, im.height - b)).resize((W, round(W * 2.5 / 3.5)), Image.LANCZOS)
        im.save(os.path.join(OUT, fid + '.jpg'), quality=80, optimize=True, progressive=True)
        cards.append({'id': fid, 'n': name, 's': st, 'o': 1 if name in on else 0})
    tpl = open(os.path.join(ROOT, 'tools', 'carousel', 'scheme-flip-template.html'), encoding='utf-8').read()
    html = tpl.replace('/*CARDS*/[]', json.dumps(cards, ensure_ascii=False)).replace('/*SETS*/{}', json.dumps(SETS))
    open(os.path.join(ROOT, 'archenemy-flip.html'), 'w', encoding='utf-8', newline='\n').write(html)
    print(len(cards), 'schemes,', sum(c['o'] for c in cards), 'ongoing')


if __name__ == '__main__':
    main()
