import json
M = json.load(open('meta.json'))
def card(d): return M['cards'][f"{d['set'].lower()}|{d['num']}"]
def tl(c): return c.get('type_line') or c['card_faces'][0]['type_line']
def styles(d):
    c = card(d); fe = c.get('frame_effects', []); pt = c.get('promo_types', [])
    s = []
    if c['frame'] in ('1993', '1997'): s.append('old frame' if c['released_at'] < '2003' else 'retro frame')
    if c['frame'] == '2003': s.append('2003 frame')
    if c['set'] == 'sld': s.append('Secret Lair')
    if c.get('security_stamp') == 'triangle' or c['set'] in ('trk', 'trc', 'fin', 'fic', 'tmt', 'tmc', 'spm', 'pip', 'who', 'ltr', 'ltc', 'acr'): s.append('crossover')
    if c['border_color'] == 'borderless': s.append('borderless')
    if c['border_color'] == 'white': s.append('white border')
    if 'showcase' in fe: s.append('showcase')
    if 'extendedart' in fe: s.append('extended art')
    if c.get('full_art'): s.append('full art')
    if 'etched' in fe: s.append('etched')
    if 'textless' in pt or c.get('textless'): s.append('textless/inverted')
    if c.get('card_faces') and c['layout'] in ('transform', 'modal_dfc'): s.append('two-sided')
    if c['layout'] in ('saga', 'class', 'case'): s.append(c['layout'])
    if 'Planeswalker' in tl(c): s.append('planeswalker')
    if 'Land' in tl(c).split('//')[0]: s.append('land')
    if c['frame'] == '2015' and c['border_color'] == 'black' and not fe and c['set'] != 'sld': s.append('modern regular')
    if c['frame'] == 'future': s.append('future frame')
    return s
if __name__ == '__main__':
    from collections import Counter
    cnt = Counter(x for d in M['lines'] for x in styles(d)); print(cnt)
