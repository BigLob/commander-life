import json, os, re, time, urllib.request
HDR = {'User-Agent': 'commander-life-proxies/1.0', 'Accept': 'application/json', 'Content-Type': 'application/json'}
lines = []
for l in open(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'archive', 'first-print-list.txt'), encoding='utf-8'):
    m = re.match(r'(\d+) (.+) \(([A-Z0-9]+)\) (\S+)$', l.strip())
    if not m: print('SKIP', l); continue
    lines.append(dict(n=int(m[1]), name=m[2], set=m[3], num=m[4]))
keys = sorted({(d['set'].lower(), d['num']) for d in lines})
data = {}
for i in range(0, len(keys), 75):
    body = json.dumps({'identifiers': [{'set': s, 'collector_number': n} for s, n in keys[i:i+75]]}).encode()
    r = json.loads(urllib.request.urlopen(urllib.request.Request('https://api.scryfall.com/cards/collection', body, HDR)).read())
    for c in r['data']: data[f"{c['set']}|{c['collector_number']}"] = c
    for nf in r['not_found']: print('NOT FOUND', nf)
    time.sleep(0.2)
json.dump({'lines': lines, 'cards': data}, open('meta.json', 'w'))
print(len(lines), sum(d['n'] for d in lines), len(data))
