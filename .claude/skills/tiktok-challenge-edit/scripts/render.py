import json, math, subprocess, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter

import os
S = os.environ.get('WORK', os.getcwd()).rstrip('/') + '/'
W, H, FPS = 1080, 1920, 30
tr = json.load(open(S + 'track.json'))
T = tr['T']
N = len(T)
if len(sys.argv) > 1:
    FRAMES = [int(float(x) * FPS) for x in sys.argv[1].split(',')]
else:
    FRAMES = None

F_ANTON = S + 'fonts/f1.ttf'
F_MONT = S + 'fonts/f3.ttf'      # Montserrat 900
F_MONT8 = S + 'fonts/f2.ttf'     # Montserrat 800
F_ROBO = S + 'fonts/f4.ttf'
F_ROBOM = S + 'fonts/f5.ttf'
F_ARIMO = S + 'fonts/f6.ttf'
def font(p, s): return ImageFont.truetype(p, int(s))

# ---------------- timing (seconds) ----------------
HIT_NATION, HIT_VEREIN = 8.63, 13.20
REV_NATION, REV_VEREIN, REV_POS = HIT_NATION, HIT_VEREIN, 48.22
KAKAO1, THINK_END = 78.74, 82.70
KAKAO2, GOOGLE = 84.30, 86.82

# ---------------- helpers ----------------
def clamp(x, a=0., b=1.): return max(a, min(b, x))
def ease_out(x): x = clamp(x); return 1 - (1 - x) ** 3
def back(x):
    x = clamp(x); c1 = 1.70158; c3 = c1 + 1
    return 1 + c3 * (x - 1) ** 3 + c1 * (x - 1) ** 2

