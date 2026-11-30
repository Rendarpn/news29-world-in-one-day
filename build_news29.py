#!/usr/bin/env python3
"""NEWS-29 entry renderer — Python + Pillow, measured boxes, 2048x2048."""
import json, os, textwrap
from PIL import Image, ImageDraw, ImageFont

W = H = 2048
CREAM = (245, 241, 230)
CREAM2 = (251, 248, 240)
NAVY = (22, 40, 64)
NAVY2 = (14, 41, 70)
NAVY3 = (36, 43, 69)
CRIMSON = (164, 42, 55)
BADGE = (186, 27, 49)
GOLD = (224, 183, 104)
GOLD2 = (172, 140, 53)
GREY = (90, 88, 80)
DARK = (30, 32, 50)
CLAIM = (122, 52, 40)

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

def person(d, cx, cy, s, shirt, pants=(40,40,50), skin=(232,190,150)):
    # simple flat person: head, body, legs
    d.ellipse([cx-0.32*s, cy-1.55*s, cx+0.32*s, cy-0.9*s], fill=skin)
    d.ellipse([cx-0.32*s, cy-1.62*s, cx+0.32*s, cy-1.05*s], fill=(50,40,35))
    d.polygon([(cx-0.42*s, cy-0.9*s), (cx+0.42*s, cy-0.9*s), (cx+0.5*s, cy+0.15*s), (cx-0.5*s, cy+0.15*s)], fill=shirt)
    d.rectangle([cx-0.42*s, cy+0.15*s, cx-0.08*s, cy+1.0*s], fill=pants)
    d.rectangle([cx+0.08*s, cy+0.15*s, cx+0.42*s, cy+1.0*s], fill=pants)

def tree(d, x, y, s):
    d.polygon([(x, y-2.2*s), (x-0.8*s, y-0.5*s), (x+0.8*s, y-0.5*s)], fill=(46,110,70))
    d.polygon([(x, y-1.7*s), (x-0.65*s, y), (x+0.65*s, y)], fill=(58,130,82))
    d.rectangle([x-0.12*s, y, x+0.12*s, y+0.5*s], fill=(110,80,50))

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
textbox(d, "masthead", "Sunday 29 November 2026", SERIF_B(112), MX, 48, CW, NAVY2, lh=118, align="center")
# ---- 3. Deck ----
textbox(d, "deck", "Spain's right wins — Sánchez concedes after eight years  ·  a wedding bombed in Myanmar  ·  1,017 drones over Russia",
        SERIF_BI(28), MX+40, 178, CW-80, CRIMSON, lh=36, align="center")
d.line([MX, 228, W-MX, 228], fill=(180,170,150), width=2)

# ---- 4. Numbers strip y 238-350 ----
nums = [
    ("1,017", "drones Russia claims downed in one night"),
    ("59", "killed in Myanmar air strikes in three days"),
    ("110", "hurt in the Kunar school blast — 10 dead"),
    ("350", "seats at stake in Spain — 176 to rule"),
    ("49", "nautical miles off Burgos, Philippines"),
    ("4–0", "Brentford at Old Trafford — first since 1937"),
]
cellw = CW / 6
for i, (n, cap) in enumerate(nums):
    x0 = MX + i*cellw
    if i: d.line([x0, 246, x0, 342], fill=(190,180,160), width=2)
    f = SANS_B(58)
    d.text((x0 + (cellw - d.textlength(n, font=f))/2, 240), n, font=f, fill=NAVY3)
    textbox(d, f"num{i+1}", cap, SANS(20), x0+12, 302, cellw-24, (70,70,70), lh=24, align="center", max_lines=2)
d.line([MX, 352, W-MX, 352], fill=(180,170,150), width=2)

# ---- 5. Region chips y 366-408 ----
chips = ["EUROPE 9","MIDDLE EAST 8","SE ASIA 4","E ASIA 4","S ASIA 2","N AMERICA 2","S AMERICA 1","OCEANIA 2"]
cx = MX
cf = SANS_B(21)
for c in chips:
    w, _ = pill(d, cx, 366, c, cf, NAVY)
    cx += w + 12

