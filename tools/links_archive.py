#!/usr/bin/env python3
"""Archive the rows deleted on links-review.html (the user's ask, Dec 6, 2026).

    python tools/links_archive.py          archive every deletion waiting on the shared table
    python tools/links_archive.py --dry    say what it would do, change nothing

Deletions wait at tables/t7q2xm4k-links/del/<href, %-escaped> = {h: href, t: title, d: description, at}. For each:
- its row comes out of links.html;
- what the row held is written to archive/README.md (date, title, link, description, what happened to its files);
- a page file in this repo (a plain path, not a folder, anchor or query) moves to archive/<same path>, unless another
  served page still links or loads it (then it stays, and the README says so). A builder under tools/ that writes it is
  only named: rerunning that builder would make the page again;
- folders, anchors, queries, claude.ai artifacts and outside links: only the row is archived;
- the table entry is deleted.
Read the output: anything kept in place may need a word with the user."""
import datetime, json, os, re, subprocess, sys, urllib.parse, urllib.request

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..'))
DB = 'https://commander-life-39708-default-rtdb.firebaseio.com/tables/t7q2xm4k-links/del'
SKIP = {'links.html', 'links-review.html', 'CLAUDE.md'}
TEXT = ('.html', '.py', '.md', '.txt', '.json', '.js', '.css')


def http(method, url):
    req = urllib.request.Request(url, method=method)
    with urllib.request.urlopen(req, timeout=30) as r:
        return json.loads(r.read() or b'null')


def users(path):
    """Files outside archive/ that mention this path's file name: (served pages, builders under tools/)."""
    name = os.path.basename(path)
    pages, tools = [], []
    for d, dirs, files in os.walk(ROOT):
        rel_d = os.path.relpath(d, ROOT)
        dirs[:] = [x for x in dirs if not x.startswith('.') and not (rel_d == '.' and x == 'archive')]
        for f in files:
            rel = os.path.normpath(os.path.join(rel_d, f))
            if rel in SKIP or rel == os.path.normpath(path) or not f.endswith(TEXT):
                continue
            try:
                if name in open(os.path.join(d, f), encoding='utf-8', errors='ignore').read():
                    (tools if rel.startswith('tools' + os.sep) else pages).append(rel)
            except OSError:
                pass
    return pages, tools


def main():
    dry = '--dry' in sys.argv
    dels = http('GET', DB + '.json') or {}
    if not dels:
        print('Nothing waiting.')
        return
    links = open(os.path.join(ROOT, 'links.html'), encoding='utf-8').read()
    readme = os.path.join(ROOT, 'archive', 'README.md')
    log = []
    today = datetime.date.today().isoformat()
    for k, v in dels.items():
        href, title, desc = v.get('h', ''), v.get('t', ''), v.get('d', '')
        row = re.search(r'<li><a href="%s">.*?</li>\n' % re.escape(href), links)
        if row:
            links = links.replace(row.group(0), '', 1)
        done = []
        local = not re.match(r'[a-z]+:', href) and not any(c in href for c in '#?') and href not in ('', './')
        path = urllib.parse.unquote(href)
        if not row:
            done.append('row was already gone from links.html')
        if not local:
            done.append('outside link or anchor: only the row is archived')
        elif href.endswith('/') or os.path.isdir(os.path.join(ROOT, path)):
            done.append('folder: its files stay where they are; only the row is archived')
        elif not os.path.isfile(os.path.join(ROOT, path)):
            done.append('no such file here')
        else:
            pages, tools = users(path)
            if pages:
                done.append('file kept in place: still used by ' + ', '.join(sorted(pages)[:6]))
            else:
                done.append('file moved to archive/' + path)
                if tools:
                    done.append('built by ' + ', '.join(sorted(tools)[:4]) + ' (rerunning it makes the page again)')
                if not dry:
                    os.makedirs(os.path.dirname(os.path.join(ROOT, 'archive', path)), exist_ok=True)
                    subprocess.run(['git', 'mv', path, os.path.join('archive', path)], cwd=ROOT, check=True)
        log.append((title, href, desc, done))
        print(f'- {title} ({href}): ' + '; '.join(done))
    if dry:
        print('(dry run: nothing changed)')
        return
    open(os.path.join(ROOT, 'links.html'), 'w', encoding='utf-8', newline='\n').write(links)
    os.makedirs(os.path.dirname(readme), exist_ok=True)
    if not os.path.exists(readme):
        open(readme, 'w', encoding='utf-8', newline='\n').write(
            '# Archive\n\nRows taken off All our pages (links.html) with its review page, and the files they pointed to.\n'
            'Each entry keeps what the row said. Files moved here keep their old path under archive/.\n')
    with open(readme, 'a', encoding='utf-8', newline='\n') as f:
        f.write(f'\n## Archived {today}\n\n')
        for title, href, desc, done in log:
            f.write(f'- **{title}** (`{href}`): {desc.strip()}\n  - ' + '; '.join(done) + '\n')
    for k in dels:
        http('DELETE', DB + '/' + urllib.parse.quote(k, safe='') + '.json')
    print(f'{len(log)} archived; links.html and archive/README.md updated, table cleared.')


if __name__ == '__main__':
    main()
