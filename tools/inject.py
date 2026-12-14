#!/usr/bin/env python3
"""Rebuilds the IMAGE_SOURCES block in index.html and CREDITS.md from data/images.json.

data/images.json is a list of entries:
  {"id": "<perfume id>", "kind": "open" | "icecat", "src": "...", "page": "...",
   "author": "...", "license": "CC BY-SA 4.0", "licenseUrl": "...", "via": "Wikimedia Commons"}

Only CC0, CC BY and CC BY-SA licenses are accepted for kind "open".
Usage: python3 tools/inject.py   (run from the repository root)
"""
import json, re, sys, pathlib

ROOT = pathlib.Path(__file__).resolve().parent.parent
ALLOWED = re.compile(r'^(CC0( 1\.0)?|CC BY( \d\.\d)?|CC BY-SA( \d\.\d)?|Public domain)$', re.I)


def commons_thumb(url, width=500):
    m = re.match(r'^https://upload\.wikimedia\.org/wikipedia/commons/([0-9a-f]/[0-9a-f]{2})/([^/?#]+)$', url)
    if not m:
        return url
    return f'https://upload.wikimedia.org/wikipedia/commons/thumb/{m[1]}/{m[2]}/{width}px-{m[2]}'


def main():
    entries = json.loads((ROOT / 'data/images.json').read_text(encoding='utf-8'))
    html = (ROOT / 'index.html').read_text(encoding='utf-8')
    ids = set(re.findall(r'^\["[^"]+","[^"]+",\d{4},', html, re.M))  # sanity only
    block = {'order': ['open', 'icecat'], 'open': {}, 'icecat': {}}
    for e in entries:
        kind = e.get('kind', 'open')
        if kind == 'open' and not ALLOWED.match(e['license'].strip()):
            sys.exit(f"license not allowed for {e['id']}: {e['license']}")
        if not e['src'].startswith('https://'):
            sys.exit(f"src must be https for {e['id']}")
        src = commons_thumb(e['src']) if e.get('via') == 'Wikimedia Commons' else e['src']
        block[kind][e['id']] = {k: v for k, v in {
            'src': src, 'page': e.get('page', ''), 'author': e.get('author', ''),
            'license': e.get('license', ''), 'licenseUrl': e.get('licenseUrl', ''), 'via': e.get('via', ''),
        }.items() if v}
    js = 'const IMAGE_SOURCES = ' + json.dumps(block, ensure_ascii=False, indent=2).replace('</', '<\\/') + ';'
    new, n = re.subn(r'/\*IMAGE_SOURCES:START\*/.*?/\*IMAGE_SOURCES:END\*/',
                     lambda _: '/*IMAGE_SOURCES:START*/\n' + js + '\n/*IMAGE_SOURCES:END*/', html, flags=re.S)
    if n != 1:
        sys.exit('IMAGE_SOURCES markers not found')
    (ROOT / 'index.html').write_text(new, encoding='utf-8')

    # CREDITS.md
    names = dict(re.findall(r'^\["([^"]+)","([^"]+)",\d{4},', html, re.M))
    rows = []
    for e in sorted(entries, key=lambda x: x['id']):
        rows.append(f"| {e['id']} | [{e.get('via','')}]({e.get('page','')}) | {e.get('author','')} | [{e.get('license','')}]({e.get('licenseUrl','')}) |")
    md = ['# Image credits', '',
          'Photos are shown under their open licenses (CC0, CC BY, CC BY-SA). Perfume and brand names belong to their owners; this app is not affiliated with any brand.', '',
          '| Perfume id | Source | Author | License |', '|---|---|---|---|', *rows, '']
    (ROOT / 'CREDITS.md').write_text('\n'.join(md), encoding='utf-8')
    print(f"{len(block['open'])} open + {len(block['icecat'])} icecat images written")


if __name__ == '__main__':
    main()
