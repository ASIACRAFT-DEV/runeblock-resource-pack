#!/usr/bin/env python3
"""Gear v5 held-item models from the Nov 19 icon art (ArcaneSouls gear-v5.yml `icon:` lines).

  python3 -I tools/v5_item_models.py <gear-v5.yml> <icons root> pack/assets/runeblock [--manifest <file>]

  <icons root>  = MMO/docs/screenshots/gear-v4-icons-2026-11-19 (weapons/<class>/, armour/<rarity>/, armour_sets/<set>/,
                  accessories/<rarity>/; flat 32x32 sprites, handle bottom-left like vanilla tools)

For every gear-v5.yml item with an `icon:` it writes
  textures/item/v5/<icon path>.png      copy of the icon (same sub-folders as the icon root)
  models/item/v5/<id>.json              weapons: parent minecraft:item/handheld (bow -> item/bow, crossbow -> item/crossbow,
                                        flat, no pull / charge states in v1); armour + accessories: minecraft:item/generated
  items/v5/<id>.json                    item definition -> runeblock:item/v5/<id>  (= item_model runeblock:v5/<id>)

The three v5 folders are emptied first, so a re-run after a gear-v5.yml change leaves no stale files.
Items without an icon get nothing (ArcaneSouls keeps the vanilla material look for them).
--manifest writes the ids that got a model, one per line (the list ArcaneSouls may ship as a resource).

Inert until ArcaneSouls sets item_model runeblock:v5/<id> on v5 items (gear-v5.yml `item-models: true`), so this can
ride in any pack release before that switch is flipped.
"""
import json
import os
import re
import shutil
import sys

import yaml

ID_OK = re.compile(r'^[a-z0-9_]+$')
PATH_OK = re.compile(r'^[a-z0-9_/.-]+$')


def parent_for(it):
    kind = it.get('kind', 'weapon')
    if kind != 'weapon':
        return 'minecraft:item/generated'
    t = it.get('type') or ''
    if t == 'bow':
        return 'minecraft:item/bow'
    if t == 'crossbow':
        return 'minecraft:item/crossbow'
    return 'minecraft:item/handheld'


def png_size(path):
    with open(path, 'rb') as f:
        head = f.read(24)
    if head[:8] != b'\x89PNG\r\n\x1a\n':
        raise ValueError('not a PNG: ' + path)
    return int.from_bytes(head[16:20], 'big'), int.from_bytes(head[20:24], 'big')


def dump(path, obj):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, 'w', encoding='utf-8') as f:
        json.dump(obj, f, indent=2)
        f.write('\n')


def main(argv):
    args = [a for a in argv[1:]]
    manifest = None
    if '--manifest' in args:
        i = args.index('--manifest')
        manifest = args[i + 1]
        del args[i:i + 2]
    if len(args) != 3:
        sys.exit(__doc__)
    yml, icons, root = args
    items = (yaml.safe_load(open(yml, encoding='utf-8')) or {}).get('items') or {}

    tex_dir = os.path.join(root, 'textures/item/v5')
    mod_dir = os.path.join(root, 'models/item/v5')
    itm_dir = os.path.join(root, 'items/v5')
    for d in (tex_dir, mod_dir, itm_dir):
        if os.path.isdir(d):
            shutil.rmtree(d)

    done, no_icon, problems = [], [], []
    used_icons = set()
    for iid, it in items.items():
        icon = (it or {}).get('icon')
        if not icon:
            no_icon.append(iid)
            continue
        if not ID_OK.match(iid) or not PATH_OK.match(icon) or not icon.endswith('.png'):
            problems.append(f'{iid}: bad id or icon path {icon!r}')
            continue
        src = os.path.join(icons, icon)
        if not os.path.isfile(src):
            problems.append(f'{iid}: icon missing {icon}')
            continue
        w, h = png_size(src)
        if w != h or w < 16 or w & (w - 1):
            problems.append(f'{iid}: icon {icon} is {w}x{h} (want square power of two)')
            continue
        rel = icon[:-4]
        dst = os.path.join(tex_dir, icon)
        os.makedirs(os.path.dirname(dst), exist_ok=True)
        shutil.copyfile(src, dst)
        used_icons.add(icon)
        dump(os.path.join(mod_dir, iid + '.json'),
             {'parent': parent_for(it), 'textures': {'layer0': 'runeblock:item/v5/' + rel}})
        dump(os.path.join(itm_dir, iid + '.json'),
             {'model': {'type': 'minecraft:model', 'model': 'runeblock:item/v5/' + iid}})
        done.append(iid)

    all_icons = set()
    for dp, _, fs in os.walk(icons):
        for f in fs:
            if f.endswith('.png'):
                all_icons.add(os.path.relpath(os.path.join(dp, f), icons).replace(os.sep, '/'))
    unused = sorted(all_icons - used_icons)

    if manifest:
        with open(manifest, 'w', encoding='utf-8') as f:
            f.write('\n'.join(done) + '\n')
    print(f'items {len(items)} · models {len(done)} · no icon {len(no_icon)} · problems {len(problems)} · unused icons {len(unused)}')
    for p in problems:
        print('  PROBLEM', p)
    if no_icon:
        print('  no icon:', ' '.join(no_icon))
    if unused:
        print('  unused icons:', ' '.join(unused))
    return 1 if problems else 0


if __name__ == '__main__':
    sys.exit(main(sys.argv))
