"""Gear v5 worn armour looks (kuwusaki 2026-12-06: "armor still doesnt have its own look"; pilot: Ironbound + Dragonbone).

Same method as the Dread sets (tools/dread_models.py, the v3 look kuwusaki picked in game on 2026-10-30): every look has
its own geometry (cubes per bone, a material per cube) painted into a 512x512 atlas, saved as a Blockbench file, baked
into the vanilla humanoid / humanoid_leggings layers with depth shading, and a 3D helmet item model worn on the head.
Shapes and colours follow the v5 inventory icons (MMO/docs/screenshots/gear-v4-icons-2026-11-19/armour/).

Writes (pack/assets/runeblock):
  equipment/v5_<look>.json                                 equippable asset `runeblock:v5_<look>` (chest, legs, boots)
  textures/entity/equipment/humanoid[_leggings]/v5_<look>.png
  models/item/v5look/<look>_helmet.json + textures/item/v5look/<look>_helmet.png   the helmet on the head
  blockbench/v5_armour/<look>_armor.bbmodel                (editable; --from-blockbench bakes your edits)
The helmet's item definition (items/v5/<id>.json, head context -> the 3D helmet) is written by tools/v5_item_models.py
from gear-v5.yml `armour-looks:`. ArcaneSouls 0.117.0 puts the equippable asset on v5 armour from the same section.

Usage: python3 -I tools/v5_armour_looks.py [--out pack] [--bb blockbench/v5_armour] [--from-blockbench] [--preview x.png]
"""
import argparse, base64, io, json, os, sys
from PIL import Image, ImageDraw

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import dread_models as D
B = D.B
C, lames, front_back, body_base = D.C, D.lames, D.front_back, D.body_base

# 0.117.1: the humanoid layer also gets the head (vanilla helmet box, uv 0,0) baked from the `helmet` bone, so a v5
# helmet without icon art (no item model to draw in 3D: the dungeon sets) can wear the flat layer instead.
# Local to this tool: the Dread sets keep bake_reforged_armour.LAYERS as it was.
B.BOX = dict(B.BOX, head=((-4, 24, -4), (4, 32, 4), (0, 0)))
B.LAYERS = dict(B.LAYERS, humanoid=[('head', 'helmet', 1.0)] + [l for l in B.LAYERS['humanoid'] if l[0] != 'head'])

LOOKS = {}
NAMES = {}


def look(key, name, palette):
    def deco(fn):
        LOOKS[key] = fn
        NAMES[key] = name
        D.PALETTES[key] = palette
        D.SETS[key] = fn
        return fn
    return deco


# ── Ironbound (Common, Lv 1: the tutorial set) ── grey iron, brimmed kettle hat with a nasal bar, strapped plates, gold buckle
@look('ironbound', 'Ironbound', {
    'main': ['#2a2c31', '#4b4f57', '#7b8089', '#b6bbc4'],
    'acc': ['#4a3208', '#9a6a12', '#e0a826', '#ffe58a'],
    'det': ['#141519', '#26282e', '#3d4048', '#5c6069']})
def ironbound():
    g = body_base('plate', 'plate', 'leather:det', 'plate', 'plate')
    g += [
        # kettle hat: dome, wide riveted brim, nasal bar; mail coif on the sides and back (the face stays open)
        C('helmet', [-4.4, 28.2, -4.4], [4.4, 32.6, 4.4], 'plate'),
        C('helmet', [-6.2, 27.6, -6.2], [6.2, 28.4, 6.2], 'plate:det', {'up': 'plate'}),
        C('helmet', [-4.5, 28.4, -4.5], [4.5, 29.0, 4.5], 'trim:det'),
        C('helmet', [-0.5, 25.0, -4.9], [0.5, 28.2, -4.5], 'plate:det'),
        C('helmet', [-4.5, 24.0, -4.0], [-4.1, 28.2, 4.2], 'scale:det'), C('helmet', [4.1, 24.0, -4.0], [4.5, 28.2, 4.2], 'scale:det'),
        C('helmet', [-4.5, 24.0, 4.1], [4.5, 28.2, 4.5], 'scale:det'),
        # torso: breastplate, dark gorget, leather belt with a gold buckle
        C('torso', [-4.2, 14.0, -3.5], [4.2, 23.4, -3.0], 'plate'),
        C('torso', [-3.8, 23.2, -3.8], [3.8, 25.1, 3.8], 'plate:det'),
        C('torso', [-5.2, 11.4, -3.5], [5.2, 12.8, 3.5], 'leather:det'),
        C('torso', [-0.8, 11.3, -3.8], [0.8, 12.9, -3.5], 'trim:acc'),
        C('torso', [-0.5, 14.2, -3.7], [0.5, 23.2, -3.4], 'trim:det'),                                   # centre ridge
        # arm: rounded pauldron, dark bracer
        C('right_arm', [2.8, 21.6, -3.4], [9.2, 25.3, 3.4], 'plate'),
        C('right_arm', [3.0, 11.0, -3.3], [9.0, 14.4, 3.3], 'plate:det'),
        # legs: gold buckle on the waist, knee cop; boots: dark toe cap and cuff
        C('hips', [-0.9, 13.6, -3.1], [0.9, 15.2, -2.7], 'trim:acc'),
        C('right_leg', [0.2, 5.4, -2.9], [3.8, 8.0, -2.5], 'plate'),
        C('right_boot', [-1.1, -1.1, -3.6], [5.1, 1.4, -3.0], 'plate:det'),
        C('right_boot', [-1.2, 4.4, -3.4], [5.2, 5.6, 3.4], 'plate:det'),
    ]
    return g


