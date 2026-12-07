import json
from style import M, card, styles, tl
def tx(c): return 'textless' in c.get('promo_types', []) or c.get('textless')
SLOTS = [
 ('old frame (pre-2003)', lambda d,c,s: 'old frame' in s),
 ('retro frame, new card', lambda d,c,s: 'retro frame' in s),
 ('2003 frame', lambda d,c,s: '2003 frame' in s),
 ('white border', lambda d,c,s: 'white border' in s),
 ('modern regular', lambda d,c,s: s == ['modern regular']),
 ('Secret Lair, regular border', lambda d,c,s: 'Secret Lair' in s and 'borderless' not in s),
 ('Secret Lair, borderless', lambda d,c,s: 'Secret Lair' in s and 'borderless' in s),
 ('borderless', lambda d,c,s: 'borderless' in s and not set(s) & {'Secret Lair','crossover','planeswalker','showcase','full art'}),
 ('borderless planeswalker', lambda d,c,s: 'borderless' in s and 'planeswalker' in s),
 ('showcase', lambda d,c,s: 'showcase' in s and 'crossover' not in s),
 ('extended art', lambda d,c,s: 'extended art' in s),
 ('full art', lambda d,c,s: 'full art' in s),
 ('etched', lambda d,c,s: 'etched' in s),
 ('crossover: Star Trek', lambda d,c,s: c['set'] in ('trk', 'trc')),
 ('crossover: other', lambda d,c,s: 'crossover' in s and c['set'] not in ('trk', 'trc', 'sld')),
 ('Room (split card)', lambda d,c,s: c['layout'] == 'split'),
 ('saga', lambda d,c,s: c['layout'] == 'saga'),
 ('land', lambda d,c,s: s == ['land'] or s == ['land', 'modern regular']),
]
def pick():
    used, out = set(), []
    for label, f in SLOTS:
        for d in M['lines']:
            c = card(d); s = styles(d); k = (d['set'], d['num'])
            if k in used or c['layout'] in ('transform', 'modal_dfc'): continue
            if f(d, c, s): used.add(k); out.append((label, d)); break
        else: print('none for', label)
    # one two-sided card, both sides
    pair = [d for d in M['lines'] if d['set'] == 'FIN' and d['num'] == '542']
    out += [('two-sided, front', pair[0]), ('two-sided, back', pair[1])]
    return out
if __name__ == '__main__':
    for i, (l, d) in enumerate(pick(), 1): print(i, l, '|', d['name'], d['set'], d['num'], styles(d))
