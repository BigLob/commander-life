"""Rebuild sounds/index.html, the list of every turn-button clip, sounds/lines.html, every spoken line
with who says it, its occasion (from) and source, and the turn button's pools in
index.html (TURN_POOLS), from sounds/clips.json.

sounds/clips.json holds each clip's file (f, 'long/' prefix for files in sounds/long/), pool,
length (d), kind ('sound', or 'talk' for anything with words), source name and link (src, url),
group (OpenGameArt, Presidents, ...) and, for quotes, the words. This refreshes lengths from the
files, sets each pool from its length (short 3 s or less, mid up to 5 s, long up to 7 s, xlong over that, whatever the folder), adds any
new file with an unknown source (fill it in by hand, from sounds/CREDITS.md; a new clip's kind is
'talk' if it has a quote, else 'sound', so check it), drops files that are gone, and writes both
pages. Run from the repo root (on Windows with PYTHONUTF8=1). A clip marked "off": 1 keeps its file and
entry but is left out of the pools, the pages and the remote (v1.164: clips heard for under 0.3 s).
"""
import concurrent.futures as cf, json, os, re, subprocess
SHORT_MAX, MID_MAX, LONG_MAX = 3.0, 5.0, 7.0  # v1.114: short 3 s or less, mid up to 5 s, long up to 7 s, xlong over 7 s
root = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'sounds')
data = {c['f']: c for c in json.load(open(os.path.join(root, 'clips.json')))}
seen = []
def length(p):
    return float(subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', p], capture_output=True, text=True).stdout)
for sub in ('', 'long'):
    files = [f for f in sorted(os.listdir(os.path.join(root, sub))) if f.endswith('.mp3')]
    with cf.ThreadPoolExecutor(8) as ex: lens = list(ex.map(length, [os.path.join(root, sub, f) for f in files]))
    for f, d in zip(files, lens):
        key = (sub + '/' if sub else '') + f[:-4]
        c = data.get(key) or {'f': key, 'src': 'Unknown (add to clips.json)', 'url': '', 'grp': 'OpenGameArt'}
        c.update(d=round(d, 1)); c['pool'] = 'short' if c['d'] <= SHORT_MAX else 'mid' if c['d'] <= MID_MAX else 'long' if c['d'] <= LONG_MAX else 'xlong'
        c.setdefault('kind', 'talk' if c.get('quote') else 'sound'); seen.append(c)
json.dump(seen, open(os.path.join(root, 'clips.json'), 'w'), indent=0, ensure_ascii=False)
seen = [c for c in seen if not c.get('off')]
t = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'list-template.html')).read()
open(os.path.join(root, 'index.html'), 'w').write(t.replace('/*CLIPS*/[]', json.dumps(seen, ensure_ascii=False, separators=(',', ':'))))
lt = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'lines-template.html')).read()
lines = [{k: c[k] for k in ('f', 'd', 'quote', 'who', 'from', 'src', 'url', 'grp', 'note') if c.get(k)} for c in seen if c.get('kind') == 'talk']
open(os.path.join(root, 'lines.html'), 'w').write(lt.replace('/*LINES*/[]', json.dumps(lines, ensure_ascii=False, separators=(',', ':'))))
pools = {p: {k: ' '.join(c['f'] for c in seen if c['pool'] == p and c['kind'] == k) for k in ('sound', 'talk')}
         for p in ('short', 'mid', 'long', 'xlong')}
page = os.path.join(root, '..', 'index.html')
html = open(page).read()
html, n = re.subn(r'(const TURN_POOLS = /\*POOLS\*/).*?;\n', lambda m: m.group(1) + json.dumps(pools) + ';\n', html, count=1)
assert n == 1, 'TURN_POOLS not found in index.html'
open(page, 'w').write(html)
print(len(seen), 'clips;', ', '.join(f'{p} {k} {len(v.split()) if v else 0}' for p in pools for k, v in pools[p].items()))
