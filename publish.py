#!/usr/bin/env python3
"""Publish the POE2 Leveling Ledger at https://winterwinds42.github.io/poe2-leveling-ledger/

Copies the built guide (../poe2-leveling-guide/poe2-leveling-guide.html) here as index.html, takes out
personal notes, and if anything changed, commits and pushes it; GitHub Pages then serves the new copy
within a minute or two. It never writes to the guide's own folder.

Runs from "Publish now.cmd", and every day at 10:43 from the scheduled task "POE2 Leveling Ledger publish"
(the guide's weekly update runs Fridays at 8:13). Each run adds a line to publish.log.

    python -I publish.py            publish if the guide changed
    python -I publish.py --check    only check: would it publish, and is the copy clean?
"""
import datetime as dt
import json
import os
import re
import subprocess
import sys

ROOT = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(os.path.dirname(ROOT), 'poe2-leveling-guide', 'poe2-leveling-guide.html')
OUT = os.path.join(ROOT, 'index.html')
LOG = os.path.join(ROOT, 'publish.log')
SITE = 'https://winterwinds42.github.io/poe2-leveling-ledger/'

# Personal words live in private-words.json next to this script. It is never uploaded (.gitignore), so the
# public copy of this script doesn't list them. "scrub": [old, new] pairs replaced in the published copy;
# "block": patterns that stop a publish. Without that file nothing is published.
PRIVATE = os.path.join(ROOT, 'private-words.json')
# Always blocked: login cookies and Windows home folders.
ALWAYS = r"POESESSID|C:[\\/]+Users[\\/]"


def private_words():
    with open(PRIVATE, encoding='utf-8') as f:
        w = json.load(f)
    return [tuple(x) for x in w.get('scrub', [])], re.compile('|'.join(w.get('block', []) + [ALWAYS]), re.I)


def log(msg):
    line = f'{dt.datetime.now():%Y-%m-%d %H:%M}  {msg}'
    print(line)
    with open(LOG, 'a', encoding='utf-8') as f:
        f.write(line + '\n')


def git(*args):
    return subprocess.run(['git', *args], cwd=ROOT, capture_output=True, text=True)


def main():
    check = '--check' in sys.argv
    if not os.path.exists(SRC):
        log('Not published: the guide page is missing (' + SRC + ').')
        return 1
    with open(SRC, encoding='utf-8') as f:
        html = f.read()
    # A half-written page (the guide being rebuilt right now) is skipped; the next run picks it up.
    if len(html) < 500_000 or not html.rstrip().endswith('</html>'):
        log('Not published: the guide page looks incomplete (being rebuilt?). Will try again next run.')
        return 1
    try:
        SCRUB, BLOCK = private_words()
    except (OSError, ValueError) as e:
        log(f'Not published: private-words.json is missing or broken ({e}).')
        return 1
    for a, b in SCRUB:
        html = html.replace(a, b)
    bad = BLOCK.search(html)
    if bad:
        log(f'Not published: personal text at character {bad.start()} of the guide page. Check it, then add it to SCRUB.')
        return 2
    if os.path.exists(OUT):
        with open(OUT, encoding='utf-8') as f:
            if f.read() == html:
                if check:
                    print('Clean, and the same as the published copy.')
                    return 0
                # Nothing new, but an earlier upload may have failed: send anything not uploaded yet.
                git('fetch', '-q', 'origin')
                ahead = git('rev-list', '--count', 'origin/main..main').stdout.strip()
                if ahead and ahead != '0':
                    p = git('push', 'origin', 'main')
                    log("Uploaded what an earlier run couldn't." if p.returncode == 0 else
                        'Upload failed again: ' + p.stderr.strip()[-300:])
                    return 0 if p.returncode == 0 else 4
                log('No change since the last publish.')
                return 0
    if check:
        print('Clean. It would publish a new copy.')
        return 0
    with open(OUT + '.tmp', 'w', encoding='utf-8', newline='') as f:
        f.write(html)
    os.replace(OUT + '.tmp', OUT)
    built = dt.datetime.fromtimestamp(os.path.getmtime(SRC))
    git('add', 'index.html')
    c = git('commit', '-m', f'Guide built {built:%Y-%m-%d %H:%M}')
    if c.returncode != 0:
        log('Not published: git commit failed: ' + (c.stderr or c.stdout).strip()[:300])
        return 3
    p = git('push', 'origin', 'main')
    if p.returncode != 0:
        log('Committed, but the upload failed (it will go with the next run): ' + p.stderr.strip()[-300:])
        return 4
    log(f'Published the guide built {built:%Y-%m-%d %H:%M} -> {SITE}')
    return 0


if __name__ == '__main__':
    sys.exit(main())
