#!/usr/bin/env python3
"""NEWS-29 entry renderer — Python + Pillow, measured boxes, 2048x2048."""
import json, os, textwrap
from PIL import Image, ImageDraw, ImageFont

W = H = 2048
CREAM = (255, 255, 255)
CREAM2 = (255, 255, 255)
NAVY = (16, 32, 56)
NAVY2 = (10, 34, 64)
NAVY3 = (28, 36, 64)
CRIMSON = (158, 26, 46)
BADGE = (178, 16, 42)
GOLD = (214, 158, 58)
GOLD2 = (150, 108, 28)
GREY = (84, 78, 66)
DARK = (30, 32, 50)
CLAIM = (116, 44, 34)

FD = "/usr/share/fonts/truetype/dejavu/"
def F(name, size):
    p = os.path.join(FD, name)
    return ImageFont.truetype(p, size) if os.path.exists(p) else ImageFont.truetype(os.path.join(FD, "DejaVuSans-Bold.ttf"), size)

SERIF_B = lambda s: F("DejaVuSerif-Bold.ttf", s)
SERIF = lambda s: F("DejaVuSerif.ttf", s)
SERIF_BI = lambda s: F("DejaVuSerif-BoldItalic.ttf", s) if os.path.exists(FD+"DejaVuSerif-BoldItalic.ttf") else F("DejaVuSerif-Bold.ttf", s)
SANS_B = lambda s: F("DejaVuSans-Bold.ttf", s)
SANS = lambda s: F("DejaVuSans.ttf", s)

LOG = []
def wrap(draw, text, font, maxw):
    words = text.split(); lines, cur = [], ""
    for wd in words:
        t = (cur + " " + wd).strip()
        if draw.textlength(t, font=font) <= maxw or not cur:
            cur = t
        else:
            lines.append(cur); cur = wd
    if cur: lines.append(cur)
    return lines

def textbox(draw, name, text, font, x, y, maxw, fill, lh=None, align="left", max_lines=None):
    lines = wrap(draw, text, font, maxw)
    if max_lines: lines = lines[:max_lines]
    lh = lh or int(font.size * 1.22)
    for i, ln in enumerate(lines):
        xx = x
        if align == "center":
            xx = x + (maxw - draw.textlength(ln, font=font)) / 2
        draw.text((xx, y + i * lh), ln, font=font, fill=fill)
    bottom = y + len(lines) * lh
    LOG.append({"box": name, "lines": len(lines), "last_bottom": bottom, "text": text[:80]})
    return bottom

