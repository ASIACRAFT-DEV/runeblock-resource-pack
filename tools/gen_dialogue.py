"""NPC dialogue window (RuneDialogue 0.3.0): textures + fonts, drawn on the ACTION BAR so it works without a client mod.
python3 tools/gen_dialogue.py <minecraft client jar> <pack/assets> <rune-dialogue/src/main/resources/window.json>
Positions are GUI pixels: x from the screen's middle, y from its bottom edge. Action bar text: baseline at y -65, so a glyph whose
top sits at y Y has ascent -65 - Y; ascent may not be larger than the height, which is why the letters live in 80 px tall cells."""
import sys, io, json, os, zipfile
from PIL import Image, ImageDraw
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'tools', 'dialogue_look'))
import portraits, portraits_act2, portraits_act3, portraits_act4, portraits_act5, portraits_act6, portraits_act7
jar, assets, meta = sys.argv[1:4]; T = f'{assets}/runeblock/textures/dialogue'; os.makedirs(T + '/portrait', exist_ok=True)
C = dict(fill='#f3e8d2', in_='#e2cfac', edge='#8a4f30', lit='#d99a5a', dark='#3a1f18', plate='#f8efdc', key='#b0632f', gold='#e8c063')
def R(d, x, y, w, h, c): d.rectangle((x, y, x + w - 1, y + h - 1), fill=c)
def box(d, x, y, w, h, fill=C['fill'], cut=2):
    R(d, x+cut, y, w-2*cut, h, C['dark']); R(d, x, y+cut, w, h-2*cut, C['dark']); R(d, x+1, y+1, w-2, h-2, C['dark'])
    R(d, x+cut, y+1, w-2*cut, h-2, C['edge']); R(d, x+1, y+cut, w-2, h-2*cut, C['edge']); R(d, x+cut, y+1, w-2*cut, 1, C['lit']); R(d, x+3, y+3, w-6, h-6, fill)
def corner(d, x, y, fx, fy):
    for a, b in ((0,0),(1,0),(2,0),(3,0),(4,0),(0,1),(0,2),(0,3),(0,4),(1,1),(2,2)): d.point((x+a*fx, y+b*fy), fill=C['gold'])
new = lambda w, h: Image.new('RGBA', (w, h))
DOWN = 10   # everything 10 px lower than drawn in the comments: the panel then covers the HUD's skill row with its key labels and ends just over the health bar
prov = []; glyphs = {}; code = [0xE300]
def glyph(name, file, im, y):
    """im is saved once per file; y = top of the picture from the bottom of the screen"""
    im.save(f'{T}/{file}.png'); a = -65 - y - DOWN; h = im.height
    if a > h: raise SystemExit(f'{name}: ascent {a} > height {h}')
    ch = chr(code[0]); code[0] += 1; prov.append({'type': 'bitmap', 'file': f'runeblock:dialogue/{file}.png', 'ascent': a, 'height': h, 'chars': [ch]})
    glyphs[name] = [ch, im.getchannel('A').getbbox()[2] + 1]
def tall(im, y):  # a small picture high above the baseline needs empty rows under it (ascent <= height)
    need = -65 - y - DOWN; return im if need <= im.height else (lambda o: (o.paste(im, (0, 0)), o)[1])(new(im.width, need))
# panel 310 x 74 at x -148, y -154, in two halves
p = new(310, 74); d = ImageDraw.Draw(p); box(d, 0, 0, 310, 74); d.rectangle((5, 5, 304, 68), outline=C['in_'])
for a in ((3,3,1,1),(306,3,-1,1),(306,70,-1,-1),(3,70,1,-1)): corner(d, *a)
glyph('panel_l', 'panel_l', tall(p.crop((0,0,155,74)), -154), -154); glyph('panel_r', 'panel_r', tall(p.crop((155,0,310,74)), -154), -154)
# portrait frame 64 x 72 at x -168, y -166; the picture 56 x 64 inside it
f = new(64, 72); d = ImageDraw.Draw(f); box(d, 0, 0, 64, 72); R(d, 3, 3, 58, 66, C['dark'])
for a in ((1,1,1,1),(62,1,-1,1),(62,70,-1,-1),(1,70,1,-1)): corner(d, *a)
glyph('frame', 'frame', tall(f, -166), -166)
FACE = lambda k, fn: glyph('face_' + k, 'portrait/' + k, tall(fn(), -162), -162)
for k, fn in portraits.ALL.items(): FACE(k, fn)
# name plates (16 high, y -97), centred on the portrait (x -136)
NAMES = [68, 84, 100, 120, 140, 160]
for w in NAMES:
    i = new(w, 16); d = ImageDraw.Draw(i); box(d, 0, 0, w, 16); R(d, 3, 3, w-6, 10, C['plate']); glyph(f'name_{w}', f'name_{w}', tall(i, -97), -97)
