#!/usr/bin/env python3
"""Visual check of the BetterHud mockup layouts WITHOUT a client: places the pictures BetterHud actually GENERATED (its
build.zip, or pack/ after tools/merge-betterhud.sh) where BetterHud 1.14.1 will draw them, over an in-game GUI-3 shot.

- y comes from the generated font: each picture is a bitmap glyph whose ascent encodes the layout y
  (BetterHud Huds.createAscent: ascent = -(((shaderId + 1024) << 13) + 4095 + y)), so a wrong y in the yml, a trimmed
  top row or a scale mistake shows up here exactly as in game.
- x comes from the layout yml (BetterHud sends it as space characters, not in the pack) + the left trim BetterHud adds
  back (xOffset x the element's scale); the layout must use `offset: left` (checked), so x is the left edge.
- listener pictures (bars) pick frame round(fraction x split) like ImageType.LISTENER; sequence pictures (M2 icons,
  cooldown sweep, badges) pick file round(value / max x files) like ImageType.SEQUENCE; frame 0 = nothing.
- scaled glyphs (the 64 px skill icons at scale 0.25) are drawn at screen resolution, nearest-sampled, like the game.
- texts: the y is decoded from the generated text fonts; glyphs are drawn with the vanilla font (BetterHud's rb_font
  merges the vanilla bitmap font, scale 0.5 = 8 px), centred like TextRenderer (x - width / 2), `outline: true` = a black
  1 px shadow; `conditions` on health_percentage and %arcane_…% placeholders are evaluated against the state.
- underneath: the pack's hotbar sprites, 4 items, and the vanilla EXPERIENCE BAR BACKGROUND (ArcaneSouls empties the bar
  on the pack layout but the empty frame is still drawn), so anything it peeks out from is visible.

Also checks every placed single picture (and the M2 icon / badge spots) against layout.json (the approved M0 spots).

    python3 -I tools/composite_betterhud.py --build <build.zip | pack dir> --out <dir> [--set m1|m2|all]
"""
import argparse
import importlib.util
import io
import json
import os
import zipfile
import yaml
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
PACK = os.path.normpath(os.path.join(HERE, '..'))
BH = os.environ.get('BH') or os.path.join(PACK, 'betterhud')   # BH=<plugins/BetterHud of a server> checks that tree instead
ART = os.path.join(PACK, 'art', 'mockup-hud')
G = 3   # GUI scale of the base shot

spec = importlib.util.spec_from_file_location('cm', os.path.join(HERE, 'composite_mockup_hud.py'))
cm = importlib.util.module_from_spec(spec)
spec.loader.exec_module(cm)

HUDS = [('runeblock_m1', 'rb_m1'), ('runeblock_m2', 'rb_m2'), ('runeblock_m3', 'rb_m3'), ('runeblock_m4', 'rb_m4'), ('runeblock_m5', 'rb_m5')]   # draw order


class Source:
    """build.zip (assets/… + overlay betterhud_1_21_6/assets/…) or a merged pack dir."""
    def __init__(self, path):
        self.zip = zipfile.ZipFile(path) if path.endswith('.zip') else None
        self.dir = None if self.zip else path

    def names(self, prefix):
        if self.zip:
            return sorted({n.split('/', 1)[1] if n.startswith('betterhud_1_21_6/') else n for n in self.zip.namelist()
                           if n.startswith(prefix) or n.startswith('betterhud_1_21_6/' + prefix)})
        return sorted(prefix + f for f in os.listdir(os.path.join(self.dir, prefix)))

    def read(self, rel):
        if self.zip:
            for pre in ('betterhud_1_21_6/', ''):
                try:
                    return self.zip.read(pre + rel)
                except KeyError:
                    pass
            raise KeyError(rel)
        return open(os.path.join(self.dir, rel), 'rb').read()


def decode_y(ascent):
    v = -ascent - 4095
    return ((v + 4096) % 8192) - 4096


def load_yaml(sub, name):
    p = os.path.join(BH, sub, name)
    return yaml.safe_load(open(p)) if os.path.exists(p) else None


def tex_name(file):
    """BetterHud names a picture's texture after its file (folders -> '_')."""
    return 'image_' + file.replace('/', '_')