# ================= ILLUSTRATIONS =================
def ill1(x, y, w, h):
    d.rectangle([x, y, x+w, y+h], fill=(243, 232, 205))
    d.rectangle([x, y+h-58, x+w, y+h], fill=(222, 200, 160))  # floor
    # board left — starts right of the badge (badge ends x+56), short lines fit
    bw = 232
    d.rectangle([x+64, y+16, x+64+bw, y+112], fill=(255,255,255), outline=NAVY, width=3)
    d.text((x+74, y+22), "CONGRESO · 350", font=SANS_B(17), fill=NAVY)
    d.text((x+74, y+44), "RESULTS — NOT POLLS", font=SANS_B(15), fill=CRIMSON)
    d.text((x+74, y+66), "PP 132 · PSOE 115", font=SANS_B(16), fill=NAVY)
    d.text((x+74, y+88), "VOX 52 · RIGHT 186", font=SANS_B(15), fill=NAVY)
    # flag right
    fx, fy = x+int(w*0.70), y+18
    fw = int(w*0.27)
    d.rectangle([fx, fy, fx+fw, fy+30], fill=(198,12,48))
    d.rectangle([fx, fy+30, fx+fw, fy+60], fill=(255,200,40))
    d.rectangle([fx, fy+60, fx+fw, fy+90], fill=(198,12,48))
    d.rectangle([fx-5, fy, fx, fy+140], fill=(90,70,40))
    d.rectangle([fx, fy+96, fx+fw, fy+124], fill=NAVY)
    d.text((fx+18, fy+101), "VOTING TODAY", font=SANS_B(19), fill=(255,255,255))
    # big voter centre (red shirt), smaller so board/flag stay clear
    person(d, x+int(w*0.50), y+150, 72, (186,27,49))
    # small queue between board and voter
    for j, sh in enumerate([(40,60,110),(110,90,60)]):
        person(d, x+int(w*0.36)+j*52, y+205, 36, sh)
    # glass ballot box bottom-right, below flag
    bx0, by0 = x+int(w*0.68), y+h-118
    d.rectangle([bx0, by0, bx0+int(w*0.29), by0+100], fill=(200,225,235), outline=NAVY, width=4)
    d.rectangle([bx0, by0, bx0+int(w*0.29), by0+16], fill=NAVY)
    d.rectangle([bx0+int(w*0.11), by0-22, bx0+int(w*0.18), by0+4], fill=(255,255,255), outline=NAVY, width=2)
    for j in range(2):
        d.rectangle([bx0+16+j*88, by0+48, bx0+76+j*88, by0+82], fill=(255,255,255), outline=(150,170,180), width=2)
    # booth far left
    d.rectangle([x+6, y+130, x+44, y+h-58], fill=(180,200,215), outline=NAVY, width=2)

def ill2(x, y, w, h):
    d.rectangle([x, y, x+w, y+h], fill=(238, 222, 190))
    d.rectangle([x, y, x+w, y+52], fill=(250, 235, 205))
    # smoke clouds
    for sx, sy, s in [(x+120, y+40, 46), (x+200, y+22, 36), (x+520, y+30, 40)]:
        d.ellipse([sx, sy, sx+s, sy+s*0.7], fill=(150,140,130))
        d.ellipse([sx+20, sy-12, sx+20+s, sy-12+s*0.7], fill=(170,160,150))
    # damaged wedding hall / village building (proportional to h)
    top = y + int(h*0.62); mid = y + int(h*0.32)
    d.polygon([(x+60, top), (x+360, top), (x+400, y+h-8), (x+20, y+h-8)], fill=(200,170,130))
    d.polygon([(x+60, top), (x+210, mid), (x+360, top)], fill=(150,60,50))
    d.rectangle([x+90, top+18, x+150, y+h-8], fill=(120,70,60))
    d.rectangle([x+230, top+18, x+290, top+48], fill=(90,60,50))
    # rubble
    for j, (rx, rw) in enumerate([(x+420, 60), (x+500, 44), (x+580, 52)]):
        ry = y+h-8
        d.polygon([(rx, ry), (rx+rw, ry), (rx+rw-10, ry-18), (rx+10, ry-14)], fill=(140,120,100))
    # rescuers
    person(d, x+480, y+h-16, 26, (220,120,40))
    person(d, x+560, y+h-16, 26, (40,90,140))
    person(d, x+640, y+h-16, 26, (200,200,200))
    # string lights / garland remnant
    d.arc([x+40, y+int(h*0.3), x+420, y+int(h*0.85)], 0, 180, fill=(220,150,40), width=3)
    for j in range(6):
        d.ellipse([x+70+j*55, top+6, x+82+j*55, top+16], fill=(220,150,40))

