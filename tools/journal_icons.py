#!/usr/bin/env python3
"""Quest Journal icons (ArcaneSouls 0.95.0, Ett's example 2026-11-21; look = MMO/tools/quest_journal_mock.py act_tile /
state_tile / marker). 16x16 pixel art, written as item textures + item models + item definitions:

  python3 -I tools/journal_icons.py pack/assets/runeblock

  textures/item/journal/<name>.png · models/item/journal/<name>.json · items/journal/<name>.json  (item model runeblock:journal/<name>)

  act_1 .. act_5     act tile: act colour, bronze rim, roman numeral
  act_locked         grey tile with a padlock
  state_done         chapter / quest done (green tile, check)
  state_current      current (amber tile, arrow)
  state_locked       locked (grey tile, padlock)
  state_todo         not started (dark tile, "?")
  marker_available   Ett's quest markers: gold "!"
  marker_progress    blue "!"
  marker_turnin      green "?"
  marker_locked      grey "!"

ArcaneSouls draws them only when journal.yml `pack-icons: true` (and the player has the pack), so they can ship in any
pack release before that switch is flipped.
"""
import json
import os
import sys

from PIL import Image

ROOT = sys.argv[1]
TEX = os.path.join(ROOT, 'textures/item/journal')
MOD = os.path.join(ROOT, 'models/item/journal')
ITM = os.path.join(ROOT, 'items/journal')
for d in (TEX, MOD, ITM):
    os.makedirs(d, exist_ok=True)


def c(argb):
    return ((argb >> 16) & 255, (argb >> 8) & 255, argb & 255, (argb >> 24) & 255)


ORNAMENT, EDGE, MUTED = 0xFF8A6A3A, 0xFF0E0809, 0xFF8C7F72
GOLD, GREEN, BLUE, TEXT, GREY = 0xFFD4A64A, 0xFF8FB25E, 0xFF55B7FF, 0xFFE8DCC4, 0xFF6E5A55
ACT = {1: (0xFF4E7A35, 0xFF2F4B20), 2: (0xFF3B5E9C, 0xFF243A63), 3: (0xFF8A3A3A, 0xFF552222),
       4: (0xFF7A5AA8, 0xFF4A3668), 5: (0xFFA8873A, 0xFF6A5422), 'locked': (0xFF3A3030, 0xFF241C1C)}
STATE = {'done': (0xFF35502A, 0xFF1F3018), 'current': (0xFF6A4A1C, 0xFF3E2A10), 'locked': (0xFF3A3030, 0xFF241C1C),
         'todo': (0xFF241A1C, 0xFF160F10)}

# small bitmaps ('#' = ink), drawn centred
GLYPH = {
    'I': ['#', '#', '#', '#', '#', '#', '#'],
    'II': ['#.#', '#.#', '#.#', '#.#', '#.#', '#.#', '#.#'],
    'III': ['#.#.#', '#.#.#', '#.#.#', '#.#.#', '#.#.#', '#.#.#', '#.#.#'],
    'IV': ['#.#...#', '#.#...#', '#..#.#.', '#..#.#.', '#..#.#.', '#...#..', '#...#..'],
    'V': ['#...#', '#...#', '.#.#.', '.#.#.', '.#.#.', '..#..', '..#..'],
    'check': ['......#', '.....##', '#...##.', '##.##..', '.###...', '..#....'],
    'arrow': ['#....', '##...', '###..', '####.', '###..', '##...', '#....'],
    'lock': ['..###..', '.#...#.', '.#...#.', '#######', '###.###', '###.###', '#######'],
    '?': ['.###.', '#...#', '....#', '...#.', '..#..', '.....', '..#..'],
    '!': ['##', '##', '##', '##', '##', '..', '##'],
    '?big': ['.####.', '##..##', '....##', '...##.', '..##..', '......', '..##..'],
}


def blank():
    return Image.new('RGBA', (16, 16), (0, 0, 0, 0))


