"""Swappable characters and tactical symbols (.tif, alpha = coverage). Needs numpy-free Pillow.
Usage: python make_sign_textures.py <output folder>   writes Signs/Sign_*_BCA.tif and Signs/Plate_*_BCA.tif"""
import os, sys, json, math
from PIL import Image, ImageDraw, ImageFont
OUT = os.path.join(sys.argv[1], 'Signs'); os.makedirs(OUT, exist_ok=True)
GREY, BLACK = (150, 158, 160), (18, 18, 18)               # "Fehgrau" (RAL 7000), a little weathered
def save(name, mask, c): im = Image.new('RGBA', mask.size, c + (0,)); im.putalpha(mask); im.save(f'{OUT}/{name}_BCA.tif', compression='tiff_lzw')
def glyph(ch, mm, size, high):
    """one character, centred; mm = size of the surface it is shown on"""
    W, H = 512, 512; im = Image.new('L', (W, H))
    if ch:
        f = ImageFont.truetype('bahnschrift.ttf', 400); x0, y0, x1, y1 = f.getbbox(ch); hx = f.getbbox('H'); k = high / (hx[3] - hx[1])      # mm per font pixel
        g = Image.new('L', (x1 - x0, y1 - y0)); ImageDraw.Draw(g).text((-x0, -y0), ch, font=f, fill=255); w = min((x1 - x0) * k, mm[0] * .92); h = (y1 - y0) * k
        g = g.resize((max(1, round(w / mm[0] * W)), round(h / mm[1] * H)), Image.LANCZOS); im.paste(g, ((W - g.width) // 2, (H - g.height) // 2))
    return im.resize((size, size), Image.LANCZOS)
CH = '0123456789ABCDEFGHIJKLMNOPQRSTUVWXYZ'
for c in CH: save('Sign_' + c, glyph(c, (40, 64), 128, 58), GREY)
for c in CH[:10]: save('Plate_' + c, glyph(c, (52, 84), 128, 75), BLACK)
save('Sign_Blank', glyph('', (1, 1), 16, 1), GREY); save('Plate_Blank', glyph('', (1, 1), 16, 1), BLACK)
# symbols: 200 x 150 mm surface, 8 px per mm, frame 180 x 130 mm
P = 8; L = 7 * P
def sym(name, draw):
    im = Image.new('L', (200 * P, 150 * P)); d = ImageDraw.Draw(im)
    if draw is not None:
        d.rectangle((10 * P, 10 * P, 190 * P, 140 * P), outline=255, width=L); draw(d)
    save('Symbol_' + name, im.resize((512, 512), Image.LANCZOS), GREY)
p = lambda x, y: ((100 + x) * P, (75 - y) * P)            # mm from the middle of the frame
line = lambda d, *q: d.line([p(*a) for a in q], fill=255, width=L, joint='curve')
oval = lambda d: d.rounded_rectangle((*p(-58, 32), *p(58, -32)), 32 * P, outline=255, width=L)
slash = lambda d: line(d, (-87, -62), (87, 62))
cross = lambda d: (slash(d), line(d, (-87, 62), (87, -62)))
def both(*f): return lambda d: [g(d) for g in f]
sym('None', None); sym('Frame', lambda d: None); sym('Recon', slash); sym('ArmouredRecon', both(slash, oval)); sym('Infantry', cross); sym('MechInfantry', both(cross, oval)); sym('Armour', oval)
sym('Artillery', lambda d: d.ellipse((*p(-17, 17), *p(17, -17)), fill=255)); sym('Engineers', lambda d: (line(d, (-45, 22), (45, 22)), line(d, (-45, 25), (-45, -25)), line(d, (0, 22), (0, -25)), line(d, (45, 25), (45, -25))))
sym('AirDefence', lambda d: d.arc((*p(-87, 5), *p(87, -130)), 180, 360, fill=255, width=L)); sym('Signals', lambda d: line(d, (-87, 62), (0, -20), (0, 20), (87, -62)))
sym('Medical', lambda d: (line(d, (-87, 0), (87, 0)), line(d, (0, 62), (0, -62)))); sym('Supply', lambda d: line(d, (-87, -38), (87, -38))); sym('Headquarters', lambda d: line(d, (-87, 38), (87, 38)))
def fdgo(d):
    """'FDGO Ultras': bar on the left, double lines, two lines of text. Its mark on top is the unit size Company"""
    d.rectangle((*p(-100, 75), *p(100, -75)), fill=0); d.rectangle((*p(-90, 65), *p(90, -65)), outline=255, width=5 * P); d.rectangle((*p(-90, 65), *p(-75, -65)), fill=255)
    for y in (52, -47): d.rectangle((*p(-75, y), *p(90, y - 5)), fill=255)
    f = ImageFont.truetype('bahnschrift.ttf', 40 * P); f.set_variation_by_name('Bold')
    for t, y in (('FDGO', 20), ('Ultras', -20)): d.text(p(7.5, y), t, font=f, fill=255, anchor='mm')
sym('FDGOUltras', fdgo)
def ech(name, dots=0, bars=0):
    im = Image.new('L', (100 * P, 30 * P)); d = ImageDraw.Draw(im); n = dots or bars
    for i in range(n):
        x = 50 + (i - (n - 1) / 2) * 18
        if dots: d.ellipse(((x - 6) * P, 10 * P, (x + 6) * P, 22 * P), fill=255)
        else: d.rectangle(((x - 3.5) * P, 4 * P, (x + 3.5) * P, 30 * P), fill=255)
    save('Echelon_' + name, im.resize((256, 128), Image.LANCZOS), GREY)
ech('None'); ech('Squad', dots=1); ech('Section', dots=2); ech('Platoon', dots=3); ech('Company', bars=1); ech('Battalion', bars=2); ech('Regiment', bars=3)
print('SIGNS', len(os.listdir(OUT)))
