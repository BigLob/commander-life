"""Print-shop pages: each card 2.5 x 3.5 in plus 0.125 in bleed, 300 dpi, no cut lines.
The card is scaled uniformly (no stretch); only the bleed strip is filled, by first filling the scan's
transparent rounded corners from the nearest card pixels, then repeating the edge pixels outward."""
import json, sys, time, urllib.request, urllib.parse, io, os
import numpy as np
from PIL import Image
DPI, BLEED, W, H = 300, 0.125, 2.5, 3.5
PW, PH = round((W + 2*BLEED)*DPI), round((H + 2*BLEED)*DPI)   # 825 x 1125
HDR = {'User-Agent': 'commander-life-proxies/1.0', 'Accept': '*/*'}
def get(url):
    time.sleep(0.12)
    return urllib.request.urlopen(urllib.request.Request(url, headers=HDR)).read()
def scan(name, s, n):
    f = f'img/{s}-{n}-{name.replace("/", "_")}.png'
    if not os.path.exists(f):
        c = json.loads(get(f'https://api.scryfall.com/cards/{s.lower()}/{urllib.parse.quote(n)}'))
        uris = c.get('image_uris')
        if not uris:
            uris = next(x for x in c['card_faces'] if x['name'] == name)['image_uris']
        open(f, 'wb').write(get(uris['png']))
    return Image.open(f).convert('RGBA')
def fill_corners(im):
    a = np.asarray(im).astype(np.float32)
    rgb, al = a[..., :3], a[..., 3] > 200
    rgb[~al] = 0
    while not al.all():          # grow the opaque area one pixel at a time, averaging opaque neighbours
        acc = np.zeros_like(rgb); cnt = np.zeros(al.shape, np.float32)
        for dy, dx in [(-1,0),(1,0),(0,-1),(0,1),(-1,-1),(-1,1),(1,-1),(1,1)]:
            sh = np.roll(np.roll(al, dy, 0), dx, 1); sr = np.roll(np.roll(rgb, dy, 0), dx, 1)
            acc += sr * sh[..., None]; cnt += sh
        new = (~al) & (cnt > 0)
        rgb[new] = acc[new] / cnt[new][:, None]; al = al | new
    return Image.fromarray(rgb.astype(np.uint8), 'RGB')
def match_corners(im):
    # Scryfall's corner wedges come out near pure black; paint each wedge with the border colour sampled
    # just beside that corner, so the bleed is one even colour
    a = np.asarray(im).copy(); h, w = a.shape[:2]; R = round(w * 0.05)
    yy, xx = np.mgrid[0:R, 0:R]
    for top in (True, False):
        for left in (True, False):
            ys = slice(0, R) if top else slice(h-R, h); xs = slice(0, R) if left else slice(w-R, w)
            dy = (R - yy) if top else (yy + 1); dx = (R - xx) if left else (xx + 1)
            wedge = dx**2 + dy**2 > (R - 3)**2
            ey = 4 if top else h-5; ex = 4 if left else w-5
            col = np.median(np.concatenate([a[ey, (R+5 if left else w-R-25):(R+25 if left else w-R-5)],
                                            a[(R+5 if top else h-R-25):(R+25 if top else h-R-5), ex]]), axis=0)
            a[ys, xs][wedge] = col
    return Image.fromarray(a)
def art_corners(im):
    # art to the edge: drop the scan's anti-aliased outer ring, then fill each rounded-corner wedge by
    # mirroring the straight edge just below/above it, so the corner continues the art
    a = np.asarray(im.convert('RGB'))[3:-3, 3:-3].copy(); h, w = a.shape[:2]; R = round(w * 0.05)
    yy, xx = np.mgrid[0:R, 0:R]
    for top in (True, False):
        for left in (True, False):
            dy = (R - yy) if top else (yy + 1); dx = (R - xx) if left else (xx + 1)
            wedge = dx**2 + dy**2 > (R - 4)**2
            ys = (yy if top else h - R + yy); xs = (xx if left else w - R + xx)
            src_y = (2*R - yy) if top else (h - 1 - R - (R - 1 - yy))
            a[ys[wedge], xs[wedge]] = a[src_y[wedge], xs[wedge]]
    return Image.fromarray(a)
def plain_border(im):
    # a printed border is one even colour along all four outer edges; art that runs to the edge isn't
    a = np.asarray(im.convert('RGB')).astype(float); h, w = a.shape[:2]; m = 60
    strips = [a[2:6, m:w-m], a[h-6:h-2, m:w-m], a[m:h-m, 2:6], a[m:h-m, w-6:w-2]]
    return max(s.reshape(-1, 3).std(0).mean() for s in strips) < 10
def page(im):
    plain = plain_border(im)
    if plain: im = match_corners(fill_corners(im))
    else: im = art_corners(im)
    w, h = im.size
    P = 60
    # plain border: repeat the border outward; art to the edge: mirror the outer art into the bleed
    big = Image.fromarray(np.pad(np.asarray(im), ((P, P), (P, P), (0, 0)), mode='edge' if plain else 'symmetric'))
    s = H*DPI / h                 # one scale both ways: card height = exactly 3.5 in
    bw, bh = PW/s, PH/s
    cx, cy = P + w/2, P + h/2
    return big.resize((PW, PH), Image.LANCZOS, box=(cx-bw/2, cy-bh/2, cx+bw/2, cy+bh/2))
if __name__ == '__main__':
    out, cards = sys.argv[1], [l.split('|') for l in sys.argv[2:]]
    pages = [page(scan(n, s, k)) for n, s, k in cards]
    pages[0].save(out, save_all=True, append_images=pages[1:], resolution=DPI, quality=95)
    for (n, s, k), p in zip(cards, pages): p.save(f'page-{s}-{k}-{n[:10]}.png')