def ill3(x, y, w, h):
    # DARK night panel
    d.rectangle([x, y, x+w, y+h], fill=(10, 16, 42))
    for sx, sy in [(x+40,y+20),(x+150,y+45),(x+300,y+15),(x+480,y+35),(x+620,y+18),(x+90,y+70),(x+420,y+60)]:
        d.ellipse([sx, sy, sx+4, sy+4], fill=(255,255,255))
    # moon
    d.ellipse([x+w-90, y+14, x+w-46, y+58], fill=(245,230,170))
    # drone trails orange arcs
    for j, yy in enumerate([30, 55, 80]):
        d.arc([x+20+j*180, y+yy-30, x+260+j*180, y+yy+70], 200, 340, fill=(255,140,40), width=5)
        d.ellipse([x+230+j*180, y+yy+18, x+242+j*180, y+yy+30], fill=(255,180,80))
    # city lights below
    d.rectangle([x, y+h-42, x+w, y+h], fill=(20,26,55))
    for j in range(14):
        bx = x+12+j*52
        bh = 18 + (j*7 % 22)
        d.rectangle([bx, y+h-42-bh+18, bx+34, y+h-8], fill=(30,40,80))
        for k in range(2):
            d.rectangle([bx+6+k*14, y+h-30+k*8, bx+12+k*14, y+h-24+k*8], fill=(255,200,90))

def ill4(x, y, w, h):
    d.rectangle([x, y, x+w, y+h], fill=(214, 228, 235))
    # mountains
    d.polygon([(x, y+90), (x+140, y+10), (x+280, y+90)], fill=(140,160,175))
    d.polygon([(x+140, y+10), (x+180, y+38), (x+120, y+38)], fill=(255,255,255))
    d.polygon([(x+220, y+90), (x+380, y+20), (x+540, y+90)], fill=(120,145,165))
    d.polygon([(x+380, y+20), (x+415, y+48), (x+350, y+48)], fill=(255,255,255))
    d.polygon([(x+480, y+90), (x+620, y+30), (x+w, y+90)], fill=(150,168,180))
    # school building
    d.rectangle([x+90, y+110, x+520, y+h-30], fill=(240,225,190), outline=(120,90,60), width=3)
    d.polygon([(x+70, y+110), (x+305, y+70), (x+540, y+110)], fill=(170,50,45))
    d.rectangle([x+270, y+170, x+340, y+h-30], fill=(120,70,55))
    for j in range(3):
        d.rectangle([x+120+j*110, y+140, x+170+j*110, y+180], fill=(90,130,160))
    # rubble + crack
    d.polygon([(x+520, y+h-30), (x+620, y+h-30), (x+600, y+h-70), (x+540, y+h-60)], fill=(160,140,115))
    d.line([x+420, y+120, x+440, y+160, x+425, y+190], fill=(90,60,40), width=3)
    # people / rescuers
    person(d, x+580, y+h-40, 34, (200,90,40))
    person(d, x+650, y+h-40, 34, (40,100,140))
    tree(d, x+40, y+h-40, 22); tree(d, x+w-30, y+h-40, 22)