def ironbound_depth():
    return (lames('torso', -4.4, 4.4, 15.6, 3, 1.4, -3.55, 'ribs')
            + [C('right_arm', [2.6, 19.4, -3.7], [9.4, 21.6, 3.7], 'plate'), C('right_arm', [2.6, 17.6, -3.5], [9.2, 19.8, 3.5], 'plate'),
               C('right_leg', [-0.6, 9.8, -2.9], [4.6, 12.6, -2.6], 'plate'),
               C('right_boot', [-1.2, 2.0, -3.5], [5.2, 3.4, -3.1], 'plate')]
            + front_back([C('hips', [-4.6, 12.0, -3.1], [-0.4, 15.4, -2.6], 'plate'), C('hips', [0.4, 12.0, -3.1], [4.6, 15.4, -2.6], 'plate')]))


# ── Dragonbone (Epic, Lv 28) ── pale bone, crimson bands, amber gem; horned skull mask with a red stripe
@look('dragonbone', 'Dragonbone', {
    'main': ['#2a0406', '#6a0a10', '#b0141e', '#e04a4a'],     # crimson cloth (cloth -> main)
    'acc': ['#5a1a02', '#c2500a', '#ff9a1a', '#ffe08a'],
    'det': ['#4a3f30', '#8a7a5e', '#c9b994', '#efe4c6']})    # bone (bone -> det)
def dragonbone():
    g = body_base('bone', 'bone', 'bone', 'bone', 'bone')
    horns = []
    for sx in (-1, 1):   # horns: out from the temples, then up
        horns += [C('helmet', [min(sx * 4.4, sx * 7.6), 29.8, -0.8], [max(sx * 4.4, sx * 7.6), 31.2, 0.8], 'bone',
                    rot=[0, 0, sx * 22.5], origin=[sx * 4.4, 30.5, 0]),
                  C('helmet', [min(sx * 7.0, sx * 8.4), 31.0, -0.6], [max(sx * 7.0, sx * 8.4), 34.6, 0.6], 'bone',
                    rot=[0, 0, -sx * 22.5], origin=[sx * 7.7, 31.0, 0])]
    g += [
        # skull mask: dark sockets with amber pupils, crimson stripe down the brow, teeth along the jaw
        C('helmet', [-4.6, 23.6, -4.6], [4.6, 32.6, 4.6], 'bone'),
        C('helmet', [-3.4, 27.8, -4.9], [-0.9, 29.6, -4.6], 'void'), C('helmet', [0.9, 27.8, -4.9], [3.4, 29.6, -4.6], 'void'),
        C('helmet', [-2.5, 28.3, -5.0], [-1.7, 29.1, -4.9], 'eye'), C('helmet', [1.7, 28.3, -5.0], [2.5, 29.1, -4.9], 'eye'),
        C('helmet', [-0.6, 25.6, -4.9], [0.6, 32.4, -4.6], 'cloth'),
        C('helmet', [-3.2, 23.6, -4.9], [3.2, 25.0, -4.6], 'bone', {'north': 'ribs:det'}),
        *horns,
        # torso: bone plate, crimson V collar, amber heart gem, crimson belt
        C('torso', [-4.2, 13.5, -3.5], [4.2, 23.0, -3.0], 'bone'),
        C('torso', [-4.0, 19.2, -3.8], [-0.2, 24.6, -3.5], 'cloth', rot=[0, 0, -20], origin=[-2.1, 21.9, -3.65]),
        C('torso', [0.2, 19.2, -3.8], [4.0, 24.6, -3.5], 'cloth', rot=[0, 0, 20], origin=[2.1, 21.9, -3.65]),
        C('torso', [-1.1, 17.0, -4.0], [1.1, 19.2, -3.7], 'glow', rot=[0, 0, 45], origin=[0, 18.1, -3.85]),
        C('torso', [-5.2, 11.2, -3.5], [5.2, 12.6, 3.5], 'cloth'),
        # arm: bone pauldron with three claws reaching up
        C('right_arm', [2.8, 21.4, -3.5], [9.4, 25.2, 3.5], 'bone'),
        *[C('right_arm', [4.0 + 1.7 * i, 24.8, -0.5], [5.0 + 1.7 * i, 28.0 - 0.5 * i, 0.5], 'bone', rot=[0, 0, -15 + 7.5 * i],
            origin=[4.5 + 1.7 * i, 24.8, 0]) for i in range(3)],
        C('right_arm', [3.0, 11.0, -3.3], [9.0, 13.8, 3.3], 'cloth'),
        # legs: crimson belt with an amber buckle, crimson knee and shin bands; boots: crimson cuff, dark sole, amber stud
        C('hips', [-4.6, 14.0, -2.8], [4.6, 16.0, 2.8], 'cloth'),
        C('hips', [-0.8, 14.2, -3.1], [0.8, 15.8, -2.8], 'glow'),
        C('right_leg', [-0.6, 6.2, -2.9], [4.6, 7.4, 2.9], 'cloth'),
        C('right_leg', [-0.6, 1.0, -2.9], [4.6, 2.0, -2.6], 'cloth'),
        C('right_boot', [-1.2, 4.0, -3.5], [5.2, 5.6, 3.5], 'cloth'),
        C('right_boot', [-1.1, -1.1, -3.6], [5.1, -0.2, 3.6], 'void'),
        C('right_boot', [1.4, 2.0, -3.7], [2.6, 3.2, -3.4], 'glow'),
    ]
    return g


def dragonbone_depth():
    return ([C('torso', [-4.0 + 0.3 * i, 21.0 - 1.9 * i, -3.6], [4.0 - 0.3 * i, 22.0 - 1.9 * i, -3.1], 'ribs:det') for i in range(4)]
            + [C('right_arm', [2.6, 19.2, -3.8], [9.6, 21.4, 3.8], 'bone'),
               C('right_leg', [-0.6, 8.4, -2.9], [4.6, 12.6, -2.6], 'bone'), C('right_leg', [0.4, 2.6, -3.2], [3.6, 6.0, -2.8], 'bone'),
               C('right_boot', [-1.2, 0.6, -3.6], [5.2, 2.2, -3.2], 'bone')]
            + front_back([C('hips', [-4.6, 11.6, -3.1], [-0.4, 14.2, -2.6], 'bone'), C('hips', [0.4, 11.6, -3.1], [4.6, 14.2, -2.6], 'bone')]))


