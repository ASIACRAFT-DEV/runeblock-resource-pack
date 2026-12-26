#!/usr/bin/env python3
"""Rank icons as chat/TAB font characters (art v2 since v0.8.57).

Copies the 72 px chat icons (MMO/tools/rank_emblems.py) from MMO/rank-icons/emblems/ into textures/font/rank/ and writes
assets/minecraft/font/default.json, one bitmap glyph per rank, 9 units high (one chat line) from U+E100 up.
The order follows MMO/rank-icons/manifest.json; LuckPerms prefixes use the same codepoints.

  python3 -I tools/rank_glyphs.py <MMO/rank-icons> pack/assets
"""
import json, os, shutil, sys

FIRST = 0xE100

def main():
    src, assets = sys.argv[1], sys.argv[2]
    manifest = json.load(open(os.path.join(src, 'manifest.json')))
    tex = os.path.join(assets, 'runeblock', 'textures', 'font', 'rank')
    os.makedirs(tex, exist_ok=True)
    providers = []
    for i, r in enumerate(manifest):
        shutil.copyfile(os.path.join(src, 'emblems', r['file'].replace('.png', '_chat.png')), os.path.join(tex, r['file']))
        cp = FIRST + i
        providers.append({'type': 'bitmap', 'file': 'runeblock:font/rank/' + r['file'],
                          'ascent': 8, 'height': 9, 'chars': [chr(cp)]})
        print('U+%04X %s' % (cp, r['rank']))
    os.makedirs(os.path.join(assets, 'minecraft', 'font'), exist_ok=True)
    font = os.path.join(assets, 'minecraft', 'font', 'default.json')
    if os.path.exists(font):
        providers += [p for p in json.load(open(font))['providers'] if ':font/rank/' not in p.get('file', '')]
    with open(font, 'w') as f:
        json.dump({'providers': providers}, f, indent=2, ensure_ascii=True)
        f.write('\n')

if __name__ == '__main__':
    main()