def ill5(x, y, w, h):
    d.rectangle([x, y, x+w, y+70], fill=(175, 215, 235))
    d.ellipse([x+40, y+16, x+110, y+44], fill=(255,255,255))
    d.ellipse([x+80, y+26, x+150, y+50], fill=(255,255,255))
    d.rectangle([x, y+70, x+w, y+h], fill=(40, 110, 165))
    for j in range(5):
        d.arc([x+30+j*140, y+110, x+110+j*140, y+150], 0, 180, fill=(255,255,255), width=3)
    # research vessel (centre, grey)
    d.polygon([(x+220, y+95), (x+520, y+95), (x+490, y+130), (x+250, y+130)], fill=(200,205,210))
    d.rectangle([x+300, y+60, x+430, y+95], fill=(240,240,240))
    d.rectangle([x+330, y+40, x+380, y+60], fill=(180,60,50))
    d.line([x+430, y+60, x+470, y+30], fill=(60,60,60), width=3)
    # coast guard ship (right, white/orange)
    d.polygon([(x+540, y+120), (x+700, y+120), (x+680, y+150), (x+560, y+150)], fill=(255,255,255))
    d.rectangle([x+580, y+95, x+650, y+120], fill=(255,140,40))
    d.rectangle([x+600, y+78, x+630, y+95], fill=(255,255,255))
    # aircraft top-left
    d.ellipse([x+30, y+55, x+150, y+75], fill=(230,230,230))
    d.polygon([(x+150, y+60), (x+200, y+52), (x+200, y+68)], fill=(200,200,200))
    d.polygon([(x+80, y+55), (x+95, y+35), (x+110, y+55)], fill=(180,180,180))
    # buoy
    d.polygon([(x+60, y+150), (x+90, y+150), (x+82, y+130), (x+68, y+130)], fill=(220,60,40))