DEPTH = {'ironbound': ironbound_depth, 'dragonbone': dragonbone_depth}
# ── the other 32 families (kuwusaki 2026-12-06 "okay build them all", after the pilot) ─────────────────────────────────
# Each family = a body type (plate / leather / robe) + a helmet type + options, coloured from its v5 icons
# (MMO/docs/screenshots/gear-v4-icons-2026-11-19/armour). Dungeon sets (mossroot, lanternbearer, rimeguard,
# cinderforged) have no icon art: colours picked from their names / dungeons.

def ramp(h):
    r, g, b = D.hexrgb(h)
    out = []
    for k in (0.3, 0.58, 1.0):
        out.append('#%02x%02x%02x' % tuple(max(0, min(255, int(v * k))) for v in (r, g, b)))
    out.append('#%02x%02x%02x' % tuple(int(v + (255 - v) * 0.38) for v in (r, g, b)))
    return out


def pal(main, det, acc):
    return {'main': ramp(main), 'det': ramp(det), 'acc': ramp(acc)}


def M(x0, x1): return min(x0, x1), max(x0, x1)


def both(make):
    """make(sx) -> cubes for one side (sx = -1 left, +1 right of the head); returns both sides."""
    return make(-1) + make(1)


# ---- helmets (head x -4..4, y 24..32, z -4..4, the face looks to -z) ----
def helm_greathelm(visor='slit', crest=False, horns=False, spikes=False, glow_slit=False):
    g = [C('helmet', [-4.6, 23.6, -4.6], [4.6, 32.8, 4.6], 'plate'),
         C('helmet', [-4.7, 31.2, -4.7], [4.7, 31.9, 4.7], 'trim'),
         C('helmet', [-3.4, 28.2, -4.9], [3.4, 29.0, -4.6], 'glow' if glow_slit else 'void')]
    if visor == 'grill':
        g += [C('helmet', [x, 25.2, -4.9], [x + 0.6, 28.2, -4.6], 'void') for x in (-2.4, -1.0, 0.4, 1.8)]
    else:
        g += [C('helmet', [-0.5, 24.6, -4.9], [0.5, 28.2, -4.6], 'plate:det')]
    if crest:
        g += [C('helmet', [-0.6, 32.6, -4.2], [0.6, 34.8, 4.4], 'cloth:det')]
    if horns:
        g += both(lambda sx: [C('helmet', [*[M(sx * 4.4, sx * 7.2)[0]], 29.6, -0.8], [M(sx * 4.4, sx * 7.2)[1], 31.0, 0.8], 'plate:det',
                                rot=[0, 0, sx * 22.5], origin=[sx * 4.4, 30.3, 0]),
                              C('helmet', [M(sx * 6.6, sx * 8.0)[0], 30.8, -0.6], [M(sx * 6.6, sx * 8.0)[1], 34.0, 0.6], 'plate:det',
                                rot=[0, 0, -sx * 22.5], origin=[sx * 7.3, 30.8, 0])])
    if spikes:
        g += [C('helmet', [-0.6 + x, 32.6, -0.6], [0.6 + x, 34.6, 0.6], 'glow' if glow_slit else 'plate:det') for x in (-2.6, 0, 2.6)]
    return g


def helm_hood(ears=False, tip=False, leaves=False, gem=False, eyes=True):
    g = [C('helmet', [-5.0, 23.6, -4.4], [5.0, 33.2, 5.0], 'cloth', {'north': 'void'}),
         C('helmet', [-5.0, 31.4, -5.2], [5.0, 33.2, -4.4], 'cloth', {'down': 'cloth:det'}),
         C('helmet', [-5.0, 23.6, -5.2], [-3.8, 31.4, -4.4], 'cloth'), C('helmet', [3.8, 23.6, -5.2], [5.0, 31.4, -4.4], 'cloth'),
         C('helmet', [-5.1, 31.8, -5.3], [5.1, 32.4, -5.2], 'trim')]
    if eyes:
        g += [C('helmet', [-2.6, 28.0, -4.5], [-1.2, 28.8, -4.4], 'eye'), C('helmet', [1.2, 28.0, -4.5], [2.6, 28.8, -4.4], 'eye')]
    if tip:
        g += [C('helmet', [-1.4, 33.0, 1.0], [1.4, 35.6, 5.4], 'cloth', rot=[-22.5, 0, 0], origin=[0, 33.2, 3])]
    if ears:
        g += both(lambda sx: [C('helmet', [M(sx * 2.0, sx * 4.6)[0], 32.8, -1.6], [M(sx * 2.0, sx * 4.6)[1], 35.4, 0.4], 'cloth', {'north': 'cloth:det'})])
    if leaves:
        g += [C('helmet', [-4.2, 33.0, -2.0], [-1.6, 34.0, 1.6], 'moss', rot=[0, 0, 22.5], origin=[-2.9, 33.5, 0]),
              C('helmet', [1.2, 33.0, -0.4], [4.4, 34.2, 2.6], 'moss', rot=[0, 0, -22.5], origin=[2.8, 33.6, 1]),
              C('helmet', [4.8, 27.0, -2.0], [5.6, 30.0, 1.0], 'moss')]
    if gem:
        g += [C('helmet', [-0.8, 31.5, -5.6], [0.8, 33.1, -5.3], 'glow', rot=[0, 0, 45], origin=[0, 32.3, -5.45])]
    return g


