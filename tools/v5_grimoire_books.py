#!/usr/bin/env python3
"""Open-book held models for v5 grimoires (kuwusaki 2026-12-06 "the grimoire still doesn't show open").

  python3 -I tools/v5_grimoire_books.py <gear-v5.yml> pack/assets/runeblock

Run AFTER tools/v5_item_models.py. For every gear-v5.yml weapon with `type: grimoire` and an icon it writes
  textures/item/v5/held_book/<id>.png   64x64 atlas: two written pages, the cover (colours taken from the icon),
                                        page edges, gutter, ribbon
  models/item/v5/held/<id>.json         a 3D open book (replaces the flat icon from v5_item_models.py)
The inventory / ground / frame look stays the icon (items/v5/<id>.json is not touched).

Model: the spread lies in the x/y plane, pages facing south (+z) = the face the camera sees in first person, like the
front of any flat item. Covers 16 x 12, pages raised toward the spine, a ribbon hanging out at the bottom.
No element rotations (none needed, so no sign guessing). Hand transforms = vanilla item/generated (held upright).
"""
import colorsys
import json
import os
import sys
from collections import Counter

import yaml
from PIL import Image, ImageDraw

PX = 2            # atlas pixels per model unit
ATLAS = 64
# atlas regions (pixels)
LP = (0, 0, 14, 22)       # left page  (7 x 11 units)
RP = (14, 0, 28, 22)      # right page
BACK = (0, 24, 32, 48)    # outside of the covers (16 x 12)
COVER = (40, 0, 48, 8)    # cover colour, flat
EDGE = (48, 0, 56, 8)     # page edges (stripes)
GUTTER = (56, 0, 64, 8)
RIBBON = (40, 8, 48, 16)

PAPER = (236, 226, 198, 255)
PAPER_SHADE = (214, 200, 166, 255)
INK = (92, 74, 56, 255)

# vanilla minecraft:item/generated display (1.21.x); left hands mirror the right ones
DISPLAY = {
    'ground': {'rotation': [0, 0, 0], 'translation': [0, 2, 0], 'scale': [0.5, 0.5, 0.5]},
    'head': {'rotation': [0, 180, 0], 'translation': [0, 13, 7], 'scale': [1, 1, 1]},
    'thirdperson_righthand': {'rotation': [0, 0, 0], 'translation': [0, 3, 1], 'scale': [0.55, 0.55, 0.55]},
    'firstperson_righthand': {'rotation': [0, -90, 25], 'translation': [1.13, 3.2, 1.13], 'scale': [0.68, 0.68, 0.68]},
    'fixed': {'rotation': [0, 180, 0], 'scale': [1, 1, 1]},
}


def icon_colours(path):
    """(cover, accent) from the icon: cover = most common mid-tone colour, accent = most common bright saturated
    colour of another hue (gold trim, gems)."""
    im = Image.open(path).convert('RGBA')
    cnt = Counter(p[:3] for p in im.getdata() if p[3] > 200)
    tones = []
    for rgb, n in cnt.most_common():
        h, s, v = colorsys.rgb_to_hsv(*(c / 255 for c in rgb))
        tones.append((rgb, n, h, s, v))
    mids = [t for t in tones if 0.25 < t[4] < 0.9 and t[3] > 0.25]
    cover = (mids or tones)[0]
    def hue_gap(a, b):
        d = abs(a - b)
        return min(d, 1 - d)
    acc = [t for t in tones if t[4] > 0.6 and t[3] > 0.35 and (hue_gap(t[2], cover[2]) > 0.08 or abs(t[4] - cover[4]) > 0.3)]
    accent = (acc or [((230, 190, 70), 0, 0, 0, 0)])[0]
    return cover[0], accent[0]


def shade(rgb, k):
    return tuple(max(0, min(255, int(c * k))) for c in rgb) + (255,)


def page(draw, box, right, accent):
    x0, y0, x1, y1 = box
    w = x1 - x0
    draw.rectangle([x0, y0, x1 - 1, y1 - 1], fill=PAPER)
    # darker toward the spine
    gx = x0 if right else x1 - 2
    draw.rectangle([gx, y0, gx + 1, y1 - 1], fill=PAPER_SHADE)
    mx0, mx1 = (x0 + 3, x1 - 2) if right else (x0 + 2, x1 - 3)
    if not right:
        lengths = [9, 8, 9, 7, 9, 8, 6, 9, 5]
        for i, ln in enumerate(lengths):
            y = y0 + 3 + i * 2
            if y >= y1 - 2:
                break
            draw.line([mx0, y, min(mx0 + ln - 1, mx1), y], fill=INK)
    else:
        # a rune circle in the grimoire's accent colour, two lines of text under it
        cx, cy = (mx0 + mx1) // 2, y0 + 8
        a = accent + (255,)
        draw.ellipse([cx - 4, cy - 4, cx + 4, cy + 4], outline=a)
        draw.line([cx, cy - 2, cx, cy + 2], fill=a)
        draw.line([cx - 2, cy, cx + 2, cy], fill=a)
        draw.point([cx, cy], fill=(255, 255, 255, 255))
        for i, ln in enumerate([9, 7, 8]):
            y = y0 + 15 + i * 2
            if y >= y1 - 1:
                break
            draw.line([mx0, y, min(mx0 + ln - 1, mx1), y], fill=INK)


