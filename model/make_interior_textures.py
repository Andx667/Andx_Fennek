"""Instrument panels, screens and markings (.tif), laid out by panel_layout.json and marking_layout.json. Needs numpy and Pillow.
Usage: python make_interior_textures.py <output folder>"""
import sys, os, json, math
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
OUT = sys.argv[1]; H = os.path.dirname(os.path.abspath(__file__)); os.makedirs(OUT, exist_ok=True)
L = json.load(open(os.path.join(H, 'panel_layout.json'))); K = json.load(open(os.path.join(H, 'marking_layout.json')))
Z = 4      # the panels are drawn four times as fine as panel_layout.json counts and saved at half of that: smooth lines and letters
FONT = [Z]
F = lambda s, b=False: ImageFont.truetype('bahnschrift.ttf', s * FONT[0])
class Fine:
    """ImageDraw in the coordinates of the layout"""
    def __init__(s, im): s.d = ImageDraw.Draw(im)
    def __getattr__(s, name):
        def call(xy, *a, **k):
            xy = [tuple(q * Z for q in p) for p in xy] if isinstance(xy[0], (tuple, list)) else tuple(q * Z for q in xy)
            if name != 'text': k['width'] = k.get('width', 1) * Z
            if name == 'rounded_rectangle': a = (a[0] * Z, *a[1:])
            return getattr(s.d, name)(xy, *a, **k)
        return call