def helm_crown(style='spikes', gem=True, halo=False):
    g = [C('helmet', [-4.5, 31.0, -4.5], [4.5, 32.6, 4.5], 'trim')]
    if style in ('spikes', 'flames'):
        mat = 'glow' if style == 'flames' else 'trim'
        hs = [3.2, 2.4, 3.6, 2.4, 3.2] if style == 'flames' else [1.8, 2.4, 3.0, 2.4, 1.8]
        for i, x in enumerate((-4.0, -2.2, -0.6, 1.0, 2.8)):
            g += [C('helmet', [x, 32.4, -4.7], [x + 1.2, 32.4 + hs[i], -4.2], mat),
                  C('helmet', [x, 32.4, 4.2], [x + 1.2, 32.4 + hs[i] * 0.8, 4.7], mat)]
        g += both(lambda sx: [C('helmet', [M(sx * 4.2, sx * 4.7)[0], 32.4, -1.0], [M(sx * 4.2, sx * 4.7)[1], 34.6, 1.0], mat)])
    elif style == 'trident':
        g += [C('helmet', [x - 0.4, 32.4, -4.7], [x + 0.4, 32.4 + h, -4.2], 'glow') for x, h in ((-2.6, 3.0), (0, 4.4), (2.6, 3.0))]
    if gem:
        g += [C('helmet', [-0.8, 31.2, -4.9], [0.8, 32.4, -4.6], 'glow')]
    if halo or style == 'halo':
        g += [C('helmet', [-3.6, 35.2, -3.6], [3.6, 35.8, -2.8], 'glow'), C('helmet', [-3.6, 35.2, 2.8], [3.6, 35.8, 3.6], 'glow'),
              C('helmet', [-3.6, 35.2, -2.8], [-2.8, 35.8, 2.8], 'glow'), C('helmet', [2.8, 35.2, -2.8], [3.6, 35.8, 2.8], 'glow')]
    return g


def helm_mask(style):
    base = {'dread': 'plate', 'raven': 'leather', 'titan': 'plate', 'heaven': 'plate', 'sack': 'cloth', 'veil': 'cloth',
            'dragon': 'scale', 'eternity': 'plate', 'dawn': 'plate'}[style]
    g = [C('helmet', [-4.6, 23.6, -4.6], [4.6, 32.6, 4.6], base)]
    eyes = [C('helmet', [-3.2, 27.8, -4.9], [-1.0, 29.2, -4.6], 'void'), C('helmet', [1.0, 27.8, -4.9], [3.2, 29.2, -4.6], 'void')]
    pupils = [C('helmet', [-2.4, 28.2, -5.0], [-1.6, 28.9, -4.9], 'eye'), C('helmet', [1.6, 28.2, -5.0], [2.4, 28.9, -4.9], 'eye')]
    if style == 'dread':
        g += eyes + pupils + both(lambda sx: [C('helmet', [M(sx * 4.4, sx * 6.4)[0], 30.4, -2.0], [M(sx * 4.4, sx * 6.4)[1], 31.6, -0.6], 'bone',
                                                rot=[0, 0, sx * 30], origin=[sx * 4.4, 31, -1.3])])
    elif style == 'raven':
        g += pupils + [C('helmet', [-0.9, 24.6, -7.4], [0.9, 28.2, -4.6], 'bone', rot=[-22.5, 0, 0], origin=[0, 28.2, -4.6]),
                       C('helmet', [-4.7, 31.6, -4.7], [4.7, 33.6, 2.0], 'scale')]
    elif style in ('titan', 'heaven', 'dawn', 'eternity'):
        g += [C('helmet', [-3.2, 28.0, -4.9], [-0.9, 28.8, -4.6], 'void'), C('helmet', [0.9, 28.0, -4.9], [3.2, 28.8, -4.6], 'void'),
              C('helmet', [-0.5, 24.8, -4.9], [0.5, 31.8, -4.6], 'trim')]
        if style == 'titan':
            g += [C('helmet', [-0.9, 30.0, -5.2], [0.9, 31.6, -4.9], 'glow')]
        if style in ('dawn', 'eternity'):
            g += helm_crown('halo', gem=False)[1:] if False else [c for c in helm_crown('halo', gem=False) if c['from'][1] > 34]
    elif style == 'sack':
        g += [C('helmet', [-3.2, 27.6, -4.8], [-1.2, 29.4, -4.6], 'void'), C('helmet', [1.2, 27.6, -4.8], [3.2, 29.4, -4.6], 'void'),
              C('helmet', [-2.6, 25.4, -4.8], [2.6, 26.0, -4.6], 'trim:det'),
              *[C('helmet', [x, 25.0, -4.9], [x + 0.3, 26.4, -4.75], 'trim:det') for x in (-2.0, -0.8, 0.4, 1.6)],
              C('helmet', [-0.4, 32.4, -0.4], [0.4, 33.6, 0.4], 'trim:det')]
    elif style == 'veil':
        g[0]['faces'] = {'north': 'void'}
        g += [C('helmet', [-4.8, 23.4, -5.0], [4.8, 27.6, -4.6], 'cloth:acc'), C('helmet', [-4.8, 31.2, -5.0], [4.8, 32.8, -4.6], 'cloth'),
              C('helmet', [-2.6, 28.2, -4.7], [-1.2, 29.0, -4.6], 'eye'), C('helmet', [1.2, 28.2, -4.7], [2.6, 29.0, -4.6], 'eye')]
    elif style == 'dragon':
        g += [C('helmet', [-3.0, 24.0, -6.6], [3.0, 28.0, -4.6], 'scale', {'up': 'plate'}),
              C('helmet', [-3.4, 28.2, -5.2], [-0.6, 29.0, -4.6], 'eye'), C('helmet', [0.6, 28.2, -5.2], [3.4, 29.0, -4.6], 'eye'),
              C('helmet', [-2.6, 23.6, -6.8], [2.6, 24.4, -6.4], 'bone')]
        g += both(lambda sx: [C('helmet', [M(sx * 4.4, sx * 6.2)[0], 30.0, 0.0], [M(sx * 4.4, sx * 6.2)[1], 31.6, 6.0], 'bone',
                                rot=[22.5, 0, 0], origin=[sx * 4.6, 30.8, 1])])
    return g