class Hud:
    def __init__(self, src, hud, lay_name, problems):
        self.name, self.problems = hud, problems
        self.lay = load_yaml('layouts', hud + '.yml')[lay_name]
        self.imgs = load_yaml('images', hud + '.yml')
        h = load_yaml('huds', hud + '.yml')[hud]['layouts'][1]
        self.gui = (h['gui']['x'], h['gui']['y'])   # anchor in % of the screen (50/100 bottom centre, 100/0 top right)
        self.hx, self.hy = h['pixel']['x'], h['pixel']['y']
        if str(self.lay.get('offset', 'center')).lower() != 'left':
            problems.append('%s: layout offset is not left: every piece shifts left by half the widest picture' % hud)
        font_img = json.loads(src.read('assets/betterhud/font/hud_%s_image.json' % hud))
        self.glyph = {}   # texture file -> [(y, height)]: one glyph per y the file is drawn at (M3 boxes share a file)
        for p in font_img['providers']:
            if p.get('type') == 'bitmap':
                self.glyph.setdefault(p['file'].split(':', 1)[1], []).append((decode_y(p['ascent']), p['height']))
        self.text_y = set()
        for rel in src.names('assets/betterhud/font/'):
            if os.path.basename(rel).startswith('hud_%s_text_' % hud):
                ft = json.loads(src.read(rel))
                self.text_y |= {decode_y(p['ascent']) for p in ft['providers'] if p.get('type') == 'bitmap' and p.get('height') in ((6, 8) if hud == 'runeblock_m2' else (8,))}   # M2 scaled texts: mana 0.375 (6 px), cooldown 0.5 (8 px, Ett 05:48 Nov 21); each text font also carries a 1.5x glyph set (9 / 12 px), not a row
        want = {t['y'] for t in self.lay.get('texts', {}).values()}
        if want != self.text_y:
            problems.append('%s: text rows in the generated fonts %s != layout %s' % (hud, sorted(self.text_y), sorted(want)))
        self.src = src

    def texture(self, fname):
        return Image.open(io.BytesIO(self.src.read('assets/betterhud/textures/' + fname))).convert('RGBA')

    def place(self, state):
        """[(name, PIL texture, x, y, w, h)] in GUI px from the bottom centre (w/h = drawn size), in draw order."""
        out = []
        for k in sorted(self.lay['images'], key=int):
            el = self.lay['images'][k]
            name = el['name']
            d = self.imgs[name]
            scale = float(el.get('scale', 1.0))
            x = self.hx + el['x']
            if d['type'] == 'single':
                orig = Image.open(os.path.join(BH, 'assets', d['file'])).convert('RGBA')
                fname = tex_name(d['file'])
                bb = orig.getbbox()
                x += round(bb[0] * scale)
            elif d['type'] == 'listener':
                orig = Image.open(os.path.join(BH, 'assets', d['file'])).convert('RGBA')
                bb = orig.getbbox()
                split, side = d['split'], d['split-type']
                n = round(state[name] * split)
                if n <= 0:
                    continue
                fname = 'image_image_%s_%s_%d_%d.png' % (name, side, split, n)
                im = self.texture(fname)
                x += bb[0] + (orig.width - bb[0] - im.width if side == 'right' else 0)
            else:   # sequence: value / max x files
                files = d['files']
                v = state.get(name, 0)
                n = round(v * len(files))
                if n <= 0:
                    continue
                file = files[min(n, len(files)) - 1]
                orig = Image.open(os.path.join(BH, 'assets', file)).convert('RGBA')
                cols = [c for c in range(orig.width) if any(orig.getpixel((c, r))[3] for r in range(orig.height))]
                x += round(cols[0] * scale)
                fname = tex_name(file)
            im = self.texture(fname)
            gl = self.glyph[fname]
            gy, gh = gl[0]
            if len(gl) > 1:   # same texture at several rows: the glyph whose y is the element's (+ the file's top trim)
                want = el['y'] + (orig.getbbox()[1] if d['type'] == 'single' else 0)
                hit = [g for g in gl if g[0] == want]
                if not hit:
                    self.problems.append('%s: no glyph at y %d (have %s)' % (name, want, [g[0] for g in gl]))
                gy, gh = (hit or gl)[0]
            if gh != round(im.height * scale):
                self.problems.append('%s: glyph height %d != texture %d x %.2f' % (fname, gh, im.height, scale))
            out.append((name, im, x, self.hy + gy, round(im.width * scale), gh))
        return out

    def texts(self, state):
        out = []
        for k in sorted(self.lay.get('texts', {}), key=int):
            t = self.lay['texts'][k]
            if not conditions_ok(t.get('conditions'), state):
                continue
            s = t['pattern'].replace('//', '/')
            for ph, v in state['ph'].items():
                s = s.replace('[%s]' % ph, str(v))
            col = tuple(int(t['color'][i:i + 2], 16) for i in (1, 3, 5))
            out.append((s, self.hx + t['x'], self.hy + t['y'], col, bool(t.get('outline')), t.get('align', 'center'),
                        float(t.get('scale', 0.5))))
        return out