GREY, DARK, WHITE, GREEN, YEL, RED = (58, 66, 76), (22, 23, 25), (222, 222, 216), (74, 86, 62), (226, 178, 32), (196, 28, 26)
FULL = [q * Z for q in L['size']]; im = Image.new('RGB', FULL, DARK); em = Image.new('RGB', FULL, 0); rng = np.random.default_rng(4)
class P:
    """drawing surface of one panel, coordinates in its own pixels"""
    def __init__(s, k, bg): s.x, s.y, s.w, s.h = L[k]; s.a = Image.new('RGB', (s.w * Z, s.h * Z), bg); s.e = Image.new('RGB', (s.w * Z, s.h * Z)); s.d = Fine(s.a); s.g = Fine(s.e)
    def screws(s, m=16, c=(120, 122, 124), nx=2, ny=2):
        for i in range(nx):
            for j in range(ny):
                x = m + (s.w - 2 * m) * i / max(1, nx - 1); y = m + (s.h - 2 * m) * j / max(1, ny - 1); s.d.ellipse((x - 6, y - 6, x + 6, y + 6), fill=c, outline=(20, 20, 20)); s.d.line((x - 4, y - 3, x + 4, y + 3), fill=(30, 30, 30), width=2)
    def text(s, x, y, t, z=16, c=WHITE, glow=False, anchor='mm'):
        s.d.text((x, y), t, font=F(z), fill=c, anchor=anchor)
        if glow: s.g.text((x, y), t, font=F(z), fill=c, anchor=anchor)
    def box(s, r, f, o=(12, 12, 12), w=2, rad=5): s.d.rounded_rectangle(r, rad, fill=f, outline=o, width=w)
    def lamp(s, r, c, on=False):
        s.box(r, tuple(int(q * (1 if on else .55)) for q in c), rad=3)
        if on: s.g.rounded_rectangle(r, 3, fill=c)
    def dial(s, x, y, r, lo, hi, n, t, val, red=None):
        s.d.ellipse((x - r, y - r, x + r, y + r), fill=(14, 14, 15), outline=(80, 82, 84), width=3); A = lambda f: math.radians(135 + 270 * f)
        if red: s.d.arc((x - r + 9, y - r + 9, x + r - 9, y + r - 9), 135 + 270 * red, 405, fill=RED, width=5)
        for i in range(n * 5 + 1):
            f = i / (n * 5); q = r * (.70 if i % 5 == 0 else .80); a = A(f); l = (x + q * math.cos(a), y + q * math.sin(a), x + r * .9 * math.cos(a), y + r * .9 * math.sin(a)); s.d.line(l, fill=WHITE, width=3 if i % 5 == 0 else 1); s.g.line(l, fill=(90, 100, 80), width=2 if i % 5 == 0 else 1)
        if r > 45:
            for i in range(n + 1): a = A(i / n); s.text(x + r * .52 * math.cos(a), y + r * .52 * math.sin(a), str(int(lo + (hi - lo) * i / n)), max(11, r // 6), glow=True)
        s.text(x, y + r * .42, t, max(11, r // 7)); a = A(val); s.d.line((x, y, x + r * .74 * math.cos(a), y + r * .74 * math.sin(a)), fill=(235, 90, 30), width=5); s.d.ellipse((x - r * .1, y - r * .1, x + r * .1, y + r * .1), fill=(30, 30, 30))
    def knob(s, x, y, r, t=''):
        for i in range(9): a = math.radians(150 + 30 * i); s.d.line((x + r * 1.15 * math.cos(a), y + r * 1.15 * math.sin(a), x + r * 1.4 * math.cos(a), y + r * 1.4 * math.sin(a)), fill=WHITE, width=2)
        s.d.ellipse((x - r, y - r, x + r, y + r), fill=(16, 16, 17), outline=(70, 70, 70), width=2); s.d.line((x, y, x + r * .6, y - r * .7), fill=WHITE, width=3); t and s.text(x, y + r * 1.65, t, 14)
    def done(s): im.paste(s.a, (s.x * Z, s.y * Z)); em.paste(s.e, (s.x * Z, s.y * Z))
p = P('cluster', GREY); p.screws(18, nx=4)
p.box((110, 78, 850, 392), (30, 32, 35), rad=16)
for i in range(16): p.lamp((180 + 40 * i, 36, 214 + 40 * i, 66), YEL if i in (0, 1, 5, 12) else RED, i in (3,))
p.dial(205, 165, 62, 0, 10, 2, 'bar', .62); p.dial(205, 312, 62, 0, 10, 2, 'bar', .58); p.dial(385, 238, 118, 0, 125, 5, 'km/h', .0)
p.dial(662, 238, 104, 0, 30, 6, 'x100/min', .0, .82); p.box((520, 200, 540, 320), DARK)
for i in range(6): p.lamp((512 + 0, 96 + 0, 542, 118), (60, 190, 80)) if i == 0 else None
for i, (t, v) in enumerate((('°C', .45), ('L', .7), ('V', .55))): p.dial(806 - 0, 130 + 96 * i, 38, 0, 1, 2, t, v)
p.box((505, 330, 545, 372), (30, 70, 40)); p.text(385, 360, '0 1 2 7 4 6', 20, (200, 220, 190), True)
for r in range(4):
    for c in range(2): p.lamp((900 + 74 * c, 96 + 70 * r, 954 + 74 * c, 148 + 70 * r), YEL if (r + c) % 3 else DARK)
p.d.ellipse((915, 20, 975, 80), fill=RED, outline=(10, 10, 10), width=3); p.d.polygon([(945, 32), (928, 62), (962, 62)], outline=WHITE); p.done()
p = P('leftpanel', GREY); p.screws(14, nx=3); p.box((40, 90, 300, 300), (46, 50, 54), rad=8); p.d.ellipse((66, 140, 156, 230), fill=(150, 20, 20), outline=(214, 170, 40), width=9); p.text(111, 185, 'PUSH', 18)
for i in range(4): x, y = 196 + 48 * (i % 2), 160 + 52 * (i // 2); p.d.ellipse((x - 14, y - 14, x + 14, y + 14), fill=RED if i in (0, 3) else DARK, outline=(12, 12, 12), width=3)
p.text(170, 60, 'WINDE', 20); p.text(170, 274, 'EIN   AUS', 16); p.knob(395, 120, 40, 'LICHT'); p.knob(490, 230, 28, 'GEBLÄSE'); p.knob(490, 340, 28, 'HEIZUNG'); p.box((330, 210, 430, 410), (150, 152, 150)); p.text(380, 235, 'REIFEN', 15, DARK)
for i in range(4): p.lamp((346 + 0, 256 + 36 * i, 414, 284 + 36 * i), (60, 90, 60) if i else (70, 200, 90), i == 0); p.text(380, 270 + 36 * i, ('STRASSE', 'GELÄNDE', 'SAND', 'NOT')[i], 13)
for i in range(5): p.lamp((40 + 54 * i, 330, 84 + 54 * i, 392), DARK)
p.d.rectangle((166, 402, 174, 432), fill=WHITE); p.d.rectangle((155, 413, 185, 421), fill=WHITE)      # white cross: convoy marker, switch above it
p.done()
p = P('monitor', (40, 45, 52)); p.screws(14)
for i in range(9): p.d.line((14, 40 + 34 * i, 40, 40 + 34 * i), fill=(12, 12, 13), width=9); p.d.line((368, 40 + 34 * i, 394, 40 + 34 * i), fill=(12, 12, 13), width=9)
p.box((52, 24, 356, 312), (18, 19, 20), rad=22)
for i, c in enumerate((RED, RED, RED, DARK, (40, 150, 70))): p.lamp((56 + 60 * i, 340, 106 + 60 * i, 374), c, i == 4)
p.box((130, 392, 276, 428), (30, 8, 8)); p.text(203, 410, 'KAMERA HECK', 17, (255, 90, 60), True); p.done()
p = P('ircam', (26, 27, 28)); p.screws(14, nx=3); p.d.rounded_rectangle((190, 86, 470, 400), 10, outline=WHITE, width=2); p.d.rectangle((258, 80, 402, 94), fill=(26, 27, 28)); p.text(330, 86, 'IR CAMERA', 24)
for i, t in enumerate(('⇧', '−', '+', '↵')): p.box((190 + 72 * i, 24, 234 + 72 * i, 66), (30, 31, 32), WHITE); p.text(212 + 72 * i, 45, ('^', '-', '+', 'OK')[i], 20)
for x, y, r, t in ((80, 60, 24, 'HELL'), (80, 200, 24, 'KONTR'), (80, 330, 24, 'FILTER'), (250, 160, 22, 'BEREICH'), (250, 290, 22, 'NIVEAU'), (390, 160, 22, 'POL'), (390, 300, 26, 'FOKUS'), (545, 80, 32, 'BETRIEB'), (545, 210, 22, 'TV FELD'), (545, 330, 26, 'TV FOKUS')): p.knob(x, y, r, t)
p.done()
p = P('keypad', (28, 29, 30)); p.box((40, 40, 260, 230), (24, 38, 28), rad=6)
for i, t in enumerate(('WAFFE GESICHERT', 'AZ 0372  EL +12', 'E 0600 m', 'LASER BEREIT')): p.text(54, 66 + 42 * i, t, 22, (130, 230, 120), True, 'lm')
p.d.ellipse((310, 50, 450, 190), fill=(16, 17, 17), outline=WHITE, width=3)
for i in range(12): a = math.radians(30 * i); p.d.line((380 + 50 * math.cos(a), 120 + 50 * math.sin(a), 380 + 62 * math.cos(a), 120 + 62 * math.sin(a)), fill=WHITE, width=3)
for i in range(16): x, y = 44 + 73 * (i % 8), 262 + 72 * (i // 8); p.box((x, y, x + 58, y + 54), RED if i == 7 else (44, 46, 46), (150, 150, 146)); p.text(x + 29, y + 27, ('1', '2', '3', '4', '5', 'F1', 'F2', 'LSR', '6', '7', '8', '9', '0', 'F3', 'F4', 'ENT')[i], 19)
for i in range(3): p.box((490, 48 + 62 * i, 600, 94 + 62 * i), (44, 46, 46), (150, 150, 146)); p.text(545, 71 + 62 * i, ('MESSEN', 'STAB', 'SICHERN')[i], 18)
p.done()
p = P('atm', GREEN); p.screws(20, nx=3, ny=3); p.box((70, 50, 718, 536), (14, 15, 15), rad=6)
for i in range(4): p.lamp((90 + 66 * i, 566, 112 + 66 * i, 588), ((60, 200, 80), RED)[i % 2], i in (0, 2))
p.text(122, 606, 'RECHNER', 14, (214, 190, 60)); p.text(254, 606, 'ANZEIGE', 14, (214, 190, 60))
for i in range(4): p.box((380 + 66 * i, 560, 430 + 66 * i, 600), (18, 18, 18))
p.d.ellipse((672, 556, 716, 600), fill=(170, 172, 168), outline=(20, 20, 20), width=3); p.done()
p = P('crt', GREEN); p.screws(16, nx=4, ny=4); p.box((60, 40, 560, 440), (14, 15, 15), rad=40); p.done()
for k, t in (('radio', 'SEM 93'), ('radio2', 'SEM 80')):
    p = P(k, (62, 72, 54)); p.screws(14, nx=3); w, h = p.w, p.h; p.box((30, 34, w - 250, 120), (30, 42, 30)); p.text(46, 78, '47.250  K03', 34, (150, 235, 120), True, 'lm'); p.text(w - 130, 60, t, 26)
    for i in range(12): x, y = 34 + 56 * (i % 6), 146 + 58 * (i // 6); p.box((x, y, x + 46, y + 44), (32, 34, 32), (140, 142, 130)); p.text(x + 23, y + 22, '123456789*0#'[i], 20)
    p.knob(w - 190, 170, 34, 'KANAL'); p.knob(w - 80, 170, 34, 'LAUT'); 
    for i in range(4 if h > 400 else 0): p.d.ellipse((50 + 140 * i, 330, 140 + 140 * i, 420), fill=(24, 24, 24), outline=(150, 150, 140), width=6); p.d.ellipse((74 + 140 * i, 354, 116 + 140 * i, 396), fill=(70, 66, 40))
    p.done()
p = P('switchbox', (60, 70, 52)); p.screws(22); p.knob(197, 180, 62); p.text(197, 50, 'WAHLSCHALTER', 28); p.text(70, 330, 'BORD', 24, YEL); p.text(300, 330, 'FUNK', 24, YEL); p.done()
p = P('shifter', (168, 170, 170)); p.screws(26, (90, 90, 90)); p.d.line((197, 60, 197, 330), fill=(20, 20, 20), width=22)
for i, t in enumerate('RND321'): p.text(262, 74 + 48 * i, t, 34, DARK)
p.done()
p = P('plate', (18, 18, 18)); p.d.rectangle((8, 8, 291, 291), outline=(200, 200, 196), width=3); p.text(150, 34, 'SPÄHWAGEN FENNEK', 24)
for i, t in enumerate(('Baujahr', 'Fahrgestell', 'Gewicht kg', 'Zul. Ges. kg', 'Achslast v/h')): p.text(20, 82 + 42 * i, t, 20, anchor='lm'); p.d.rectangle((150, 66 + 42 * i, 280, 98 + 42 * i), fill=(176, 178, 174))
p.done()
p = P('breaker', (44, 46, 46)); p.screws(14, nx=4)
for i in range(24): x, y = 40 + 53 * (i % 12), 60 + 120 * (i // 12); p.d.ellipse((x, y, x + 36, y + 36), fill=(12, 12, 12), outline=(150, 150, 150), width=3); p.text(x + 18, y + 18, str((5, 10, 15, 25)[i % 4]), 15); p.d.rectangle((x - 2, y + 46, x + 40, y + 66), fill=(180, 180, 172))
p.done()
FONT[0] = 1; HALF = [q // 2 for q in FULL]; im, em = im.resize(HALF, Image.BOX), em.resize(HALF, Image.BOX)
a = np.asarray(im, 'float32'); n = rng.standard_normal(a.shape[:2]); d = np.asarray(Image.fromarray(((n * 40 + 128).clip(0, 255)).astype('uint8')).filter(ImageFilter.GaussianBlur(12)), float) - 128
a = a * (1 + .012 * n + .02 * d / 3)[..., None]
# use: dust that settled, rubbed grime, fine scratches down to the metal
def soft(seed, r_, lo, hi):
    q = 0; g_ = np.random.default_rng(seed); k_ = 4; h_, b_ = a.shape[0] // k_, a.shape[1] // k_; fy, fx = np.fft.fftfreq(h_)[:, None], np.fft.rfftfreq(b_)
    for f_, w_ in ((2 * r_, 1), (r_ / 1.25, .55), (r_ / 3, .3)):      # clouds in three sizes, blurred: no squares
        n_ = np.fft.irfft2(np.fft.rfft2(g_.normal(0, 1, (h_, b_))) * np.exp(-2 * (math.pi * max(f_ / k_ / 2, .8)) ** 2 * (fx ** 2 + fy ** 2)), (h_, b_)); q = q + w_ * (n_ - n_.mean()) / n_.std()
    q = np.asarray(Image.fromarray(((q - q.mean()) / q.std()).astype('float32')).resize((a.shape[1], a.shape[0]), Image.BICUBIC), float); return ((q - lo) / (hi - lo)).clip(0, 1)
dust = (.08 + .16 * soft(31, 90, -.6, 1.8) + .10 * soft(32, 14, .2, 2.2))[..., None]; a = a * (1 - dust) + np.array((112, 100, 80)) * dust
a *= 1 - .24 * soft(33, 46, .5, 2.4)[..., None]
sc_ = Image.new('L', (2 * a.shape[1], 2 * a.shape[0])); sd = ImageDraw.Draw(sc_); g_ = np.random.default_rng(34)
for _ in range(420):
    x_, y_, w_, l_ = g_.uniform(0, 2048), g_.uniform(0, 2048), g_.uniform(-.5, .5) + (math.pi if g_.random() < .5 else 0) + (math.pi / 2 if g_.random() < .3 else 0), g_.exponential(26) + 5; sd.line((x_ * 4, y_ * 4, (x_ + l_ * math.cos(w_)) * 4, (y_ + l_ * math.sin(w_)) * 4), fill=int(g_.uniform(15, 80)), width=2)
sq = np.asarray(sc_.resize((a.shape[1], a.shape[0]), Image.BOX), float)[..., None] / 255; a = a * (1 - sq) + np.array((150, 150, 146)) * sq
Image.fromarray(np.dstack([a.clip(0, 255), np.full(a.shape[:2], 135) + d]).clip(0, 255).astype('uint8'), 'RGBA').save(f'{OUT}/Fennek_Interior_Panels_BCR.tif', compression='tiff_lzw'); em.save(f'{OUT}/Fennek_Interior_Panels_EM.tif', compression='tiff_lzw')
# ---- screens ----
def nz(w, h, s, lo, hi, p):
    f = np.hypot(np.fft.fftfreq(h, 1 / h)[:, None], np.fft.rfftfreq(w, 1 / w)[None]); q = np.where(f > 0, f, 1); n = np.fft.irfft2(np.fft.rfft2(np.random.default_rng(s).standard_normal((h, w))) * np.exp(-(q / hi) ** 4) * (f >= lo) * q ** -p, s=(h, w)); return (n - n.mean()) / n.std()
def crt(a, name):
    h, w = a.shape[:2]; y, x = np.mgrid[-1:1:h * 1j, -1:1:w * 1j]; v = 1 - .28 * (x ** 2 + y ** 2); v = v * (.93 + .07 * np.sin(np.arange(h) * np.pi))[:, None]; Image.fromarray((a * v[..., None]).clip(0, 255).astype('uint8')).save(f'{OUT}/{name}', compression='tiff_lzw')
def scene(w, h, seed, hz):
    """distant landscape: sky, tree line, field"""
    y = np.arange(h)[:, None] / h; ridge = hz - .045 * nz(w, 8, seed, 1, 60, 1.3)[0] / 3; g = 90 + 60 * y + 16 * nz(w, h, seed + 1, 2, 120, .8); t = 48 + 12 * nz(w, h, seed + 2, 10, 200, .5); return np.where(y < ridge, 178 - 60 * y, np.where(y < hz + .035, t, g))
g = scene(640, 512, 5, .36); r = Image.fromarray(np.dstack([g * .84, g * .92, g * .86]).clip(0, 255).astype('uint8')); d = ImageDraw.Draw(r)
for s in (-1, 1): d.line([(320 + s * 60, 230), (320 + s * 150, 380), (320 + s * 250, 505)], fill=(20, 26, 22), width=7)
for y, q in ((250, 72), (320, 114), (410, 174)): d.line((320 - q, y, 320 - q + 40, y), fill=(20, 26, 22), width=6); d.line((320 + q - 40, y, 320 + q, y), fill=(20, 26, 22), width=6)
crt(np.asarray(r, float), 'Fennek_Screen_Rear_EM.tif')
g = 255 - scene(1024, 768, 9, .45); r = Image.fromarray(np.dstack([g * .75] * 3).clip(0, 255).astype('uint8')); d = ImageDraw.Draw(r); W = (245, 245, 245)
for a_, b_ in (((512, 300), (512, 364)), ((512, 404), (512, 468)), ((400, 384), (492, 384)), ((532, 384), (624, 384))): d.line((*a_, *b_), fill=W, width=3)
d.rectangle((640, 372, 664, 386), fill=(250, 250, 250)); d.rectangle((632, 384, 676, 396), fill=(235, 235, 235)); d.text((40, 36), 'WBG  NFOV  WEISS HEISS', font=F(26), fill=W); d.text((40, 700), 'AZ 0372   EL +0012', font=F(26), fill=W); d.text((760, 700), 'E 4210 m', font=F(26), fill=W); crt(np.asarray(r, float), 'Fennek_Screen_Thermal_EM.tif')
# commander: day picture of the weapon station's sight with range, rounds and aiming mark
g = scene(1024, 768, 15, .42); r = Image.fromarray(np.dstack([g * .30, g * .34, g * .27]).clip(0, 255).astype('uint8')); d = ImageDraw.Draw(r); W = (150, 255, 140)
for a_, b_ in (((512, 250), (512, 356)), ((512, 412), (512, 560)), ((330, 384), (484, 384)), ((540, 384), (694, 384))): d.line((*a_, *b_), fill=W, width=4)
d.ellipse((508, 380, 516, 388), fill=W)
for q in range(1, 5): d.line((512 - 26 + 4 * q, 412 + 34 * q, 512 + 26 - 4 * q, 412 + 34 * q), fill=W, width=3); [d.line((512 + s_ * (60 + 34 * q), 374, 512 + s_ * (60 + 34 * q), 394), fill=W, width=3) for s_ in (-1, 1)]
d.rectangle((0, 0, 1024, 58), fill=(16, 22, 16)); d.rectangle((0, 706, 1024, 768), fill=(16, 22, 16)); d.text((24, 12), 'WAFFENSTATION   TAGSICHT   3x', font=F(30), fill=W); d.text((770, 12), 'GESICHERT', font=F(30), fill=(255, 190, 70)); d.text((24, 720), 'AZ 0372   EL +012', font=F(30), fill=W); d.text((440, 720), 'E 0600 m', font=F(30), fill=W); d.text((770, 720), 'LSR BEREIT', font=F(30), fill=W)
crt(np.asarray(r, float), 'Fennek_Screen_Weapon_EM.tif')
# ---- markings, alpha = coverage ----
S = 2; W, H_ = K['size']; m = Image.new('RGBA', (W * S, H_ * S), (128, 128, 128, 0)); d = ImageDraw.Draw(m); R = lambda k: [q * S for q in K[k]]
x, y, w, h = R('cross'); U = w / 2                         # traced from photo 01: dark cross between broad white edges
def arm(off, r0): return [(t, .175 + off + .185 * max(0, (t - .175) / .825) ** 1.6) for t in np.linspace(r0, 1, 30)]
for off, r0, c in ((.183, .37, (232, 232, 228, 255)), (0, .175, (38, 40, 46, 255))):
    e = arm(off, r0)
    for q in range(4):
        co, si = ((1, 0), (0, 1), (-1, 0), (0, -1))[q]; d.polygon([(x + U + (a * co - b * si) * U, y + U + (a * si + b * co) * U) for a, b in [(0, 0)] + e + [(a, -b) for a, b in reversed(e)]], fill=c)
x, y, w, h = R('tactical'); C = (232, 232, 226, 255); d.rectangle((x + 190, y + 90, x + 730, y + 430), outline=C, width=24); d.line((x + 200, y + 425, x + 720, y + 95), fill=C, width=22); d.text((x + 90, y + 400), '4', font=F(190), fill=C, anchor='mm'); d.text((x + 950, y + 400), 'L3', font=F(190), fill=C, anchor='mm'); d.line((x + 460, y + 20, x + 460, y + 90), fill=C, width=22)
x, y, w, h = R('shield'); C = (226, 214, 160, 255); d.rectangle((x + w // 2 - 50, y + 60, x + w // 2 + 50, y + h - 60), fill=C); d.rectangle((x + 60, y + h // 2 - 50, x + w - 60, y + h // 2 + 50), fill=C)
x, y, w, h = R('tyre'); d.rounded_rectangle((x + 10, y + 10, x + w - 10, y + h - 10), 20, fill=(52, 104, 70, 255)); d.text((x + w // 2, y + h // 2), '7,2 bar\n720 kPa', font=F(110), fill=(16, 30, 20, 255), anchor='mm', align='center')
x, y, w, h = R('winch'); T = lambda k: [(x + 196 + a * k, y + 236 + b * k) for a, b in ((0, -205), (178, 104), (-178, 104))]      # hand injury at the rope, type label
d.polygon(T(1.1), fill=(16, 16, 16, 255)); d.polygon(T(1), fill=(238, 196, 24, 255)); d.polygon(T(.86), fill=(16, 16, 16, 255)); d.polygon(T(.74), fill=(238, 196, 24, 255))
d.ellipse((x + 200, y + 220, x + 262, y + 282), fill=(16, 16, 16, 255)); d.line((x + 126, y + 226, x + 230, y + 226), fill=(16, 16, 16, 255), width=14); d.rounded_rectangle((x + 122, y + 246, x + 196, y + 284), 12, fill=(16, 16, 16, 255))
d.rectangle((x + 430, y + 24, x + 620, y + 376), fill=(24, 24, 26, 255)); d.rectangle((x + 520, y + 250, x + 600, y + 350), fill=(190, 190, 186, 255))
for i in range(8): d.line((x + 450, y + 50 + i * 24, x + 590 - 37 * (i % 3), y + 50 + i * 24), fill=(170, 170, 166, 255), width=7)
x, y, w, h = R('mlc'); C = (170, 180, 168, 255); d.ellipse((x + 14, y + 14, x + w - 14, y + h - 14), outline=C, width=30); d.text((x + w // 2, y + h // 2), '12', font=F(250), fill=C, anchor='mm')
m.resize((W, H_), Image.LANCZOS).save(f'{OUT}/Fennek_Markings_BCA.tif', compression='tiff_lzw')