def rrect(size, r, fill, outline=None, width=0):
    im = Image.new('RGBA', size, (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle([0, 0, size[0] - 1, size[1] - 1], r, fill=fill, outline=outline, width=width)
    return im

def text_img(txt, fnt, fill=(255, 255, 255, 255), stroke=0, stroke_fill=(0, 0, 0, 255), shadow=True):
    d = ImageDraw.Draw(Image.new('RGBA', (1, 1)))
    b = d.textbbox((0, 0), txt, font=fnt, stroke_width=stroke)
    w, h = b[2] - b[0] + 12, b[3] - b[1] + 12
    im = Image.new('RGBA', (w, h), (0, 0, 0, 0))
    dd = ImageDraw.Draw(im)
    if shadow:
        sh = Image.new('RGBA', (w, h), (0, 0, 0, 0))
        ImageDraw.Draw(sh).text((6 - b[0], 9 - b[1]), txt, font=fnt, fill=(0, 0, 0, 150), stroke_width=stroke, stroke_fill=(0, 0, 0, 150))
        im = Image.alpha_composite(im, sh.filter(ImageFilter.GaussianBlur(3)))
        dd = ImageDraw.Draw(im)
    dd.text((6 - b[0], 6 - b[1]), txt, font=fnt, fill=fill, stroke_width=stroke, stroke_fill=stroke_fill)
    return im

def paste(canvas, im, cx, cy, scale=1.0, alpha=1.0, rot=0.0):
    if alpha <= 0.01 or scale <= 0.01: return
    if scale != 1.0:
        im = im.resize((max(1, int(im.width * scale)), max(1, int(im.height * scale))), Image.LANCZOS)
    if rot:
        im = im.rotate(rot, resample=Image.BICUBIC, expand=True)
    if alpha < 1:
        a = im.getchannel('A').point(lambda v: int(v * alpha))
        im = im.copy(); im.putalpha(a)
    canvas.alpha_composite(im, (int(cx - im.width / 2), int(cy - im.height / 2)))

def fit(im, w, h):
    r = min(w / im.width, h / im.height)
    return im.resize((int(im.width * r), int(im.height * r)), Image.LANCZOS)

# ---------------- sprites ----------------
# headline
def headline():
    f = font(F_ANTON, 96)
    a = text_img('ERRATE DEN ', f, stroke=6)
    b = text_img('FUSSBALLER', f, fill=(255, 212, 0, 255), stroke=6)
    im = Image.new('RGBA', (a.width + b.width - 12, max(a.height, b.height)), (0, 0, 0, 0))
    im.alpha_composite(a, (0, 0)); im.alpha_composite(b, (a.width - 12, 0))
    return im
HEAD = headline()
SUB = text_img('5 BÄLLE · 5 HINWEISE', font(F_MONT, 30), fill=(255, 255, 255, 235), stroke=3)

# German flag
def flag():
    w, h = 132, 88
    im = Image.new('RGBA', (w, h))
    d = ImageDraw.Draw(im)
    for i, c in enumerate([(0, 0, 0), (221, 0, 0), (255, 206, 0)]):
        d.rectangle([0, i * h / 3, w, (i + 1) * h / 3], fill=c + (255,))
    m = Image.new('L', (w, h), 0); ImageDraw.Draw(m).rounded_rectangle([0, 0, w - 1, h - 1], 10, fill=255)
    im.putalpha(m)
    out = Image.new('RGBA', (w + 8, h + 8)); out.alpha_composite(rrect((w + 8, h + 8), 13, (255, 255, 255, 255)))
    out.alpha_composite(im, (4, 4))
    return out
FLAG = flag()
VFB = fit(Image.open(S + 'dl/vfb.png').convert('RGBA'), 112, 118)
ST = text_img('ST', font(F_ANTON, 100), fill=(255, 255, 255, 255), stroke=5)
QM = text_img('?', font(F_ANTON, 96), fill=(255, 255, 255, 120), stroke=0, shadow=False)

CATS = ['FUSS', 'LIGA', 'VEREIN', 'POSITION', 'NATION']   # left -> right like the balls
CW, CHT, GAP = 156, 196, 14
X0 = (W - (5 * CW + 4 * GAP)) / 2
CY0 = 318
CARD_CX = [X0 + i * (CW + GAP) + CW / 2 for i in range(5)]
CAT_TXT = [text_img(c, font(F_MONT, 24 if c != 'POSITION' else 21), shadow=False) for c in CATS]
GREEN = (34, 197, 94, 255)
YELLOW = (255, 212, 0, 255)

def card(i, state_hit, content, flash):
    im = Image.new('RGBA', (CW + 20, CHT + 20))
    border = GREEN if state_hit else ((255, 212, 0, 255) if content is not None else (255, 255, 255, 90))
    base = rrect((CW, CHT), 24, (12, 16, 28, 175), outline=border, width=4 if (state_hit or content is not None) else 3)
    im.alpha_composite(base, (10, 10))
    # label strip
    lab = CAT_TXT[i]
    strip = rrect((CW - 16, 40), 14, (255, 255, 255, 40) if not state_hit else (34, 197, 94, 230))
    im.alpha_composite(strip, (18, 10 + CHT - 50))
    im.alpha_composite(lab, (int(10 + CW / 2 - lab.width / 2), int(10 + CHT - 30 - lab.height / 2)))
    if flash > 0:
        fl = rrect((CW, CHT), 24, (255, 255, 255, int(200 * flash)))
        im.alpha_composite(fl, (10, 10))
    return im

# pill label under balls
LAB_SPR = {}
def pill(txt, hit):
    key = (txt, hit)
    if key not in LAB_SPR:
        t = text_img(txt, font(F_MONT, 22), shadow=False)
        w, h = t.width + 18, 38
        im = rrect((w, h), 19, GREEN if hit else (10, 14, 24, 185), outline=(255, 255, 255, 200) if not hit else (255, 255, 255, 255), width=2)
        im.alpha_composite(t, (int(w / 2 - t.width / 2), int(h / 2 - t.height / 2)))
        LAB_SPR[key] = im
    return LAB_SPR[key]
TREFFER = text_img('TREFFER!', font(F_ANTON, 64), fill=(34, 230, 110, 255), stroke=5)

BASE = [(66, 393), (118, 396), (162, 398), (201, 400), (246, 404)]
HEAD_R = (243, 267)   # right person's head in base (360x640) coords

# cocoa thought bubble
def bubble():
    w, h = 420, 330
    im = Image.new('RGBA', (w, h + 120))
    d = ImageDraw.Draw(im)
    d.ellipse([0, 0, w, h], fill=(255, 255, 255, 245), outline=(30, 30, 30, 255), width=5)
    for (x, y, r) in [(300, h + 10, 28), (345, h + 70, 17), (370, h + 105, 10)]:
        d.ellipse([x - r, y - r, x + r, y + r], fill=(255, 255, 255, 245), outline=(30, 30, 30, 255), width=4)
    return im
BUBBLE = bubble()
def cocoa_img():
    Z=4; w,h=260*Z,240*Z
    im=Image.new('RGBA',(w,h)); d=ImageDraw.Draw(im)
    ol=(40,25,15,255)
    # steam
    for k,x in enumerate((95,130,165)):
        pts=[(x*Z+18*Z*math.sin(j/6+k), (70-j*1.1)*Z) for j in range(0,60)]
        d.line(pts,fill=(200,200,200,230),width=7*Z,joint='curve')
    # handle
    d.ellipse([170*Z,110*Z,240*Z,190*Z],outline=ol,width=8*Z)
    d.ellipse([175*Z,115*Z,235*Z,185*Z],outline=(200,60,50,255),width=10*Z)
    # mug body
    d.rounded_rectangle([40*Z,80*Z,200*Z,230*Z],22*Z,fill=(214,64,52,255),outline=ol,width=5*Z)
    # cocoa surface
    d.ellipse([40*Z,62*Z,200*Z,104*Z],fill=(214,64,52,255),outline=ol,width=5*Z)
    d.ellipse([52*Z,68*Z,188*Z,98*Z],fill=(110,60,30,255))
    # cream
    for (x,y,r) in [(80,72,20),(105,64,24),(135,62,24),(160,72,20),(120,78,20)]:
        d.ellipse([(x-r)*Z,(y-r)*Z,(x+r)*Z,(y+r)*Z],fill=(255,250,240,255),outline=(220,210,200,255),width=2*Z)
    d.ellipse([112*Z,40*Z,132*Z,60*Z],fill=(170,20,40,255))  # cherry
    # label
    f=font(F_ANTON,40*Z)
    tw=d.textlength('KAKAO',font=f)
    d.text((120*Z-tw/2,135*Z),'KAKAO',font=f,fill=(255,255,255,255),stroke_width=2*Z,stroke_fill=ol)
    return im.resize((w//Z,h//Z),Image.LANCZOS)
COCOA = cocoa_img()
KAKAO_TXT = text_img('KAKAO?! ☕' if False else 'KAKAO?!', font(F_ANTON, 56), fill=(120, 72, 40, 255), stroke=4, stroke_fill=(255, 255, 255, 255))

def gear(r_out, teeth=10, col=(90, 90, 100, 255)):
    sz = int(r_out * 2 + 4)
    im = Image.new('RGBA', (sz * 4, sz * 4))
    d = ImageDraw.Draw(im)
    c = sz * 2; R = r_out * 4; r_in = R * 0.78
    pts = []
    for k in range(teeth * 4):
        a = 2 * math.pi * k / (teeth * 4)
        rr = R if (k % 4) in (1, 2) else r_in
        pts.append((c + rr * math.cos(a), c + rr * math.sin(a)))
    d.polygon(pts, fill=col, outline=(30, 30, 30, 255))
    d.ellipse([c - R * 0.32, c - R * 0.32, c + R * 0.32, c + R * 0.32], fill=(255, 255, 255, 0))
    hole = Image.new('L', im.size, 255); ImageDraw.Draw(hole).ellipse([c - R * 0.3, c - R * 0.3, c + R * 0.3, c + R * 0.3], fill=0)
    a = Image.fromarray(np.minimum(np.array(im.getchannel('A')), np.array(hole)))
    im.putalpha(a)
    return im.resize((sz, sz), Image.LANCZOS)
GEAR1 = gear(46, 10, (120, 120, 132, 255))
GEAR2 = gear(32, 8, (255, 190, 40, 255))
QMARK = text_img('?', font(F_ANTON, 70), fill=(255, 60, 60, 255), stroke=4)

# Cacau photo card
def cacau_card():
    ph = Image.open(S + 'dl/cacau.jpg').convert('RGB')
    ph = ph.crop((60, 40, 470, 600))
    ph = ph.resize((400, int(400 * ph.height / ph.width)), Image.LANCZOS)
    w, h = ph.width + 24, ph.height + 24 + 92
    im = rrect((w, h), 20, (255, 255, 255, 255))
    im.alpha_composite(ph.convert('RGBA'), (12, 12))
    name = text_img('CACAU', font(F_ANTON, 64), fill=(20, 20, 20, 255), shadow=False)
    im.alpha_composite(name, (int(w / 2 - name.width / 2), ph.height + 12))
    sub = text_img('VfB-Legende · Stürmer', font(F_MONT, 22), fill=(200, 16, 46, 255), shadow=False)
    im.alpha_composite(sub, (int(w / 2 - sub.width / 2), ph.height + 12 + 62))
    sh = Image.new('RGBA', (w + 60, h + 60)); sh.alpha_composite(rrect((w, h), 20, (0, 0, 0, 150)), (30, 40))
    sh = sh.filter(ImageFilter.GaussianBlur(14)); sh.alpha_composite(im, (30, 30))
    return sh
CACAU = cacau_card()

# Google-style search card
G_COLORS = [(66, 133, 244), (234, 67, 53), (251, 188, 5), (66, 133, 244), (52, 168, 83), (234, 67, 53)]
def google_card(typed, show_result):
    w, h = 860, 760 if show_result else 210
    im = rrect((w, h), 28, (255, 255, 255, 255))
    d = ImageDraw.Draw(im)
    fg = font(F_ROBOM, 58); x = 40
    for ch, c in zip('Google', G_COLORS):
        d.text((x, 22), ch, font=fg, fill=c + (255,)); x += d.textlength(ch, font=fg)
    # search bar
    d.rounded_rectangle([36, 112, w - 36, 184], 36, fill=(255, 255, 255, 255), outline=(218, 220, 224, 255), width=3)
    ic = 74; d.ellipse([ic - 12, 136, ic + 8, 156], outline=(154, 160, 166, 255), width=4); d.line([ic + 5, 153, ic + 14, 162], fill=(154, 160, 166, 255), width=4)
    d.text((104, 126), typed, font=font(F_ARIMO, 36), fill=(32, 33, 36, 255))
    if not show_result:
        tw = d.textlength(typed, font=font(F_ARIMO, 36))
        d.line([108 + tw, 130, 108 + tw, 170], fill=(32, 33, 36, 255), width=3)
    if show_result:
        y0 = 214
        d.line([36, y0, w - 36, y0], fill=(232, 234, 237, 255), width=2)
        ph = Image.open(S + 'dl/cacau.jpg').convert('RGB').crop((150, 90, 420, 400))
        ph = ph.resize((230, int(230 * ph.height / ph.width)), Image.LANCZOS)
        m = Image.new('L', ph.size, 0); ImageDraw.Draw(m).rounded_rectangle([0, 0, ph.width - 1, ph.height - 1], 18, fill=255)
        php = ph.convert('RGBA'); php.putalpha(m)
        im.alpha_composite(php, (w - 36 - ph.width, y0 + 30))
        d.text((40, y0 + 26), 'Cacau', font=font(F_ARIMO, 64), fill=(32, 33, 36, 255))
        d.text((40, y0 + 108), 'Ehemaliger Fußballspieler', font=font(F_ARIMO, 30), fill=(95, 99, 104, 255))
        facts = [('Position:', 'Stürmer'), ('Verein:', 'VfB Stuttgart (2003–2014)'), ('Nationalteam:', 'Deutschland (23 Spiele)'), ('Erfolg:', 'Deutscher Meister 2007')]
        fb = font(F_ROBOM, 28); fr = font(F_ARIMO, 28)
        yy = y0 + 300
        for k, v in facts:
            d.text((40, yy), k, font=fb, fill=(32, 33, 36, 255))
            kw = d.textlength(k + ' ', font=fb)
            d.text((40 + kw, yy), v, font=fr, fill=(77, 81, 86, 255))
            yy += 50
        d.text((40, yy + 14), 'de.wikipedia.org › wiki › Cacau', font=font(F_ARIMO, 24), fill=(26, 13, 171, 255))
    sh = Image.new('RGBA', (w + 60, h + 60)); sh.alpha_composite(rrect((w, h), 28, (0, 0, 0, 140)), (30, 40))
    sh = sh.filter(ImageFilter.GaussianBlur(16)); sh.alpha_composite(im, (30, 30))
    return sh
G_CACHE = {}

# ---------------- per frame ----------------
def tf(i, p):
    s, tx, ty = T[min(i, N - 1)]
    return ((s * p[0] + tx) * 3, (s * p[1] + ty) * 3, s)


# ======== v3 additions ========
SS = 4
def bubble2():
    Z = SS; w, h = 560, 490
    im = Image.new('RGBA', (w * Z, h * Z)); d = ImageDraw.Draw(im)
    ol = (30, 30, 30, 255)
    d.ellipse([20 * Z, 0, 540 * Z, 380 * Z], fill=(255, 255, 255, 245), outline=ol, width=5 * Z)
    for (x, y, r) in [(300, 410, 26), (287, 456, 15), (277, 482, 8)]:
        d.ellipse([(x - r) * Z, (y - r) * Z, (x + r) * Z, (y + r) * Z], fill=(255, 255, 255, 245), outline=ol, width=4 * Z)
    return im.resize((w, h), Image.LANCZOS)
BUB2 = bubble2()

def drink(kind):
    Z = SS; w, h = 240, 250
    im = Image.new('RGBA', (w * Z, h * Z)); d = ImageDraw.Draw(im)
    ol = (40, 40, 50, 255)
    P = lambda pts: [(x * Z, y * Z) for x, y in pts]
    if kind == 'wasser':
        d.polygon(P([(60, 20), (180, 20), (165, 235), (75, 235)]), fill=(225, 240, 250, 200))
        d.polygon(P([(66, 90), (174, 90), (165, 235), (75, 235)]), fill=(120, 190, 240, 255))
        d.ellipse(P([(66, 80), (174, 100)]), fill=(170, 215, 248, 255))
        for (x, y, r) in [(100, 200, 5), (130, 170, 4), (115, 140, 6), (145, 210, 4), (95, 120, 3)]:
            d.ellipse(P([(x - r, y - r), (x + r, y + r)]), outline=(255, 255, 255, 255), width=2 * Z)
        d.line(P([(78, 35), (88, 220)]), fill=(255, 255, 255, 220), width=7 * Z)
        d.polygon(P([(60, 20), (180, 20), (165, 235), (75, 235)]), outline=ol, width=5 * Z)
        d.line(P([(60, 20), (180, 20)]), fill=ol, width=5 * Z)
    elif kind == 'tee':
        for k, x in enumerate((95, 125, 155)):
            pts = [(x + 12 * math.sin(j / 5 + k), 75 - j) for j in range(0, 55)]
            d.line(P(pts), fill=(190, 190, 190, 230), width=6 * Z, joint='curve')
        d.ellipse(P([(20, 200), (220, 245)]), fill=(240, 240, 245, 255), outline=ol, width=4 * Z)
        d.ellipse(P([(165, 120), (225, 185)]), outline=ol, width=14 * Z)
        d.ellipse(P([(165, 120), (225, 185)]), outline=(90, 170, 120, 255), width=8 * Z)
        d.chord(P([(45, 30), (195, 225)]), 0, 180, fill=(90, 170, 120, 255), outline=ol, width=5 * Z)
        d.rectangle(P([(45, 95), (195, 128)]), fill=(90, 170, 120, 255))
        d.line(P([(45, 95), (45, 128)]), fill=ol, width=5 * Z); d.line(P([(195, 95), (195, 128)]), fill=ol, width=5 * Z)
        d.ellipse(P([(45, 80), (195, 112)]), fill=(180, 110, 40, 255), outline=ol, width=5 * Z)
        d.line(P([(150, 92), (172, 140)]), fill=(250, 250, 250, 255), width=3 * Z)
        d.rectangle(P([(160, 140), (186, 168)]), fill=(250, 210, 60, 255), outline=ol, width=3 * Z)
    elif kind == 'eistee':
        d.polygon(P([(70, 25), (170, 25), (160, 240), (80, 240)]), fill=(230, 240, 250, 200))
        d.polygon(P([(73, 60), (167, 60), (160, 240), (80, 240)]), fill=(225, 130, 40, 255))
        for (x, y, r) in [(100, 90, 17), (138, 105, 16), (112, 140, 16), (145, 160, 14)]:
            d.rounded_rectangle(P([(x - r, y - r), (x + r, y + r)]), 5 * Z, fill=(240, 250, 255, 190), outline=(255, 255, 255, 255), width=2 * Z)
        d.line(P([(140, 0), (125, 200)]), fill=(235, 60, 80, 255), width=9 * Z)
        d.pieslice(P([(140, 0), (210, 70)]), 90, 270, fill=(250, 230, 60, 255), outline=ol, width=4 * Z)
        d.ellipse(P([(70, 52), (170, 68)]), fill=(240, 160, 70, 255))
        d.polygon(P([(70, 25), (170, 25), (160, 240), (80, 240)]), outline=ol, width=5 * Z)
    return im.resize((w, h), Image.LANCZOS)

def drink_card(kind, label):
    w, h = 300, 380
    c = rrect((w, h), 30, (255, 255, 255, 250), outline=(20, 20, 30, 255), width=5)
    dr = drink(kind); c.alpha_composite(dr, (int(w / 2 - dr.width / 2), 22))
    tx = text_img(label, font(F_ANTON, 58), fill=(25, 25, 35, 255), shadow=False)
    c.alpha_composite(tx, (int(w / 2 - tx.width / 2), h - 92))
    out = Image.new('RGBA', (w + 50, h + 50)); out.alpha_composite(rrect((w, h), 30, (0, 0, 0, 140)), (25, 35))
    out = out.filter(ImageFilter.GaussianBlur(10)); out.alpha_composite(c, (25, 25))
    return out
DRINKS = [(53.70, drink_card('wasser', 'WASSER?')), (54.54, drink_card('tee', 'TEE?')), (56.00, drink_card('eistee', 'EISTEE?'))]
DRINK_X = [205, 540, 875]
DRINK_END = 58.4
def xmark():
    Z = SS; im = Image.new('RGBA', (200 * Z, 200 * Z)); d = ImageDraw.Draw(im)
    for (a1, b1) in [((30, 30), (170, 170)), ((170, 30), (30, 170))]:
        d.line([(a1[0] * Z, a1[1] * Z), (b1[0] * Z, b1[1] * Z)], fill=(255, 255, 255, 255), width=38 * Z)
    for (a1, b1) in [((30, 30), (170, 170)), ((170, 30), (30, 170))]:
        d.line([(a1[0] * Z, a1[1] * Z), (b1[0] * Z, b1[1] * Z)], fill=(230, 40, 40, 255), width=26 * Z)
    return im.resize((200, 200), Image.LANCZOS)
XMARK = xmark()

def cacau_card2():
    ph = Image.open(S + 'dl/cacau.jpg').convert('RGB').crop((40, 20, 480, 600))
    ph = ph.resize((300, int(300 * ph.height / ph.width)), Image.LANCZOS)   # 300x395
    w, h = 820, ph.height + 30
    im = rrect((w, h), 26, (255, 255, 255, 255))
    m = Image.new('L', ph.size, 0); ImageDraw.Draw(m).rounded_rectangle([0, 0, ph.width - 1, ph.height - 1], 18, fill=255)
    php = ph.convert('RGBA'); php.putalpha(m); im.alpha_composite(php, (15, 15))
    d = ImageDraw.Draw(im); x0 = 345
    d.text((x0, 40), 'CACAU', font=font(F_ANTON, 120), fill=(20, 20, 20, 255))
    d.rounded_rectangle([x0, 205, x0 + 300, 255], 12, fill=(200, 16, 46, 255))
    d.text((x0 + 14, 212), 'VfB-LEGENDE', font=font(F_MONT, 30), fill=(255, 255, 255, 255))
    d.text((x0, 280), 'Stürmer · Deutschland', font=font(F_MONT8, 30), fill=(60, 60, 70, 255))
    v = fit(Image.open(S + 'dl/vfb.png').convert('RGBA'), 70, 80); im.alpha_composite(v, (w - 100, 40))
    sh = Image.new('RGBA', (w + 60, h + 60)); sh.alpha_composite(rrect((w, h), 26, (0, 0, 0, 150)), (30, 40))
    sh = sh.filter(ImageFilter.GaussianBlur(14)); sh.alpha_composite(im, (30, 30))
    return sh
CACAU2 = cacau_card2()

def google_card2(typed, show_result):
    w, h = 900, 330 if show_result else 110
    im = rrect((w, h), 26, (255, 255, 255, 255)); d = ImageDraw.Draw(im)
    fg = font(F_ROBOM, 50); x = 30
    for ch, c in zip('Google', G_COLORS):
        d.text((x, 20), ch, font=fg, fill=c + (255,)); x += d.textlength(ch, font=fg)
    bx0 = 230
    d.rounded_rectangle([bx0, 22, w - 26, 88], 33, fill=(255, 255, 255, 255), outline=(218, 220, 224, 255), width=3)
    ic = bx0 + 34; d.ellipse([ic - 11, 43, ic + 8, 62], outline=(154, 160, 166, 255), width=4); d.line([ic + 5, 59, ic + 13, 67], fill=(154, 160, 166, 255), width=4)
    fa = font(F_ARIMO, 34)
    d.text((bx0 + 62, 35), typed, font=fa, fill=(32, 33, 36, 255))
    if not show_result:
        tw = d.textlength(typed, font=fa); d.line([bx0 + 66 + tw, 36, bx0 + 66 + tw, 76], fill=(32, 33, 36, 255), width=3)
    if show_result:
        y0 = 106
        d.line([26, y0, w - 26, y0], fill=(232, 234, 237, 255), width=2)
        ph = Image.open(S + 'dl/cacau.jpg').convert('RGB').crop((150, 90, 420, 400))
        ph = ph.resize((170, int(170 * ph.height / ph.width)), Image.LANCZOS)
        m = Image.new('L', ph.size, 0); ImageDraw.Draw(m).rounded_rectangle([0, 0, ph.width - 1, ph.height - 1], 16, fill=255)
        php = ph.convert('RGBA'); php.putalpha(m); im.alpha_composite(php, (w - 26 - ph.width, y0 + 14))
        d.text((30, y0 + 10), 'Cacau', font=font(F_ARIMO, 52), fill=(32, 33, 36, 255))
        d.text((30, y0 + 72), 'Ehemaliger Fußballspieler', font=font(F_ARIMO, 26), fill=(95, 99, 104, 255))
        fb = font(F_ROBOM, 25); fr = font(F_ARIMO, 25); yy = y0 + 112
        for k, v in [('Position:', 'Stürmer'), ('Verein:', 'VfB Stuttgart (2003–2014)'), ('Nationalteam:', 'Deutschland (23 Spiele)')]:
            d.text((30, yy), k, font=fb, fill=(32, 33, 36, 255))
            d.text((30 + d.textlength(k + ' ', font=fb), yy), v, font=fr, fill=(77, 81, 86, 255)); yy += 34
    sh = Image.new('RGBA', (w + 60, h + 60)); sh.alpha_composite(rrect((w, h), 26, (0, 0, 0, 140)), (30, 40))
    sh = sh.filter(ImageFilter.GaussianBlur(14)); sh.alpha_composite(im, (30, 30))
    return sh

def nt_card():
    ph = Image.open(S + 'dl/nt.jpg').convert('RGB').crop((0, 30, 960, 610))
    ph = ph.resize((700, int(700 * ph.height / ph.width)), Image.LANCZOS)
    w, h = ph.width + 16, ph.height + 16
    im = rrect((w, h), 24, (255, 255, 255, 255))
    m = Image.new('L', ph.size, 0); ImageDraw.Draw(m).rounded_rectangle([0, 0, ph.width - 1, ph.height - 1], 18, fill=255)
    php = ph.convert('RGBA'); php.putalpha(m); im.alpha_composite(php, (8, 8))
    # bottom gradient + caption
    g = Image.new('RGBA', ph.size, (0, 0, 0, 0)); gd = ImageDraw.Draw(g)
    for y in range(ph.height - 130, ph.height):
        gd.line([0, y, ph.width, y], fill=(0, 0, 0, int(200 * (y - ph.height + 130) / 130)))
    g.putalpha(Image.fromarray(np.minimum(np.array(g.getchannel('A')), np.array(m))))
    im.alpha_composite(g, (8, 8))
    tx = text_img('DEUTSCHE NATIONALMANNSCHAFT', font(F_ANTON, 50), stroke=3)
    fl = FLAG.resize((66, 46), Image.LANCZOS)
    tot = fl.width + 14 + tx.width
    x0 = int(w / 2 - tot / 2); yb = h - 70
    im.alpha_composite(fl, (x0, yb - 2)); im.alpha_composite(tx, (x0 + fl.width + 14, yb - 14))
    sh = Image.new('RGBA', (w + 60, h + 60)); sh.alpha_composite(rrect((w, h), 24, (0, 0, 0, 150)), (30, 40))
    sh = sh.filter(ImageFilter.GaussianBlur(14)); sh.alpha_composite(im, (30, 30))
    return sh
NTC = nt_card()
NT_IN, NT_OUT = 35.90, 39.70
HIDE = [(NT_IN - 0.25, NT_OUT), (53.45, DRINK_END + 0.2), (KAKAO1 - 0.25, 999)]
def hud_vis(t):
    v = 1.0
    for a0, a1 in HIDE:
        if a0 - 0.25 <= t <= a1 + 0.25:
            v = min(v, max(clamp((a0 - t) / 0.25), clamp((t - a1) / 0.25)))
    return v
TOP = 190   # top safe edge (below TikTok tabs)

def draw(i):
    t = i / FPS
    cv = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    # --- headline (gone after 5 s)
    a = ease_out(t / 0.35) * (1 - clamp((t - 4.75) / 0.3))
    if a > 0:
        paste(cv, HEAD, W / 2, 236, scale=(1 + 0.35 * (1 - back(t / 0.4))) * (1 - 0.15 * clamp((t - 4.75) / 0.3)), alpha=a)
    # --- HUD cards
    hv = hud_vis(t)
    cy0 = CY0 - 118 * ease_out((t - 4.8) / 0.4)
    for k in range(5):
        if hv <= 0.01: break
        st = 0.55 + 0.1 * k
        p = (t - st) / 0.35
        if p <= 0: continue
        hit = (k == 4 and t >= HIT_NATION) or (k == 2 and t >= HIT_VEREIN)
        rev = {4: REV_NATION, 2: REV_VEREIN, 3: REV_POS}.get(k)
        content = None; cp = 0
        if rev is not None and t >= rev:
            content = {4: FLAG, 2: VFB, 3: ST}[k]; cp = (t - rev) / 0.4
        flash = 0
        for ev in ([rev] if rev else []):
            if ev <= t < ev + 0.35: flash = 1 - (t - ev) / 0.35
        c = card(k, hit, content, flash)
        cx, cy = CARD_CX[k], cy0 + CHT / 2
        pulse = 1.0
        if rev and rev <= t < rev + 0.5: pulse = 1 + 0.18 * math.sin(math.pi * (t - rev) / 0.5)
        sc = back(p) * pulse * (0.85 + 0.15 * hv)
        paste(cv, c, cx, cy, scale=sc, alpha=hv)
        inner_cy = cy0 + 10 + (CHT - 56) / 2 + 4
        if content is not None:
            paste(cv, content, cx, inner_cy, scale=back(cp) * pulse * (0.9 if content is ST else 1.0) * (0.85 + 0.15 * hv), alpha=hv)
        elif p >= 1:
            paste(cv, QM, cx, inner_cy, scale=pulse, alpha=hv)
    # --- labels under the balls
    show_labels = not (KAKAO2 - 0.05 <= t)
    la = ease_out((t - 1.2) / 0.4)
    if show_labels and la > 0:
        for k in range(5):
            x, y, s = tf(i, BASE[k])
            if x < 60 or x > 1020: continue
            hit = (k == 4 and t >= HIT_NATION) or (k == 2 and t >= HIT_VEREIN)
            sp = pill(CATS[k], hit)
            sc = min(1.25, 0.95 + 0.3 * (s - 1))
            off = (22 + (44 if k % 2 == 1 else 0)) * sc
            yy = y + 10 * s + off
            if k % 2 == 1:
                ImageDraw.Draw(cv).line([x, y + 8 * s, x, yy - 16 * sc], fill=(255, 255, 255, int(200 * la)), width=3)
            paste(cv, sp, x, yy, scale=sc * (0.8 + 0.2 * la), alpha=la)
    # --- TREFFER pop over the hit cone
    for k, ev in ((4, HIT_NATION), (2, HIT_VEREIN)):
        if ev <= t < ev + 1.1:
            x, y, s = tf(i, BASE[k])
            p = (t - ev)
            al = 1 if p < 0.8 else 1 - (p - 0.8) / 0.3
            paste(cv, TREFFER, min(max(x, 170), 910), y - 140 * s - 40 * ease_out(p / 1.1), scale=back(p / 0.3), alpha=al, rot=6)
    # --- German national team photo
    if NT_IN <= t < NT_OUT + 0.3:
        p = (t - NT_IN) / 0.4
        out = 1 - clamp((t - NT_OUT) / 0.3)
        paste(cv, NTC, W / 2, TOP + NTC.height / 2 - 28, scale=back(p) * (0.7 + 0.3 * out), alpha=out, rot=2 * (1 - ease_out(p)))
    # --- drinks (Wasser / Tee / Eistee) in the sky
    for j, (t0, spr) in enumerate(DRINKS):
        if t0 <= t < DRINK_END + 0.3:
            p = (t - t0) / 0.35
            out = 1 - clamp((t - DRINK_END) / 0.3)
            wob = 3 * math.sin((t - t0) * 3 + j)
            cy = TOP + spr.height / 2 - 20
            paste(cv, spr, DRINK_X[j], cy, scale=back(p) * (0.6 + 0.4 * out), alpha=out, rot=wob + (-4, 3, -2)[j])
            nxt = DRINKS[j + 1][0] if j + 1 < len(DRINKS) else None
            if nxt and t >= nxt:
                q = (t - nxt) / 0.3
                paste(cv, XMARK, DRINK_X[j], cy - 10, scale=back(q) * 0.9 * (0.6 + 0.4 * out), alpha=out)
    # --- Kakao thought bubble over the right person's head
    if KAKAO1 <= t < THINK_END + 0.25:
        hx, hy, s = tf(i, HEAD_R)
        tail_y = hy - 40 * s
        p = (t - KAKAO1) / 0.35
        out = 1 - clamp((t - THINK_END) / 0.25)
        fitsc = min(1.0, (tail_y - TOP) / BUB2.height)
        sc = back(p) * out * fitsc
        cx = min(max(hx + 5, 300), 780)
        cy = tail_y - (BUB2.height / 2) * sc
        paste(cv, BUB2, cx, cy, scale=sc)
        ccx, ccy = cx, cy - 55 * sc
        if t < KAKAO1 + 0.6:
            paste(cv, COCOA, ccx, ccy - 40 * sc, scale=sc)
            paste(cv, KAKAO_TXT, ccx, ccy + 118 * sc, scale=sc)
        else:
            q = clamp((t - KAKAO1 - 0.6) / 0.3)
            paste(cv, COCOA, ccx - 150 * q * sc, ccy - (40 + 50 * q) * sc, scale=sc * (1 - 0.55 * q))
            tt = t - KAKAO1
            jit = 5 * math.sin(tt * 55) * sc
            paste(cv, GEAR1, ccx + 10 * sc + jit, ccy + 10 * sc, scale=sc * 1.3, rot=-tt * 260)
            paste(cv, GEAR2, ccx + 120 * sc - jit, ccy - 60 * sc, scale=sc * 1.2, rot=tt * 380)
            paste(cv, GEAR2, ccx - 95 * sc + jit, ccy + 95 * sc, scale=sc, rot=tt * 330)
            for j in range(3):
                ph = (tt * 2.2 + j / 3) % 1
                paste(cv, QMARK, ccx + (150 + 35 * j) * sc, ccy + (30 - 140 * ph) * sc, scale=sc * (0.6 + 0.3 * ph), alpha=(1 - ph) * out)
    # --- Cacau card (sky, above heads)
    if KAKAO2 <= t < GOOGLE + 0.2:
        p = (t - KAKAO2) / 0.4
        out = 1 - clamp((t - GOOGLE) / 0.1)
        paste(cv, CACAU2, W / 2, TOP + CACAU2.height / 2 - 25, scale=back(p) * 0.98, alpha=out, rot=-2 + 3 * (1 - ease_out(p)))
        if t - KAKAO2 < 0.15:
            cv.alpha_composite(Image.new('RGBA', (W, H), (255, 255, 255, int(150 * (1 - (t - KAKAO2) / 0.15)))))
    # --- Google card
    if t >= GOOGLE:
        tt = t - GOOGLE
        word = 'Cacau'
        n = int(clamp((tt - 0.2) / 0.5) * len(word) + 0.0001)
        typed = word[:n]; res = tt >= 0.85
        key = (typed, res)
        if key not in G_CACHE: G_CACHE[key] = google_card2(typed, res)
        g = G_CACHE[key]
        p = tt / 0.3
        paste(cv, g, W / 2, TOP + g.height / 2 - 25, scale=0.6 + 0.4 * back(p), alpha=ease_out(p))
    return cv

if FRAMES:
    for f in FRAMES:
        im = Image.open(S + 'frames/tmp_bg.png') if False else None
        bg = subprocess.run(['ffmpeg', '-v', 'error', '-ss', str(f / FPS), '-i', S + 'cfr.mp4', '-frames:v', '1', '-f', 'rawvideo', '-pix_fmt', 'rgba', '-'], capture_output=True).stdout
        bgi = Image.frombytes('RGBA', (W, H), bg)
        bgi.alpha_composite(draw(f))
        bgi.convert('RGB').resize((540, 960)).save(S + f'frames/prev_{f/FPS:.2f}.png')
    sys.exit()

ff = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgba', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
                       '-c:v', 'qtrle', S + 'overlay.mov'], stdin=subprocess.PIPE)
for i in range(N):
    ff.stdin.write(draw(i).tobytes())
    if i % 300 == 0: print(i, flush=True)
ff.stdin.close(); ff.wait()