def value(token, state):
    token = token.strip()
    if token.startswith("'") and token.endswith("'"):
        return token[1:-1]
    try:
        return float(token)
    except ValueError:
        pass
    v = state['ph'].get(token.replace('(number)', ''), '')
    return v


def conditions_ok(conds, state):
    if not conds:
        return True
    for c in conds.values():
        a, b = value(c['first'], state), value(c['second'], state)
        if isinstance(b, float):
            a = float(a)
        else:
            a, b = str(a), str(b)
        ok = {'==': a == b, '!=': a != b, '>': a > b, '<': a < b, '>=': a >= b, '<=': a <= b}[c['operation']]
        if not ok:
            return False
    return True


def slot_state(st, n_icons, order):
    """Expand a state's skill list into the placeholder values + listener fractions BetterHud would see."""
    ph = {'health': st['hp'], 'max_health': st['hpm'], 'health_percentage': st['hp'] / st['hpm'],
          'papi:arcane_mana': st['mp'], 'papi:arcane_mana_max': st['mpm'], 'papi:arcane_level': st['lv'],
          'papi:arcane_xp': st['xp'], 'papi:arcane_xp_next': st['xpn'], 'papi:arcane_packhud': 'true'}
    out = dict(st)
    # M3 tracker (lines = what ArcaneSouls 0.46.0 sends: hudm3.js output), track = None -> panel off
    tr = st.get('track')
    ph['papi:arcane_track'] = 'true' if tr else 'false'
    if tr:
        ph['papi:arcane_track_main'] = 'true' if tr['main'] else 'false'
        ph['papi:arcane_track_title'] = tr['title']
        ph['papi:arcane_track_lines'] = str(len(tr['lines']))
        out['rb_m3_panel'] = len(tr['lines']) / 4
        for i in range(4):
            text, style, box = tr['lines'][i] if i < len(tr['lines']) else ('', 0, 0)
            ph['papi:arcane_track_line_%d' % (i + 1)] = text
            ph['papi:arcane_track_line_%d_style' % (i + 1)] = str(style)
            out['rb_m3_box_%d' % (i + 1)] = box / 2
    # M3 goal line (ArcaneSouls 0.124.18): its lines start on the row of the panel's last text line
    goal = [''] * 6
    if tr and st.get('goal'):
        for i, ln in enumerate(st['goal']):
            goal[len(tr['lines']) - 1 + i] = ln
    for i in range(6):
        ph['papi:arcane_goal_%d' % (i + 1)] = goal[i]
        ph['papi:arcane_goal_%d_on' % (i + 1)] = 'true' if goal[i] else 'false'
    # M5 buff timers: {'g': [(icon, text, 1|2)], 'b': [...]}
    bf = st.get('buffs')
    ph['papi:arcane_buffs'] = '1' if bf else '0'
    if bf:
        bi = [ln.strip() for ln in open(os.path.join(PACK, 'betterhud', 'buff_icons.txt')) if ln.strip() and not ln.startswith('#')]
        for r in 'gb':
            for i in range(6):
                ic, t, s_ = bf.get(r, [])[i] if i < len(bf.get(r, [])) else (None, '', 0)
                out['rb_m5_%s%d' % (r, i + 1)] = (bi.index(ic) + 1) / len(bi) if ic else 0
                ph['papi:arcane_buff_%s%d_t' % (r, i + 1)] = t
                ph['papi:arcane_buff_%s%d_s' % (r, i + 1)] = str(s_)
    # M4 compass: heading in degrees, marker frame (0 none, 1-177, 178/179 off), distance text (ArcaneSouls 0.47.0)
    cps = st.get('compass')
    if cps:
        adv = '42466662444626266666666666225656766666666466666666666666666464663666665662653666666646666664247'
        w = sum(int(adv[ord(ch) - 32]) if 32 <= ord(ch) <= 126 else 9 for ch in cps['dist'])
        ph['papi:arcane_compass_dist'] = cps['dist']
        ph['papi:arcane_compass_dist_w'] = str(w)
        out['rb_m4_dial'] = (int(cps['heading']) % 360 + 1) / 360
        out['rb_m4_marker'] = cps['marker'] / 179
        out['rb_m4_dist'] = w / 80
    out['rb_m1_hp_fill'] = st['hp'] / st['hpm']
    out['rb_m1_mp_fill'] = st['mp'] / st['mpm']
    out['rb_m1_exp_fill'] = st['xp'] / st['xpn']
    for i, sk in enumerate(st.get('skills', [None] * 4), 1):
        cd = sk.get('cd') if sk else None                    # (seconds left, seconds total)
        icon = 0
        if sk:
            icon = order.index(sk['sid']) + 1
            if sk.get('nomana') and not cd:
                icon += n_icons
        out['rb_m2_icon_%d' % i] = icon / (2 * n_icons)
        out['rb_m2_cd_%d' % i] = (cd[0] / cd[1]) if cd else 0
        out['rb_m2_badge_%d' % i] = (3 if cd else 1) / 4   # badge4: 1 normal, 3 normal dimmed (on cooldown)
        ph['papi:arcane_skill_%d_cd' % i] = str(int(-(-cd[0] // 1))) if cd else '0'
        # ArcaneSouls 0.92.0: cds ("4.2" under 10 s), mp (cost), mpc (0 hide / 1 affordable / 2 can't afford)
        ph['papi:arcane_skill_%d_cds' % i] = ('%.1f' % cd[0] if cd[0] < 10 else str(int(-(-cd[0] // 1)))) if cd else ''
        ph['papi:arcane_skill_%d_mp' % i] = str(sk.get('mp', 10)) if sk else ''
        ph['papi:arcane_skill_%d_mpc' % i] = '0' if not sk or cd else ('2' if sk.get('nomana') else '1')
    out['ph'] = ph
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--build', required=True)
    ap.add_argument('--out', required=True)
    ap.add_argument('--set', default='all', choices=['m1', 'm2', 'm3', 'm4', 'm5', 'all'])
    ap.add_argument('--shot', default=cm.DEF_SHOT)
    ap.add_argument('--client-jar', default=cm.DEF_JAR)
    a = ap.parse_args()
    os.makedirs(a.out, exist_ok=True)
    src = Source(a.build)
    problems = []
    huds = [Hud(src, h, l, problems) for h, l in HUDS if load_yaml('layouts', h + '.yml')]
    ref = json.load(open(os.path.join(ART, 'layout.json')))
    order = [ln.strip() for ln in open(os.path.join(PACK, 'betterhud', 'skill_icons.txt')) if ln.strip() and not ln.startswith('#')]

    font = cm.Font(a.client_jar)
    with zipfile.ZipFile(a.client_jar) as z:
        xp_bg = Image.open(io.BytesIO(z.read('assets/minecraft/textures/gui/sprites/hud/experience_bar_background.png'))).convert('RGBA')
    hotbar = Image.open(os.path.join(PACK, 'pack/assets/minecraft/textures/gui/sprites/hud/hotbar.png')).convert('RGBA')
    sel = Image.open(os.path.join(PACK, 'pack/assets/minecraft/textures/gui/sprites/hud/hotbar_selection.png')).convert('RGBA')

    def up(im, w=None, h=None):
        return im.resize(((w or im.width) * G, (h or im.height) * G), Image.NEAREST)

    def canvas(state, gw, gh, vanilla_xp=True, texts=True, only=None):
        """Screen-resolution layer (GUI px x G) of everything the HUD draws."""
        c = Image.new('RGBA', (gw * G, gh * G), (0, 0, 0, 0))
        bx, by = gw // 2, gh

        def put(im, x, y, w=None, h=None):
            c.alpha_composite(up(im, w, h), ((bx + x) * G, (by + y) * G))

        def put_at(anchor, im, x, y, w=None, h=None):
            ax, ay = gw * anchor[0] // 100, gh * anchor[1] // 100
            c.alpha_composite(up(im, w, h), ((ax + x) * G, (ay + y) * G))
        if vanilla_xp:
            put(xp_bg, -91, -29)   # vanilla: bar at height - 32 + 3
        put(hotbar, -91, -22)
        put(sel, -92 + 20 * state['slot'], -23)
        for i, item in enumerate(('iron_sword', 'iron_shovel', 'iron_pickaxe', 'iron_axe')):
            put(font.items[item], -91 + 3 + 20 * i, -19)
        for hud in huds:
            if only and hud.name not in only:
                continue
            if hud.name == 'runeblock_m5' and not state.get('buffs'):
                continue
            if (hud.gui == (100, 0) and not state.get('track')) or (hud.gui == (50, 0) and not state.get('compass')):
                continue   # nothing to place / evaluate for the tracker when it is off
            for name, im, x, y, w, h in hud.place(state):
                put_at(hud.gui, im, x, y, w, h)
            if texts:
                ax, ay = gw * hud.gui[0] // 100, gh * hud.gui[1] // 100
                for s, x, y, col, outline, align, tscale in hud.texts(state):
                    t = Image.new('RGBA', (font.width(s) + 2, 9), (0, 0, 0, 0))
                    if outline:
                        font.draw(t, 1, 1, s, (0, 0, 0), shadow=False)
                    font.draw(t, 0, 0, s, col, shadow=False)
                    f = tscale / 0.5   # 2026-11-21: scale 0.5 = the vanilla 8 px font; other scales resize the glyphs
                    tw = round(font.width(s) * f)
                    left = x if align == 'left' else x - tw if align == 'right' else x - tw // 2
                    if f != 1:
                        t = t.resize((max(1, round(t.width * f * G)), max(1, round(t.height * f * G))), Image.NEAREST)
                        c.alpha_composite(t, ((ax + left) * G, (ay + y) * G))
                    else:
                        c.alpha_composite(up(t), ((ax + left) * G, (ay + y) * G))
        return c

    # layout.json check: singles (+ trim) and the M2 icon / badge spots
    st0 = slot_state(STATES['ready'], len(order), order)
    for hud in huds:
        if hud.gui != (50, 100):
            continue   # top-right huds: checked against layout.json by tools/gen_hud_m3.py
        for name, im, x, y, w, h in hud.place(st0):
            key = name.replace('rb_m1_', '').replace('rb_m2_', '')
            d = hud.imgs[name]
            if d['type'] == 'single' and key in ref:
                bb = Image.open(os.path.join(BH, 'assets', d['file'])).convert('RGBA').getbbox()
                wants = [(ref[key]['x'] + bb[0], ref[key]['y'] + bb[1])] if not key.startswith('skill_slot') else \
                    [(ref['skill_slot_%d' % i]['x'] + bb[0], ref['skill_slot_%d' % i]['y'] + bb[1]) for i in range(1, 5)
                     if ref['skill_slot_%d' % i]['sprite'] == key]
                if (x, y) not in wants:
                    problems.append('%s at (%d,%d), layout.json wants %s' % (name, x, y, wants))
            elif key.startswith('icon_'):
                ic = ref['skill_slot_%s' % key[5:]]['icon']
                if (x, y, w, h) != (ic['x'], ic['y'], ic['w'], ic['h']):
                    problems.append('%s at (%d,%d) %dx%d, layout.json wants %s' % (name, x, y, w, h, ic))
            elif key.startswith('badge_'):
                b = ref['skill_badge_%s' % key[6:]]
                if (x, y) != (b['x'], b['y']):
                    problems.append('%s at (%d,%d), layout.json wants (%d,%d)' % (name, x, y, b['x'], b['y']))

    shot = Image.open(a.shot).convert('RGBA')
    base = cm.clean_v032(shot, G)
    W, H = base.size
    gw, gh = W // G, H // G
    sets = {'m1': ['full', 'fight', 'nearly'], 'm2': ['ready', 'cooldown', 'nomana', 'ett', 'empty', 'lowhp'],
            'm3': ['track_fresh', 'track_contract', 'track_done', 'track_side'],
            'm4': ['compass_ahead', 'compass_right', 'compass_behind', 'compass_here'], 'm5': ['buffs_1', 'buffs_4']}
    chosen = sum(sets.values(), []) if a.set == 'all' else sets[a.set]
    for tag in chosen:
        st = slot_state(STATES[tag], len(order), order)
        c = canvas(st, gw, gh)
        out = base.copy()
        out.alpha_composite(c, (0, H - gh * G))
        pre = next(k for k, v in sets.items() if tag in v)
        out.convert('RGB').save(os.path.join(a.out, '%s_gui3_%s.png' % (pre, tag)))
        if pre == 'm3':
            crop = out.crop((W - 175 * G, 0, W, 75 * G))
            crop.convert('RGB').save(os.path.join(a.out, '%s_gui3_%s_topright.png' % (pre, tag)))
        elif pre == 'm5':
            crop = Image.new('RGB', (175 * G * 2 + 8, 95 * G))
            crop.paste(out.crop((0, 0, 175 * G, 95 * G)).convert('RGB'), (0, 0))
            crop.paste(out.crop((W - 175 * G, 0, W, 95 * G)).convert('RGB'), (175 * G + 8, 0))
            crop.save(os.path.join(a.out, '%s_gui3_%s_corners.png' % (pre, tag)))
        elif pre == 'm4':
            crop = out.crop((W // 2 - 110 * G, 0, W // 2 + 110 * G, 34 * G))
            crop.convert('RGB').save(os.path.join(a.out, '%s_gui3_%s_top.png' % (pre, tag)))
        else:
            crop = out.crop((W // 2 - 130 * G, H - 112 * G, W // 2 + 130 * G, H))
            crop.convert('RGB').save(os.path.join(a.out, '%s_gui3_%s_bottom.png' % (pre, tag)))
    for p in problems:
        print('PROBLEM', p)
    print('%d problem(s); wrote %s' % (len(problems), ', '.join(sorted(os.listdir(a.out)))))


ASSASSIN = ['dagger_flick', 'shadow_lurk', 'shadowstep_execution', 'deaths_whisper']   # the M0 art's skills
ADVENTURER = ['rune_strike', 'sidestep', 'second_wind']
STATES = {
    # M1
    'full': dict(hp=20, hpm=20, mp=100, mpm=100, lv=1, xp=0, xpn=30, slot=4),
    'fight': dict(hp=3, hpm=20, mp=12, mpm=100, lv=14, xp=12, xpn=30, slot=0),
    'nearly': dict(hp=19, hpm=20, mp=97, mpm=100, lv=27, xp=4410, xpn=8460, slot=8),
    # M2 (skills: sid, cd = (seconds left, total), nomana)
    'ready': dict(hp=20, hpm=20, mp=100, mpm=100, lv=27, xp=1210, xpn=8460, slot=0,
                  skills=[{'sid': s} for s in ASSASSIN]),
    'cooldown': dict(hp=17, hpm=20, mp=64, mpm=100, lv=27, xp=1210, xpn=8460, slot=0,
                     skills=[{'sid': ASSASSIN[0]}, {'sid': ASSASSIN[1], 'cd': (8, 14)}, {'sid': ASSASSIN[2]}, {'sid': ASSASSIN[3]}]),
    'nomana': dict(hp=17, hpm=20, mp=4, mpm=100, lv=27, xp=1210, xpn=8460, slot=0,
                   skills=[{'sid': ASSASSIN[0], 'nomana': True}, {'sid': ASSASSIN[1], 'cd': (3, 14)},
                           {'sid': ASSASSIN[2], 'nomana': True}, {'sid': ASSASSIN[3], 'nomana': True}]),
    # 2026-11-21 Ett's mockup: ready (12) · cooling down 4.2 s · can't afford (24) · ult ready (80)
    'ett': dict(hp=17, hpm=20, mp=20, mpm=100, lv=27, xp=1210, xpn=8460, slot=0,
                skills=[{'sid': ASSASSIN[0], 'mp': 12}, {'sid': ASSASSIN[1], 'cd': (4.2, 14), 'mp': 18},
                        {'sid': ASSASSIN[2], 'nomana': True, 'mp': 24}, {'sid': ASSASSIN[3], 'mp': 80}]),
    'empty': dict(hp=20, hpm=20, mp=40, mpm=40, lv=6, xp=12, xpn=104, slot=0,
                  skills=[{'sid': s} for s in ADVENTURER] + [None]),
    'lowhp': dict(hp=5, hpm=20, mp=70, mpm=100, lv=27, xp=1210, xpn=8460, slot=0,
                  skills=[{'sid': s} for s in ASSASSIN]),
    # M3 (tracker lines: (text, style 1 open / 2 done, box 0 none / 1 open / 2 done)), exactly as ArcaneSouls 0.46.0
    # sent them in tools/hudm3.js
    'track_fresh': dict(hp=20, hpm=20, mp=40, mpm=40, lv=1, xp=0, xpn=30, slot=0, skills=[{'sid': s} for s in ADVENTURER] + [None],
                        track={'main': True, 'title': 'Alone in the Woods', 'lines': [
                            ('Something is pulling at', 1, 1), ('you. Follow it to the old', 1, 0), ('stones', 1, 0)]}),
    'track_contract': dict(hp=20, hpm=20, mp=40, mpm=40, lv=6, xp=12, xpn=104, slot=0, skills=[{'sid': s} for s in ADVENTURER] + [None],
                           track={'main': True, 'title': 'First Contract', 'lines': [
                               ('Slay 5 monsters outside', 1, 1), ('the walls (2/5)', 1, 0),
                               ("Load Hale's 3 supply", 1, 1), ('barrels', 1, 0)]}),
    'track_done': dict(hp=20, hpm=20, mp=40, mpm=40, lv=6, xp=12, xpn=104, slot=0, skills=[{'sid': s} for s in ADVENTURER] + [None],
                       track={'main': True, 'title': 'First Contract', 'lines': [
                           ('Slay 5 monsters outside', 2, 2), ('the walls (5/5)', 2, 0),
                           ("Load Hale's 3 supply", 1, 1), ('barrels', 1, 0)]}),
    # M4 (heading deg, marker frame as PackCompass, dist text); with the M3 contract panel so the top row is complete
    'compass_ahead': dict(hp=20, hpm=20, mp=40, mpm=40, lv=6, xp=12, xpn=104, slot=0, skills=[{'sid': s} for s in ADVENTURER] + [None],
                          compass={'heading': 352, 'marker': 89 + 8, 'dist': '155m'}),
    'compass_right': dict(hp=20, hpm=20, mp=40, mpm=40, lv=6, xp=12, xpn=104, slot=0, skills=[{'sid': s} for s in ADVENTURER] + [None],
                          compass={'heading': 315, 'marker': 89 + 45, 'dist': '1,240m \u25b2'}),
    'compass_behind': dict(hp=20, hpm=20, mp=40, mpm=40, lv=6, xp=12, xpn=104, slot=0, skills=[{'sid': s} for s in ADVENTURER] + [None],
                           compass={'heading': 90, 'marker': 178, 'dist': '35m'}),
    'compass_here': dict(hp=20, hpm=20, mp=40, mpm=40, lv=6, xp=12, xpn=104, slot=0, skills=[{'sid': s} for s in ADVENTURER] + [None],
                         compass={'heading': 200, 'marker': 0, 'dist': 'Here'}),
    'buffs_1': dict(hp=20, hpm=20, mp=40, mpm=40, lv=3, xp=12, xpn=104, slot=0, skills=[{'sid': s} for s in ADVENTURER] + [None],
                    track={'main': True, 'title': 'Warm Notes', 'lines': [('Talk to Pell', 1, 1)]},
                    goal=['Next: Lv 5 — Your First', 'Dungeon (Mossgrave', 'Cellars)'],
                    buffs={'g': [('effect/empowered', '2:41', 1)]}),
    'buffs_4': dict(hp=20, hpm=20, mp=40, mpm=40, lv=8, xp=12, xpn=104, slot=0, skills=[{'sid': s} for s in ADVENTURER] + [None],
                    track={'main': True, 'title': 'First Contract', 'lines': [
                        ('Slay 5 monsters outside', 1, 1), ('the walls (2/5)', 1, 0), ("Load Hale's 3 supply", 1, 1), ('barrels', 1, 0)]},
                    goal=['Next: Lv 10 — Unlock Your', 'Echo & The Road to Briar', 'Glen'],
                    buffs={'g': [('effect/empowered', '2:41', 1), ('effect/speed', '1:12', 1), ('effect/resistance', '45s', 1),
                                 ('effect/regeneration', '8s', 2), ('mana_shield', '6s', 2), ('effect/haste', '3s', 2)],
                           'b': [('effect/poisoned', '12s', 1), ('effect/weakened', '4s', 2)]}),
    'track_side': dict(hp=20, hpm=20, mp=40, mpm=40, lv=6, xp=12, xpn=104, slot=0, skills=[{'sid': s} for s in ADVENTURER] + [None],
                       track={'main': False, 'title': "The Crown's Ledger", 'lines': [
                           ('Carry the sealed ledger', 1, 1)] + [(l, 1, 0) for l in ['to Trader Oswin']]}),
}


if __name__ == '__main__':
    main()