def ill6(x, y, w, h):
    d.rectangle([x, y, x+w, y+80], fill=(30, 45, 80))  # stands
    # crowd dots
    for j in range(28):
        cxp = x+12+(j%14)*52; cyp = y+14+(j//14)*28
        d.ellipse([cxp, cyp, cxp+10, cyp+10], fill=[(220,60,60),(255,255,255),(255,200,60),(80,160,220)][j%4])
    # scoreboard
    d.rectangle([x+70, y+18, x+w-190, y+72], fill=(15,15,20), outline=(255,200,60), width=3)
    d.text((x+92, y+24), "STRETFORD END", font=SANS_B(18), fill=(255,255,255))
    d.text((x+92, y+44), "MAN UTD  0 – 4  BRENTFORD", font=SANS_B(24), fill=(255,200,60))
    # pitch
    d.rectangle([x, y+80, x+w, y+h], fill=(50, 150, 70))
    d.rectangle([x, y+80, x+w, y+92], fill=(255,255,255))
    for j in range(6):
        d.rectangle([x+j*(w//6), y+92, x+(j+1)*(w//6), y+h], fill=(55,160,75) if j%2 else (45,140,65))
    d.ellipse([x+w//2-60, y+120, x+w//2+60, y+175], fill=None, outline=(255,255,255), width=3)
    d.line([x+w//2, y+92, x+w//2, y+h], fill=(255,255,255), width=3)
    # players
    person(d, x+120, y+h-30, 30, (200,30,30))
    person(d, x+w-140, y+h-30, 30, (255,255,255))
    d.ellipse([x+w//2-8, y+h-18, x+w//2+8, y+h-2], fill=(255,255,255))
    # goal
    d.rectangle([x+w-90, y+100, x+w-10, y+150], fill=None, outline=(255,255,255), width=4)

def ill7(x, y, w, h):
    d.rectangle([x, y, x+w, y+90], fill=(200, 210, 220))
    # buildings
    for j, (bx, bw, bh, col) in enumerate([(x+10,90,70,(180,170,150)), (x+110,70,90,(160,150,140)), (x+190,100,60,(200,185,160))]):
        d.rectangle([bx, y+90-bh, bx+bw, y+90], fill=col)
        for k in range(3):
            d.rectangle([bx+10+k*24, y+90-bh+12, bx+22+k*24, y+90-bh+28], fill=(60,80,110))
    # square ground
    d.rectangle([x, y+90, x+w, y+h], fill=(210, 200, 180))
    # protesters with flags
    for j in range(5):
        px = x+40+j*62
        person(d, px, y+130, 34, [(200,40,40),(40,60,120),(220,220,220)][j%3])
        d.line([px+14, y+70, px+14, y+110], fill=(80,60,40), width=3)
        d.polygon([(px+14, y+70), (px+44, y+80), (px+14, y+92)], fill=(200,40,40))
    # police van + water cannon right
    d.rectangle([x+w-260, y+95, x+w-20, y+150], fill=(40,60,90))
    d.rectangle([x+w-240, y+105, x+w-180, y+125], fill=(180,210,230))
    d.ellipse([x+w-220, y+150, x+w-190, y+178], fill=(20,20,20))
    d.ellipse([x+w-80, y+150, x+w-50, y+178], fill=(20,20,20))
    d.line([x+w-260, y+110, x+w-320, y+90], fill=(90,110,130), width=8)
    # water spray arcs
    for j in range(3):
        d.arc([x+w-420, y+60+j*12, x+w-300, y+120+j*12], 180, 270, fill=(150,200,230), width=3)

def ill8(x, y, w, h):
    # DARK night panel
    d.rectangle([x, y, x+w, y+h], fill=(12, 18, 48))
    for sx, sy in [(x+30,y+18),(x+120,y+40),(x+260,y+14),(x+420,y+30),(x+560,y+16),(x+640,y+44)]:
        d.ellipse([sx, sy, sx+4, sy+4], fill=(255,220,120))
    # skyline
    for j, (bx, bw, bh) in enumerate([(x+10,60,70),(x+80,50,100),(x+140,70,130),(x+220,55,90),(x+285,80,150),(x+375,60,110),(x+445,70,80),(x+525,55,120),(x+590,65,95)]):
        d.rectangle([bx, y+h-30-bh, bx+bw, y+h-30], fill=(25,35,75))
        for k in range(bh//18):
            for m in range(bw//18):
                if (j+k+m) % 2 == 0:
                    d.rectangle([bx+6+m*18, y+h-30-bh+8+k*18, bx+12+m*18, y+h-30-bh+14+k*18], fill=(255,200,90))
    # Taipei 101-like tower centre-right
    tx = x+w//2
    d.polygon([(tx-28, y+h-30), (tx-18, y+18), (tx+18, y+18), (tx+28, y+h-30)], fill=(35,55,110))
    for k in range(5):
        d.rectangle([tx-20, y+30+k*22, tx+20, y+36+k*22], fill=(255,200,90))
    # board
    d.rectangle([x+70, y+16, x+314, y+56], fill=(15,15,20), outline=(255,200,60), width=3)
    d.text((x+82, y+24), "TAIPEI  53.7 – 45.7", font=SANS_B(20), fill=(255,200,60))
    # street + people silhouettes
    d.rectangle([x, y+h-30, x+w, y+h], fill=(20,25,55))
    for j in range(6):
        person(d, x+50+j*90, y+h-8, 20, (120,120,140))

def ill9(x, y, w, h):
    d.rectangle([x, y, x+w, y+80], fill=(190, 220, 235))
    d.ellipse([x+60, y+14, x+130, y+40], fill=(255,255,255))
    # volcano
    d.polygon([(x+60, y+110), (x+330, y+10), (x+600, y+110)], fill=(120,130,145))
    d.polygon([(x+330, y+10), (x+365, y+42), (x+295, y+42)], fill=(255,255,255))
    d.polygon([(x+330, y+10), (x+350, y+30), (x+315, y+30)], fill=(200,60,40))  # crater glow
    d.rectangle([x, y+110, x+w, y+h], fill=(50, 120, 170))
    # seismic rings
    for r in [30, 55, 80, 105]:
        d.ellipse([x+480-r, y+150-r*0.45, x+480+r, y+150+r*0.45], outline=(255,255,255), width=3)
    d.ellipse([x+472, y+142, x+488, y+158], fill=(200,40,40))
    # ship
    d.polygon([(x+80, y+150), (x+220, y+150), (x+200, y+175), (x+100, y+175)], fill=(40,40,50))
    d.rectangle([x+130, y+125, x+180, y+150], fill=(255,255,255))
    # waves
    for j in range(4):
        d.arc([x+20+j*160, y+185, x+100+j*160, y+215], 0, 180, fill=(255,255,255), width=3)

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
    d.rectangle([x, y, x+w, y+ill_h+170], outline=(190,180,160), width=2)
    draw_ill(n, x+2, y+2, w-4, ill_h-4)
    badge_pill(d, x+2, y+2, w-4, ill_h-4, n, status)
    ty = y + ill_h + 10
    ty = textbox(d, f"s{n}-kicker", kick, SANS_B(kicker_size), x+10, ty, w-20, CRIMSON, lh=kicker_size+6)
    ty = textbox(d, f"s{n}-head", head, SERIF_B(head_size), x+10, ty+2, w-20, NAVY2, lh=head_size+7)
    ty = textbox(d, f"s{n}-deck", deck, SERIF(deck_size), x+10, ty+2, w-20, (50,50,50), lh=deck_size+6)
    if why:
        ty = textbox(d, f"s{n}-why", why, SANS_B(20), x+10, ty+4, w-20, GOLD2, lh=26)
    textbox(d, f"s{n}-src", src, SANS(17), x+10, ty+4, w-20, GREY, lh=22)
    return ty

# ---- 6. Lead zone y 424-1010 ----
LY = 424
# story 1 wide left
s1w = 1210
d.rectangle([MX, LY, MX+s1w, LY+606], outline=(190,180,160), width=2)
draw_ill(1, MX+2, LY+2, s1w-4, 288)
badge_pill(d, MX+2, LY+2, s1w-4, 288, 1, "OFFICIAL")
ty = LY + 300
ty = textbox(d, "s1-kicker", "MADRID — ELECTION", SANS_B(24), MX+12, ty, s1w-24, CRIMSON, lh=30)
ty = textbox(d, "s1-head", STORIES[0][2], SERIF_B(58), MX+12, ty+4, s1w-24, NAVY2, lh=64)
ty = textbox(d, "s1-deck", STORIES[0][3], SERIF(27), MX+12, ty+4, s1w-24, (50,50,50), lh=34)
ty = textbox(d, "s1-why", "WHY IT MATTERS   Spain could seat its first far-right ministers since Franco.", SANS_B(22), MX+12, ty+6, s1w-24, GOLD2, lh=28)
textbox(d, "s1-src", "Reuters · El País (Interior Ministry results)", SANS(18), MX+12, ty+6, s1w-24, GREY, lh=24)
# stories 2,3 right stacked
rx = MX + s1w + 24
rw = W - MX - rx
for idx, (sy, sh) in enumerate([(LY, 298), (LY+308, 278)]):
    s = STORIES[1+idx]
    n, kick, head, deck, why, src, status = s
    d.rectangle([rx, sy, rx+rw, sy+sh], outline=(190,180,160), width=2)
    ih = 120
    draw_ill(n, rx+2, sy+2, rw-4, ih)
    badge_pill(d, rx+2, sy+2, rw-4, ih, n, status)
    ty2 = sy + ih + 8
    ty2 = textbox(d, f"s{n}-kicker", kick, SANS_B(19), rx+10, ty2, rw-20, CRIMSON, lh=24)
    ty2 = textbox(d, f"s{n}-head", head, SERIF_B(28), rx+10, ty2+2, rw-20, NAVY2, lh=34)
    ty2 = textbox(d, f"s{n}-deck", deck, SERIF(20), rx+10, ty2+2, rw-20, (50,50,50), lh=25)
    textbox(d, f"s{n}-src", src, SANS(16), rx+10, ty2+3, rw-20, GREY, lh=20)

# ---- 7. Grid 4-9 y 1030-1680 ----
GY = 1030
gw = (CW - 48) // 3
for r in range(2):
    for c in range(3):
        s = STORIES[3 + r*3 + c]
        gx = MX + c*(gw+24); gy = GY + r*325
        # card height fixed 315
        d.rectangle([gx, gy, gx+gw, gy+315], outline=(190,180,160), width=2)
        n, kick, head, deck, why, src, status = s
        draw_ill(n, gx+2, gy+2, gw-4, 140)
        badge_pill(d, gx+2, gy+2, gw-4, 140, n, status)
        ty3 = gy + 150
        ty3 = textbox(d, f"s{n}-kicker", kick, SANS_B(18), gx+10, ty3, gw-20, CRIMSON, lh=23)
        ty3 = textbox(d, f"s{n}-head", head, SERIF_B(26), gx+10, ty3+2, gw-20, NAVY2, lh=31)
        ty3 = textbox(d, f"s{n}-deck", deck, SERIF(18), gx+10, ty3+2, gw-20, (50,50,50), lh=22)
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
    (18, "Melbourne — Wilson sworn in as Victoria's first female Liberal premier (10 News)"),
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
for ci, col in enumerate(cols):
    cx0 = MX + ci*colw
    yy = AY + 48
    for n, t in col:
        # number red bold + text wrapped 2 lines
        textbox(d, f"also{n}", f"{n}  {t}", SANS(17), cx0, yy, colw-14, (40,40,40), lh=20, max_lines=2)
        # recolour number: draw red number over start
        d.text((cx0, yy), str(n), font=SANS_B(17), fill=CRIMSON)
        yy += 42
    LOG.append({"box": f"also-col{ci}", "lines": len(col), "last_bottom": yy})

# Map + DATE CHECK right column
mapx = MX + 1444
mapw = W - MX - mapx
d.text((mapx, AY), "WHERE IT HAPPENED — pins 1–9 as pictured", font=SANS_B(20), fill=NAVY)
# dotted map
mx0, my0, mw, mh = mapx, AY+32, mapw, 120
d.rectangle([mx0, my0, mx0+mw, my0+mh], fill=(238, 242, 235), outline=(190,180,160), width=2)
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
            d.ellipse([gx-2, gy-2, gx+2, gy+2], fill=(150,170,140))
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
        SANS(15), mapx, my0+mh+4, mapw, (60,60,60), lh=18)
# DATE CHECK box
dy = AY + 32 + 120 + 45
d.rectangle([mapx, dy, mapx+mapw, dy+92], outline=CRIMSON, width=3)
d.rectangle([mapx, dy, mapx+mapw, dy+30], fill=CRIMSON)
d.text((mapx+10, dy+4), "DATE CHECK", font=SANS_B(20), fill=(255,255,255))
textbox(d, "datecheck", "Every story happened on or was first reported on Sunday 29 Nov 2026. Left out: US Black Friday sales ($13.1bn, Sat 28). Tonight: Spain's new government; aftershocks off Los Angeles.",
        SANS(15), mapx+10, dy+34, mapw-20, (40,40,40), lh=18)

# ---- Footer ----
d.line([MX, 2000, W-MX, 2000], fill=(180,170,150), width=2)
textbox(d, "footer-legend", "OFFICIAL authority's own word  ·  REPORTED named outlets  ·  CLAIM one side's account, unverified  ·  ON RECORD named official",
        SANS_B(18), MX, 2010, 1450, (60,60,60), lh=24)
ft = "NEWS-29 — THE WORLD IN ONE DAY"; d.text((W-MX-d.textlength(ft, font=SANS_B(18)), 2010), ft, font=SANS_B(18), fill=CRIMSON)

img.save(os.path.join(os.path.dirname(os.path.abspath(__file__)), "entry.png"))
img.resize((300, 300), Image.LANCZOS).save(os.path.join(os.path.dirname(os.path.abspath(__file__)), "entry-300px.jpg"), quality=92)
with open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "measurement-log.json"), "w") as f:
    json.dump(LOG, f, indent=2)
print("saved entry.png 2048x2048, boxes:", len(LOG))
for e in LOG:
    print(e["box"], e["lines"], "bottom", e["last_bottom"])