def helm_hat(style='wide', feather=True):
    w = 6.6 if style == 'wide' else 5.4
    g = [C('helmet', [-w, 28.6, -w], [w, 29.4, w], 'leather', {'up': 'leather'}),
         C('helmet', [-4.2, 29.2, -4.2], [4.2, 33.0 if style == 'wide' else 32.4, 4.2], 'leather'),
         C('helmet', [-4.3, 29.4, -4.3], [4.3, 30.2, 4.3], 'trim')]
    if style == 'round':
        g += [C('helmet', [-2.4, 32.2, -2.4], [2.4, 33.4, 2.4], 'leather'),
              C('helmet', [-3.4, 29.4, -4.6], [-0.6, 30.8, -4.3], 'glow'), C('helmet', [0.6, 29.4, -4.6], [3.4, 30.8, -4.3], 'glow')]   # goggles
    if feather:
        g += [C('helmet', [3.8, 29.6, -0.6], [4.6, 35.0, 1.6], 'moss', rot=[0, 0, -22.5], origin=[4.2, 29.6, 0.5])]
    return g


def helm_coif():
    return [C('helmet', [-4.5, 30.4, -4.5], [4.5, 32.6, 4.5], 'scale'),
            C('helmet', [-4.5, 24.0, -4.0], [-4.1, 30.4, 4.5], 'scale'), C('helmet', [4.1, 24.0, -4.0], [4.5, 30.4, 4.5], 'scale'),
            C('helmet', [-4.5, 24.0, 4.1], [4.5, 30.4, 4.5], 'scale'),
            C('helmet', [-4.6, 29.8, -4.7], [4.6, 30.6, -4.4], 'trim'),
            C('helmet', [-0.7, 30.6, -4.9], [0.7, 31.8, -4.6], 'glow')]


def helm_wrap():
    return [C('helmet', [-4.4, 24.0, -4.4], [4.4, 32.4, 4.4], 'cloth'),
            C('helmet', [-3.4, 28.0, -4.6], [3.4, 29.0, -4.4], 'void'),
            *[C('helmet', [-4.5, y, -4.5], [4.5, y + 0.6, 4.5], 'cloth:det') for y in (25.6, 30.2, 31.6)]]


HELMS = {'greathelm': helm_greathelm, 'hood': helm_hood, 'crown': helm_crown, 'mask': helm_mask, 'hat': helm_hat,
         'coif': helm_coif, 'wrap': helm_wrap}


# ---- bodies ----
def body_plate(o):
    g = body_base('plate', 'plate', 'plate:det', 'plate', 'plate')
    g += [C('torso', [-4.2, 14.0, -3.5], [4.2, 23.4, -3.0], 'plate'),
          C('torso', [-3.8, 23.2, -3.8], [3.8, 25.1, 3.8], 'trim'),
          C('torso', [-5.2, 11.4, -3.5], [5.2, 12.8, 3.5], 'plate:det'),
          C('torso', [-0.5, 14.2, -3.7], [0.5, 23.2, -3.4], 'trim'),
          C('right_arm', [2.8, 21.4, -3.6], [9.6, 25.6, 3.6], 'plate'), C('right_arm', [2.8, 21.0, -3.7], [9.6, 21.6, 3.7], 'trim'),
          C('right_arm', [3.0, 11.0, -3.3], [9.0, 14.4, 3.3], 'plate:det'),
          C('right_leg', [0.2, 5.4, -2.9], [3.8, 8.0, -2.5], 'trim'),
          C('right_boot', [-1.1, -1.1, -3.6], [5.1, 1.4, -3.0], 'plate:det'), C('right_boot', [-1.2, 4.4, -3.4], [5.2, 5.6, 3.4], 'trim')]
    if o.get('gem', True):
        g += [C('torso', [-1.1, 17.4, -4.0], [1.1, 19.6, -3.7], 'glow', rot=[0, 0, 45], origin=[0, 18.5, -3.85])]
    if o.get('belt_glow'):
        g += [C('torso', [-5.2, 11.2, -3.6], [5.2, 11.8, 3.6], 'glow')]
    if o.get('spikes'):
        g += [C('right_arm', [4.0 + 1.8 * i, 25.4, -0.5], [5.0 + 1.8 * i, 27.8 - 0.4 * i, 0.5], 'plate:det', rot=[0, 0, -15 + 7.5 * i],
                origin=[4.5 + 1.8 * i, 25.4, 0]) for i in range(3)]
    if o.get('wings'):
        g += [C('right_arm', [7.6, 23.0, 1.0], [8.6, 28.6, 3.6], 'trim', rot=[0, 0, -22.5], origin=[8, 23, 2]),
              C('right_arm', [8.4, 24.0, 2.0], [9.4, 30.0, 4.0], 'trim', rot=[0, 0, -30], origin=[8.8, 24, 3])]
    if o.get('cape'):
        g += [C('torso', [-4.6, 11.0, 3.2], [4.6, 24.6, 3.6], 'cloth:det', {'south': 'cloth:det'})]
    return g


