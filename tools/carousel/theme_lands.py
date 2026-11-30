#!/usr/bin/env python3
"""theme/lands.md: the land picks we set aside (the user's ask, Nov 30, 2026).

The theme picks dropped land swaps: Final review now only brings each deck down to 15 adds, 2 tutors, 1 Game Changer
and 1 infinite combo. The user might come back to lands, so this keeps, per deck, the land version's picks (10
nonbasic lands for 10 basics, from theme/<slug>.json) and what the user answered on them in Approve theme picks
(Firebase tables/t7q2xm4k-theme/<slug>/d, keys l:<name>).

    python3 tools/carousel/theme_lands.py
"""
import json, os, urllib.request
ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..')
DB = 'https://commander-life-39708-default-rtdb.firebaseio.com/tables/t7q2xm4k-theme.json'

def dec(k):
    import re
    return re.sub(r'%([0-9A-F]{2})', lambda m: chr(int(m.group(1), 16)), k)

def main():
    remote = json.load(urllib.request.urlopen(DB, timeout=30)) or {}
    index = json.load(open(os.path.join(ROOT, 'theme', 'index.json')))
    out = ['# Land picks (set aside)', '',
           'The theme picks stopped swapping basics for nonbasic lands on Nov 30, 2026. This keeps each deck\'s land '
           'options and the answers given in Approve theme picks, in case we come back to them. '
           'Never shock lands or lands that always enter tapped (the Nov 22, 2026 rule).', '',
           'Written by `python3 tools/carousel/theme_lands.py`.', '']
    W = {'y': 'Yes', 'm': 'Maybe', 'n': 'No', '': 'Not answered'}
    for d in index:
        p = os.path.join(ROOT, 'theme', d['slug'] + '.json')
        if not d.get('ready') or not os.path.exists(p): continue
        J = json.load(open(p)); lands = J.get('lands') or []
        if not lands: continue
        ans = {dec(k)[2:]: v for k, v in ((remote.get(d['slug']) or {}).get('d') or {}).items() if dec(k).startswith('l:')}
        out += [f"## {d['name']}", '', f"{J['cmd']} · {J.get('direction', '')} · box basics: {J.get('basics', '?')}", '',
                '| Land | Answer | In the 10 | On theme | Played by | Price |', '| --- | --- | --- | --- | --- | --- |']
        order = {'y': 0, 'm': 1, '': 2, 'n': 3}
        for x in sorted(lands, key=lambda x: (order[ans.get(x['n'], '')], not x.get('top'))):
            price = f"${x['usd']:.2f}" if x.get('usd') else ''
            out.append(f"| [{x['n']}]({x['url']}) | {W[ans.get(x['n'], '')]} | {'yes' if x.get('top') else ''} | "
                       f"{'yes' if x.get('theme') else ''} | {round(x.get('a', 0) * 100)}% of theme decks | {price} |")
        out.append('')
    open(os.path.join(ROOT, 'theme', 'lands.md'), 'w', encoding='utf-8').write('\n'.join(out))
    print('wrote theme/lands.md')

if __name__ == '__main__':
    main()