# "Continue" / answers boxes: right edge x 172, bottom y -72. rows = text rows in it
WID = [100, 120, 140, 160, 180, 200, 220, 240]
ROW = 13
def arrow(d, x, y):
    for k in range(4): R(d, x + k, y + k, 1, 8 - 2*k, C['key'])
for w in WID:
    for r in range(1, 5):
        h = r*ROW + 7; i = new(w, h); box(ImageDraw.Draw(i), 0, 0, w, h); glyph(f'box_{w}_{r}', f'box_{w}_{r}', tall(i, -72 - h), -72 - h)
    for k in range(4):
        i = new(w - 8, 11); R(ImageDraw.Draw(i), 0, 0, w - 8, 11, C['in_']); y = -88 - ROW*k; glyph(f'sel_{w}_{k}', f'sel_{w}_{k}', tall(i, y), y)
for k in range(4):
    y = -88 - ROW*k; i = new(11, 11); d = ImageDraw.Draw(i); R(d, 0, 0, 11, 11, C['key']); R(d, 1, 1, 9, 9, C['plate']); glyph(f'key_{k}', f'key_{k}', tall(i, y), y)
i = new(4, 8); arrow(ImageDraw.Draw(i), 0, 0); glyph('arrow', 'arrow', tall(i, -86), -86)
# portraits added after v0.8.65 go LAST, so every older glyph keeps its code (an old plugin and a new pack still fit together)
for k, fn in portraits_act2.ACT2.items(): FACE(k, fn)
for k, fn in portraits_act3.ACT3.items(): FACE(k, fn)   # v0.8.67
for k, fn in portraits_act4.ACT4.items(): FACE(k, fn)   # v0.8.69
for k, fn in portraits_act5.ACT5.items(): FACE(k, fn)   # v0.8.70
for k, fn in portraits_act7.ACT7.items(): FACE(k, fn)   # v0.8.76
for k, fn in portraits_act6.ACT6.items(): FACE(k, fn)   # v0.8.79
for k, same in portraits_act6.SAME6.items(): glyphs['face_' + k] = glyphs['face_' + same]
# letters: vanilla ASCII in 80 px tall cells, one font per text row
A = Image.open(io.BytesIO(zipfile.ZipFile(jar).read('assets/minecraft/textures/font/ascii.png'))).convert('RGBA'); s = new(128, 480); adv = {' ': 4}; rows = []
for r in range(6):
    line = ''
    for c in range(16):
        n = 32 + r*16 + c; g = A.crop((c*8, (n//16)*8, c*8+8, (n//16)*8+8)); b = g.getchannel('A').getbbox()
        if n == 32 or n == 127 or not b: line += '\0'; continue
        s.paste(g, (c*8, r*80)); line += chr(n); adv[chr(n)] = b[2] + 1
    rows.append(line)
s.save(f'{T}/letters.png')
LINES = {**{f'l{i}': -142 + 10*i for i in range(5)}, 'name': -93, **{f'a{k}': -86 - ROW*k for k in range(4)}}
F = f'{assets}/runeblock/font'; sp = {chr(0xE200 + i): 1 << i for i in range(9)} | {chr(0xE210 + i): -(1 << i) for i in range(9)}
dump = lambda n, P: json.dump({'providers': P}, open(f'{F}/{n}.json', 'w'), indent=1, ensure_ascii=True)
dump('talk', [{'type': 'space', 'advances': sp}] + prov)
for n, y in LINES.items(): dump('talk_' + n, [{'type': 'space', 'advances': {' ': 4}}, {'type': 'bitmap', 'file': 'runeblock:dialogue/letters.png', 'height': 80, 'ascent': -65 - y - DOWN, 'chars': rows}])
json.dump({'glyphs': glyphs, 'letters': adv, 'names': NAMES, 'boxes': WID}, open(meta, 'w'), ensure_ascii=True, separators=(',', ':'))
print(len(glyphs), 'pictures,', len(LINES) + 1, 'fonts')