def pill(draw, x, y, text, font, bg, fg=(255,255,255)):
    tw = draw.textlength(text, font=font)
    w = int(tw + 22); h = font.size + 14
    draw.rounded_rectangle([x, y, x + w, y + h], radius=h//2, fill=bg)
    draw.text((x + 11, y + 6), text, font=font, fill=fg)
    return w, h

def badge_pill(draw, x, y, w, h, num, status):
    # badge top-left, pill top-right — inside illustration, small, clear of centre
    r = 24
    draw.ellipse([x + 8, y + 8, x + 8 + 2*r, y + 8 + 2*r], fill=BADGE, outline=(255,255,255), width=3)
    f = SANS_B(28)
    t = str(num)
    draw.text((x + 8 + r - draw.textlength(t, font=f)/2, y + 8 + 11), t, font=f, fill=(255,255,255))
    bg = CLAIM if status == "CLAIM" else NAVY
    pf = SANS_B(20)
    tw = draw.textlength(status, font=pf)
    pw = int(tw + 20); ph = 32
    draw.rounded_rectangle([x + w - pw - 8, y + 8, x + w - 8, y + 8 + ph], radius=16, fill=bg)
    draw.text((x + w - pw - 8 + 10, y + 8 + 6), status, font=pf, fill=(255,255,255))

import math

def person(d, cx, cy, s, shirt, pants=(40,40,50), skin=(232,190,150), hair=(50,40,35), pose="down", hair_style="short"):
    # head
    d.ellipse([cx-0.30*s, cy-1.52*s, cx+0.30*s, cy-0.92*s], fill=skin)
    # hair variants
    if hair_style == "long":
        d.ellipse([cx-0.34*s, cy-1.72*s, cx+0.34*s, cy-1.05*s], fill=hair)
        d.ellipse([cx-0.30*s, cy-1.45*s, cx+0.30*s, cy-0.92*s], fill=skin)
        d.rectangle([cx-0.34*s, cy-1.30*s, cx-0.18*s, cy-0.85*s], fill=hair)
        d.rectangle([cx+0.18*s, cy-1.30*s, cx+0.34*s, cy-0.85*s], fill=hair)
    elif hair_style == "bun":
        d.ellipse([cx-0.32*s, cy-1.68*s, cx+0.32*s, cy-1.12*s], fill=hair)
        d.ellipse([cx-0.30*s, cy-1.45*s, cx+0.30*s, cy-0.92*s], fill=skin)
        d.ellipse([cx-0.12*s, cy-1.92*s, cx+0.12*s, cy-1.62*s], fill=hair)
    elif hair_style == "cap":
        d.ellipse([cx-0.32*s, cy-1.66*s, cx+0.32*s, cy-1.18*s], fill=(192, 30, 32))
        d.ellipse([cx-0.30*s, cy-1.45*s, cx+0.30*s, cy-0.92*s], fill=skin)
        d.rectangle([cx-0.32*s, cy-1.28*s, cx+0.32*s, cy-1.16*s], fill=(192, 30, 32))
    elif hair_style == "grey":
        d.ellipse([cx-0.32*s, cy-1.68*s, cx+0.32*s, cy-1.12*s], fill=(190, 190, 190))
        d.ellipse([cx-0.30*s, cy-1.45*s, cx+0.30*s, cy-0.92*s], fill=skin)
    else:  # short
        d.ellipse([cx-0.32*s, cy-1.68*s, cx+0.32*s, cy-1.12*s], fill=hair)
        d.ellipse([cx-0.30*s, cy-1.45*s, cx+0.30*s, cy-0.92*s], fill=skin)
    # torso (slightly tapered)
    d.polygon([(cx-0.40*s, cy-0.90*s), (cx+0.40*s, cy-0.90*s), (cx+0.48*s, cy+0.14*s), (cx-0.48*s, cy+0.14*s)], fill=shirt)
    # shirt collar detail
    collar = (255,255,255) if shirt != (255,255,255) else (190,190,190)
    d.polygon([(cx-0.12*s, cy-0.90*s), (cx+0.12*s, cy-0.90*s), (cx, cy-0.68*s)], fill=collar)
    # arms
    aw = max(3, int(s*0.13))
    sh_y = cy-0.82*s
    if pose == "raised":
        d.line([cx-0.38*s, sh_y, cx-0.62*s, cy-1.35*s], fill=shirt, width=aw)
        d.line([cx+0.38*s, sh_y, cx+0.62*s, cy-1.35*s], fill=shirt, width=aw)
        d.ellipse([cx-0.68*s, cy-1.42*s, cx-0.56*s, cy-1.30*s], fill=skin)
        d.ellipse([cx+0.56*s, cy-1.42*s, cx+0.68*s, cy-1.30*s], fill=skin)
    elif pose == "reach":  # right arm forward, left arm down
        d.line([cx+0.38*s, sh_y, cx+0.95*s, cy-0.55*s], fill=shirt, width=aw)
        d.ellipse([cx+0.88*s, cy-0.62*s, cx+1.02*s, cy-0.48*s], fill=skin)
        d.line([cx-0.38*s, sh_y, cx-0.52*s, cy-0.05*s], fill=shirt, width=aw)
        d.ellipse([cx-0.58*s, cy-0.12*s, cx-0.46*s, cy+0.0*s], fill=skin)
    elif pose == "run":
        d.line([cx-0.38*s, sh_y, cx-0.05*s, cy-0.25*s], fill=shirt, width=aw)
        d.line([cx+0.38*s, sh_y, cx+0.75*s, cy-0.45*s], fill=shirt, width=aw)
        d.ellipse([cx-0.10*s, cy-0.30*s, cx+0.02*s, cy-0.18*s], fill=skin)
        d.ellipse([cx+0.70*s, cy-0.50*s, cx+0.82*s, cy-0.38*s], fill=skin)
    else:  # down
        d.line([cx-0.38*s, sh_y, cx-0.50*s, cy-0.08*s], fill=shirt, width=aw)
        d.line([cx+0.38*s, sh_y, cx+0.50*s, cy-0.08*s], fill=shirt, width=aw)
        d.ellipse([cx-0.56*s, cy-0.14*s, cx-0.44*s, cy-0.02*s], fill=skin)
        d.ellipse([cx+0.44*s, cy-0.14*s, cx+0.56*s, cy-0.02*s], fill=skin)
    # legs + shoes
    if pose == "run":
        d.polygon([(cx-0.40*s, cy+0.14*s), (cx-0.10*s, cy+0.14*s), (cx+0.15*s, cy+0.85*s), (cx-0.02*s, cy+0.85*s)], fill=pants)
        d.polygon([(cx+0.10*s, cy+0.14*s), (cx+0.40*s, cy+0.14*s), (cx+0.55*s, cy+0.55*s), (cx+0.38*s, cy+0.55*s)], fill=pants)
        d.rectangle([cx-0.02*s, cy+0.82*s, cx+0.22*s, cy+0.95*s], fill=(20,20,20))
        d.rectangle([cx+0.38*s, cy+0.52*s, cx+0.60*s, cy+0.65*s], fill=(20,20,20))
    else:
        d.rectangle([cx-0.42*s, cy+0.14*s, cx-0.07*s, cy+0.86*s], fill=pants)
        d.rectangle([cx+0.07*s, cy+0.14*s, cx+0.42*s, cy+0.86*s], fill=pants)
        d.rectangle([cx-0.46*s, cy+0.86*s, cx-0.03*s, cy+1.0*s], fill=(25,25,25))
        d.rectangle([cx+0.03*s, cy+0.86*s, cx+0.46*s, cy+1.0*s], fill=(25,25,25))

def tree(d, x, y, s):
    d.rectangle([x-0.12*s, y, x+0.12*s, y+0.5*s], fill=(100, 70, 44))
    d.polygon([(x, y-2.6*s), (x-0.95*s, y-0.7*s), (x+0.95*s, y-0.7*s)], fill=(28, 88, 54))
    d.polygon([(x, y-2.0*s), (x-0.8*s, y-0.1*s), (x+0.8*s, y-0.1*s)], fill=(38, 104, 64))
    d.polygon([(x, y-1.4*s), (x-0.65*s, y+0.3*s), (x+0.65*s, y+0.3*s)], fill=(48, 122, 76))

def car(d, x, y, w, h, body, lightbar=False):
    # side-view car/van: x,y top-left of bounding box
    d.polygon([(x, y+h*0.55), (x+w*0.12, y+h*0.30), (x+w*0.30, y+h*0.18), (x+w*0.68, y+h*0.18),
               (x+w*0.88, y+h*0.32), (x+w, y+h*0.45), (x+w, y+h*0.78), (x, y+h*0.78)],
              fill=body, outline=(20,20,30), width=2)
    # cabin windows
    d.polygon([(x+w*0.32, y+h*0.24), (x+w*0.44, y+h*0.24), (x+w*0.44, y+h*0.50), (x+w*0.30, y+h*0.50)],
              fill=(160, 200, 224), outline=(20,20,30), width=2)
    d.polygon([(x+w*0.48, y+h*0.24), (x+w*0.64, y+h*0.24), (x+w*0.66, y+h*0.50), (x+w*0.48, y+h*0.50)],
              fill=(160, 200, 224), outline=(20,20,30), width=2)
    # door line + handle
    d.line([x+w*0.46, y+h*0.52, x+w*0.46, y+h*0.76], fill=(20,20,30), width=2)
    d.rectangle([x+w*0.52, y+h*0.58, x+w*0.60, y+h*0.62], fill=(190, 190, 190))
    # grille + headlight + taillight
    for gy in range(3):
        d.line([x+w*0.86, y+h*0.56+gy*4, x+w*0.97, y+h*0.56+gy*4], fill=(190, 190, 190), width=2)
    d.ellipse([x+w*0.93, y+h*0.52, x+w*0.99, y+h*0.60], fill=(255, 220, 90))
    d.ellipse([x+w*0.01, y+h*0.52, x+w*0.06, y+h*0.60], fill=(192, 30, 32))
    # wheels + hubs
    for wx in (x+w*0.22, x+w*0.76):
        d.ellipse([wx-11, y+h*0.68, wx+11, y+h*0.92], fill=(15,15,15), outline=(0,0,0), width=2)
        d.ellipse([wx-5, y+h*0.74, wx+5, y+h*0.86], fill=(168, 168, 168))
    if lightbar:
        d.rectangle([x+w*0.40, y+h*0.04, x+w*0.60, y+h*0.18], fill=(192, 24, 24))
        d.rectangle([x+w*0.40, y+h*0.04, x+w*0.50, y+h*0.18], fill=(24, 52, 192))

def winrow(d, x, y, n, ww, wh, gap, frame=(255,255,255), glass=(70,110,150)):
    for i in range(n):
        wx = x + i*(ww+gap)
        d.rectangle([wx, y, wx+ww, y+wh], fill=frame, outline=(60,50,40), width=2)
        d.rectangle([wx+3, y+3, wx+ww-3, y+wh-3], fill=glass)
        d.line([wx+ww//2, y+3, wx+ww//2, y+wh-3], fill=frame, width=2)
        d.line([wx+3, y+wh//2, wx+ww-3, y+wh//2], fill=frame, width=2)


img = Image.new("RGB", (W, H), CREAM)
d = ImageDraw.Draw(img)
MX = 28
CW = W - 2*MX  # 1992

# ---- 1. Top bar ----
d.rectangle([0, 0, W, 40], fill=NAVY)
d.text((MX, 8), "THE WORLD IN ONE DAY", font=SANS_B(24), fill=(255,255,255))
rt = "32 STORIES  ·  8 REGIONS  ·  ALL FROM SUNDAY 29 NOVEMBER 2026"
d.text((W - MX - d.textlength(rt, font=SANS_B(22)), 9), rt, font=SANS_B(22), fill=GOLD)

# ---- 2. Masthead ----
textbox(d, "masthead", "Sunday 29 November 2026", SERIF_B(108), MX, 48, CW, NAVY2, lh=112, align="center")
# ---- 3. Deck ----
textbox(d, "deck", "Spain's right wins — Sánchez concedes after eight years  ·  a wedding bombed in Myanmar  ·  1,017 drones over Russia",
        SERIF_BI(28), MX+40, 170, CW-80, CRIMSON, lh=36, align="center")
d.line([MX, 218, W-MX, 218], fill=(158, 138, 108), width=2)

# ---- 3b. Timeline strip y 226-262: SUNDAY IN UTC, verified times only ----
tl_y = 226
d.text((MX, tl_y+2), "SUNDAY IN UTC", font=SANS_B(22), fill=CRIMSON)
tl_entries = [
    ("08:00", "Madrid polls open"),
    ("≈08:30", "Russia claims 1,017 drones"),
    ("19:00", "Madrid polls close"),
    ("≈21:00", "PP claims victory"),
    ("≈22:00", "Sánchez concedes"),
]
_lab_w = d.textlength("SUNDAY IN UTC", font=SANS_B(22))
_ew = []
_tot = _lab_w
for _t, _l in tl_entries:
    _w = d.textlength(_t + " ", font=SANS_B(20)) + d.textlength(_l, font=SANS(20))
    _ew.append(_w); _tot += _w
_gap = (CW - _tot) / 6
_tx = MX + _lab_w + _gap
for (_t, _l), _w in zip(tl_entries, _ew):
    d.text((_tx, tl_y+4), _t + " ", font=SANS_B(20), fill=NAVY)
    _tw = d.textlength(_t + " ", font=SANS_B(20))
    d.text((_tx + _tw, tl_y+4), _l, font=SANS(20), fill=NAVY)
    _tx += _w + _gap
d.line([MX, 262, W-MX, 262], fill=(158, 138, 108), width=2)
LOG.append({"box": "timeline", "lines": 1, "last_bottom": 262,
            "text": "SUNDAY IN UTC 08:00 Madrid polls open ~08:30 Russia claims 1,017 drones 19:00 Madrid polls close ~21:00 PP claims victory ~22:00 Sanchez concedes"})

# ---- 4. Numbers strip y 266-366: big red numbers, 1-line captions ----
nums = [
    ("1,017", "drones downed in one night"),
    ("59", "killed in Myanmar raids, 3 days"),
    ("110", "hurt in Kunar blast — 10 dead"),
    ("350", "seats at stake — 176 to rule"),
    ("49", "miles off Burgos, Philippines"),
    ("4–0", "Brentford 4–0 at Old Trafford"),
]
cellw = CW / 6
for i, (n, cap) in enumerate(nums):
    x0 = MX + i*cellw
    if i: d.line([x0, 272, x0, 356], fill=(165, 145, 115), width=2)
    f = SANS_B(64)
    d.text((x0 + (cellw - d.textlength(n, font=f))/2, 266), n, font=f, fill=BADGE)
    textbox(d, f"num{i+1}", cap, SANS(19), x0+12, 336, cellw-24, (72, 64, 52), lh=24, align="center")
d.line([MX, 366, W-MX, 366], fill=(158, 138, 108), width=2)

# ---- 5. Region chips y 378-413 ----
chips = ["EUROPE 9","MIDDLE EAST 8","SE ASIA 4","E ASIA 4","S ASIA 2","N AMERICA 2","S AMERICA 1","OCEANIA 2"]
cx = MX
cf = SANS_B(21)
for c in chips:
    w, _ = pill(d, cx, 378, c, cf, NAVY)
    cx += w + 12

# ================= ILLUSTRATIONS =================
def ill1(x, y, w, h):
    d.rectangle([x, y, x+w, y+h], fill=(230, 201, 152))
    d.rectangle([x, y+h-58, x+w, y+h], fill=(203, 170, 116))  # floor
    d.line([x, y+h-58, x+w, y+h-58], fill=(170, 138, 88), width=2)
    d.line([x, y+250, x+w, y+250], fill=(185, 152, 104), width=2)
    # ---- hemicycle FIRST (behind everything): big dominant arcs, centre (350,290) ----
    cxh, cyh = x+350, y+290
    for r in (170, 200, 230):
        d.arc([cxh-r, cyh-r, cxh+r, cyh+r], 180, 360, fill=(108, 92, 66), width=3)
    for r in (170, 200, 230):
        for ang in range(180, 361, 8):
            rad = math.radians(ang)
            px = cxh + r*math.cos(rad); py = cyh + r*math.sin(rad)
            if ang < 240: col = (178, 16, 42)      # PP red, left
            elif ang < 300: col = (130, 128, 122)  # others grey, centre
            else: col = (40, 80, 160)              # PSOE blue, right
            d.ellipse([px-5, py-5, px+5, py+5], fill=col, outline=(255,255,255), width=1)
    # majority marker 176 at the apex of the outer arc
    d.rounded_rectangle([x+372, y+50, x+428, y+74], radius=12, fill=GOLD)
    f176 = SANS_B(20)
    d.text((x+400-d.textlength("176", font=f176)/2, y+53), "176", font=f176, fill=NAVY)
    d.line([x+400, y+74, x+400, y+100], fill=GOLD2, width=3)
    # results board left — unchanged text
    bw = 232
    d.rectangle([x+64, y+16, x+64+bw, y+112], fill=(255,255,255), outline=NAVY, width=3)
    d.text((x+74, y+22), "CONGRESO · 350", font=SANS_B(17), fill=NAVY)
    d.text((x+74, y+44), "RESULTS — NOT POLLS", font=SANS_B(15), fill=CRIMSON)
    d.text((x+74, y+66), "PP 132 · PSOE 115", font=SANS_B(16), fill=NAVY)
    d.text((x+74, y+88), "VOX 52 · RIGHT 186", font=SANS_B(15), fill=NAVY)
    # flag right (pole first, then stripes, then VOTING TODAY band)
    fx, fy = x+int(w*0.70), y+18
    fw = int(w*0.27)
    d.ellipse([fx-9, fy-4, fx-1, fy+4], fill=GOLD)
    d.rectangle([fx-5, fy, fx, fy+140], fill=(90,70,40))
    d.rectangle([fx, fy, fx+fw, fy+30], fill=(198,12,48))
    d.rectangle([fx, fy+30, fx+fw, fy+60], fill=(255,200,40))
    d.rectangle([fx, fy+60, fx+fw, fy+90], fill=(198,12,48))
    d.rectangle([fx, fy+96, fx+fw, fy+124], fill=NAVY)
    d.text((fx+18, fy+101), "VOTING TODAY", font=SANS_B(19), fill=(255,255,255))
    # main voter centre: crimson coat, reaching arm with ballot toward the box
    person(d, x+420, y+178, 58, (158, 26, 46), pants=(40,40,50), hair=(30,25,20), pose="reach", hair_style="short")
    d.rectangle([x+472, y+134, x+498, y+158], fill=(255,255,255), outline=NAVY, width=2)
    d.line([x+476, y+142, x+494, y+142], fill=NAVY, width=2)
    d.line([x+476, y+149, x+494, y+149], fill=NAVY, width=2)
    # queue of voters, varied height / shirt / hair
    person(d, x+150, y+215, 30, (40,60,110), pants=(50,50,55), hair=(20,20,20), pose="down", hair_style="short")
    person(d, x+205, y+212, 34, (110,90,60), pants=(60,55,45), hair=(90,60,30), pose="raised", hair_style="long")
    person(d, x+258, y+216, 28, (90,110,90), pants=(45,45,50), hair=(190, 190, 190), pose="down", hair_style="grey")
    # glass ballot box bottom-right, below flag, with slot detail
    bx0, by0 = x+int(w*0.68), y+h-118
    d.rectangle([bx0, by0, bx0+int(w*0.29), by0+100], fill=(168, 203, 226), outline=NAVY, width=4)
    d.rectangle([bx0, by0, bx0+int(w*0.29), by0+16], fill=NAVY)
    d.rectangle([bx0+int(w*0.11), by0-22, bx0+int(w*0.18), by0+4], fill=(255,255,255), outline=NAVY, width=2)
    d.line([bx0+int(w*0.125), by0-9, bx0+int(w*0.165), by0-9], fill=NAVY, width=3)
    d.ellipse([bx0+int(w*0.24), by0+6, bx0+int(w*0.26), by0+12], fill=GOLD)
    for j in range(2):
        d.rectangle([bx0+16+j*88, by0+48, bx0+76+j*88, by0+82], fill=(255,255,255), outline=(150,170,180), width=2)
        d.line([bx0+24+j*88, by0+58, bx0+68+j*88, by0+58], fill=(100, 120, 135), width=2)
        d.line([bx0+24+j*88, by0+68, bx0+60+j*88, by0+68], fill=(100, 120, 135), width=2)
    # voting booth far left with curtain folds
    d.rectangle([x+6, y+130, x+44, y+h-58], fill=(150, 176, 198), outline=NAVY, width=2)
    d.line([x+16, y+134, x+16, y+h-62], fill=NAVY, width=2)
    d.line([x+28, y+134, x+28, y+h-62], fill=NAVY, width=2)

def ill2(x, y, w, h):
    d.rectangle([x, y, x+w, y+h], fill=(226, 197, 152))
    d.rectangle([x, y, x+w, y+52], fill=(240, 214, 164))
    # layered smoke drifting right: pale + dark puffs
    for sx, sy, s, col in [(x+120, y+40, 46, (150,140,130)), (x+200, y+22, 36, (170,160,150)),
                           (x+520, y+30, 40, (150,140,130)), (x+150, y+28, 30, (110,100,95)),
                           (x+560, y+18, 28, (120,110,105)), (x+330, y+34, 26, (160,150,140))]:
        d.ellipse([sx, sy, sx+s, sy+s*0.7], fill=col)
        d.ellipse([sx+20, sy-12, sx+20+s, sy-12+s*0.7], fill=col)
    d.arc([x+90, y+8, x+260, y+60], 200, 340, fill=(128, 116, 104), width=3)
    # damaged wedding hall: roof with tile lines, framed windows, door + steps
    top = y + int(h*0.62); mid = y + int(h*0.32)
    d.polygon([(x+60, top), (x+360, top), (x+400, y+h-8), (x+20, y+h-8)], fill=(186, 146, 96))
    # brick texture lines on the face
    for yy, xa, xb in [(y+215, x+44, x+376), (y+235, x+36, x+384), (y+255, x+29, x+391)]:
        d.line([xa, yy, xb, yy], fill=(150, 116, 80), width=2)
    # roof tile lines
    for yy, xa, xb in [(y+110, x+174, x+246), (y+130, x+139, x+281), (y+150, x+103, x+317)]:
        d.line([xa, yy, xb, yy], fill=(110, 36, 32), width=2)
    d.polygon([(x+60, top), (x+210, mid), (x+360, top)], fill=(138, 42, 36))
    d.ellipse([x+30, y+h-14, x+390, y+h-2], fill=(158, 130, 96))  # base shadow
    # framed windows (one cracked)
    winrow(d, x+100, y+205, 1, 44, 36, 0, frame=(255,255,255), glass=(70,60,55))
    winrow(d, x+310, y+205, 1, 44, 36, 0, frame=(255,255,255), glass=(70,60,55))
    d.line([x+108, y+208, x+136, y+238], fill=(255,255,255), width=2)
    # door with frame + steps
    d.rectangle([x+224, y+186, x+296, y+h-8], fill=(82, 42, 36), outline=(60,35,30), width=3)
    d.rectangle([x+218, y+258, x+302, y+266], fill=(146, 122, 94))
    d.rectangle([x+212, y+266, x+308, y+h-8], fill=(128, 104, 80))
    # rubble chunks + dust
    for rx, rw in [(x+420, 60), (x+500, 44), (x+580, 52)]:
        ry = y+h-8
        d.polygon([(rx, ry), (rx+rw, ry), (rx+rw-10, ry-18), (rx+10, ry-14)], fill=(128, 104, 80))
    d.ellipse([x+430, y+h-30, x+460, y+h-18], fill=(180,165,145))
    d.polygon([(x+380, y+h-20), (x+430, y+h-8), (x+420, y+h-28)], fill=(108, 88, 72))  # fallen beam
    # rescuers, varied
    person(d, x+455, y+h-16, 26, (220,120,40), pants=(50,50,55), hair=(20,20,20), pose="down", hair_style="cap")
    person(d, x+515, y+h-16, 26, (40,90,140), pants=(45,45,50), hair=(60,40,25), pose="raised", hair_style="long")
    # stretcher with a casualty + third rescuer at its foot
    d.line([x+560, y+h-34, x+690, y+h-34], fill=(120,90,60), width=3)
    d.line([x+560, y+h-22, x+690, y+h-22], fill=(120,90,60), width=3)
    d.rectangle([x+575, y+h-36, x+670, y+h-20], fill=(214, 200, 172), outline=(150,130,105), width=2)
    d.ellipse([x+578, y+h-44, x+594, y+h-28], fill=(232,190,150))
    d.rectangle([x+596, y+h-34, x+650, y+h-24], fill=(40,90,140))
    person(d, x+672, y+h-16, 26, (190, 190, 190), pants=(50,50,55), hair=(20,20,20), pose="down", hair_style="short")
    # string lights / garland remnant
    d.arc([x+40, y+int(h*0.3), x+420, y+int(h*0.85)], 0, 180, fill=(220,150,40), width=3)
    for j in range(6):
        d.ellipse([x+70+j*55, top+6, x+82+j*55, top+16], fill=(220,150,40))

def ill3(x, y, w, h):
    # DARK night panel
    d.rectangle([x, y, x+w, y+h], fill=(10, 16, 42))
    # stars
    for sx, sy in [(x+40,y+20),(x+150,y+45),(x+300,y+15),(x+480,y+35),(x+620,y+18),(x+90,y+70),
                   (x+420,y+60),(x+250,y+75),(x+560,y+70),(x+180,y+18),(x+520,y+12),(x+60,y+110),
                   (x+360,y+95),(x+660,y+95),(x+210,y+105),(x+450,y+110)]:
        d.ellipse([sx, sy, sx+4, sy+4], fill=(255,255,255))
    d.line([x+300, y+13, x+300, y+21], fill=(255,255,255), width=2)
    d.line([x+296, y+17, x+304, y+17], fill=(255,255,255), width=2)
    # moon with glow ring
    d.ellipse([x+w-186, y+8, x+w-130, y+64], fill=(248, 224, 140))
    d.ellipse([x+w-180, y+14, x+w-136, y+58], fill=(248, 224, 140))
    d.ellipse([x+w-174, y+20, x+w-142, y+52], fill=(235,215,150))
    # searchlight beams from the ground
    d.line([x+150, y+h-42, x+250, y+40], fill=(255, 232, 150), width=2)
    d.line([x+550, y+h-42, x+480, y+30], fill=(255, 232, 150), width=2)
    # drone trails: orange arcs + drone dots + small drone silhouettes
    for j, yy in enumerate([30, 55, 80, 105]):
        d.arc([x+20+j*150, y+yy-30, x+260+j*150, y+yy+70], 200, 340, fill=(255, 126, 30), width=5)
        d.ellipse([x+230+j*150, y+yy+18, x+242+j*150, y+yy+30], fill=(255,180,80))
        dx, dy2 = x+180+j*150, y+yy+8
        d.ellipse([dx-6, dy2-3, dx+6, dy2+3], fill=(40,40,45))
        d.ellipse([dx-2, dy2-2, dx+2, dy2+2], fill=(255,80,60))
    # skyline: varied heights, lit windows, antenna beacons, one spire tower
    blds = [(x+10,55,60),(x+70,45,95),(x+120,60,75),(x+185,50,120),(x+240,65,85),
            (x+310,55,140),(x+370,50,100),(x+425,60,70),(x+490,55,115),(x+550,60,80),(x+615,55,105),(x+675,25,60)]
    for bi, (bx, bw, bh) in enumerate(blds):
        d.rectangle([bx, y+h-42-bh+18, bx+bw, y+h-8], fill=(30,40,80))
        for k in range(bh//18):
            for m in range(bw//18):
                if (bi+k+m) % 3 == 0:
                    d.rectangle([bx+6+m*18, y+h-30-bh+8+k*18, bx+12+m*18, y+h-30-bh+14+k*18], fill=(255, 190, 60))
    # spire tower with red beacon
    d.polygon([(x+640, y+h-42-150), (x+648, y+h-42-185), (x+656, y+h-42-150)], fill=(30,40,80))
    d.ellipse([x+644, y+h-42-192, x+652, y+h-42-184], fill=(255, 48, 48))
    d.ellipse([x+312, y+h-42-148, x+320, y+h-42-140], fill=(255, 48, 48))
    # city base band
    d.rectangle([x, y+h-42, x+w, y+h], fill=(16, 22, 48))
    d.rectangle([x, y+h-42, x+w, y+h-38], fill=(45,55,95))

def ill4(x, y, w, h):
    d.rectangle([x, y, x+w, y+h], fill=(162, 198, 226))
    # distant ridge
    d.polygon([(x, y+90), (x+90, y+45), (x+200, y+90)], fill=(128, 158, 182))
    # mountains with slope shading + snow
    d.polygon([(x, y+90), (x+140, y+10), (x+280, y+90)], fill=(104, 132, 158))
    d.polygon([(x+140, y+10), (x+280, y+90), (x+140, y+90)], fill=(92, 118, 146))
    d.polygon([(x+140, y+10), (x+180, y+38), (x+120, y+38)], fill=(255,255,255))
    d.polygon([(x+220, y+90), (x+380, y+20), (x+540, y+90)], fill=(96, 126, 150))
    d.polygon([(x+380, y+20), (x+540, y+90), (x+380, y+90)], fill=(84, 112, 138))
    d.polygon([(x+380, y+20), (x+415, y+48), (x+350, y+48)], fill=(255,255,255))
    d.polygon([(x+480, y+90), (x+620, y+30), (x+w, y+90)], fill=(150,168,180))
    d.polygon([(x+620, y+30), (x+650, y+52), (x+595, y+52)], fill=(255,255,255))
    # school building with brick texture, framed windows, door + steps, tiled roof
    d.rectangle([x+90, y+110, x+520, y+h-30], fill=(230, 206, 158), outline=(120,90,60), width=3)
    for yy in range(y+120, y+h-40, 14):
        d.line([x+94, yy, x+516, yy], fill=(200, 174, 128), width=2)
    d.polygon([(x+70, y+110), (x+305, y+70), (x+540, y+110)], fill=(152, 36, 32))
    for yy, xa, xb in [(y+82, x+235, x+375), (y+94, x+164, x+446)]:
        d.line([xa, yy, xb, yy], fill=(118, 28, 26), width=2)
    # name board above the door
    d.rectangle([x+268, y+116, x+348, y+138], fill=(255,255,255), outline=NAVY, width=2)
    _sf = SANS_B(14)
    d.text((x+308-d.textlength("SCHOOL", font=_sf)/2, y+121), "SCHOOL", font=_sf, fill=NAVY)
    # door with frame + steps
    d.rectangle([x+270, y+170, x+340, y+h-30], fill=(108, 58, 44), outline=(80,45,35), width=3)
    d.rectangle([x+296, y+205, x+304, y+213], fill=(255, 190, 40))
    d.rectangle([x+260, y+h-30, x+350, y+h-22], fill=(176, 162, 140))
    d.rectangle([x+250, y+h-22, x+360, y+h-14], fill=(158, 144, 122))
    d.rectangle([x+240, y+h-14, x+370, y+h-6], fill=(140, 126, 104))
    # framed windows with cross mullions (middle one cracked)
    winrow(d, x+120, y+140, 1, 50, 40, 0, frame=(255,255,255), glass=(90,130,160))
    winrow(d, x+230, y+140, 1, 50, 40, 0, frame=(255,255,255), glass=(90,130,160))
    winrow(d, x+360, y+140, 1, 50, 40, 0, frame=(255,255,255), glass=(90,130,160))
    winrow(d, x+410, y+200, 1, 50, 40, 0, frame=(255,255,255), glass=(90,130,160))
    d.line([x+368, y+142, x+402, y+178], fill=(255,255,255), width=2)
    d.line([x+402, y+142, x+368, y+178], fill=(255,255,255), width=2)
    # crack in the wall
    d.line([x+420, y+120, x+440, y+160, x+425, y+190], fill=(90,60,40), width=3)
    # flagpole with gold flag
    d.rectangle([x+583, y+95, x+587, y+h-30], fill=(80,80,80), width=2)
    d.ellipse([x+579, y+91, x+591, y+99], fill=GOLD)
    d.polygon([(x+587, y+95), (x+627, y+103), (x+587, y+113)], fill=(192, 48, 40))
    # rubble + fallen roof tile
    d.polygon([(x+520, y+h-30), (x+620, y+h-30), (x+600, y+h-70), (x+540, y+h-60)], fill=(146, 122, 94))
    d.polygon([(x+560, y+h-30), (x+600, y+h-30), (x+590, y+h-48), (x+568, y+h-44)], fill=(128, 104, 80))
    # rescuers + a child being helped
    person(d, x+580, y+h-40, 34, (200,90,40), pants=(50,50,55), hair=(20,20,20), pose="reach", hair_style="cap")
    person(d, x+650, y+h-40, 34, (40,100,140), pants=(45,45,50), hair=(60,40,25), pose="down", hair_style="long")
    person(d, x+615, y+h-40, 22, (240,220,80), pants=(50,50,55), hair=(20,20,20), pose="down", hair_style="short")
    tree(d, x+40, y+h-40, 22); tree(d, x+w-30, y+h-40, 22)
    d.ellipse([x+55, y+h-18, x+85, y+h-8], fill=(70, 122, 62))
    d.ellipse([x+w-75, y+h-18, x+w-45, y+h-8], fill=(70, 122, 62))

def ill5(x, y, w, h):
    d.rectangle([x, y, x+w, y+70], fill=(138, 193, 230))
    # clouds
    for cx0, cy0 in [(x+40, y+16), (x+430, y+10), (x+580, y+30)]:
        d.ellipse([cx0, cy0, cx0+70, cy0+28], fill=(255,255,255))
        d.ellipse([cx0+40, cy0+10, cx0+110, cy0+34], fill=(255,255,255))
    # sun
    d.ellipse([x+215, y+10, x+251, y+46], fill=(255, 208, 90))
    d.rectangle([x, y+70, x+w, y+h], fill=(22, 98, 158))
    # horizon line + distant ship silhouette
    d.line([x, y+70, x+w, y+70], fill=(100, 165, 200), width=2)
    d.polygon([(x+210, y+62), (x+270, y+62), (x+260, y+70), (x+220, y+70)], fill=(76, 116, 148))
    d.rectangle([x+230, y+50, x+250, y+62], fill=(76, 116, 148))
    # waves + foam
    for j in range(5):
        d.arc([x+30+j*140, y+110, x+110+j*140, y+150], 0, 180, fill=(255,255,255), width=3)
    for j in range(6):
        d.arc([x+10+j*120, y+200, x+70+j*120, y+228], 0, 180, fill=(190, 224, 242), width=3)
    for fx0, fy0 in [(x+180, y+160), (x+420, y+190), (x+600, y+170), (x+90, y+230)]:
        d.ellipse([fx0, fy0, fx0+26, fy0+8], fill=(255,255,255))
    # research vessel (centre, grey): portholes, deck rail, mast + flag, funnel, lifeboat
    d.polygon([(x+220, y+95), (x+520, y+95), (x+490, y+130), (x+250, y+130)], fill=(186, 192, 200))
    for px0 in range(x+280, x+470, 45):
        d.ellipse([px0, y+106, px0+9, y+115], fill=(30,60,90), outline=(255,255,255), width=1)
    d.rectangle([x+300, y+60, x+430, y+95], fill=(240,240,240))
    d.line([x+300, y+60, x+430, y+60], fill=(120,120,120), width=2)
    for vx0 in range(x+310, x+430, 24):
        d.line([vx0, y+60, vx0, y+52], fill=(120,120,120), width=2)
    d.rectangle([x+330, y+40, x+380, y+60], fill=(180,60,50))
    d.rectangle([x+330, y+40, x+380, y+47], fill=(60,60,60))
    d.rectangle([x+395, y+78, x+425, y+90], fill=(255, 126, 30), outline=(200,90,20), width=2)
    d.line([x+455, y+60, x+455, y+28], fill=(60,60,60), width=3)
    d.polygon([(x+455, y+28), (x+485, y+34), (x+455, y+42)], fill=(192, 30, 32))
    # coast guard ship (right, white/orange): portholes, mast + flag, bow foam
    d.polygon([(x+540, y+120), (x+700, y+120), (x+680, y+150), (x+560, y+150)], fill=(255,255,255))
    for px0 in range(x+575, x+665, 30):
        d.ellipse([px0, y+130, px0+8, y+138], fill=(30,60,90))
    d.rectangle([x+580, y+95, x+650, y+120], fill=(255, 126, 30))
    d.rectangle([x+600, y+78, x+630, y+95], fill=(255,255,255))
    d.rectangle([x+606, y+82, x+624, y+91], fill=(76, 116, 148))
    d.line([x+640, y+78, x+640, y+58], fill=(60,60,60), width=3)
    d.polygon([(x+640, y+58), (x+662, y+63), (x+640, y+69)], fill=(255, 126, 30))
    d.arc([x+660, y+140, x+700, y+165], 270, 90, fill=(255,255,255), width=3)
    # aircraft top-left with windows
    d.ellipse([x+30, y+55, x+150, y+75], fill=(220, 220, 220))
    d.polygon([(x+150, y+60), (x+200, y+52), (x+200, y+68)], fill=(190, 190, 190))
    d.polygon([(x+80, y+55), (x+95, y+35), (x+110, y+55)], fill=(168, 168, 168))
    for wx0 in range(x+50, x+130, 14):
        d.ellipse([wx0, y+62, wx0+5, y+67], fill=(60,90,120))
    # small fishing boat bottom-left with a fisher
    d.polygon([(x+40, y+195), (x+160, y+195), (x+145, y+215), (x+55, y+215)], fill=(180,80,40))
    d.line([x+100, y+195, x+100, y+165], fill=(80,60,40), width=3)
    d.polygon([(x+100, y+165), (x+132, y+195), (x+100, y+195)], fill=(255,255,255))
    person(d, x+122, y+192, 13, (240,220,60), pants=(40,40,50), hair=(20,20,20), pose="down", hair_style="short")
    # buoy with light + reflection
    d.polygon([(x+60, y+150), (x+90, y+150), (x+82, y+130), (x+68, y+130)], fill=(220,60,40))
    d.ellipse([x+71, y+122, x+79, y+130], fill=(255, 210, 100))
    d.ellipse([x+58, y+154, x+92, y+160], fill=(220,120,100))

def ill6(x, y, w, h):
    d.rectangle([x, y, x+w, y+80], fill=(24, 38, 74))  # stands
    # crowd dots, two rows
    for j in range(28):
        cxp = x+12+(j%14)*52; cyp = y+14+(j//14)*28
        d.ellipse([cxp, cyp, cxp+10, cyp+10], fill=[(220,60,60),(255,255,255),(255, 190, 40),(80,160,220)][j%4])
    # scoreboard — unchanged
    d.rectangle([x+70, y+18, x+w-190, y+72], fill=(15,15,20), outline=(255, 190, 40), width=3)
    d.text((x+92, y+24), "STRETFORD END", font=SANS_B(18), fill=(255,255,255))
    d.text((x+92, y+44), "MAN UTD  0 – 4  BRENTFORD", font=SANS_B(24), fill=(255, 190, 40))
    # pitch with mowing stripes
    d.rectangle([x, y+80, x+w, y+h], fill=(34, 138, 58))
    d.rectangle([x, y+80, x+w, y+92], fill=(255,255,255))
    for j in range(6):
        d.rectangle([x+j*(w//6), y+92, x+(j+1)*(w//6), y+h], fill=(40, 152, 66) if j%2 else (28, 124, 52))
    # grass texture dashes
    for gx0, gy0 in [(x+60,y+200),(x+180,y+230),(x+480,y+210),(x+620,y+235),(x+250,y+180),(x+540,y+170)]:
        d.line([gx0, gy0, gx0+14, gy0], fill=(28, 108, 48), width=3)
    # halfway line + centre circle + spot
    d.ellipse([x+w//2-60, y+120, x+w//2+60, y+175], fill=None, outline=(255,255,255), width=3)
    d.line([x+w//2, y+92, x+w//2, y+h], fill=(255,255,255), width=3)
    d.ellipse([x+w//2-4, y+143, x+w//2+4, y+151], fill=(255,255,255))
    # penalty boxes both ends
    d.rectangle([x, y+100, x+110, y+190], fill=None, outline=(255,255,255), width=3)
    d.rectangle([x+w-110, y+100, x+w, y+190], fill=None, outline=(255,255,255), width=3)
    # goals at both ends with net lines
    for gx0 in (x+28, x+w-72):
        d.rectangle([gx0, y+100, gx0+60, y+150], fill=None, outline=(255,255,255), width=4)
        d.line([gx0+20, y+100, gx0+20, y+150], fill=(255,255,255), width=2)
        d.line([gx0+40, y+100, gx0+40, y+150], fill=(255,255,255), width=2)
        d.line([gx0, y+125, gx0+60, y+125], fill=(255,255,255), width=2)
    # corner arcs
    for cxx, cyy, a0, a1 in [(x, y+92, 0, 90), (x+w, y+92, 90, 180), (x, y+h, 270, 360), (x+w, y+h, 180, 270)]:
        d.arc([cxx-20, cyy-20, cxx+20, cyy+20], a0, a1, fill=(255,255,255), width=3)
    # players: red vs white kits, running poses, bigger
    person(d, x+140, y+246, 40, (192, 24, 24), pants=(255,255,255), hair=(20,20,20), pose="run", hair_style="short")
    person(d, x+300, y+252, 36, (192, 24, 24), pants=(255,255,255), hair=(60,40,25), pose="run", hair_style="short")
    person(d, x+455, y+252, 36, (255,255,255), pants=(30,30,40), hair=(20,20,20), pose="run", hair_style="cap")
    person(d, x+560, y+246, 40, (255,255,255), pants=(30,30,40), hair=(190, 190, 190), pose="run", hair_style="grey")
    # ball at the red striker's feet
    d.ellipse([x+378, y+250, x+394, y+266], fill=(255,255,255), outline=(0,0,0), width=2)
    d.ellipse([x+384, y+256, x+388, y+260], fill=(0,0,0))

def ill7(x, y, w, h):
    d.rectangle([x, y, x+w, y+90], fill=(162, 192, 218))
    # pale sun + clouds
    d.ellipse([x+500, y+8, x+536, y+44], fill=(255, 224, 130))
    d.ellipse([x+330, y+12, x+390, y+30], fill=(255,255,255))
    d.ellipse([x+360, y+20, x+420, y+36], fill=(255,255,255))
    # buildings with framed windows, roof lines, antenna, shop awning
    for bx, bw, bh, col in [(x+10,90,70,(158, 138, 108)), (x+110,70,90,(160,150,140)), (x+190,100,60,(200,185,160)), (x+300,110,80,(175,165,150))]:
        d.rectangle([bx, y+90-bh, bx+bw, y+90], fill=col, outline=(120,110,100), width=2)
        d.line([bx, y+90-bh, bx+bw, y+90-bh], fill=(90,80,70), width=3)
        for k in range(3):
            d.rectangle([bx+10+k*24, y+90-bh+12, bx+22+k*24, y+90-bh+28], fill=(255,255,255), outline=(60,80,110), width=2)
            d.rectangle([bx+12+k*24, y+90-bh+14, bx+20+k*24, y+90-bh+26], fill=(60,80,110))
        for k in range(2):
            d.rectangle([bx+14+k*30, y+90-bh+36, bx+26+k*30, y+90-bh+52], fill=(255,255,255), outline=(60,80,110), width=2)
            d.rectangle([bx+16+k*30, y+90-bh+38, bx+24+k*30, y+90-bh+50], fill=(60,80,110))
    # square ground with road markings
    d.rectangle([x, y+90, x+w, y+h], fill=(192, 174, 138))
    d.line([x, y+90, x+w, y+90], fill=(140, 126, 106), width=3)
    for mx0 in range(x+20, x+w-20, 60):
        d.rectangle([mx0, y+265, mx0+30, y+271], fill=(255,255,255))
    # crowd of 8 protesters, varied shirts / hair / poses + placards
    shirts = [(192, 30, 32),(40,60,120),(220,220,220),(60,140,80),(220,180,40),(192, 30, 32),(40,60,120),(120,120,120)]
    hairs = ["short", "long", "bun", "cap", "short", "grey", "long", "short"]
    poses = ["raised", "down", "raised", "down", "raised", "down", "raised", "down"]
    for j in range(8):
        px = x+80+j*60
        person(d, px, y+140, 34, shirts[j], pants=(45,45,55), hair=(40,30,25), pose=poses[j], hair_style=hairs[j])
    # placards with short text above three protesters
    for j, txt in [(1, "RAMA OUT"), (4, "ENOUGH"), (6, "RAMA OUT")]:
        px = x+80+j*60
        d.line([px+14, y+52, px+14, y+86], fill=(80,60,40), width=3)
        pw = 76
        d.rectangle([px-pw//2, y+26, px+pw//2, y+52], fill=(255,255,255), outline=NAVY, width=2)
        fpl = SANS_B(13)
        d.text((px-d.textlength(txt, font=fpl)/2, y+31), txt, font=fpl, fill=NAVY)
    # tear-gas puffs near the crowd
    d.ellipse([x+300, y+185, x+340, y+200], fill=(176, 176, 170))
    d.ellipse([x+520, y+195, x+555, y+208], fill=(176, 176, 170))
    # police van: real vehicle with windows, wheels+hubs, lights, grille, roof bar
    d.ellipse([x+430, y+168, x+670, y+182], fill=(136, 124, 106))  # shadow
    car(d, x+430, y+100, 230, 75, (28,55,105), lightbar=True)
    d.text((x+490, y+128), "POLICE", font=SANS_B(16), fill=(255,255,255))
    # water cannon nozzle + spray arcs
    d.line([x+430, y+122, x+382, y+102], fill=(90,110,130), width=8)
    for j in range(3):
        d.arc([x+260, y+62+j*12, x+380, y+122+j*12], 180, 270, fill=(130, 190, 225), width=3)
    # police officer standing by the van
    person(d, x+400, y+215, 34, (28,55,105), pants=(30,30,40), hair=(20,20,20), pose="down", hair_style="cap")

def ill8(x, y, w, h):
    # DARK night panel
    d.rectangle([x, y, x+w, y+h], fill=(12, 18, 48))
    # stars + crescent moon
    for sx, sy in [(x+30,y+18),(x+120,y+40),(x+260,y+14),(x+420,y+30),(x+640,y+16),(x+90,y+70),
                   (x+200,y+60),(x+500,y+60),(x+600,y+90),(x+160,y+100),(x+380,y+80)]:
        d.ellipse([sx, sy, sx+4, sy+4], fill=(255, 210, 100))
    d.ellipse([x+455, y+48, x+483, y+76], fill=(248, 224, 140))
    d.ellipse([x+462, y+44, x+486, y+70], fill=(12,18,48))
    # distant mountain ridge behind the skyline
    d.polygon([(x, y+h-30), (x+120, y+h-110), (x+260, y+h-30)], fill=(18,28,60))
    d.polygon([(x+420, y+h-30), (x+560, y+h-95), (x+700, y+h-30)], fill=(18,28,60))
    # skyline: more buildings, varied heights, gold lit windows
    blds = [(x+10,55,70),(x+70,48,105),(x+125,62,135),(x+195,50,90),(x+252,72,155),
            (x+332,58,115),(x+398,62,85),(x+466,52,125),(x+525,66,95),(x+598,60,140),(x+665,35,80)]
    for bi, (bx, bw, bh) in enumerate(blds):
        d.rectangle([bx, y+h-30-bh, bx+bw, y+h-30], fill=(22, 32, 70))
        for k in range(bh//18):
            for m in range(bw//18):
                if (bi+k+m) % 2 == 0:
                    d.rectangle([bx+6+m*18, y+h-30-bh+8+k*18, bx+12+m*18, y+h-30-bh+14+k*18], fill=(255, 190, 60))
    # second slim tower with spire + red beacon
    d.polygon([(x+612, y+h-30-140), (x+622, y+h-30-175), (x+632, y+h-30-140)], fill=(32, 50, 104))
    d.ellipse([x+618, y+h-30-182, x+626, y+h-30-174], fill=(255, 48, 48))
    # Taipei 101: 8 stacked bamboo tiers, centre tx, base y+250, spire to y+12
    tx = x+350
    segs = [(224, 250, 64, 68), (198, 224, 61, 65), (172, 198, 58, 62),
            (146, 172, 55, 59), (120, 146, 52, 56), (94, 120, 49, 53),
            (68, 94, 46, 50), (42, 68, 43, 47)]
    for (yt, yb, wb, wt) in segs:
        d.polygon([(tx-wb/2, y+yb), (tx+wb/2, y+yb), (tx+wt/2, y+yt), (tx-wt/2, y+yt)],
                  fill=(32, 50, 104), outline=(10, 14, 40), width=2)
        d.line([tx-wt/2-2, y+yt, tx+wt/2+2, y+yt], fill=(255, 190, 60), width=2)
        ym = (yt + yb)//2
        for wx in (-12, 0, 12):
            if abs(wx) < wt/2 - 6:
                d.rectangle([tx+wx-3, y+ym-4, tx+wx+3, y+ym+4], fill=(255, 190, 60))
    d.polygon([(tx-5, y+42), (tx+5, y+42), (tx, y+12)], fill=(32, 50, 104), outline=(10, 14, 40), width=2)
    d.ellipse([tx-4, y+4, tx+4, y+12], fill=(255, 48, 48))
    # board — unchanged
    d.rectangle([x+70, y+16, x+314, y+56], fill=(15,15,20), outline=(255, 190, 40), width=3)
    d.text((x+82, y+24), "TAIPEI  53.7 – 45.7", font=SANS_B(20), fill=(255, 190, 40))
    # street + lamps + people silhouettes
    d.rectangle([x, y+h-30, x+w, y+h], fill=(20,25,55))
    for lx0 in (x+120, x+560):
        d.line([lx0, y+h-30, lx0, y+h-78], fill=(60,60,70), width=3)
        d.ellipse([lx0-16, y+h-88, lx0+16, y+h-72], fill=(255, 210, 100))
        d.ellipse([lx0-7, y+h-84, lx0+7, y+h-76], fill=(255, 232, 150))
    for j, sh in enumerate([(120,120,140),(90,90,120),(140,110,110),(110,110,130),(100,100,115),(130,120,140)]):
        person(d, x+50+j*90, y+h-8, 20, sh, pants=(25,25,35), hair=(20,20,20), pose="down", hair_style="short")

def ill9(x, y, w, h):
    d.rectangle([x, y, x+w, y+80], fill=(148, 198, 230))
    # clouds + birds
    d.ellipse([x+60, y+14, x+130, y+40], fill=(255,255,255))
    d.ellipse([x+100, y+24, x+170, y+48], fill=(255,255,255))
    for bx0, by0 in [(x+520, y+30), (x+560, y+44), (x+600, y+28)]:
        d.arc([bx0, by0, bx0+14, by0+8], 180, 360, fill=(60,60,70), width=2)
    # ash plume above the crater, drifting right
    for ax0, ay0, asz, acol in [(x+300, y+2, 46, (150,150,150)), (x+340, y+0, 40, (120,120,120)),
                                (x+270, y+10, 36, (170,170,170)), (x+385, y+8, 30, (140,140,140))]:
        d.ellipse([ax0, ay0, ax0+asz, ay0+asz*0.7], fill=acol)
    for ax0, ay0 in [(x+430, y+16), (x+460, y+26), (x+495, y+18)]:
        d.ellipse([ax0, ay0, ax0+6, ay0+5], fill=(150,150,150))
    # volcano with slope shading, rock texture, snow cap + streaks, glowing crater
    d.polygon([(x+60, y+110), (x+330, y+10), (x+600, y+110)], fill=(98, 108, 130))
    d.polygon([(x+330, y+10), (x+600, y+110), (x+330, y+110)], fill=(84, 94, 118))
    for lx0, ly0, lx1, ly1 in [(x+180, y+60, x+210, y+75), (x+220, y+45, x+250, y+60),
                               (x+420, y+55, x+450, y+70), (x+470, y+75, x+500, y+88),
                               (x+150, y+85, x+185, y+95), (x+500, y+95, x+535, y+105)]:
        d.line([lx0, ly0, lx1, ly1], fill=(78, 88, 104), width=3)
    d.polygon([(x+330, y+10), (x+365, y+42), (x+295, y+42)], fill=(255,255,255))
    d.polygon([(x+318, y+42), (x+326, y+42), (x+322, y+70)], fill=(255,255,255))
    d.polygon([(x+340, y+42), (x+348, y+42), (x+344, y+66)], fill=(255,255,255))
    d.polygon([(x+330, y+10), (x+350, y+30), (x+315, y+30)], fill=(192, 48, 32))  # crater glow
    for lx0, ly0 in [(x+335, y+34), (x+345, y+40), (x+325, y+44)]:
        d.ellipse([lx0, ly0, lx0+5, ly0+5], fill=(255, 126, 30))
    # sea
    d.rectangle([x, y+110, x+w, y+h], fill=(32, 104, 164))
    # seismic rings, neat and even
    for r in [30, 55, 80, 105]:
        d.ellipse([x+480-r, y+150-r*0.45, x+480+r, y+150+r*0.45], outline=(255,255,255), width=3)
    d.ellipse([x+472, y+142, x+488, y+158], fill=(192, 30, 32))
    d.ellipse([x+476, y+146, x+484, y+154], fill=(255,255,255))
    # ship with portholes, windows, funnel + smoke, mast + flag
    d.polygon([(x+80, y+150), (x+220, y+150), (x+200, y+175), (x+100, y+175)], fill=(40,40,50))
    for px0 in range(x+120, x+195, 28):
        d.ellipse([px0, y+158, px0+8, y+166], fill=(200,220,235), outline=(255,255,255), width=1)
    d.rectangle([x+130, y+125, x+180, y+150], fill=(255,255,255))
    for wx0 in range(x+136, x+176, 14):
        d.rectangle([wx0, y+132, wx0+8, y+140], fill=(60,90,120))
    d.rectangle([x+185, y+130, x+200, y+150], fill=(60,60,70))
    d.rectangle([x+185, y+130, x+200, y+136], fill=(255, 126, 30))
    d.ellipse([x+188, y+120, x+198, y+130], fill=(168, 168, 168))
    d.line([x+150, y+125, x+150, y+100], fill=(60,60,60), width=3)
    d.polygon([(x+150, y+100), (x+168, y+105), (x+150, y+111)], fill=(192, 30, 32))
    d.arc([x+195, y+172, x+235, y+190], 270, 90, fill=(255,255,255), width=3)
    # second small boat near the rings
    d.polygon([(x+560, y+195), (x+640, y+195), (x+628, y+212), (x+572, y+212)], fill=(200,90,50))
    d.line([x+600, y+195, x+600, y+172], fill=(80,60,40), width=3)
    d.polygon([(x+600, y+172), (x+624, y+195), (x+600, y+195)], fill=(255,255,255))
    # waves
    for j in range(4):
        d.arc([x+20+j*160, y+185, x+100+j*160, y+215], 0, 180, fill=(255,255,255), width=3)
    for j in range(5):
        d.arc([x+60+j*130, y+235, x+120+j*130, y+258], 0, 180, fill=(190, 224, 242), width=3)
    # lighthouse on a rocky outcrop, bottom-left
    d.polygon([(x+15, y+h), (x+90, y+h), (x+80, y+240), (x+25, y+240)], fill=(110,115,120))
    d.polygon([(x+38, y+240), (x+62, y+240), (x+58, y+190), (x+42, y+190)], fill=(255,255,255))
    d.rectangle([x+40, y+205, x+60, y+215], fill=(192, 30, 32))
    d.rectangle([x+41, y+222, x+59, y+232], fill=(192, 30, 32))
    d.ellipse([x+44, y+182, x+56, y+194], fill=(255, 210, 100))
    d.ellipse([x+36, y+176, x+64, y+200], fill=(255, 232, 150))


ILLS = {1: ill1, 2: ill2, 3: ill3, 4: ill4, 5: ill5, 6: ill6, 7: ill7, 8: ill8, 9: ill9}
def draw_ill(n, x, y, w, h):
    global d
    tmp = Image.new("RGB", (700, 280), CREAM)
    old = d
    d = ImageDraw.Draw(tmp)
    try:
        ILLS[n](0, 0, 700, 280)
    finally:
        d = old
    img.paste(tmp.resize((w, h), Image.LANCZOS), (x, y))

STORIES = [
    (1, "MADRID — ELECTION", "Spain votes: the right leads as Sánchez fights to survive",
     "PP 132, PSOE 115, Vox 52 — the right takes 186 of 350 seats. Turnout near 80%, a record; Sánchez concedes after eight years.",
     "WHY IT MATTERS  Spain could seat its first far-right ministers since Franco.", "Reuters · El País", "OFFICIAL"),
    (2, "SHAN STATE, MYANMAR — WAR", "Air strike hits a wedding: 21 of 59 killed in junta raids",
     "Strikes over three days hit a wedding in Moe Bye, a market and a school-temple. Rescuers give the toll; the junta is silent.", None, "AFP · Reuters", "REPORTED"),
    (3, "KYIV — WAR", "1,017 drones in a single night over Russia",
     "Russia claims a second night of 1,000-plus interceptions. Ukraine says it downed 101 of 140 incoming; four civilians died.", None, "Russian Defence Ministry · AP", "CLAIM"),
    (4, "KUNAR, AFGHANISTAN — DISASTER", "Blast beside a school kills 10, hurts 110",
     "A mining explosives store next to a primary school in Asadabad blew up; most of the injured are children.", None, "AP · UNICEF", "OFFICIAL"),
    (5, "ILOCOS NORTE — MARITIME STANDOFF", "Philippines challenges Chinese survey ship",
     "Coast guard aircraft and ships confronted the research vessel Tan Suo Er Hao, accused of an illegal survey off Burgos.", None, "Reuters · Philippine Coast Guard", "OFFICIAL"),
    (6, "MANCHESTER — FOOTBALL", "Brentford rout United 4-0 at Old Trafford",
     "Callum Wilson scored twice on Pochettino's home debut. United sit 19th; Brentford's first win here since 1937.", None, "AP · The Times", "REPORTED"),
    (7, "TIRANA — PROTESTS", "Independence Day turns to clashes in Tirana",
     "Water cannon and tear gas against crowds demanding PM Rama quit; 12 more hurt on day two, after 30 on Saturday.", None, "Reuters · AP", "REPORTED"),
    (8, "TAIPEI — ELECTION", "Taiwan votes; Beijing answers back",
     "KMT holds Taipei 53.7–45.7; DPP doubles its local seats. Beijing calls reunification 'unstoppable'.", None, "CEC · BBC · Reuters", "ON RECORD"),
    (9, "KAMCHATKA — EARTHQUAKE", "M6.7 quake strikes Russia's far east",
     "An offshore tremor rattles the volcanic Kamchatka peninsula. Deep and far from towns, it caused no reported damage.", None, "USGS · GFZ", "ON RECORD"),
]

def card(s, x, y, w, ill_h, head_size, deck_size, kicker_size=21):
    n, kick, head, deck, why, src, status = s
    # border
    d.rectangle([x, y, x+w, y+ill_h+170], outline=(165, 145, 115), width=2)
    draw_ill(n, x+2, y+2, w-4, ill_h-4)
    badge_pill(d, x+2, y+2, w-4, ill_h-4, n, status)
    ty = y + ill_h + 10
    ty = textbox(d, f"s{n}-kicker", kick, SANS_B(kicker_size), x+10, ty, w-20, CRIMSON, lh=kicker_size+6)
    ty = textbox(d, f"s{n}-head", head, SERIF_B(head_size), x+10, ty+2, w-20, NAVY2, lh=head_size+7)
    ty = textbox(d, f"s{n}-deck", deck, SERIF(deck_size), x+10, ty+2, w-20, (48, 44, 38), lh=deck_size+6)
    if why:
        ty = textbox(d, f"s{n}-why", why, SANS_B(20), x+10, ty+4, w-20, GOLD2, lh=26)
    textbox(d, f"s{n}-src", src, SANS(17), x+10, ty+4, w-20, GREY, lh=22)
    return ty

# ---- 6. Lead zone y 424-1024 ----
LY = 424
# story 1 wide left
s1w = 1210
d.rectangle([MX, LY, MX+s1w, LY+600], outline=(165, 145, 115), width=2)
draw_ill(1, MX+2, LY+2, s1w-4, 282)
badge_pill(d, MX+2, LY+2, s1w-4, 282, 1, "OFFICIAL")
ty = LY + 294
ty = textbox(d, "s1-kicker", "MADRID — ELECTION", SANS_B(24), MX+12, ty, s1w-24, CRIMSON, lh=30)
ty = textbox(d, "s1-head", STORIES[0][2], SERIF_B(58), MX+12, ty+4, s1w-24, NAVY2, lh=64)
ty = textbox(d, "s1-deck", STORIES[0][3], SERIF(27), MX+12, ty+4, s1w-24, (48, 44, 38), lh=34)
ty = textbox(d, "s1-why", "WHY IT MATTERS   Spain could seat its first far-right ministers since Franco.", SANS_B(22), MX+12, ty+6, s1w-24, GOLD2, lh=28)
textbox(d, "s1-src", "Reuters · El País (Interior Ministry results)", SANS(18), MX+12, ty+6, s1w-24, GREY, lh=24)
# stories 2,3 right stacked
rx = MX + s1w + 24
rw = W - MX - rx
for idx, (sy, sh) in enumerate([(LY, 298), (LY+308, 278)]):
    s = STORIES[1+idx]
    n, kick, head, deck, why, src, status = s
    d.rectangle([rx, sy, rx+rw, sy+sh], outline=(165, 145, 115), width=2)
    ih = 120
    draw_ill(n, rx+2, sy+2, rw-4, ih)
    badge_pill(d, rx+2, sy+2, rw-4, ih, n, status)
    ty2 = sy + ih + 8
    ty2 = textbox(d, f"s{n}-kicker", kick, SANS_B(19), rx+10, ty2, rw-20, CRIMSON, lh=24)
    ty2 = textbox(d, f"s{n}-head", head, SERIF_B(28), rx+10, ty2+2, rw-20, NAVY2, lh=34)
    ty2 = textbox(d, f"s{n}-deck", deck, SERIF(20), rx+10, ty2+2, rw-20, (48, 44, 38), lh=25)
    textbox(d, f"s{n}-src", src, SANS(16), rx+10, ty2+3, rw-20, GREY, lh=20)

# ---- 7. Grid 4-9 y 1030-1664: solid category bar + 128px illustration ----
GY = 1030
gw = (CW - 48) // 3
BAR = {4: ("DISASTER", CRIMSON), 5: ("MARITIME", (30, 90, 150)),
       6: ("FOOTBALL", (34, 138, 58)), 7: ("PROTESTS", (200, 110, 30)),
       8: ("ELECTION", NAVY), 9: ("EARTHQUAKE", (96, 70, 130))}
for r in range(2):
    for c in range(3):
        s = STORIES[3 + r*3 + c]
        gx = MX + c*(gw+24); gy = GY + r*322
        # card height fixed 312
        d.rectangle([gx, gy, gx+gw, gy+312], outline=(165, 145, 115), width=2)
        n, kick, head, deck, why, src, status = s
        # solid category bar, 22px, inside the border
        blab, bcol = BAR[n]
        d.rectangle([gx+2, gy+2, gx+gw-2, gy+24], fill=bcol)
        d.text((gx+12, gy+7), blab, font=SANS_B(15), fill=(255, 255, 255))
        draw_ill(n, gx+2, gy+24, gw-4, 128)
        badge_pill(d, gx+2, gy+24, gw-4, 128, n, status)
        ty3 = gy + 158
        ty3 = textbox(d, f"s{n}-kicker", kick, SANS_B(18), gx+10, ty3, gw-20, CRIMSON, lh=23)
        ty3 = textbox(d, f"s{n}-head", head, SERIF_B(26), gx+10, ty3+2, gw-20, NAVY2, lh=30)
        ty3 = textbox(d, f"s{n}-deck", deck, SERIF(18), gx+10, ty3+2, gw-20, (48, 44, 38), lh=20)
        textbox(d, f"s{n}-src", src, SANS(15), gx+10, ty3+2, gw-20, GREY, lh=19)

# ---- 8. Also-on + map/datecheck y 1695-1980 ----
AY = 1695
d.text((MX, AY), "ALSO ON SUNDAY 29 NOVEMBER", font=SANS_B(26), fill=NAVY)
d.line([MX, AY+36, MX+1420, AY+36], fill=NAVY, width=3)
also = [
    (10, "Jerusalem — Netanyahu offers Eisenkot first term (BBC)"),
    (11, "Gaza — Israeli strike kills two MSF aid workers (Reuters)"),
    (12, "Los Angeles — M5.0 quake off Manhattan Beach (AP)"),
    (13, "Lusail — Antonelli wins Qatar GP, 10th win (Reuters)"),
    (14, "Riyadh — coalition strikes 19 Houthi targets (AP)"),
    (15, "Islamabad — Pakistan sends troops to Saudi Arabia (AP)"),
    (16, "Gulf of Oman — US disables ship breaching Iran blockade (AP)"),
    (17, "Bern — Switzerland votes to ease arms export rules (Globe Recap)"),
    (18, "Melbourne — Wilson sworn in as first female premier (10 News)"),
    (19, "Wellington — Tall Blacks qualify for 2027 World Cup (NZ Herald)"),
    (20, "Moe Bye — rescuers search the wedding ruins (AFP)"),
    (21, "Mrauk-U — nine killed at a market in Rakhine (AFP)"),
    (22, "Madrid — polls close 20:00 CET; count tonight (Reuters)"),
    (23, "Taipei — KMT holds capital, Chiang 53.7–45.7 (Reuters)"),
    (24, "Tirana — students call day two of protests (Reuters)"),
    (25, "Kyiv — Zelensky: 1,960+ drones, 1,600+ bombs in a week (AP)"),
    (26, "Beijing — China insists on reunification after DPP gains (BBC)"),
    (27, "Tehran — Iran 'used Starlink' for drone control (Washington Post)"),
    (28, "Montevideo — Palmeiras lift a 4th Libertadores (Reuters)"),
    (29, "Tbilisi — tens of thousands rally for the EU (AFP)"),
    (30, "West Bank — Israeli forces fatally shoot a Palestinian (AP)"),
    (31, "Gaza — Hamas says strike targeted al-Hayya son (AP)"),
    (32, "California — Mike Love, Beach Boys co-founder, dies at 85 (Zark)"),
]
cols = [also[0:6], also[6:12], also[12:18], also[18:23]]
colw = 1420 // 4
# REV4: place-name category colours (winner pattern 20 Nov #1) — no NAVY here,
# navy at 17px reads as black on the honey cream.
BLUE = (30, 90, 150)
GREEN = (16, 96, 36)
TEAL = (0, 90, 90)
SLATE_PURPLE = (70, 45, 110)
ORANGE = (170, 80, 10)
BRONZE_DARK = (120, 80, 10)  # REV6: dark bronze for place name #32 only; GOLD2 global untouched
CATCOL = {10: BLUE, 11: CRIMSON, 12: SLATE_PURPLE, 13: GREEN, 14: CRIMSON,
          15: CRIMSON, 16: TEAL, 17: BLUE, 18: BLUE, 19: GREEN, 20: CRIMSON,
          21: CRIMSON, 22: BLUE, 23: BLUE, 24: ORANGE, 25: CRIMSON, 26: BLUE,
          27: CRIMSON, 28: GREEN, 29: ORANGE, 30: CRIMSON, 31: CRIMSON,
          32: BRONZE_DARK}
for ci, col in enumerate(cols):
    cx0 = MX + ci*colw
    yy = AY + 48
    for n, t in col:
        # number red bold + text wrapped 2 lines
        textbox(d, f"also{n}", f"{n}  {t}", SANS(17), cx0, yy, colw-14, (44, 38, 30), lh=20, max_lines=2)
        # recolour number: draw red number over start
        d.text((cx0, yy), str(n), font=SANS_B(17), fill=CRIMSON)
        # recolour place name: bold is wider than regular, so overdrawing the
        # dark glyphs leaves ghost strokes — erase the regular glyphs first
        # (cream rect over the place span only), then draw bold coloured name
        # NOTE: wrap() collapses the two spaces after the number to ONE, so the
        # drawn place name starts at textlength(f"{n} ") — using two spaces
        # (as first tried) lands the bold name ~5px too far right and leaves
        # the regular first-letter stem visible as a dark sliver.
        place = t.split(" — ")[0]
        x_place = cx0 + d.textlength(f"{n} ", font=SANS(17))
        pw = d.textlength(place, font=SANS(17))
        d.rectangle([x_place - 1, yy - 2, x_place + pw + 1, yy + 20], fill=CREAM)
        d.text((x_place, yy), place, font=SANS_B(17), fill=CATCOL[n])
        yy += 42
    LOG.append({"box": f"also-col{ci}", "lines": len(col), "last_bottom": yy})

# Map + DATE CHECK right column
mapx = MX + 1444
mapw = W - MX - mapx
d.text((mapx, AY), "WHERE IT HAPPENED — pins 1–9 as pictured", font=SANS_B(20), fill=NAVY)
# dotted map
mx0, my0, mw, mh = mapx, AY+32, mapw, 120
d.rectangle([mx0, my0, mx0+mw, my0+mh], fill=(228, 236, 222), outline=(165, 145, 115), width=2)
# simplified continent polygons in lon/lat
conts = [
    [(-168,66),(-140,70),(-120,72),(-95,80),(-80,73),(-55,60),(-65,45),(-75,35),(-80,25),(-97,16),(-105,20),(-125,40),(-155,58)],
    [(-80,10),(-60,5),(-35,-5),(-40,-25),(-55,-35),(-70,-40),(-75,-20),(-80,-5)],
    [(-10,36),(-10,58),(5,58),(10,55),(20,54),(30,60),(40,68),(45,55),(30,45),(20,40),(10,38),(0,36)],
    [(-18,35),(-10,30),(0,35),(10,37),(20,32),(30,31),(35,28),(43,12),(48,11),(40,0),(35,-20),(20,-35),(15,-30),(12,-18),(9,4),(-8,5),(-17,15)],
    [(60,70),(100,77),(130,72),(160,70),(180,66),(160,60),(140,40),(130,33),(120,20),(105,10),(100,15),(95,5),(90,22),(80,8),(75,20),(65,25),(55,25),(45,30),(42,40),(50,55)],
    [(113,-22),(114,-32),(130,-32),(140,-38),(150,-37),(153,-27),(146,-19),(142,-11),(132,-12),(122,-14)],
]
def inside(px, py, poly):
    ins = False; n = len(poly)
    for i in range(n):
        x1, y1 = poly[i]; x2, y2 = poly[(i+1) % n]
        if ((y1 > py) != (y2 > py)):
            xin = (x2-x1)*(py-y1)/(y2-y1)+x1
            if px < xin: ins = not ins
    return ins
for gx in range(mx0+6, mx0+mw-4, 8):
    for gy in range(my0+6, my0+mh-4, 8):
        lon = (gx-mx0)/mw*360-180; lat = 90-(gy-my0)/mh*180
        if any(inside(lon, lat, c) for c in conts):
            d.ellipse([gx-2, gy-2, gx+2, gy+2], fill=(128, 156, 116))
cities = [("Madrid",-3.7,40.4,1),("Shan",98,21,2),("Kyiv",30.5,50.4,3),("Kunar",71,34.8,4),("Ilocos",120.5,18.2,5),("Manchester",-2.2,53.5,6),("Tirana",19.8,41.3,7),("Taipei",121.5,25,8),("Kamchatka",158,53,9)]
# nudge overlapping pins apart: Madrid/Manchester (~9px), Tirana/Kyiv (~18px) and
# Ilocos/Taipei (~5px) sit closer than the 22px pin diameter, so pins 1 and 5
# were hidden behind 6 and 8 and 3/7 touched. Schematic map: small displacement
# keeps all 9 pins distinctly visible. Verified pairwise distances after nudge
# are all >= 29px (1-6 30.8, 3-7 37.2, 5-8 34.3, nearest neighbour 5-2 29.5).
PIN_OFF = {1:(-8,8), 3:(8,-6), 5:(-10,14), 6:(8,-8), 7:(-8,6), 8:(10,-8)}
for name, lon, lat, n in cities:
    dx, dy = PIN_OFF.get(n, (0,0))
    px = mx0 + (lon+180)/360*mw + dx; py = my0 + (90-lat)/180*mh + dy
    d.ellipse([px-11, py-11, px+11, py+11], fill=BADGE, outline=(255,255,255), width=2)
    f = SANS_B(15)
    d.text((px-d.textlength(str(n), font=f)/2, py-8), str(n), font=f, fill=(255,255,255))
textbox(d, "map-cities", "Madrid · Shan · Kyiv · Kunar · Ilocos · Manchester · Tirana · Taipei · Kamchatka",
        SANS(15), mapx, my0+mh+4, mapw, (66, 58, 46), lh=18)
# DATE CHECK box
dy = AY + 32 + 120 + 45
d.rectangle([mapx, dy, mapx+mapw, dy+92], outline=CRIMSON, width=3)
d.rectangle([mapx, dy, mapx+mapw, dy+30], fill=CRIMSON)
d.text((mapx+10, dy+4), "DATE CHECK", font=SANS_B(20), fill=(255,255,255))
textbox(d, "datecheck", "Every story happened on or was first reported on Sunday 29 Nov 2026. Left out: US Black Friday sales ($13.1bn, Sat 28). Tonight: Spain's new government; aftershocks off Los Angeles.",
        SANS(15), mapx+10, dy+34, mapw-20, (44, 38, 30), lh=18)

# ---- Footer ----
d.line([MX, 2000, W-MX, 2000], fill=(158, 138, 108), width=2)
textbox(d, "footer-legend", "OFFICIAL authority's own word  ·  REPORTED named outlets  ·  CLAIM one side's account, unverified  ·  ON RECORD named official",
        SANS_B(18), MX, 2010, 1450, (66, 58, 46), lh=24)
ft = "NEWS-29 — THE WORLD IN ONE DAY"; d.text((W-MX-d.textlength(ft, font=SANS_B(18)), 2010), ft, font=SANS_B(18), fill=CRIMSON)

img.save(os.path.join(os.path.dirname(os.path.abspath(__file__)), "entry-white.png"))
img.resize((300, 300), Image.LANCZOS).save(os.path.join(os.path.dirname(os.path.abspath(__file__)), "entry-white-300px.jpg"), quality=92)
with open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "measurement-log-white.json"), "w") as f:
    json.dump(LOG, f, indent=2)
print("saved entry-white.png 2048x2048, boxes:", len(LOG))
for e in LOG:
    print(e["box"], e["lines"], "bottom", e["last_bottom"])