def body_leather(o):
    g = body_base('leather', 'leather', 'leather', 'leather', 'leather:det', boot_top=5.0)
    g += [C('torso', [-4.0, 13.0, -3.5], [4.0, 23.0, -3.0], 'leather'),
          C('torso', [-5.2, 11.4, -3.5], [5.2, 12.8, 3.5], 'leather:det'),
          C('torso', [-0.8, 11.3, -3.8], [0.8, 12.9, -3.5], 'trim:acc'),
          C('torso', [-4.6, 16.0, -3.8], [4.6, 17.0, -3.5], 'leather:det', rot=[0, 0, 32], origin=[0, 16.5, -3.65]),
          C('right_arm', [2.8, 21.4, -3.4], [9.2, 25.2, 3.4], 'leather', {'up': 'leather:det'}),
          C('right_arm', [3.0, 11.0, -3.3], [9.0, 13.6, 3.3], 'leather:det'),
          C('right_leg', [-0.6, 6.0, -2.9], [4.6, 7.0, 2.9], 'leather:det'),
          C('right_boot', [-1.2, 3.6, -3.5], [5.2, 5.0, 3.5], 'leather:det')]
    if o.get('fur'):
        g += [C('torso', [-5.4, 22.4, -3.9], [5.4, 25.4, 3.9], 'cloth:det'), C('right_arm', [2.6, 23.8, -3.7], [9.4, 25.6, 3.7], 'cloth:det')]
    if o.get('feathers'):
        g += [C('right_arm', [2.6, 19.0 + 1.6 * i, -3.7], [9.6, 20.4 + 1.6 * i, 3.7], 'scale') for i in range(3)]
    if o.get('pouches'):
        g += [C('torso', [-4.4, 10.6, -3.9], [-2.4, 12.8, -3.5], 'leather:det'), C('torso', [2.4, 10.6, -3.9], [4.4, 12.8, -3.5], 'leather:det')]
    if o.get('leaves'):
        g += [C('right_arm', [2.6, 24.6, -2.0], [6.0, 25.8, 1.6], 'moss', rot=[0, 0, 15], origin=[4, 25, 0]),
              C('torso', [-5.4, 23.4, -3.9], [-1.0, 24.6, 3.9], 'moss')]
    if o.get('glow'):
        g += [C('torso', [-0.6, 13.4, -3.8], [0.6, 22.6, -3.5], 'glow')]
    return g


def body_robe(o):
    g = body_base('cloth', 'cloth', 'cloth', 'cloth', 'leather:det', boot_top=4.0, hip_top=16)
    g += [C('torso', [-2.6, 11.0, -3.9], [2.6, 23.0, -3.4], 'cloth:det'),
          C('torso', [-2.7, 11.0, -4.0], [-2.2, 23.0, -3.5], 'trim'), C('torso', [2.2, 11.0, -4.0], [2.7, 23.0, -3.5], 'trim'),
          C('torso', [-5.4, 21.0, -3.8], [5.4, 25.4, 3.8], 'cloth'),
          C('torso', [-5.2, 12.6, -3.6], [5.2, 13.6, 3.6], 'trim'),
          C('right_arm', [2.6, 17.0, -3.7], [9.4, 18.6, 3.7], 'cloth'), C('right_arm', [2.8, 11.0, -3.5], [9.2, 14.0, 3.5], 'cloth'),
          C('right_arm', [2.8, 11.0, -3.6], [9.2, 11.8, 3.6], 'glow' if o.get('glow', True) else 'trim'),
          C('right_leg', [-0.6, -0.6, -2.7], [4.6, 0.6, 2.7], 'glow' if o.get('glow', True) else 'trim'),
          C('right_leg', [1.6, 2.0, -2.8], [2.4, 11.0, -2.5], 'trim'),
          C('right_boot', [-1.1, -1.1, -3.5], [5.1, 1.0, -3.0], 'leather:det')]
    if o.get('gem', True):
        g += [C('torso', [-1.1, 17.6, -4.2], [1.1, 19.8, -3.9], 'glow', rot=[0, 0, 45], origin=[0, 18.7, -4.05])]
    if o.get('tatters'):
        g += [C('torso', [x, 9.6, -3.6], [x + 1.4, 11.4, -3.2], 'cloth') for x in (-4.6, -2.2, 0.6, 3.0)]
    if o.get('lantern'):
        g += [C('torso', [3.6, 9.4, -4.4], [5.2, 11.6, -3.4], 'glow'), C('torso', [3.8, 11.4, -4.2], [5.0, 12.0, -3.6], 'trim')]
    if o.get('leaves'):
        g += [C('torso', [-5.4, 24.6, -3.9], [5.4, 25.6, 3.9], 'moss'), C('right_arm', [2.6, 24.6, -2.0], [6.0, 25.8, 1.6], 'moss')]
    return g


BODIES = {'plate': body_plate, 'leather': body_leather, 'robe': body_robe}


def depth_plate():
    return (lames('torso', -4.4, 4.4, 15.6, 3, 1.4, -3.55, 'ribs')
            + [C('right_arm', [2.6, 19.4, -3.7], [9.4, 21.6, 3.7], 'plate'), C('right_arm', [2.6, 17.6, -3.5], [9.2, 19.8, 3.5], 'plate'),
               C('right_leg', [-0.6, 9.8, -2.9], [4.6, 12.6, -2.6], 'plate'), C('right_leg', [-0.6, 0.8, -2.9], [4.6, 4.4, -2.6], 'plate'),
               C('right_boot', [-1.2, 2.0, -3.5], [5.2, 3.4, -3.1], 'plate')]
            + front_back([C('hips', [-4.6, 12.0, -3.1], [-0.4, 15.4, -2.6], 'plate'), C('hips', [0.4, 12.0, -3.1], [4.6, 15.4, -2.6], 'plate')]))


def depth_leather():
    return ([C('torso', [-5.1, 13.4, -3.6], [1.0, 22.6, -3.2], 'leather', rot=[0, 0, 6], origin=[-2, 18, -3.4]),
             C('right_arm', [2.8, 15.8, -3.6], [9.2, 17.2, 3.6], 'leather:det'), C('right_arm', [3.0, 20.6, -3.5], [9.0, 22.8, 3.5], 'leather'),
             C('right_leg', [0.0, 9.8, -3.0], [4.2, 11.6, -2.6], 'leather:det'), C('right_leg', [0.4, 2.0, -3.0], [3.6, 5.4, -2.6], 'leather'),
             C('right_boot', [-1.2, 0.6, -3.6], [5.2, 2.4, 3.6], 'leather:det')]
            + front_back([C('hips', [-4.0, 11.5, -3.0], [-1.4, 15.6, -2.6], 'leather'), C('hips', [1.4, 11.5, -3.0], [4.0, 15.6, -2.6], 'leather')]))


