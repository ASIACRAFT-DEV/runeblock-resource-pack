#!/usr/bin/env python3
"""Drawn skill art (2026-12-27): rune circles, light waves, sword arcs, impact stars, light pillars, one colour per class.
classes.yml shows them with `fx: object, model: runeblock:fx/<shape>_<class>` (path hover = stands and grows; line = flies).
Grey textures + a constant tint per class, plus an untinted white core. Front = NORTH, centre (8,8,8), 16 px = 1 block, like skill_objects.py.
Usage: python3 -I tools/skill_fx_art.py [<assets/runeblock dir>]"""
import json, math, os, sys
import numpy as np
from PIL import Image
RB = sys.argv[1] if len(sys.argv) > 1 else os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'pack', 'assets', 'runeblock')
TINT = dict(warrior='#FF5A3C', guardian='#FFC83D', samurai='#FF4A5E', berserker='#E0203F', archer='#8BE05A', marksman='#7FB8F0', ranger='#62B84A', falconer='#E09A55',
            mage='#5C8CFF', arcanist='#9E6CFF', summoner='#FFD23F', priest='#FFE27A', hierophant='#FFE27A', soulbinder='#7FFFD4', rogue='#A85CF0', assassin='#8A4AC8', reaver='#E01E4A', swashbuckler='#2FE0CC')
MOTIF = dict(warrior='blade', guardian='shield', archer='aim', mage='star', priest='sun', rogue='claw')
PARENT = dict(samurai='blade', berserker='blade', marksman='aim', ranger='aim', falconer='aim', arcanist='star', summoner='star', hierophant='sun', soulbinder='sun', assassin='claw', reaver='claw', swashbuckler='claw')
N, SS, FR = 128, 4, 12
M = N * SS; y, x = np.mgrid[0:M, 0:M]; X = (x + .5) / M * 2 - 1; Y = (y + .5) / M * 2 - 1; R = np.hypot(X, Y)
def down(a): return np.clip(a, 0, 1).reshape(N, SS, N, SS).mean((1, 3))
def ring(r, w, soft=.006): return np.clip((w - np.abs(R - r)) / soft + .5, 0, 1)
def glow(r, w): return np.exp(-((R - r) / w) ** 2)
def seg(p, q, w, soft=.006):
    dx, dy = q[0] - p[0], q[1] - p[1]; t = np.clip(((X - p[0]) * dx + (Y - p[1]) * dy) / (dx * dx + dy * dy), 0, 1)
    return np.clip((w - np.hypot(X - p[0] - t * dx, Y - p[1] - t * dy)) / soft + .5, 0, 1)
def pt(r, a): return r * math.cos(a), r * math.sin(a)
def circle(motif, f):
    """6-fold symmetric, so 60 degrees of turn over the frames loops cleanly; the inner motif turns the other way."""
    a0 = math.radians(60) * f / FR; T = math.tau; A = np.arctan2(Y, X)
    m = np.maximum.reduce([ring(.95, .014), ring(.90, .006), ring(.70, .008), ring(.40, .008)])
    ticks = ring(.80, .055) * (np.abs(((A - a0) / (T / 36)) % 1 - .5) < .10); runes = ring(.80, .035) * (np.sin((A - a0) * 24) * np.sin((A - a0) * 6 + 1) > .35)
    m = np.maximum.reduce([m, ticks * .9, runes * .8]); b = -a0
    for k in range(6):
        a = b + T * k / 6; P = lambda r, d=0: pt(r, a + d)
        if motif == 'star': m = np.maximum(m, seg(P(.70), P(.70, T / 3), .009))
        elif motif == 'blade': m = np.maximum.reduce([m, seg(P(.42), P(.88), .016), seg(P(.52, -.12), P(.52, .12), .012), seg(P(.88), P(.74, .06), .009), seg(P(.88), P(.74, -.06), .009)])
        elif motif == 'shield': m = np.maximum.reduce([m, seg(P(.70), P(.70, T / 6), .012), seg(P(.55), P(.55, T / 6), .009), seg(P(.40), P(.70), .009)])
        elif motif == 'aim': m = np.maximum.reduce([m, seg(P(.16), P(.66), .008), seg(P(.66), P(.56, .12), .012), seg(P(.66), P(.56, -.12), .012)])
        elif motif == 'sun': m = np.maximum.reduce([m, seg(P(.40, .20), P(.68), .010), seg(P(.40, -.20), P(.68), .010), seg(P(.12), P(.34), .010)])
        elif motif == 'claw': m = np.maximum.reduce([m, seg(P(.68), P(.44, .42), .013), seg(P(.44, .42), P(.20, .55), .009), seg(P(.60, .1), P(.42, .30), .008)])
    haze = .20 * glow(.92, .07) + .16 * glow(.55, .22) + .10 * (R < .95)
    return down(np.maximum(m * .95, haze * (R < 1))), down(m * glow(.93, .05) * .75)
def wave():
    a = np.where(R < .93, np.clip((R - .45) / .48, 0, 1) ** 3 * .55, 0); a = np.maximum(a, ring(.93, .03, .03)); n = .75 + .25 * np.sin(np.arctan2(Y, X) * 23 + np.sin(np.arctan2(Y, X) * 7) * 3)
    return down(a * np.where(R < .9, n, 1)), down(ring(.945, .010, .015))
