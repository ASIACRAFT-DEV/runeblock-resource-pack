#!/usr/bin/env python3
"""Rune Dice item sprite (Ett 2026-11-26: "icon like the RuneBlock logo, not identical").

The logo is an isometric purple rune block with gold runes; the die is the same idea at item size: a small isometric
purple cube with a gold edge highlight and gold pips (1 on top, 2 on the left face, 3 on the right) instead of runes.
32x32, drawn pixel by pixel (no anti-aliasing), used through minecraft:item/generated.

  python3 -I tools/rune_dice_art.py <pack dir> [preview.png]
"""
import os
import sys

from PIL import Image

S = 32
OUT = (24, 12, 40, 255)          # outline, dark violet
TOP = [(122, 78, 196), (110, 68, 182)]      # lit top face (two tones for a little grain)
LEFT = [(84, 48, 148), (76, 42, 138)]
RIGHT = [(60, 32, 112), (54, 28, 102)]
GOLD = (244, 182, 58, 255)
GOLD_HI = (255, 226, 140, 255)
GOLD_LO = (190, 120, 30, 255)

# cube corners (x, y): top rhombus and the two side faces
T, R, B, L = (16, 3), (29, 9), (16, 15), (3, 9)
LB, RB, BB = (3, 23), (29, 23), (16, 29)


def inside(p, poly):
    x, y = p
    n, ok = len(poly), False
    for i in range(n):
        (x1, y1), (x2, y2) = poly[i], poly[(i + 1) % n]
        if (y1 > y) != (y2 > y) and x < (x2 - x1) * (y - y1) / (y2 - y1) + x1:
            ok = not ok
    return ok


def face_pt(origin, du, dv, u, v):
    return origin[0] + du[0] * u + dv[0] * v, origin[1] + du[1] * u + dv[1] * v


def pip(px, cx, cy, big=False):
    cx, cy = int(round(cx)), int(round(cy))
    cells = [(0, 0), (1, 0), (0, 1), (1, 1)]
    if big: cells += [(-1, 0), (2, 0), (0, -1), (1, -1), (-1, 1), (2, 1), (0, 2), (1, 2)]
    for dx, dy in cells:
        x, y = cx + dx - 1, cy + dy
        if 0 <= x < S and 0 <= y < S: px[x, y] = GOLD
    # highlight top-left pixel, shade bottom-right
    px[cx - 1, cy] = GOLD_HI
    if 0 <= cx < S and cy + 1 < S: px[cx, cy + 1] = GOLD_LO


def draw():
    img = Image.new('RGBA', (S, S), (0, 0, 0, 0))
    px = img.load()
    top, left, right = [T, R, B, L], [L, B, BB, LB], [B, R, RB, BB]
    for y in range(S):
        for x in range(S):
            c = (x + 0.5, y + 0.5)
            grain = (x * 7 + y * 13) % 5 == 0
            if inside(c, top): px[x, y] = (*TOP[grain], 255)
            elif inside(c, left): px[x, y] = (*LEFT[grain], 255)
            elif inside(c, right): px[x, y] = (*RIGHT[grain], 255)
    # outline: any empty pixel touching the cube
    solid = {(x, y) for y in range(S) for x in range(S) if px[x, y][3]}
    for y in range(S):
        for x in range(S):
            if (x, y) in solid: continue
            if any((x + dx, y + dy) in solid for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1))): px[x, y] = OUT
    # gold rim along the top face's front edges (like the logo's gold trim), darker where it meets the sides
    for t in range(0, 14):
        for (a, b) in ((L, B), (B, R)):
            x = a[0] + (b[0] - a[0]) * t / 13
            y = a[1] + (b[1] - a[1]) * t / 13
            xi, yi = int(round(x)), int(round(y))
            if (xi, yi) in solid: px[xi, yi] = GOLD_LO if t % 4 == 0 else GOLD
    # pips: 1 on top (big), 2 on the left face, 3 on the right face
    pip(px, 16, 8, big=True)
    for u, v in ((0.3, 0.3), (0.72, 0.68)):
        x, y = face_pt(L, (13, 6), (0, 14), u, v); pip(px, x, y)
    for u, v in ((0.25, 0.22), (0.5, 0.48), (0.75, 0.74)):
        x, y = face_pt(B, (13, -6), (0, 14), u, v); pip(px, x, y)
    return img


def main():
    pack = sys.argv[1]
    img = draw()
    base = os.path.join(pack, 'assets', 'runeblock')
    os.makedirs(os.path.join(base, 'textures', 'item'), exist_ok=True)
    os.makedirs(os.path.join(base, 'models', 'item'), exist_ok=True)
    os.makedirs(os.path.join(base, 'items'), exist_ok=True)
    img.save(os.path.join(base, 'textures', 'item', 'rune_dice.png'))
    with open(os.path.join(base, 'models', 'item', 'rune_dice.json'), 'w') as f:
        f.write('{\n  "parent": "minecraft:item/generated",\n  "textures": {\n    "layer0": "runeblock:item/rune_dice"\n  }\n}\n')
    with open(os.path.join(base, 'items', 'rune_dice.json'), 'w') as f:
        f.write('{\n  "model": {\n    "type": "minecraft:model",\n    "model": "runeblock:item/rune_dice"\n  }\n}\n')
    if len(sys.argv) > 2:
        img.resize((S * 12, S * 12), Image.NEAREST).save(sys.argv[2])
    print('rune_dice written')


if __name__ == '__main__':
    main()