def depth_robe():
    return ([C('right_arm', [2.6, 14.2, -3.9], [9.4, 16.0, 3.9], 'cloth'),
             C('right_leg', [-0.6, 5.0, -2.9], [4.6, 12.6, -2.6], 'cloth'), C('right_leg', [-0.6, 0.8, -3.1], [4.6, 5.4, -2.7], 'cloth'),
             C('right_boot', [-1.2, 1.0, -3.6], [5.2, 2.6, 3.6], 'leather:det')]
            + front_back([C('hips', [-2.4, 11.5, -3.2], [2.4, 16.0, -2.6], 'cloth:det')]))


BODY_DEPTH = {'plate': depth_plate, 'leather': depth_leather, 'robe': depth_robe}

# family: (name, body, body options, helmet type, helmet options, (main, det, acc))
FAMILIES = {
    'scout':             ("Scout's", 'leather', {}, 'wrap', {}, ('#b89a6a', '#5a4630', '#e0c890')),
    'padded':            ('Padded', 'leather', {'pouches': True}, 'wrap', {}, ('#7a5634', '#3e2a1a', '#c89a3a')),
    'hedgeweave':        ('Hedgeweave', 'leather', {'leaves': True}, 'hood', {'leaves': True, 'eyes': False}, ('#4f8a3a', '#2f5a2a', '#9ad25a')),
    'steel':             ('Steel', 'plate', {}, 'greathelm', {'visor': 'grill'}, ('#9aa8b8', '#4a5462', '#6ab8ff')),
    'wolfhide':          ('Wolfhide', 'leather', {'fur': True}, 'hood', {'ears': True}, ('#8a8580', '#5a4a3a', '#e8d8b8')),
    'ember':             ('Ember', 'plate', {'belt_glow': True}, 'crown', {'style': 'flames'}, ('#a81c1c', '#d89a28', '#ff8a1a')),
    'dread':             ('Dread', 'plate', {'spikes': True}, 'mask', {'style': 'dread'}, ('#2c2a30', '#b8a888', '#d01818')),
    'storm':             ('Storm', 'robe', {}, 'hood', {'gem': True}, ('#2a5ab8', '#d8a838', '#7ad8ff')),
    'raven':             ('Raven', 'leather', {'feathers': True}, 'mask', {'style': 'raven'}, ('#3a2850', '#1e1628', '#d8c8a0')),
    'ashen':             ('Ashen', 'plate', {'spikes': True, 'belt_glow': True}, 'crown', {'style': 'spikes'}, ('#7a7470', '#3a3634', '#ff7a1a')),
    'voidwatcher':       ('Voidwatcher', 'robe', {}, 'hood', {'tip': True}, ('#4a2a8a', '#22163e', '#c070ff')),
    'titan':             ("Titan's", 'plate', {'spikes': True}, 'mask', {'style': 'titan'}, ('#d8a828', '#8a5a18', '#e02828')),
    'sovereign':         ('Sovereign', 'plate', {'cape': True}, 'crown', {'style': 'spikes'}, ('#b01c28', '#e0b030', '#ffd860')),
    'heaven':            ("Heaven's", 'plate', {'wings': True}, 'mask', {'style': 'heaven'}, ('#e8e8f0', '#9aa0b8', '#f0c040')),
    'last_crown':        ('The Last Crown', 'plate', {'wings': True, 'cape': True}, 'crown', {'style': 'spikes'}, ('#e0a828', '#a01828', '#ffe070')),
    'eternity':          ('Eternity', 'plate', {'wings': True}, 'mask', {'style': 'eternity'}, ('#d8e0ea', '#e0b030', '#60e0ff')),
    'pathfinder_s_garb': ("Pathfinder's Garb", 'leather', {'pouches': True}, 'hat', {'style': 'wide'}, ('#6a4a2a', '#3a7a2a', '#8ad84a')),
    'iron_legion':       ('Iron Legion', 'plate', {'cape': True}, 'greathelm', {'crest': True}, ('#8a94a2', '#b01c1c', '#e0b030')),
    'windstalker':       ('Windstalker', 'leather', {'glow': True}, 'hood', {'tip': True}, ('#2a9a4a', '#1a5a2a', '#9affc0')),
    'arcane_apparition': ('Arcane Apparition', 'robe', {}, 'crown', {'style': 'trident'}, ('#b8a8e8', '#5a3a9a', '#e0d0ff')),
    'tinker_s_rags':     ("Tinker's Rags", 'leather', {'pouches': True}, 'hat', {'style': 'round', 'feather': False}, ('#a8783a', '#5a3a1a', '#40c0b0')),
    'dawn_s_vigil':      ("Dawn's Vigil", 'plate', {}, 'mask', {'style': 'dawn'}, ('#efe8d8', '#e0b030', '#fff0a0')),
    'gravewalker':       ('Gravewalker', 'robe', {'tatters': True, 'gem': False}, 'mask', {'style': 'sack'}, ('#a89878', '#4a4a3a', '#7aff6a')),
    'stormbinder_pact':  ('Stormbinder Pact', 'robe', {}, 'coif', {}, ('#6aa0d8', '#2a4a7a', '#e0b030')),
    'emberwyrm_regalia': ('Emberwyrm Regalia', 'plate', {'spikes': True, 'belt_glow': True}, 'mask', {'style': 'dragon'}, ('#c02818', '#5a0e0a', '#ff9a1a')),
    'nightveil':         ('Nightveil', 'leather', {'glow': True}, 'mask', {'style': 'veil'}, ('#3a3a8a', '#1a1a3a', '#b070ff')),
    'celestial_ward':    ('Celestial Ward', 'plate', {'wings': True}, 'crown', {'style': 'spikes', 'halo': True}, ('#e0e8f4', '#8a9ab8', '#ffd040')),
    'aetherborn_vestments': ('Aetherborn Vestments', 'robe', {}, 'hood', {'gem': True}, ('#4a8ad8', '#1a3a6a', '#8ae8ff')),
    'mossroot':          ('Mossroot', 'leather', {'leaves': True}, 'hood', {'leaves': True}, ('#5a7a3a', '#4a3a22', '#a0d060')),
    'lanternbearer':     ('Lanternbearer', 'robe', {'lantern': True, 'gem': False}, 'hood', {}, ('#3a3440', '#8a6a3a', '#ffc040')),
    'rimeguard':         ('Rimeguard', 'plate', {}, 'greathelm', {'spikes': True, 'glow_slit': True}, ('#a8c8e0', '#2a4a6a', '#c0f0ff')),
    'cinderforged':      ('Cinderforged', 'plate', {'belt_glow': True}, 'greathelm', {'horns': True, 'glow_slit': True}, ('#3a3634', '#a85a2a', '#ff6a1a')),
}