def crescent():
    """Arc bulging toward the front (north = top of the up face)."""
    d2 = np.hypot(X, (Y - .34) / .92); d1 = np.hypot(X, Y + .12 - .02) ; outer = d1 < .86; inner = np.hypot(X, Y - .30) < .90
    m = outer & ~inner; edge = np.clip((.86 - d1) / .16, 0, 1); a = m * np.clip(1.05 - edge * .75, 0, 1) * np.clip((1 - np.abs(X) / .86) * 3.2, 0, 1)
    return down(a), down(m * np.exp(-((.83 - d1) / .035) ** 2) * np.clip((1 - np.abs(X) / .8) * 3, 0, 1))
def star():
    A = np.arctan2(Y, X); a = np.zeros_like(R)
    for k, L in enumerate((.98, .55, .80, .5, .92, .6, .72, .5)):
        for s in (0, math.pi):
            d = np.abs((A - (math.pi * k / 8 + .13) - s + math.pi) % math.tau - math.pi) * R; a = np.maximum(a, np.clip((.045 * (1 - R / L) - d) / .02 + .3, 0, 1) * (R < L))
    a = np.maximum(a, np.exp(-(R / .26) ** 2)); return down(a), down(np.maximum(np.exp(-(R / .15) ** 2), a * (R < .5) * .7))
def pillar():
    v = (Y + 1) / 2; f = np.clip(v * 1.5, 0, 1) ** 1.2 * np.clip((1 - v) * 14, 0, 1); s = .75 + .25 * np.sin(X * 23 + np.sin(v * 9)) 
    return down(np.exp(-(X / .5) ** 2) * f * s * .8 * (np.abs(X) < .97)), down(np.exp(-(X / .14) ** 2) * f * .85)
def png(name, a, anim=0):
    p = f'{RB}/textures/item/fx/{name}.png'; os.makedirs(os.path.dirname(p), exist_ok=True)
    im = np.full((*a.shape, 2), 255, np.uint8); im[..., 1] = (a * 255).astype(np.uint8); Image.fromarray(im, 'LA').convert('RGBA').save(p, optimize=True)
    if anim: json.dump({'animation': {'frametime': anim}}, open(p + '.mcmeta', 'w'))
def dump(p, o): p = f'{RB}/{p}'; os.makedirs(os.path.dirname(p), exist_ok=True); json.dump(o, open(p, 'w'), separators=(',', ':'))
def face(t, tint, uv=(0, 0, 16, 16)): return dict(uv=list(uv), texture=t, **({'tintindex': 0} if tint else {}))
def flat(rot=None):                                              # 3 x 3 blocks, seen from above and below
    out = []
    for i, t in enumerate(('#a', '#b')):
        e = {'from': [-16, 8 + i * .06, -16], 'to': [32, 8 + i * .06, 32], 'shade': False, 'faces': {'up': face(t, not i), 'down': face(t, not i, (0, 16, 16, 0))}}
        if rot: e['rotation'] = dict(origin=[8, 8, 8], axis='z', angle=rot)
        out.append(e)
    return out
def upright(angles, x0, x1, y0, y1):
    return [{'from': [x0, y0, 8 + i * .04], 'to': [x1, y1, 8 + i * .04], 'shade': False, 'rotation': dict(origin=[8, 8, 8], axis='y', angle=a), 'faces': {'north': face(t, not i), 'south': face(t, not i)}} for a in angles for i, t in enumerate(('#a', '#b'))]
def side():                                                      # standing arc (cuts from above): the flat one turned on its side
    return [{'from': [8 + i * .06, -16, -16], 'to': [8 + i * .06, 32, 32], 'shade': False, 'faces': {'east': dict(face(t, not i), rotation=90), 'west': dict(face(t, not i, (16, 0, 0, 16)), rotation=270)}} for i, t in enumerate(('#a', '#b'))]
def model(name, tex, els): dump(f'models/item/fx/{name}.json', dict(textures=dict(a=f'runeblock:item/fx/{tex}', b=f'runeblock:item/fx/{tex}_core', particle=f'runeblock:item/fx/{tex}'), elements=els))
for mo in dict.fromkeys(MOTIF.values()):
    fr = [circle(mo, f) for f in range(FR)]; png(f'circle_{mo}', np.concatenate([f[0] for f in fr]), 2); png(f'circle_{mo}_core', np.concatenate([f[1] for f in fr]), 2); model(f'circle_{mo}', f'circle_{mo}', flat())
for n, fn in dict(wave=wave, crescent=crescent, star=star, pillar=pillar).items(): a, b = fn(); png(n, a); png(n + '_core', b)
model('wave', 'wave', flat()); model('star', 'star', upright((0, 45, -45), -16, 32, -16, 32)); model('pillar', 'pillar', upright((0, 45, -45, 22.5), 2, 14, 8, 32))
model('cut_flat', 'crescent', flat()); model('cut_right', 'crescent', flat(45)); model('cut_left', 'crescent', flat(-45)); model('cut_down', 'crescent', side())
n = 0
for c, h in TINT.items():
    for sh in ('circle', 'wave', 'star', 'pillar', 'cut_flat', 'cut_right', 'cut_left', 'cut_down'):
        mo = f'circle_{MOTIF.get(c) or PARENT[c]}' if sh == 'circle' else sh; n += 1
        dump(f'items/fx/{sh}_{c}.json', dict(model=dict(type='minecraft:model', model=f'runeblock:item/fx/{mo}', tints=[dict(type='minecraft:constant', value=int(h[1:], 16))])))
print(n, 'item definitions')
