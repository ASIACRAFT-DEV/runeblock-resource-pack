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

v2 (kuwusaki 2026-12-06 "the weapons look bad"): weapons get a second, HELD model. The item definition picks by
display context: inventory / ground / item frame / shelf = the icon as drawn; in hand = textures/item/v5/held/<icon path>
(the icon without its detached sparkle pixels: in hand every pixel is a 3D cube, so sparkles floated beside the
weapon) with per-type hand transforms (HELD_SCALE: a greatsword or halberd is bigger than a dagger; grimoires are
held upright like a book instead of diagonally like a sword).

v3 (0.117.0 armour looks): a helmet listed in gear-v5.yml `armour-looks:` gets an item definition whose `head` case is the
look's 3D helmet (models/item/v5look/<look>_helmet.json, written by tools/v5_armour_looks.py; run that first).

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


# in-hand size per weapon type, x vanilla handheld (PLACEHOLDER: tune with a real client)
HELD_SCALE = {'greatsword': 1.4, 'halberd': 1.45, 'hammer': 1.3, 'staff': 1.3, 'axe': 1.15, 'katana': 1.15,
              'sabre': 1.05, 'rapier': 1.05, 'sceptre': 1.05, 'wand': 0.9, 'dagger': 0.85, 'kris': 0.85, 'sickle': 0.9,
              'bow': 1.0, 'crossbow': 1.0, 'grimoire': 1.0}
SPARKLE_MAX = 12   # detached pixel groups this small (8-connected) are sparkles, dropped from the held texture
SPARKLE_RATIO = 0.3   # ... and any detached group under 30 % of the weapon itself (lightning marks, loose leaves)

# vanilla item/handheld hand transforms (1.21.x)
HANDHELD = {
    'thirdperson_righthand': {'rotation': [0, -90, 55], 'translation': [0, 4.0, 0.5], 'scale': 0.85},
    'thirdperson_lefthand': {'rotation': [0, 90, -55], 'translation': [0, 4.0, 0.5], 'scale': 0.85},
    'firstperson_righthand': {'rotation': [0, -90, 25], 'translation': [1.13, 3.2, 1.13], 'scale': 0.68},
    'firstperson_lefthand': {'rotation': [0, 90, -25], 'translation': [1.13, 3.2, 1.13], 'scale': 0.68},
}


def held_display(t):
    k = HELD_SCALE.get(t, 1.0)
    out = {}
    for ctx, d in HANDHELD.items():
        out[ctx] = {'rotation': d['rotation'], 'translation': [d['translation'][0], round(d['translation'][1] * (1 + (k - 1) * 0.5), 2), d['translation'][2]],
                    'scale': [round(d['scale'] * k, 3)] * 3}
    return out


def strip_sparkles(src, dst):
    """Copy the icon without detached pixel groups (<= SPARKLE_MAX px or < SPARKLE_RATIO of the main body, which is always kept)."""
    from PIL import Image
    im = Image.open(src).convert('RGBA')
    a = im.split()[3].load()
    w, h = im.size
    seen, groups = set(), []
    for y in range(h):
        for x in range(w):
            if a[x, y] and (x, y) not in seen:
                st, g = [(x, y)], []
                seen.add((x, y))
                while st:
                    cx, cy = st.pop()
                    g.append((cx, cy))
                    for dx in (-1, 0, 1):
                        for dy in (-1, 0, 1):
                            n = (cx + dx, cy + dy)
                            if 0 <= n[0] < w and 0 <= n[1] < h and a[n] and n not in seen:
                                seen.add(n)
                                st.append(n)
                groups.append(g)
    groups.sort(key=len, reverse=True)
    px = im.load()
    removed = 0
    for g in groups[1:]:
        if len(g) <= max(SPARKLE_MAX, SPARKLE_RATIO * len(groups[0])):
            for q in g:
                px[q] = (0, 0, 0, 0)
            removed += 1
    os.makedirs(os.path.dirname(dst), exist_ok=True)
    im.save(dst)
    return removed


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
    doc = yaml.safe_load(open(yml, encoding='utf-8')) or {}
    items = doc.get('items') or {}
    helm_look = {}   # 0.117.0: helmet id -> look
    for lk, ids in (doc.get('armour-looks') or {}).items():
        for i in ids or []:
            if (items.get(i) or {}).get('slot') == 'helm':
                helm_look[i] = lk
                if not os.path.isfile(os.path.join(root, 'models/item/v5look', lk + '_helmet.json')):
                    sys.exit(f'{i}: no models/item/v5look/{lk}_helmet.json: run tools/v5_armour_looks.py first')

    tex_dir = os.path.join(root, 'textures/item/v5')
    mod_dir = os.path.join(root, 'models/item/v5')
    itm_dir = os.path.join(root, 'items/v5')
    for d in (tex_dir, mod_dir, itm_dir):
        if os.path.isdir(d):
            shutil.rmtree(d)

    done, no_icon, problems = [], [], []
    weapons = sparkles = 0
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
        icon_model = {'type': 'minecraft:model', 'model': 'runeblock:item/v5/' + iid}
        if (it.get('kind') or 'weapon') == 'weapon':
            t = it.get('type') or ''
            sparkles += strip_sparkles(src, os.path.join(tex_dir, 'held', icon))
            held = {'textures': {'layer0': 'runeblock:item/v5/held/' + rel}}
            if t == 'grimoire':
                held['parent'] = 'minecraft:item/generated'   # upright in the hand, like a book or map
            elif t in ('bow', 'crossbow'):
                held['parent'] = parent_for(it)
            else:
                held['parent'] = 'minecraft:item/handheld'
                held['display'] = held_display(t)
            dump(os.path.join(mod_dir, 'held', iid + '.json'), held)
            dump(os.path.join(itm_dir, iid + '.json'), {'model': {
                'type': 'minecraft:select', 'property': 'minecraft:display_context',
                'cases': [{'when': ['gui', 'ground', 'fixed', 'on_shelf'], 'model': icon_model}],
                'fallback': {'type': 'minecraft:model', 'model': 'runeblock:item/v5/held/' + iid}}})
            weapons += 1
        elif iid in helm_look:   # worn: the look's 3D helmet; anywhere else the icon
            dump(os.path.join(itm_dir, iid + '.json'), {'model': {
                'type': 'minecraft:select', 'property': 'minecraft:display_context',
                'cases': [{'when': ['head'], 'model': {'type': 'minecraft:model', 'model': f'runeblock:item/v5look/{helm_look[iid]}_helmet'}}],
                'fallback': icon_model}})
        else:
            dump(os.path.join(itm_dir, iid + '.json'), {'model': icon_model})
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
    print(f'items {len(items)} · models {len(done)} · held weapon models {weapons} ({sparkles} sparkle groups dropped) · no icon {len(no_icon)} · problems {len(problems)} · unused icons {len(unused)}')
    for p in problems:
        print('  PROBLEM', p)
    if no_icon:
        print('  no icon:', ' '.join(no_icon))
    if unused:
        print('  unused icons:', ' '.join(unused))
    return 1 if problems else 0


if __name__ == '__main__':
    sys.exit(main(sys.argv))