def _register(key, name, body, bo, helm, ho, cols):
    def build():
        return BODIES[body](bo) + HELMS[helm](**ho)
    look(key, name, pal(*cols))(build)
    DEPTH[key] = BODY_DEPTH[body]



for _k, _v in FAMILIES.items():
    _register(_k, *_v)

_dread_depth = D.depth_layers
D.depth_layers = lambda s: DEPTH[s]() if s in DEPTH else _dread_depth(s)


def preview(bbdir, A, out):
    skin = (196, 160, 130, 255)
    tiles = []
    for s in LOOKS:
        bones = B.load(os.path.join(bbdir, f'{s}_armor.bbmodel'))
        lay = {l: Image.open(os.path.join(A, 'textures', 'entity', 'equipment', l, f'v5_{s}.png')).convert('RGBA') for l in B.LAYERS}
        head = B.Elem({'from': [-4, 24, -4], 'to': [4, 32, 4], 'faces': {}}, [], [])
        head.sample = lambda f, q: skin
        els = [head] + list(bones.get('helmet', []))
        for bx, mir in (('body', False), ('arm', False), ('arm', True), ('leg', False), ('leg', True)):
            els.append(B.BoxUV(bx, 0, None, mir, skin))
        for bx, mir in (('body', False), ('leg', False), ('leg', True)):
            els.append(B.BoxUV(bx, 0.5, lay['humanoid_leggings'], mir))
        for bx, mir in (('body', False), ('arm', False), ('arm', True), ('leg', False), ('leg', True)):
            els.append(B.BoxUV(bx, 1.0, lay['humanoid'], mir))
        tiles.append([B.render(els, yaw, 8, 320, [0, 19, 0], 36) for yaw in (-25, 155)])
    tw, th = 640, tiles[0][0].height + 26
    sheet = Image.new('RGBA', (len(tiles) * tw, th), (40, 40, 48, 255))
    dr = ImageDraw.Draw(sheet)
    for i, (s, pair) in enumerate(zip(LOOKS, tiles)):
        sheet.alpha_composite(pair[0], (i * tw, 24)); sheet.alpha_composite(pair[1], (i * tw + 320, 24))
        dr.text((i * tw + 8, 6), NAMES[s], fill=(236, 232, 240, 255))
    sheet.save(out)


def main():
    here = os.path.dirname(os.path.abspath(__file__))
    ap = argparse.ArgumentParser()
    ap.add_argument('--out', default=os.path.join(here, '..', 'pack'))
    ap.add_argument('--bb', default=os.path.join(here, '..', 'blockbench', 'v5_armour'))
    ap.add_argument('--from-blockbench', action='store_true')
    ap.add_argument('--preview')
    a = ap.parse_args()
    A = os.path.join(a.out, 'assets', 'runeblock')
    os.makedirs(a.bb, exist_ok=True)
    for s in LOOKS:
        bbp = os.path.join(a.bb, f'{s}_armor.bbmodel')
        if a.from_blockbench:
            bb = json.load(open(bbp))
        else:
            bb = D.build_bbmodel(s)
            bb['name'] = bb['meta']['model_identifier'] = bb['textures'][0]['name'] = f'v5_{s}_armor'
            with open(bbp, 'w') as f: json.dump(bb, f)
        key = f'v5_{s}'
        bones = B.load(bbp)
        for layer in B.LAYERS:
            p = os.path.join(A, 'textures', 'entity', 'equipment', layer, f'{key}.png')
            os.makedirs(os.path.dirname(p), exist_ok=True)
            D.bake_layer(bones, layer).save(p)
        B.write_json(os.path.join(A, 'equipment', f'{key}.json'), {'layers': {
            'humanoid': [{'texture': f'runeblock:{key}'}], 'humanoid_leggings': [{'texture': f'runeblock:{key}'}]}})
        d = os.path.join(A, 'textures', 'item', 'v5look'); os.makedirs(d, exist_ok=True)
        t = bb['textures'][0]
        Image.open(io.BytesIO(base64.b64decode(t['source'].split(',', 1)[1]))).save(os.path.join(d, f'{s}_helmet.png'))
        hm = D.helmet_item_model(bb, s)
        tex = f'runeblock:item/v5look/{s}_helmet'
        hm['textures'] = {'0': tex, 'particle': tex}
        B.write_json(os.path.join(A, 'models', 'item', 'v5look', f'{s}_helmet.json'), hm)
        print(s, len(bb['elements']), 'cubes ok')
    if a.preview:
        preview(a.bb, A, a.preview); print('preview', a.preview)


if __name__ == '__main__':
    main()
