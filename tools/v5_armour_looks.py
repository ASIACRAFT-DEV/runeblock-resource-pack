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