def atlas(icon, dst):
    cover, accent = icon_colours(icon)
    im = Image.new('RGBA', (ATLAS, ATLAS), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    page(d, LP, False, accent)
    page(d, RP, True, accent)
    # outside of the covers: cover colour, darker rim, accent corners and a spine band
    x0, y0, x1, y1 = BACK
    d.rectangle([x0, y0, x1 - 1, y1 - 1], fill=shade(cover, 1.0))
    d.rectangle([x0, y0, x1 - 1, y1 - 1], outline=shade(cover, 0.6))
    for cx, cy in ((x0 + 1, y0 + 1), (x1 - 3, y0 + 1), (x0 + 1, y1 - 3), (x1 - 3, y1 - 3)):
        d.rectangle([cx, cy, cx + 1, cy + 1], fill=accent + (255,))
    mid = (x0 + x1) // 2
    d.rectangle([mid - 1, y0, mid, y1 - 1], fill=shade(cover, 0.7))
    # front-cover emblem: the icon's centre, small, on the right half (front cover of a book seen from behind)
    src = Image.open(icon).convert('RGBA')
    bb = src.getbbox() or (0, 0, src.width, src.height)
    cw, ch = bb[2] - bb[0], bb[3] - bb[1]
    crop = src.crop((bb[0] + cw // 4, bb[1] + ch // 4, bb[2] - cw // 4, bb[3] - ch // 4)).resize((10, 10), Image.NEAREST)
    im.alpha_composite(crop, (mid + 3, y0 + 7))
    d = ImageDraw.Draw(im)
    d.rectangle(list(COVER[:2]) + [COVER[2] - 1, COVER[3] - 1], fill=shade(cover, 0.85))
    x0, y0, x1, y1 = EDGE
    for y in range(y0, y1):
        d.line([x0, y, x1 - 1, y], fill=PAPER if y % 2 == 0 else PAPER_SHADE)
    d.rectangle(list(GUTTER[:2]) + [GUTTER[2] - 1, GUTTER[3] - 1], fill=(120, 104, 80, 255))
    d.rectangle(list(RIBBON[:2]) + [RIBBON[2] - 1, RIBBON[3] - 1], fill=accent + (255,))
    os.makedirs(os.path.dirname(dst), exist_ok=True)
    im.save(dst)
    return cover, accent


def uv(px_box):
    return [round(v * 16 / ATLAS, 4) for v in px_box]


def sub(box, fx0, fx1):
    """Columns fx0..fx1 (0..1) of an atlas box."""
    x0, y0, x1, y1 = box
    w = x1 - x0
    return (x0 + w * fx0, y0, x0 + w * fx1, y1)


def faces(south, north=None, side=None, up=None):
    side = side or EDGE
    return {
        'south': {'uv': uv(south), 'texture': '#t'},
        'north': {'uv': uv(north or COVER), 'texture': '#t'},
        'east': {'uv': uv(side), 'texture': '#t'},
        'west': {'uv': uv(side), 'texture': '#t'},
        'up': {'uv': uv(up or side), 'texture': '#t'},
        'down': {'uv': uv(up or side), 'texture': '#t'},
    }


def model(tex):
    # spread 16 x 12 at y 2..14; covers z 6.5..7.5 (north = outside), pages to z 8.75, raised to z 9.5 near the spine
    els = [
        {'from': [0, 2, 6.5], 'to': [16, 14, 7.5], 'faces': faces(COVER, BACK, COVER, COVER)},
        {'from': [0.75, 2.5, 7.5], 'to': [7.75, 13.5, 8.75], 'faces': faces(LP)},
        {'from': [8.25, 2.5, 7.5], 'to': [15.25, 13.5, 8.75], 'faces': faces(RP)},
        # pages bulge up toward the spine
        {'from': [4.25, 2.5, 8.75], 'to': [7.75, 13.5, 9.5], 'faces': faces(sub(LP, 0.5, 1.0))},
        {'from': [8.25, 2.5, 8.75], 'to': [11.75, 13.5, 9.5], 'faces': faces(sub(RP, 0.0, 0.5))},
        # gutter + ribbon
        {'from': [7.75, 2.5, 7.5], 'to': [8.25, 13.5, 9.0], 'faces': faces(GUTTER, GUTTER, GUTTER, GUTTER)},
        {'from': [10.5, 0.5, 8.75], 'to': [11.25, 2.5, 9.0], 'faces': faces(RIBBON, RIBBON, RIBBON, RIBBON)},
    ]
    return {'textures': {'t': tex, 'particle': tex}, 'elements': els, 'display': DISPLAY}


def main(argv):
    if len(argv) != 3:
        sys.exit(__doc__)
    yml, root = argv[1:]
    items = (yaml.safe_load(open(yml, encoding='utf-8')) or {}).get('items') or {}
    n = 0
    for iid, it in items.items():
        if (it or {}).get('type') != 'grimoire' or not it.get('icon'):
            continue
        icon = os.path.join(root, 'textures/item/v5', it['icon'])
        if not os.path.isfile(icon):
            sys.exit(f'{iid}: {icon} missing: run tools/v5_item_models.py first')
        cover, accent = atlas(icon, os.path.join(root, 'textures/item/v5/held_book', iid + '.png'))
        with open(os.path.join(root, 'models/item/v5/held', iid + '.json'), 'w', encoding='utf-8') as f:
            json.dump(model('runeblock:item/v5/held_book/' + iid), f, indent=2)
            f.write('\n')
        print(f'{iid}: cover {cover} accent {accent}')
        n += 1
    print(f'{n} grimoire book model(s)')


if __name__ == '__main__':
    main(sys.argv)