def tile(top, bot, rim=ORNAMENT):
    im = blank()
    px = im.load()
    for y in range(16):
        for x in range(16):
            if x in (0, 15) or y in (0, 15):
                px[x, y] = c(rim)
            else:
                t = (y - 1) / 13
                a, b = c(top), c(bot)
                px[x, y] = tuple(round(a[i] + (b[i] - a[i]) * t) for i in range(3)) + (255,)
    for x in range(1, 15):   # top highlight
        r, g, b, a = px[x, 1]
        px[x, 1] = (min(255, r + 30), min(255, g + 30), min(255, b + 30), a)
    return im


def ink(im, name, color, dy=0, shadow=True):
    g = GLYPH[name]
    w, h = len(g[0]), len(g)
    x0, y0 = (16 - w) // 2, (16 - h) // 2 + dy
    px = im.load()
    if shadow:
        for y, row in enumerate(g):
            for x, ch in enumerate(row):
                if ch == '#' and 0 <= x0 + x + 1 < 16 and 0 <= y0 + y + 1 < 16:
                    r, gg, b, _ = c(color)
                    px[x0 + x + 1, y0 + y + 1] = (r // 4, gg // 4, b // 4, 255)
    for y, row in enumerate(g):
        for x, ch in enumerate(row):
            if ch == '#':
                px[x0 + x, y0 + y] = c(color)
    return im


def marker(name, color):
    im = blank()
    g = GLYPH[name]
    w, h = len(g[0]), len(g)
    s = 2   # Ett's markers: the glyph at 2x
    x0, y0 = (16 - w * s) // 2, (16 - h * s) // 2
    px = im.load()
    for y, row in enumerate(g):
        for x, ch in enumerate(row):
            if ch != '#':
                continue
            for dy in range(s):
                for dx in range(s):
                    X, Y = x0 + x * s + dx, y0 + y * s + dy
                    if 0 <= X < 16 and 0 <= Y < 16:
                        px[X, Y] = c(color)
    out = blank()   # 1 px dark outline so it reads on any slot
    po = out.load()
    for y in range(16):
        for x in range(16):
            if px[x, y][3] == 0 and any(0 <= x + a < 16 and 0 <= y + b < 16 and px[x + a, y + b][3] for a in (-1, 0, 1) for b in (-1, 0, 1)):
                po[x, y] = c(EDGE)
    out.alpha_composite(im)
    return out


icons = {}
for n, numeral in ((1, 'I'), (2, 'II'), (3, 'III'), (4, 'IV'), (5, 'V')):
    icons[f'act_{n}'] = ink(tile(*ACT[n]), numeral, TEXT)
icons['act_locked'] = ink(tile(*ACT['locked']), 'lock', MUTED, shadow=False)
icons['state_done'] = ink(tile(*STATE['done']), 'check', GREEN)
icons['state_current'] = ink(tile(*STATE['current']), 'arrow', GOLD)
icons['state_locked'] = ink(tile(*STATE['locked']), 'lock', MUTED, shadow=False)
icons['state_todo'] = ink(tile(*STATE['todo'], rim=0xFF4A3528), '?', GREY, shadow=False)
icons['marker_available'] = marker('!', GOLD)
icons['marker_progress'] = marker('!', BLUE)
icons['marker_turnin'] = marker('?big', GREEN)
icons['marker_locked'] = marker('!', GREY)

for name, im in icons.items():
    im.save(os.path.join(TEX, name + '.png'))
    with open(os.path.join(MOD, name + '.json'), 'w') as f:
        json.dump({'parent': 'minecraft:item/generated', 'textures': {'layer0': f'runeblock:item/journal/{name}'}}, f, indent=2)
        f.write('\n')
    with open(os.path.join(ITM, name + '.json'), 'w') as f:
        json.dump({'model': {'type': 'minecraft:model', 'model': f'runeblock:item/journal/{name}'}}, f, indent=2)
        f.write('\n')
print(f'{len(icons)} journal icons -> {TEX}')
