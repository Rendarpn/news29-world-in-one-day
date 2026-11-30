#!/usr/bin/env python3
"""NEWS-29 ivory rebuild — 41 stories, 13 illustrated panels, 1024x1024 gate.
Written fresh in this session. Renders at 2048, downscales to 1024 (LANCZOS),
writes entry-ivory-rebuild.png (<=1 MiB), a 300px judge copy and a measurement log.
Palette: warm ivory paper #F5F1E6 (V6 cream tone), navy #162840, crimson #A42A37, gold #AC8C35.
Layout: top bar / masthead / deck / UTC timeline / red numbers strip / region
chips / lead zone (1+2) / grid 4-9 / MORE IN PICTURES 10-13 / ALSO ON 14-41
(5 columns) + map pins 1-9 + DATE CHECK / footer legend.
"""
import json, math, os
from PIL import Image, ImageDraw, ImageFont

W = H = 2048
PAPER = (245, 241, 230)
NAVY = (16, 32, 56)
NAVY2 = (10, 34, 64)
CRIMSON = (158, 26, 46)
BADGE = (178, 16, 42)
GOLD = (214, 158, 58)
GOLD2 = (150, 108, 28)
GREY = (84, 78, 66)
RULE = (158, 138, 108)
CLAIM = (116, 44, 34)

FD = "/usr/share/fonts/truetype/dejavu/"
def F(name, size):
    p = os.path.join(FD, name)
    if os.path.exists(p):
        return ImageFont.truetype(p, size)
    return ImageFont.truetype(os.path.join(FD, "DejaVuSans-Bold.ttf"), size)

SERIF_B = lambda s: F("DejaVuSerif-Bold.ttf", s)
SERIF = lambda s: F("DejaVuSerif.ttf", s)
SERIF_BI = lambda s: F("DejaVuSerif-BoldItalic.ttf", s) if os.path.exists(FD + "DejaVuSerif-BoldItalic.ttf") else F("DejaVuSerif-Bold.ttf", s)
SANS_B = lambda s: F("DejaVuSans-Bold.ttf", s)
SANS = lambda s: F("DejaVuSans.ttf", s)

LOG = []
WARN = []

def wrap(draw, text, font, maxw):
    words = text.split()
    lines, cur = [], ""
    for wd in words:
        t = (cur + " " + wd).strip()
        if draw.textlength(t, font=font) <= maxw or not cur:
            cur = t
        else:
            lines.append(cur)
            cur = wd
    if cur:
        lines.append(cur)
    return lines

def textbox(draw, name, text, font, x, y, maxw, fill, lh=None, align="left", max_lines=None):
    lines = wrap(draw, text, font, maxw)
    if max_lines is not None and len(lines) > max_lines:
        WARN.append(f"{name}: {len(lines)} lines, capped to {max_lines}: {text[:60]}")
        lines = lines[:max_lines]
    lh = lh or int(font.size * 1.22)
    for i, ln in enumerate(lines):
        xx = x
        if align == "center":
            xx = x + (maxw - draw.textlength(ln, font=font)) / 2
        draw.text((xx, y + i * lh), ln, font=font, fill=fill)
    bottom = y + len(lines) * lh
    LOG.append({"box": name, "lines": len(lines), "last_bottom": bottom, "text": text[:80]})
    return bottom

def pill(draw, x, y, text, font, bg, fg=(255, 255, 255)):
    tw = draw.textlength(text, font=font)
    w = int(tw + 22)
    h = font.size + 14
    draw.rounded_rectangle([x, y, x + w, y + h], radius=h // 2, fill=bg)
    draw.text((x + 11, y + 6), text, font=font, fill=fg)
    return w, h

def badge_pill(draw, x, y, w, h, num, status=None):
    """Red numbered badge top-left; status pill top-right if given."""
    r = 24
    draw.ellipse([x + 8, y + 8, x + 8 + 2 * r, y + 8 + 2 * r], fill=BADGE, outline=(255, 255, 255), width=3)
    f = SANS_B(28)
    t = str(num)
    draw.text((x + 8 + r - draw.textlength(t, font=f) / 2, y + 8 + 11), t, font=f, fill=(255, 255, 255))
    if status:
        bg = CLAIM if status == "CLAIM" else NAVY
        pf = SANS_B(20)
        tw = draw.textlength(status, font=pf)
        pw = int(tw + 20)
        ph = 32
        draw.rounded_rectangle([x + w - pw - 8, y + 8, x + w - 8, y + 8 + ph], radius=16, fill=bg)
        draw.text((x + w - pw - 8 + 10, y + 8 + 6), status, font=pf, fill=(255, 255, 255))

def badge_only(draw, x, y, num):
    badge_pill(draw, x, y, 0, 0, num, status=None)

# ---------------- figure helpers (flat vector people / props) ----------------
def person(d, cx, cy, s, shirt, pants=(40, 40, 50), skin=(232, 190, 150),
           hair=(50, 40, 35), pose="down", hair_style="short"):
    d.ellipse([cx - 0.30 * s, cy - 1.52 * s, cx + 0.30 * s, cy - 0.92 * s], fill=skin)
    if hair_style == "long":
        d.ellipse([cx - 0.34 * s, cy - 1.72 * s, cx + 0.34 * s, cy - 1.05 * s], fill=hair)
        d.ellipse([cx - 0.30 * s, cy - 1.45 * s, cx + 0.30 * s, cy - 0.92 * s], fill=skin)
        d.rectangle([cx - 0.34 * s, cy - 1.30 * s, cx - 0.18 * s, cy - 0.85 * s], fill=hair)
        d.rectangle([cx + 0.18 * s, cy - 1.30 * s, cx + 0.34 * s, cy - 0.85 * s], fill=hair)
    elif hair_style == "bun":
        d.ellipse([cx - 0.32 * s, cy - 1.68 * s, cx + 0.32 * s, cy - 1.12 * s], fill=hair)
        d.ellipse([cx - 0.30 * s, cy - 1.45 * s, cx + 0.30 * s, cy - 0.92 * s], fill=skin)
        d.ellipse([cx - 0.12 * s, cy - 1.92 * s, cx + 0.12 * s, cy - 1.62 * s], fill=hair)
    elif hair_style == "cap":
        d.ellipse([cx - 0.32 * s, cy - 1.66 * s, cx + 0.32 * s, cy - 1.18 * s], fill=(192, 30, 32))
        d.ellipse([cx - 0.30 * s, cy - 1.45 * s, cx + 0.30 * s, cy - 0.92 * s], fill=skin)
        d.rectangle([cx - 0.32 * s, cy - 1.28 * s, cx + 0.32 * s, cy - 1.16 * s], fill=(192, 30, 32))
    elif hair_style == "grey":
        d.ellipse([cx - 0.32 * s, cy - 1.68 * s, cx + 0.32 * s, cy - 1.12 * s], fill=(190, 190, 190))
        d.ellipse([cx - 0.30 * s, cy - 1.45 * s, cx + 0.30 * s, cy - 0.92 * s], fill=skin)
    else:
        d.ellipse([cx - 0.32 * s, cy - 1.68 * s, cx + 0.32 * s, cy - 1.12 * s], fill=hair)
        d.ellipse([cx - 0.30 * s, cy - 1.45 * s, cx + 0.30 * s, cy - 0.92 * s], fill=skin)
    d.polygon([(cx - 0.40 * s, cy - 0.90 * s), (cx + 0.40 * s, cy - 0.90 * s),
               (cx + 0.48 * s, cy + 0.14 * s), (cx - 0.48 * s, cy + 0.14 * s)], fill=shirt)
    collar = (255, 255, 255) if shirt != (255, 255, 255) else (190, 190, 190)
    d.polygon([(cx - 0.12 * s, cy - 0.90 * s), (cx + 0.12 * s, cy - 0.90 * s), (cx, cy - 0.68 * s)], fill=collar)
    aw = max(3, int(s * 0.13))
    sh_y = cy - 0.82 * s
    if pose == "raised":
        d.line([cx - 0.38 * s, sh_y, cx - 0.62 * s, cy - 1.35 * s], fill=shirt, width=aw)
        d.line([cx + 0.38 * s, sh_y, cx + 0.62 * s, cy - 1.35 * s], fill=shirt, width=aw)
        d.ellipse([cx - 0.68 * s, cy - 1.42 * s, cx - 0.56 * s, cy - 1.30 * s], fill=skin)
        d.ellipse([cx + 0.56 * s, cy - 1.42 * s, cx + 0.68 * s, cy - 1.30 * s], fill=skin)
    elif pose == "reach":
        d.line([cx + 0.38 * s, sh_y, cx + 0.95 * s, cy - 0.55 * s], fill=shirt, width=aw)
        d.ellipse([cx + 0.88 * s, cy - 0.62 * s, cx + 1.02 * s, cy - 0.48 * s], fill=skin)
        d.line([cx - 0.38 * s, sh_y, cx - 0.52 * s, cy - 0.05 * s], fill=shirt, width=aw)
        d.ellipse([cx - 0.58 * s, cy - 0.12 * s, cx - 0.46 * s, cy + 0.0 * s], fill=skin)
    elif pose == "run":
        d.line([cx - 0.38 * s, sh_y, cx - 0.05 * s, cy - 0.25 * s], fill=shirt, width=aw)
        d.line([cx + 0.38 * s, sh_y, cx + 0.75 * s, cy - 0.45 * s], fill=shirt, width=aw)
        d.ellipse([cx - 0.10 * s, cy - 0.30 * s, cx + 0.02 * s, cy - 0.18 * s], fill=skin)
        d.ellipse([cx + 0.70 * s, cy - 0.50 * s, cx + 0.82 * s, cy - 0.38 * s], fill=skin)
    else:
        d.line([cx - 0.38 * s, sh_y, cx - 0.50 * s, cy - 0.08 * s], fill=shirt, width=aw)
        d.line([cx + 0.38 * s, sh_y, cx + 0.50 * s, cy - 0.08 * s], fill=shirt, width=aw)
        d.ellipse([cx - 0.56 * s, cy - 0.14 * s, cx - 0.44 * s, cy - 0.02 * s], fill=skin)
        d.ellipse([cx + 0.44 * s, cy - 0.14 * s, cx + 0.56 * s, cy - 0.02 * s], fill=skin)
    if pose == "run":
        d.polygon([(cx - 0.40 * s, cy + 0.14 * s), (cx - 0.10 * s, cy + 0.14 * s),
                   (cx + 0.15 * s, cy + 0.85 * s), (cx - 0.02 * s, cy + 0.85 * s)], fill=pants)
        d.polygon([(cx + 0.10 * s, cy + 0.14 * s), (cx + 0.40 * s, cy + 0.14 * s),
                   (cx + 0.55 * s, cy + 0.55 * s), (cx + 0.38 * s, cy + 0.55 * s)], fill=pants)
        d.rectangle([cx - 0.02 * s, cy + 0.82 * s, cx + 0.22 * s, cy + 0.95 * s], fill=(20, 20, 20))
        d.rectangle([cx + 0.38 * s, cy + 0.52 * s, cx + 0.60 * s, cy + 0.65 * s], fill=(20, 20, 20))
    else:
        d.rectangle([cx - 0.42 * s, cy + 0.14 * s, cx - 0.07 * s, cy + 0.86 * s], fill=pants)
        d.rectangle([cx + 0.07 * s, cy + 0.14 * s, cx + 0.42 * s, cy + 0.86 * s], fill=pants)
        d.rectangle([cx - 0.46 * s, cy + 0.86 * s, cx - 0.03 * s, cy + 1.0 * s], fill=(25, 25, 25))
        d.rectangle([cx + 0.03 * s, cy + 0.86 * s, cx + 0.46 * s, cy + 1.0 * s], fill=(25, 25, 25))

def tree(d, x, y, s):
    d.rectangle([x - 0.12 * s, y, x + 0.12 * s, y + 0.5 * s], fill=(100, 70, 44))
    d.polygon([(x, y - 2.6 * s), (x - 0.95 * s, y - 0.7 * s), (x + 0.95 * s, y - 0.7 * s)], fill=(28, 88, 54))
    d.polygon([(x, y - 2.0 * s), (x - 0.8 * s, y - 0.1 * s), (x + 0.8 * s, y - 0.1 * s)], fill=(38, 104, 64))
    d.polygon([(x, y - 1.4 * s), (x - 0.65 * s, y + 0.3 * s), (x + 0.65 * s, y + 0.3 * s)], fill=(48, 122, 76))

def car(d, x, y, w, h, body, lightbar=False):
    d.polygon([(x, y + h * 0.55), (x + w * 0.12, y + h * 0.30), (x + w * 0.30, y + h * 0.18),
               (x + w * 0.68, y + h * 0.18), (x + w * 0.88, y + h * 0.32), (x + w, y + h * 0.45),
               (x + w, y + h * 0.78), (x, y + h * 0.78)], fill=body, outline=(20, 20, 30), width=2)
    d.polygon([(x + w * 0.32, y + h * 0.24), (x + w * 0.44, y + h * 0.24),
               (x + w * 0.44, y + h * 0.50), (x + w * 0.30, y + h * 0.50)],
              fill=(160, 200, 224), outline=(20, 20, 30), width=2)
    d.polygon([(x + w * 0.48, y + h * 0.24), (x + w * 0.64, y + h * 0.24),
               (x + w * 0.66, y + h * 0.50), (x + w * 0.48, y + h * 0.50)],
              fill=(160, 200, 224), outline=(20, 20, 30), width=2)
    d.line([x + w * 0.46, y + h * 0.52, x + w * 0.46, y + h * 0.76], fill=(20, 20, 30), width=2)
    d.rectangle([x + w * 0.52, y + h * 0.58, x + w * 0.60, y + h * 0.62], fill=(190, 190, 190))
    for gy in range(3):
        d.line([x + w * 0.86, y + h * 0.56 + gy * 4, x + w * 0.97, y + h * 0.56 + gy * 4], fill=(190, 190, 190), width=2)
    d.ellipse([x + w * 0.93, y + h * 0.52, x + w * 0.99, y + h * 0.60], fill=(255, 220, 90))
    d.ellipse([x + w * 0.01, y + h * 0.52, x + w * 0.06, y + h * 0.60], fill=(192, 30, 32))
    for wx in (x + w * 0.22, x + w * 0.76):
        d.ellipse([wx - 11, y + h * 0.68, wx + 11, y + h * 0.92], fill=(15, 15, 15), outline=(0, 0, 0), width=2)
        d.ellipse([wx - 5, y + h * 0.74, wx + 5, y + h * 0.86], fill=(168, 168, 168))
    if lightbar:
        d.rectangle([x + w * 0.40, y + h * 0.04, x + w * 0.60, y + h * 0.18], fill=(192, 24, 24))
        d.rectangle([x + w * 0.40, y + h * 0.04, x + w * 0.50, y + h * 0.18], fill=(24, 52, 192))

def winrow(d, x, y, n, ww, wh, gap, frame=(255, 255, 255), glass=(70, 110, 150)):
    for i in range(n):
        wx = x + i * (ww + gap)
        d.rectangle([wx, y, wx + ww, y + wh], fill=frame, outline=(60, 50, 40), width=2)
        d.rectangle([wx + 3, y + 3, wx + ww - 3, y + wh - 3], fill=glass)
        d.line([wx + ww // 2, y + 3, wx + ww // 2, y + wh - 3], fill=frame, width=2)
        d.line([wx + 3, y + wh // 2, wx + ww - 3, y + wh // 2], fill=frame, width=2)

def ground_shadow(d, x, y, w, h, col=(0, 0, 0)):
    """Soft dark ellipse under a subject — same treatment in every panel."""
    d.ellipse([x, y, x + w, y + h], fill=col)


def puff(d, cx, cy, s, col):
    """Layered smoke/dust puff: three overlapping ellipses."""
    d.ellipse([cx - s, cy - s * 0.55, cx + s, cy + s * 0.55], fill=col)
    d.ellipse([cx - s * 0.7, cy - s * 0.9, cx + s * 0.7, cy + s * 0.2], fill=col)
    d.ellipse([cx - s * 0.5, cy - s * 0.4, cx + s * 1.1, cy + s * 0.6], fill=col)

def canopy_tree(d, x, y, s):
    """Round-canopy tree: trunk + three green canopy circles."""
    d.rectangle([x - 0.10 * s, y, x + 0.10 * s, y + 0.5 * s], fill=(100, 70, 44))
    d.ellipse([x - 0.95 * s, y - 1.7 * s, x + 0.95 * s, y + 0.1 * s], fill=(38, 104, 64))
    d.ellipse([x - 0.7 * s, y - 2.1 * s, x + 0.7 * s, y - 0.5 * s], fill=(48, 122, 76))
    d.ellipse([x - 0.45 * s, y - 1.3 * s, x + 0.45 * s, y - 0.2 * s], fill=(58, 140, 88))

# ---------------- illustrations 1-4 (700x280 canvas each) ----------------
def ill1(x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(232, 205, 158))
    d.rectangle([x, y + 222, x + w, y + h], fill=(203, 170, 116))
    d.line([x, y + 222, x + w, y + 222], fill=(170, 138, 88), width=2)
    # hemicycle DOMINANT: four thick coloured arcs, centre below the floor
    cxh, cyh = x + 360, y + 302
    for r in (108, 142, 176, 210):
        d.arc([cxh - r, cyh - r, cxh + r, cyh + r], 180, 235, fill=(178, 16, 42), width=26)
        d.arc([cxh - r, cyh - r, cxh + r, cyh + r], 235, 295, fill=(140, 138, 132), width=26)
        d.arc([cxh - r, cyh - r, cxh + r, cyh + r], 295, 360, fill=(40, 80, 160), width=26)
    for r in (108, 142, 176, 210):
        for ang in range(182, 360, 12):
            rad = math.radians(ang)
            px = cxh + r * math.cos(rad)
            py = cyh + r * math.sin(rad)
            d.ellipse([px - 3, py - 3, px + 3, py + 3], fill=(255, 255, 255))
    # gold 176 threshold pill above the arcs
    d.rounded_rectangle([x + 332, y + 34, x + 388, y + 60], radius=13, fill=GOLD)
    f176 = SANS_B(20)
    d.text((x + 360 - d.textlength("176", font=f176) / 2, y + 37), "176", font=f176, fill=NAVY)
    d.line([x + 360, y + 60, x + 360, y + 78], fill=GOLD2, width=3)
    d.polygon([(x + 352, y + 78), (x + 368, y + 78), (x + 360, y + 90)], fill=GOLD)
    # results board, top-left, clear of the badge and of the arcs
    d.rectangle([x + 40, y + 8, x + 232, y + 110], fill=(255, 255, 255), outline=NAVY, width=3)
    d.text((x + 50, y + 14), "CONGRESO · 350", font=SANS_B(16), fill=NAVY)
    d.text((x + 50, y + 36), "RESULTS — NOT POLLS", font=SANS_B(14), fill=CRIMSON)
    d.text((x + 50, y + 58), "PP 132 · PSOE 115", font=SANS_B(15), fill=NAVY)
    d.text((x + 50, y + 80), "VOX 52 · RIGHT 186", font=SANS_B(14), fill=NAVY)
    # Spanish flag, far right, below the status pill
    d.rectangle([x + 608, y + 52, x + 612, y + 212], fill=(90, 70, 40))
    d.ellipse([x + 604, y + 46, x + 616, y + 56], fill=GOLD)
    d.rectangle([x + 612, y + 52, x + 690, y + 70], fill=(198, 12, 48))
    d.rectangle([x + 612, y + 70, x + 690, y + 94], fill=(255, 200, 40))
    d.rectangle([x + 612, y + 94, x + 690, y + 112], fill=(198, 12, 48))
    d.rectangle([x + 555, y + 118, x + 692, y + 142], fill=NAVY)
    d.text((x + 566, y + 122), "VOTING TODAY", font=SANS_B(15), fill=(255, 255, 255))
    # floor shadow under the hemicycle
    d.ellipse([x + 170, y + 256, x + 550, y + 270], fill=(170, 138, 88))
    # main voter, large, reaching a ballot toward the box
    person(d, x + 430, y + 200, 66, (158, 26, 46), pants=(40, 40, 50), hair=(30, 25, 20), pose="reach", hair_style="short")
    d.ellipse([x + 395, y + 262, x + 465, y + 272], fill=(150, 118, 70))
    d.rectangle([x + 482, y + 148, x + 510, y + 174], fill=(255, 255, 255), outline=NAVY, width=2)
    d.line([x + 486, y + 156, x + 506, y + 156], fill=NAVY, width=2)
    d.line([x + 486, y + 164, x + 506, y + 164], fill=NAVY, width=2)
    # queue of voters, varied, in front of the left arcs
    person(d, x + 150, y + 228, 34, (40, 60, 110), pants=(50, 50, 55), hair=(20, 20, 20), pose="down", hair_style="short")
    person(d, x + 205, y + 224, 38, (110, 90, 60), pants=(60, 55, 45), hair=(90, 60, 30), pose="raised", hair_style="long")
    person(d, x + 260, y + 230, 32, (90, 110, 90), pants=(45, 45, 50), hair=(190, 190, 190), pose="down", hair_style="grey")
    person(d, x + 312, y + 232, 30, (30, 90, 120), pants=(45, 45, 50), hair=(20, 20, 20), pose="down", hair_style="bun")
    for sx0 in (150, 205, 260, 312):
        d.ellipse([x + sx0 - 24, y + 262, x + sx0 + 24, y + 270], fill=(150, 118, 70))
    # glass ballot box, bottom-right
    bx0, by0 = x + 500, y + 168
    d.rectangle([bx0, by0, bx0 + 185, by0 + 98], fill=(168, 203, 226), outline=NAVY, width=4)
    d.rectangle([bx0, by0, bx0 + 185, by0 + 16], fill=NAVY)
    d.rectangle([bx0 + 74, by0 - 20, bx0 + 111, by0 + 4], fill=(255, 255, 255), outline=NAVY, width=2)
    d.line([bx0 + 80, by0 - 8, bx0 + 105, by0 - 8], fill=NAVY, width=3)
    d.ellipse([bx0 + 168, by0 + 6, bx0 + 176, by0 + 12], fill=GOLD)
    for j in range(2):
        d.rectangle([bx0 + 14 + j * 88, by0 + 46, bx0 + 74 + j * 88, by0 + 80], fill=(255, 255, 255), outline=(150, 170, 180), width=2)
        d.line([bx0 + 22 + j * 88, by0 + 56, bx0 + 66 + j * 88, by0 + 56], fill=(100, 120, 135), width=2)
        d.line([bx0 + 22 + j * 88, by0 + 66, bx0 + 58 + j * 88, by0 + 66], fill=(100, 120, 135), width=2)
    # voting booth, far left
    d.rectangle([x + 6, y + 135, x + 46, y + 222], fill=(150, 176, 198), outline=NAVY, width=2)
    d.line([x + 16, y + 139, x + 16, y + 218], fill=NAVY, width=2)
    d.line([x + 28, y + 139, x + 28, y + 218], fill=NAVY, width=2)
    d.line([x + 38, y + 139, x + 38, y + 218], fill=NAVY, width=2)

def ill2(x, y, w, h):
    # dusk sky: warm bands + low sun
    d.rectangle([x, y, x + w, y + h], fill=(226, 197, 152))
    d.rectangle([x, y, x + w, y + 42], fill=(232, 168, 116))
    d.rectangle([x, y + 42, x + w, y + 72], fill=(240, 200, 150))
    d.ellipse([x + 58, y + 40, x + 126, y + 108], fill=None, outline=(255, 220, 140), width=3)
    d.ellipse([x + 66, y + 48, x + 118, y + 100], fill=(255, 200, 90))
    # layered smoke columns rising from the roof (orange base, grey top)
    for (sx, sy, ss, col) in [(x + 170, y + 88, 34, (200, 120, 60)), (x + 180, y + 62, 30, (150, 140, 130)), (x + 196, y + 38, 26, (120, 110, 105)), (x + 300, y + 92, 30, (200, 120, 60)), (x + 312, y + 66, 28, (150, 140, 130)), (x + 324, y + 42, 24, (130, 120, 112)), (x + 430, y + 96, 26, (170, 150, 135)), (x + 442, y + 72, 22, (140, 130, 122))]:
        puff(d, sx, sy, ss, col)
    # fire glow on the roof
    d.ellipse([x + 250, y + 96, x + 330, y + 128], fill=(255, 140, 40))
    d.ellipse([x + 268, y + 104, x + 312, y + 126], fill=(255, 210, 80))
    d.polygon([(x + 282, y + 96), (x + 292, y + 76), (x + 302, y + 96)], fill=(255, 190, 60))
    d.polygon([(x + 296, y + 100), (x + 306, y + 82), (x + 316, y + 100)], fill=(255, 120, 30))
    top = y + int(h * 0.62)
    mid = y + int(h * 0.32)
    d.polygon([(x + 60, top), (x + 360, top), (x + 400, y + h - 8), (x + 20, y + h - 8)], fill=(186, 146, 96))
    for yy, xa, xb in [(y + 215, x + 44, x + 376), (y + 235, x + 36, x + 384), (y + 255, x + 29, x + 391)]:
        d.line([xa, yy, xb, yy], fill=(150, 116, 80), width=2)
    for yy, xa, xb in [(y + 110, x + 174, x + 246), (y + 130, x + 139, x + 281), (y + 150, x + 103, x + 317)]:
        d.line([xa, yy, xb, yy], fill=(110, 36, 32), width=2)
    d.polygon([(x + 60, top), (x + 210, mid), (x + 360, top)], fill=(138, 42, 36))
    # broken right wing of the roof, tilted down
    d.polygon([(x + 360, top), (x + 430, mid + 26), (x + 470, top)], fill=(110, 36, 32))
    d.line([x + 380, top - 6, x + 420, mid + 20], fill=(80, 28, 26), width=3)
    d.ellipse([x + 30, y + h - 14, x + 390, y + h - 2], fill=(158, 130, 96))
    winrow(d, x + 100, y + 205, 1, 44, 36, 0, frame=(255, 255, 255), glass=(70, 60, 55))
    winrow(d, x + 310, y + 205, 1, 44, 36, 0, frame=(255, 255, 255), glass=(70, 60, 55))
    d.line([x + 108, y + 208, x + 136, y + 238], fill=(255, 255, 255), width=2)
    d.line([x + 318, y + 208, x + 346, y + 238], fill=(255, 255, 255), width=2)
    d.rectangle([x + 224, y + 186, x + 296, y + h - 8], fill=(82, 42, 36), outline=(60, 35, 30), width=3)
    d.rectangle([x + 218, y + 258, x + 302, y + 266], fill=(146, 122, 94))
    d.rectangle([x + 212, y + 266, x + 308, y + h - 8], fill=(128, 104, 80))
    # second damaged building, right, with a collapsed roof
    d.rectangle([x + 470, y + 150, x + 680, y + h - 8], fill=(168, 132, 92), outline=(120, 95, 65), width=3)
    d.polygon([(x + 462, y + 150), (x + 560, y + 118), (x + 688, y + 150)], fill=(120, 38, 34))
    d.polygon([(x + 560, y + 118), (x + 620, y + 132), (x + 688, y + 150), (x + 560, y + 150)], fill=(90, 30, 28))
    winrow(d, x + 495, y + 180, 1, 40, 32, 0, frame=(255, 255, 255), glass=(60, 50, 45))
    winrow(d, x + 590, y + 180, 1, 40, 32, 0, frame=(255, 255, 255), glass=(60, 50, 45))
    d.line([x + 500, y + 184, x + 530, y + 208], fill=(255, 255, 255), width=2)
    d.rectangle([x + 560, y + 220, x + 610, y + h - 8], fill=(82, 42, 36), outline=(60, 35, 30), width=3)
    # rubble piles and debris in the foreground
    for rx, rw in [(x + 420, 60), (x + 500, 44), (x + 580, 52), (x + 60, 70), (x + 330, 48)]:
        ry = y + h - 8
        d.polygon([(rx, ry), (rx + rw, ry), (rx + rw - 10, ry - 18), (rx + 10, ry - 14)], fill=(128, 104, 80))
    d.ellipse([x + 430, y + h - 30, x + 460, y + h - 18], fill=(180, 165, 145))
    d.polygon([(x + 380, y + h - 20), (x + 430, y + h - 8), (x + 420, y + h - 28)], fill=(108, 88, 72))
    d.ellipse([x + 90, y + h - 26, x + 130, y + h - 14], fill=(160, 140, 115))
    d.polygon([(x + 140, y + h - 16), (x + 190, y + h - 8), (x + 180, y + h - 26)], fill=(120, 100, 80))
    # rescuers: more of them, around the rubble
    person(d, x + 455, y + h - 16, 28, (220, 120, 40), pants=(50, 50, 55), hair=(20, 20, 20), pose="down", hair_style="cap")
    person(d, x + 515, y + h - 16, 28, (40, 90, 140), pants=(45, 45, 50), hair=(60, 40, 25), pose="raised", hair_style="long")
    person(d, x + 400, y + h - 16, 26, (60, 140, 80), pants=(50, 50, 55), hair=(20, 20, 20), pose="raised", hair_style="short")
    person(d, x + 660, y + h - 16, 28, (190, 190, 190), pants=(50, 50, 55), hair=(20, 20, 20), pose="down", hair_style="short")
    # stretcher with a patient, front right
    d.line([x + 560, y + h - 34, x + 690, y + h - 34], fill=(120, 90, 60), width=3)
    d.line([x + 560, y + h - 22, x + 690, y + h - 22], fill=(120, 90, 60), width=3)
    d.rectangle([x + 575, y + h - 36, x + 670, y + h - 20], fill=(214, 200, 172), outline=(150, 130, 105), width=2)
    d.ellipse([x + 578, y + h - 44, x + 594, y + h - 28], fill=(232, 190, 150))
    d.rectangle([x + 596, y + h - 34, x + 650, y + h - 24], fill=(40, 90, 140))
    # second stretcher, front left, carried by two rescuers
    d.rectangle([x + 70, y + h - 40, x + 200, y + h - 24], fill=(214, 200, 172), outline=(150, 130, 105), width=2)
    d.ellipse([x + 74, y + h - 48, x + 90, y + h - 32], fill=(232, 190, 150))
    d.rectangle([x + 92, y + h - 38, x + 150, y + h - 28], fill=(200, 80, 60))
    person(d, x + 58, y + h - 16, 26, (40, 90, 140), pants=(45, 45, 50), hair=(20, 20, 20), pose="down", hair_style="cap")
    person(d, x + 215, y + h - 16, 26, (220, 120, 40), pants=(50, 50, 55), hair=(60, 40, 25), pose="down", hair_style="short")
    d.arc([x + 40, y + int(h * 0.3), x + 420, y + int(h * 0.85)], 0, 180, fill=(220, 150, 40), width=3)
    for j in range(6):
        d.ellipse([x + 70 + j * 55, top + 6, x + 82 + j * 55, top + 16], fill=(220, 150, 40))

def ill3(x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(10, 16, 42))
    for sx, sy in [(x + 40, y + 20), (x + 150, y + 45), (x + 300, y + 15), (x + 480, y + 35), (x + 620, y + 18), (x + 90, y + 70), (x + 420, y + 60), (x + 250, y + 75), (x + 560, y + 70), (x + 180, y + 18), (x + 520, y + 12), (x + 60, y + 110), (x + 360, y + 95), (x + 660, y + 95), (x + 210, y + 105), (x + 450, y + 110), (x + 20, y + 150), (x + 590, y + 130), (x + 330, y + 130), (x + 130, y + 130)]:
        d.ellipse([sx, sy, sx + 4, sy + 4], fill=(255, 255, 255))
    d.line([x + 300, y + 13, x + 300, y + 21], fill=(255, 255, 255), width=2)
    d.line([x + 296, y + 17, x + 304, y + 17], fill=(255, 255, 255), width=2)
    d.ellipse([x + w - 196, y + 0, x + w - 120, y + 72], fill=None, outline=(255, 232, 150), width=2)
    d.ellipse([x + w - 186, y + 8, x + w - 130, y + 64], fill=(248, 224, 140))
    d.ellipse([x + w - 178, y + 14, x + w - 138, y + 58], fill=(255, 236, 170))
    # explosion flash, top-left
    for ang in range(0, 360, 30):
        rad = math.radians(ang)
        d.line([x + 95, y + 42, x + 95 + 22 * math.cos(rad), y + 42 + 22 * math.sin(rad)], fill=(255, 180, 60), width=3)
    d.ellipse([x + 82, y + 30, x + 108, y + 56], fill=(255, 190, 70))
    d.ellipse([x + 89, y + 37, x + 101, y + 49], fill=(255, 240, 170))
    # searchlight cones: three filled pale-gold cones from the ground
    d.polygon([(x + 120, y + h - 42), (x + 150, y + h - 42), (x + 252, y + 30)], fill=(255, 232, 150))
    d.polygon([(x + 300, y + h - 42), (x + 326, y + h - 42), (x + 386, y + 16)], fill=(255, 240, 170))
    d.polygon([(x + 520, y + h - 42), (x + 548, y + h - 42), (x + 468, y + 24)], fill=(255, 232, 150))
    for bx0 in (x + 128, x + 306, x + 528):
        d.rectangle([bx0, y + h - 48, bx0 + 14, y + h - 40], fill=(60, 60, 70))
        d.ellipse([bx0 + 2, y + h - 56, bx0 + 12, y + h - 46], fill=(255, 240, 170))
    # drone trails: glowing arcs, dots, bigger silhouettes
    for j, yy in enumerate([28, 52, 76, 100, 124]):
        d.arc([x + 20 + j * 130, y + yy - 30, x + 250 + j * 130, y + yy + 70], 200, 340, fill=(255, 126, 30), width=6)
        d.ellipse([x + 222 + j * 130, y + yy + 16, x + 236 + j * 130, y + yy + 30], fill=(255, 180, 80))
        dx, dy2 = x + 175 + j * 130, y + yy + 6
        d.ellipse([dx - 8, dy2 - 4, dx + 8, dy2 + 4], fill=(40, 40, 45))
        d.ellipse([dx - 3, dy2 - 3, dx + 3, dy2 + 3], fill=(255, 80, 60))
    # skyline: varied heights, dense lit windows
    blds = [(x + 10, 55, 60), (x + 70, 45, 95), (x + 120, 60, 75), (x + 185, 50, 120), (x + 240, 65, 85), (x + 310, 55, 140), (x + 370, 50, 100), (x + 425, 60, 70), (x + 490, 55, 115), (x + 550, 60, 80), (x + 615, 55, 105), (x + 675, 25, 60)]
    for bi, (bx, bw, bh) in enumerate(blds):
        d.rectangle([bx, y + h - 42 - bh + 18, bx + bw, y + h - 8], fill=(30, 40, 80))
        for k in range(bh // 14):
            for m in range(bw // 14):
                if (bi + k + m) % 2 == 0:
                    d.rectangle([bx + 5 + m * 14, y + h - 30 - bh + 8 + k * 14, bx + 11 + m * 14, y + h - 30 - bh + 14 + k * 14], fill=(255, 190, 60))
    d.polygon([(x + 640, y + h - 42 - 150), (x + 648, y + h - 42 - 185), (x + 656, y + h - 42 - 150)], fill=(30, 40, 80))
    d.ellipse([x + 644, y + h - 42 - 192, x + 652, y + h - 42 - 184], fill=(255, 48, 48))
    d.ellipse([x + 312, y + h - 42 - 148, x + 320, y + h - 42 - 140], fill=(255, 48, 48))
    d.ellipse([x + 492, y + h - 42 - 123, x + 500, y + h - 42 - 115], fill=(255, 48, 48))
    d.ellipse([x + 72, y + h - 42 - 103, x + 80, y + h - 42 - 95], fill=(255, 48, 48))
    # domed building, mid-left: dome + drum + lit arched windows
    d.rectangle([x + 120, y + h - 42 - 58, x + 185, y + h - 8], fill=(38, 52, 96))
    d.pieslice([x + 118, y + h - 42 - 96, x + 187, y + h - 42 - 30], 180, 360, fill=(255, 190, 60))
    for wx in (x + 132, x + 148, x + 164):
        d.rectangle([wx, y + h - 42 - 40, wx + 8, y + h - 42 - 18], fill=(255, 190, 60))
    # city base band + river reflection: gold dashes and vertical streaks
    d.rectangle([x, y + h - 42, x + w, y + h], fill=(16, 22, 48))
    d.rectangle([x, y + h - 42, x + w, y + h - 38], fill=(45, 55, 95))
    for rx in range(x + 30, x + w - 40, 70):
        d.line([rx, y + h - 22, rx + 34, y + h - 22], fill=(255, 190, 60), width=3)
        d.line([rx + 12, y + h - 12, rx + 40, y + h - 12], fill=(255, 190, 60), width=2)
    for vx in (x + 90, x + 210, x + 340, x + 520, x + 640):
        d.line([vx, y + h - 38, vx, y + h - 8], fill=(255, 190, 60), width=2)

def ill4(x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(162, 198, 226))
    for cx0, cy0 in [(x + 40, y + 14), (x + 480, y + 10), (x + 300, y + 26)]:
        d.ellipse([cx0, cy0, cx0 + 70, cy0 + 24], fill=(255, 255, 255))
        d.ellipse([cx0 + 40, cy0 + 8, cx0 + 110, cy0 + 30], fill=(255, 255, 255))
    # snow mountains, three peaks, bigger snow caps
    d.polygon([(x, y + 90), (x + 90, y + 45), (x + 200, y + 90)], fill=(128, 158, 182))
    d.polygon([(x, y + 90), (x + 140, y + 10), (x + 280, y + 90)], fill=(104, 132, 158))
    d.polygon([(x + 140, y + 10), (x + 280, y + 90), (x + 140, y + 90)], fill=(92, 118, 146))
    d.polygon([(x + 140, y + 10), (x + 182, y + 42), (x + 118, y + 42)], fill=(255, 255, 255))
    d.polygon([(x + 220, y + 90), (x + 380, y + 20), (x + 540, y + 90)], fill=(96, 126, 150))
    d.polygon([(x + 380, y + 20), (x + 540, y + 90), (x + 380, y + 90)], fill=(84, 112, 138))
    d.polygon([(x + 380, y + 20), (x + 418, y + 52), (x + 348, y + 52)], fill=(255, 255, 255))
    d.polygon([(x + 480, y + 90), (x + 620, y + 30), (x + w, y + 90)], fill=(150, 168, 180))
    d.polygon([(x + 620, y + 30), (x + 652, y + 56), (x + 594, y + 56)], fill=(255, 255, 255))
    # left side wing, receding
    d.polygon([(x + 18, y + 150), (x + 90, y + 132), (x + 90, y + h - 30), (x + 18, y + h - 30)], fill=(210, 186, 140), outline=(120, 90, 60), width=2)
    d.polygon([(x + 10, y + 150), (x + 90, y + 124), (x + 98, y + 132), (x + 18, y + 158)], fill=(128, 30, 28))
    winrow(d, x + 34, y + 170, 1, 30, 28, 0, frame=(255, 255, 255), glass=(90, 130, 160))
    # main school block
    d.rectangle([x + 90, y + 110, x + 520, y + h - 30], fill=(230, 206, 158), outline=(120, 90, 60), width=3)
    for yy in range(y + 120, y + h - 40, 14):
        d.line([x + 94, yy, x + 516, yy], fill=(200, 174, 128), width=2)
    d.polygon([(x + 70, y + 110), (x + 305, y + 70), (x + 540, y + 110)], fill=(152, 36, 32))
    for yy, xa, xb in [(y + 82, x + 235, x + 375), (y + 94, x + 164, x + 446)]:
        d.line([xa, yy, xb, yy], fill=(118, 28, 26), width=2)
    # side wing, right, receding: darker wall + lower roofline
    d.polygon([(x + 520, y + 130), (x + 640, y + 150), (x + 640, y + h - 30), (x + 520, y + h - 30)], fill=(196, 172, 128), outline=(120, 90, 60), width=2)
    d.polygon([(x + 505, y + 130), (x + 520, y + 118), (x + 655, y + 138), (x + 640, y + 150)], fill=(128, 30, 28))
    winrow(d, x + 545, y + 170, 1, 34, 30, 0, frame=(255, 255, 255), glass=(90, 130, 160))
    d.line([x + 548, y + 172, x + 576, y + 198], fill=(255, 255, 255), width=2)
    d.line([x + 576, y + 172, x + 548, y + 198], fill=(255, 255, 255), width=2)
    d.rectangle([x + 268, y + 116, x + 348, y + 138], fill=(255, 255, 255), outline=NAVY, width=2)
    _sf = SANS_B(14)
    d.text((x + 308 - d.textlength("SCHOOL", font=_sf) / 2, y + 121), "SCHOOL", font=_sf, fill=NAVY)
    d.rectangle([x + 270, y + 170, x + 340, y + h - 30], fill=(108, 58, 44), outline=(80, 45, 35), width=3)
    d.rectangle([x + 296, y + 205, x + 304, y + 213], fill=(255, 190, 40))
    d.rectangle([x + 260, y + h - 30, x + 350, y + h - 22], fill=(176, 162, 140))
    d.rectangle([x + 250, y + h - 22, x + 360, y + h - 14], fill=(158, 144, 122))
    d.rectangle([x + 240, y + h - 14, x + 370, y + h - 6], fill=(140, 126, 104))
    winrow(d, x + 120, y + 140, 1, 50, 40, 0, frame=(255, 255, 255), glass=(90, 130, 160))
    winrow(d, x + 230, y + 140, 1, 50, 40, 0, frame=(255, 255, 255), glass=(90, 130, 160))
    winrow(d, x + 360, y + 140, 1, 50, 40, 0, frame=(255, 255, 255), glass=(90, 130, 160))
    winrow(d, x + 410, y + 200, 1, 50, 40, 0, frame=(255, 255, 255), glass=(90, 130, 160))
    d.line([x + 368, y + 142, x + 402, y + 178], fill=(255, 255, 255), width=2)
    d.line([x + 402, y + 142, x + 368, y + 178], fill=(255, 255, 255), width=2)
    d.line([x + 420, y + 120, x + 440, y + 160, x + 425, y + 190], fill=(90, 60, 40), width=3)
    # flagpole with red flag
    d.rectangle([x + 583, y + 95, x + 587, y + h - 30], fill=(80, 80, 80), width=2)
    d.ellipse([x + 579, y + 91, x + 591, y + 99], fill=GOLD)
    d.polygon([(x + 587, y + 95), (x + 627, y + 103), (x + 587, y + 113)], fill=(192, 48, 40))
    # rubble pile, bigger, with planks and dust clouds
    d.polygon([(x + 500, y + h - 30), (x + 630, y + h - 30), (x + 610, y + h - 78), (x + 525, y + h - 66)], fill=(146, 122, 94))
    d.polygon([(x + 555, y + h - 30), (x + 605, y + h - 30), (x + 592, y + h - 52), (x + 566, y + h - 46)], fill=(128, 104, 80))
    d.line([x + 520, y + h - 40, x + 600, y + h - 62], fill=(110, 85, 60), width=4)
    d.line([x + 540, y + h - 58, x + 615, y + h - 36], fill=(90, 70, 50), width=3)
    for dx0, dy0, ds in [(x + 505, y + h - 84, 28), (x + 545, y + h - 98, 22), (x + 585, y + h - 80, 20), (x + 620, y + h - 66, 16)]:
        puff(d, dx0, dy0, ds, (190, 178, 158))
    # foreground fence, longer
    for fx0 in range(x + 20, x + 340, 55):
        d.rectangle([fx0, y + h - 52, fx0 + 6, y + h - 8], fill=(110, 85, 60))
    d.line([x + 20, y + h - 48, x + 340, y + h - 48], fill=(110, 85, 60), width=3)
    d.line([x + 20, y + h - 30, x + 340, y + h - 30], fill=(110, 85, 60), width=3)
    # stretcher with a child, centre foreground
    d.rectangle([x + 360, y + h - 44, x + 480, y + h - 28], fill=(214, 200, 172), outline=(150, 130, 105), width=2)
    d.ellipse([x + 364, y + h - 52, x + 380, y + h - 36], fill=(232, 190, 150))
    d.rectangle([x + 382, y + h - 42, x + 440, y + h - 32], fill=(200, 80, 60))
    person(d, x + 350, y + h - 40, 30, (40, 100, 140), pants=(45, 45, 50), hair=(20, 20, 20), pose="down", hair_style="cap")
    person(d, x + 495, y + h - 40, 30, (220, 120, 40), pants=(50, 50, 55), hair=(60, 40, 25), pose="down", hair_style="long")
    person(d, x + 585, y + h - 40, 34, (200, 90, 40), pants=(50, 50, 55), hair=(20, 20, 20), pose="reach", hair_style="cap")
    person(d, x + 650, y + h - 40, 34, (40, 100, 140), pants=(45, 45, 50), hair=(60, 40, 25), pose="down", hair_style="long")
    person(d, x + 618, y + h - 40, 22, (240, 220, 80), pants=(50, 50, 55), hair=(20, 20, 20), pose="down", hair_style="short")
    canopy_tree(d, x + 40, y + h - 40, 24)
    canopy_tree(d, x + w - 30, y + h - 40, 24)
    d.ellipse([x + 55, y + h - 18, x + 85, y + h - 8], fill=(70, 122, 62))
    d.ellipse([x + w - 75, y + h - 18, x + w - 45, y + h - 8], fill=(70, 122, 62))

def ill5(x, y, w, h):
    d.rectangle([x, y, x + w, y + 70], fill=(138, 193, 230))
    for cx0, cy0 in [(x + 40, y + 16), (x + 430, y + 10), (x + 580, y + 30), (x + 250, y + 26)]:
        d.ellipse([cx0, cy0, cx0 + 70, cy0 + 28], fill=(255, 255, 255))
        d.ellipse([cx0 + 40, cy0 + 10, cx0 + 110, cy0 + 34], fill=(255, 255, 255))
    d.ellipse([x + 215, y + 10, x + 251, y + 46], fill=(255, 208, 90))
    d.ellipse([x + 208, y + 4, x + 258, y + 52], fill=None, outline=(255, 232, 150), width=2)
    d.rectangle([x, y + 70, x + w, y + h], fill=(22, 98, 158))
    d.line([x, y + 70, x + w, y + 70], fill=(100, 165, 200), width=2)
    # sun glitter path on the water
    for gy in range(5):
        d.ellipse([x + 205 + gy * 6, y + 78 + gy * 22, x + 265 - gy * 6, y + 86 + gy * 22], fill=(255, 220, 120))
    # distant silhouette ship on the horizon
    d.polygon([(x + 20, y + 62), (x + 90, y + 62), (x + 82, y + 70), (x + 28, y + 70)], fill=(76, 116, 148))
    d.rectangle([x + 40, y + 50, x + 60, y + 62], fill=(76, 116, 148))
    # bigger waves: white crests, two depths
    for j in range(5):
        d.arc([x + 30 + j * 140, y + 108, x + 110 + j * 140, y + 152], 0, 180, fill=(255, 255, 255), width=4)
    for j in range(6):
        d.arc([x + 10 + j * 120, y + 198, x + 70 + j * 120, y + 230], 0, 180, fill=(190, 224, 242), width=4)
    for fx0, fy0 in [(x + 180, y + 160), (x + 420, y + 190), (x + 600, y + 170), (x + 90, y + 230), (x + 330, y + 225), (x + 520, y + 240)]:
        d.ellipse([fx0, fy0, fx0 + 26, fy0 + 8], fill=(255, 255, 255))
    # research vessel, centre grey, bigger: two decks, radar, crane, lifeboat
    d.polygon([(x + 220, y + 95), (x + 520, y + 95), (x + 490, y + 130), (x + 250, y + 130)], fill=(186, 192, 200))
    for px0 in range(x + 280, x + 470, 45):
        d.ellipse([px0, y + 106, px0 + 9, y + 115], fill=(30, 60, 90), outline=(255, 255, 255), width=1)
    d.rectangle([x + 300, y + 60, x + 430, y + 95], fill=(240, 240, 240))
    d.line([x + 300, y + 60, x + 430, y + 60], fill=(120, 120, 120), width=2)
    for vx0 in range(x + 310, x + 430, 24):
        d.line([vx0, y + 60, vx0, y + 52], fill=(120, 120, 120), width=2)
    d.rectangle([x + 320, y + 46, x + 410, y + 60], fill=(220, 220, 220), outline=(120, 120, 120), width=2)
    for vx0 in range(x + 330, x + 405, 20):
        d.rectangle([vx0, y + 50, vx0 + 10, y + 56], fill=(60, 90, 120))
    d.rectangle([x + 330, y + 40, x + 380, y + 60], fill=(180, 60, 50))
    d.rectangle([x + 330, y + 40, x + 380, y + 47], fill=(60, 60, 60))
    d.rectangle([x + 395, y + 78, x + 425, y + 90], fill=(255, 126, 30), outline=(200, 90, 20), width=2)
    d.line([x + 455, y + 60, x + 455, y + 28], fill=(60, 60, 60), width=3)
    d.polygon([(x + 455, y + 28), (x + 485, y + 34), (x + 455, y + 42)], fill=(192, 30, 32))
    d.line([x + 250, y + 95, x + 250, y + 55], fill=(60, 60, 60), width=3)
    d.line([x + 250, y + 55, x + 285, y + 78], fill=(60, 60, 60), width=3)
    d.rectangle([x + 280, y + 78, x + 292, y + 90], fill=(255, 190, 40))
    # bow spray on the research vessel
    d.arc([x + 490, y + 118, x + 540, y + 142], 270, 90, fill=(255, 255, 255), width=4)
    d.ellipse([x + 500, y + 128, x + 516, y + 136], fill=(255, 255, 255))
    # coast guard ship, right white/orange, with bow spray
    d.polygon([(x + 540, y + 120), (x + 700, y + 120), (x + 680, y + 150), (x + 560, y + 150)], fill=(255, 255, 255))
    for px0 in range(x + 575, x + 665, 30):
        d.ellipse([px0, y + 130, px0 + 8, y + 138], fill=(30, 60, 90))
    d.rectangle([x + 580, y + 95, x + 650, y + 120], fill=(255, 126, 30))
    d.rectangle([x + 600, y + 78, x + 630, y + 95], fill=(255, 255, 255))
    d.rectangle([x + 606, y + 82, x + 624, y + 91], fill=(76, 116, 148))
    d.line([x + 640, y + 78, x + 640, y + 58], fill=(60, 60, 60), width=3)
    d.polygon([(x + 640, y + 58), (x + 662, y + 63), (x + 640, y + 69)], fill=(255, 126, 30))
    d.arc([x + 660, y + 140, x + 700, y + 165], 270, 90, fill=(255, 255, 255), width=3)
    d.ellipse([x + 668, y + 148, x + 684, y + 156], fill=(255, 255, 255))
    # aircraft, top-left, bigger
    d.ellipse([x + 30, y + 55, x + 150, y + 75], fill=(220, 220, 220))
    d.polygon([(x + 150, y + 60), (x + 200, y + 52), (x + 200, y + 68)], fill=(190, 190, 190))
    d.polygon([(x + 80, y + 55), (x + 95, y + 35), (x + 110, y + 55)], fill=(168, 168, 168))
    for wx0 in range(x + 50, x + 130, 14):
        d.ellipse([wx0, y + 62, wx0 + 5, y + 67], fill=(60, 90, 120))
    # small fishing boat, bottom-left, with two fishers and a net
    d.polygon([(x + 40, y + 195), (x + 160, y + 195), (x + 145, y + 215), (x + 55, y + 215)], fill=(180, 80, 40))
    d.line([x + 100, y + 195, x + 100, y + 165], fill=(80, 60, 40), width=3)
    d.polygon([(x + 100, y + 165), (x + 132, y + 195), (x + 100, y + 195)], fill=(255, 255, 255))
    person(d, x + 122, y + 192, 13, (240, 220, 60), pants=(40, 40, 50), hair=(20, 20, 20), pose="down", hair_style="short")
    person(d, x + 82, y + 194, 12, (40, 90, 140), pants=(40, 40, 50), hair=(20, 20, 20), pose="reach", hair_style="cap")
    d.line([x + 160, y + 205, x + 200, y + 225], fill=(220, 200, 160), width=2)
    # buoys with lights + reflections
    d.polygon([(x + 60, y + 150), (x + 90, y + 150), (x + 82, y + 130), (x + 68, y + 130)], fill=(220, 60, 40))
    d.ellipse([x + 71, y + 122, x + 79, y + 130], fill=(255, 210, 100))
    d.ellipse([x + 58, y + 154, x + 92, y + 160], fill=(220, 120, 100))
    d.polygon([(x + 620, y + 200), (x + 646, y + 200), (x + 640, y + 184), (x + 626, y + 184)], fill=(220, 60, 40))
    d.ellipse([x + 630, y + 178, x + 636, y + 184], fill=(255, 210, 100))
    d.ellipse([x + 618, y + 203, x + 648, y + 208], fill=(220, 120, 100))

def ill6(x, y, w, h):
    d.rectangle([x, y, x + w, y + 80], fill=(24, 38, 74))
    for j in range(28):
        cxp = x + 12 + (j % 14) * 52
        cyp = y + 14 + (j // 14) * 28
        d.ellipse([cxp, cyp, cxp + 10, cyp + 10], fill=[(220, 60, 60), (255, 255, 255), (255, 190, 40), (80, 160, 220)][j % 4])
    # scoreboard, bigger
    d.rectangle([x + 70, y + 14, x + 560, y + 76], fill=(15, 15, 20), outline=(255, 190, 40), width=3)
    d.text((x + 88, y + 20), "STRETFORD END", font=SANS_B(20), fill=(255, 255, 255))
    d.text((x + 88, y + 44), "MAN UTD  0 – 4  BRENTFORD", font=SANS_B(23), fill=(255, 190, 40))
    d.rectangle([x, y + 80, x + w, y + h], fill=(34, 138, 58))
    d.rectangle([x, y + 80, x + w, y + 92], fill=(255, 255, 255))
    for j in range(8):
        d.rectangle([x + j * (w // 8), y + 92, x + (j + 1) * (w // 8), y + h], fill=(40, 152, 66) if j % 2 else (28, 124, 52))
    # floodlight pools on the pitch
    d.ellipse([x + 110, y + 150, x + 290, y + 196], fill=(52, 168, 78))
    d.ellipse([x + 430, y + 150, x + 610, y + 196], fill=(52, 168, 78))
    for gx0, gy0 in [(x + 60, y + 200), (x + 180, y + 230), (x + 480, y + 210), (x + 620, y + 235), (x + 250, y + 180), (x + 540, y + 170)]:
        d.line([gx0, gy0, gx0 + 14, gy0], fill=(28, 108, 48), width=3)
    d.ellipse([x + w // 2 - 60, y + 120, x + w // 2 + 60, y + 175], fill=None, outline=(255, 255, 255), width=3)
    d.line([x + w // 2, y + 92, x + w // 2, y + h], fill=(255, 255, 255), width=3)
    d.ellipse([x + w // 2 - 4, y + 143, x + w // 2 + 4, y + 151], fill=(255, 255, 255))
    d.rectangle([x, y + 100, x + 110, y + 190], fill=None, outline=(255, 255, 255), width=3)
    d.rectangle([x + w - 110, y + 100, x + w, y + 190], fill=None, outline=(255, 255, 255), width=3)
    for gx0 in (x + 28, x + w - 72):
        d.rectangle([gx0, y + 100, gx0 + 60, y + 150], fill=None, outline=(255, 255, 255), width=4)
        d.line([gx0 + 20, y + 100, gx0 + 20, y + 150], fill=(255, 255, 255), width=2)
        d.line([gx0 + 40, y + 100, gx0 + 40, y + 150], fill=(255, 255, 255), width=2)
        d.line([gx0, y + 125, gx0 + 60, y + 125], fill=(255, 255, 255), width=2)
    for cxx, cyy, a0, a1 in [(x, y + 92, 0, 90), (x + w, y + 92, 90, 180), (x, y + h, 270, 360), (x + w, y + h, 180, 270)]:
        d.arc([cxx - 20, cyy - 20, cxx + 20, cyy + 20], a0, a1, fill=(255, 255, 255), width=3)
    # corner flags
    for fx0 in (x + 6, x + w - 10):
        d.rectangle([fx0, y + 96, fx0 + 3, y + 128], fill=(255, 190, 40))
        d.polygon([(fx0 + 3, y + 96), (fx0 + 20, y + 100), (fx0 + 3, y + 106)], fill=(255, 190, 40))
    # six players in action poses + keeper diving at the left goal
    person(d, x + 140, y + 246, 40, (192, 24, 24), pants=(255, 255, 255), hair=(20, 20, 20), pose="run", hair_style="short")
    person(d, x + 300, y + 252, 36, (192, 24, 24), pants=(255, 255, 255), hair=(60, 40, 25), pose="run", hair_style="short")
    person(d, x + 455, y + 252, 36, (255, 255, 255), pants=(30, 30, 40), hair=(20, 20, 20), pose="run", hair_style="cap")
    person(d, x + 560, y + 246, 40, (255, 255, 255), pants=(30, 30, 40), hair=(190, 190, 190), pose="run", hair_style="grey")
    person(d, x + 70, y + 228, 36, (240, 200, 40), pants=(30, 30, 40), hair=(20, 20, 20), pose="reach", hair_style="short")
    person(d, x + 630, y + 252, 36, (192, 24, 24), pants=(255, 255, 255), hair=(20, 20, 20), pose="run", hair_style="long")
    for sx0 in (140, 300, 455, 560, 70, 630):
        d.ellipse([x + sx0 - 26, y + 262, x + sx0 + 26, y + 270], fill=(20, 96, 40))
    # ball at feet + ball in the air with motion dashes
    d.ellipse([x + 378, y + 250, x + 394, y + 266], fill=(255, 255, 255), outline=(0, 0, 0), width=2)
    d.ellipse([x + 384, y + 256, x + 388, y + 260], fill=(0, 0, 0))
    d.ellipse([x + 480, y + 168, x + 494, y + 182], fill=(255, 255, 255), outline=(0, 0, 0), width=2)
    d.line([x + 500, y + 172, x + 516, y + 172], fill=(255, 255, 255), width=2)
    d.line([x + 504, y + 180, x + 520, y + 180], fill=(255, 255, 255), width=2)

def ill7(x, y, w, h):
    d.rectangle([x, y, x + w, y + 90], fill=(162, 192, 218))
    d.ellipse([x + 500, y + 8, x + 536, y + 44], fill=(255, 224, 130))
    d.ellipse([x + 330, y + 12, x + 390, y + 30], fill=(255, 255, 255))
    d.ellipse([x + 360, y + 20, x + 420, y + 36], fill=(255, 255, 255))
    # five background buildings with window grids
    for bx, bw, bh, col in [(x + 10, 90, 70, (158, 138, 108)), (x + 110, 70, 90, (160, 150, 140)), (x + 190, 100, 60, (200, 185, 160)), (x + 300, 110, 80, (175, 165, 150)), (x + 420, 90, 66, (168, 158, 142)), (x + 520, 80, 84, (150, 140, 128)), (x + 610, 80, 60, (180, 168, 148))]:
        d.rectangle([bx, y + 90 - bh, bx + bw, y + 90], fill=col, outline=(120, 110, 100), width=2)
        d.line([bx, y + 90 - bh, bx + bw, y + 90 - bh], fill=(90, 80, 70), width=3)
        for k in range(3):
            d.rectangle([bx + 10 + k * 24, y + 90 - bh + 12, bx + 22 + k * 24, y + 90 - bh + 28], fill=(255, 255, 255), outline=(60, 80, 110), width=2)
            d.rectangle([bx + 12 + k * 24, y + 90 - bh + 14, bx + 20 + k * 24, y + 90 - bh + 26], fill=(60, 80, 110))
        for k in range(2):
            d.rectangle([bx + 14 + k * 30, y + 90 - bh + 36, bx + 26 + k * 30, y + 90 - bh + 52], fill=(255, 255, 255), outline=(60, 80, 110), width=2)
            d.rectangle([bx + 16 + k * 30, y + 90 - bh + 38, bx + 24 + k * 30, y + 90 - bh + 50], fill=(60, 80, 110))
    d.rectangle([x, y + 90, x + w, y + h], fill=(192, 174, 138))
    d.line([x, y + 90, x + w, y + 90], fill=(140, 126, 106), width=3)
    for mx0 in range(x + 20, x + w - 20, 60):
        d.rectangle([mx0, y + 265, mx0 + 30, y + 271], fill=(255, 255, 255))
    # red flags on poles behind the crowd
    for fx0 in (x + 90, x + 340):
        d.rectangle([fx0, y + 52, fx0 + 3, y + 132], fill=(80, 60, 40))
        d.rectangle([fx0 + 3, y + 52, fx0 + 43, y + 78], fill=(192, 30, 32))
        d.polygon([(fx0 + 13, y + 58), (fx0 + 23, y + 65), (fx0 + 33, y + 58), (fx0 + 28, y + 72), (fx0 + 18, y + 68)], fill=(20, 20, 20))
    # back row of demonstrators, smaller, behind the front row
    back_shirts = [(120, 120, 120), (60, 140, 80), (40, 60, 120), (220, 180, 40), (192, 30, 32)]
    for j in range(5):
        person(d, x + 110 + j * 62, y + 112, 24, back_shirts[j], pants=(45, 45, 55), hair=(40, 30, 25), pose="raised" if j % 2 == 0 else "down", hair_style=["short", "long", "cap", "short", "grey"][j])
    # front row: eight demonstrators
    shirts = [(192, 30, 32), (40, 60, 120), (220, 220, 220), (60, 140, 80), (220, 180, 40), (192, 30, 32), (40, 60, 120), (120, 120, 120)]
    hairs = ["short", "long", "bun", "cap", "short", "grey", "long", "short"]
    poses = ["raised", "down", "raised", "down", "raised", "down", "raised", "down"]
    for j in range(8):
        px = x + 80 + j * 60
        person(d, px, y + 140, 34, shirts[j], pants=(45, 45, 55), hair=(40, 30, 25), pose=poses[j], hair_style=hairs[j])
    for j, txt in [(1, "RAMA OUT"), (4, "ENOUGH"), (6, "RAMA OUT")]:
        px = x + 80 + j * 60
        d.line([px + 14, y + 52, px + 14, y + 86], fill=(80, 60, 40), width=3)
        pw = 76
        d.rectangle([px - pw // 2, y + 26, px + pw // 2, y + 52], fill=(255, 255, 255), outline=NAVY, width=2)
        fpl = SANS_B(13)
        d.text((px - d.textlength(txt, font=fpl) / 2, y + 31), txt, font=fpl, fill=NAVY)
    # tear-gas puffs drifting over the square
    for (gx, gy, gs) in [(x + 250, y + 168, 22), (x + 330, y + 180, 18), (x + 180, y + 186, 16)]:
        puff(d, gx, gy, gs, (200, 200, 195))
    d.ellipse([x + 300, y + 185, x + 340, y + 200], fill=(176, 176, 170))
    d.ellipse([x + 520, y + 195, x + 555, y + 208], fill=(176, 176, 170))
    d.ellipse([x + 430, y + 168, x + 670, y + 182], fill=(136, 124, 106))
    # police van, bigger, with water cannon
    car(d, x + 430, y + 100, 230, 75, (28, 55, 105), lightbar=True)
    d.text((x + 490, y + 128), "POLICE", font=SANS_B(16), fill=(255, 255, 255))
    # water-cannon spray: filled fan + arcs + droplets
    d.polygon([(x + 430, y + 118), (x + 258, y + 58), (x + 258, y + 128)], fill=(160, 205, 230))
    d.line([x + 430, y + 122, x + 382, y + 102], fill=(90, 110, 130), width=8)
    for j in range(3):
        d.arc([x + 260, y + 62 + j * 12, x + 380, y + 122 + j * 12], 180, 270, fill=(130, 190, 225), width=3)
    for (dx0, dy0) in [(x + 270, y + 70), (x + 290, y + 90), (x + 310, y + 108), (x + 280, y + 112)]:
        d.ellipse([dx0, dy0, dx0 + 8, dy0 + 8], fill=(200, 225, 240))
    person(d, x + 400, y + 215, 34, (28, 55, 105), pants=(30, 30, 40), hair=(20, 20, 20), pose="down", hair_style="cap")
    person(d, x + 672, y + 215, 30, (28, 55, 105), pants=(30, 30, 40), hair=(20, 20, 20), pose="raised", hair_style="cap")

def ill8(x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(12, 18, 48))
    for sx, sy in [(x + 30, y + 18), (x + 120, y + 40), (x + 260, y + 14), (x + 420, y + 30), (x + 640, y + 16), (x + 90, y + 70), (x + 200, y + 60), (x + 500, y + 60), (x + 600, y + 90), (x + 160, y + 100), (x + 380, y + 80), (x + 60, y + 120), (x + 560, y + 120), (x + 300, y + 110)]:
        d.ellipse([sx, sy, sx + 4, sy + 4], fill=(255, 210, 100))
    d.ellipse([x + 455, y + 48, x + 483, y + 76], fill=(248, 224, 140))
    d.ellipse([x + 462, y + 44, x + 486, y + 70], fill=(12, 18, 48))
    d.polygon([(x, y + h - 30), (x + 120, y + h - 110), (x + 260, y + h - 30)], fill=(18, 28, 60))
    d.polygon([(x + 420, y + h - 30), (x + 560, y + h - 95), (x + 700, y + h - 30)], fill=(18, 28, 60))
    # skyline left and right of the tower, dense lit windows
    for bi, (bx, bw, bh) in enumerate([(x + 10, 55, 70), (x + 70, 48, 105), (x + 125, 62, 135), (x + 195, 50, 90), (x + 465, 52, 125), (x + 525, 66, 95), (x + 598, 60, 140), (x + 665, 35, 80)]):
        d.rectangle([bx, y + h - 30 - bh, bx + bw, y + h - 30], fill=(22, 32, 70))
        for k in range(bh // 16):
            for m in range(bw // 16):
                if (bi + k + m) % 2 == 0:
                    d.rectangle([bx + 5 + m * 16, y + h - 30 - bh + 7 + k * 16, bx + 11 + m * 16, y + h - 30 - bh + 13 + k * 16], fill=(255, 190, 60))
    d.polygon([(x + 612, y + h - 30 - 140), (x + 622, y + h - 30 - 175), (x + 632, y + h - 30 - 140)], fill=(32, 50, 104))
    d.ellipse([x + 618, y + h - 30 - 182, x + 626, y + h - 30 - 174], fill=(255, 48, 48))
    # Taipei 101: eight wide stacked bamboo tiers + spire, gold-edged
    tx = x + 350
    segs = [(226, 252, 116, 110), (200, 226, 108, 102), (174, 200, 100, 94), (148, 174, 92, 86), (122, 148, 84, 78), (96, 122, 76, 70), (70, 96, 68, 62), (44, 70, 60, 54)]
    for (yt, yb, wb, wt) in segs:
        d.polygon([(tx - wb / 2, y + yb), (tx + wb / 2, y + yb), (tx + wt / 2, y + yt), (tx - wt / 2, y + yt)], fill=(36, 58, 112), outline=(255, 190, 60), width=2)
        d.line([tx - wt / 2 - 2, y + yt, tx + wt / 2 + 2, y + yt], fill=(255, 190, 60), width=3)
        ym = (yt + yb) // 2
        for wx in (-18, -6, 6, 18):
            if abs(wx) < wt / 2 - 8:
                d.rectangle([tx + wx - 3, y + ym - 5, tx + wx + 3, y + ym + 5], fill=(255, 190, 60))
    d.polygon([(tx - 6, y + 44), (tx + 6, y + 44), (tx, y + 8)], fill=(36, 58, 112), outline=(255, 190, 60), width=2)
    d.ellipse([tx - 4, y + 2, tx + 4, y + 10], fill=(255, 48, 48))
    # podium base + golden entrance
    d.rectangle([x + 285, y + 252, x + 415, y + h], fill=(24, 36, 78))
    d.rectangle([x + 336, y + 258, x + 364, y + h], fill=(255, 190, 60))
    d.rectangle([x + 344, y + 264, x + 356, y + h], fill=(36, 58, 112))
    # election lantern glows flanking the tower
    d.ellipse([x + 322, y + 20, x + 338, y + 36], fill=(255, 210, 100))
    d.ellipse([x + 424, y + 16, x + 440, y + 32], fill=(255, 210, 100))
    d.rectangle([x + 70, y + 16, x + 314, y + 56], fill=(15, 15, 20), outline=(255, 190, 40), width=3)
    d.text((x + 82, y + 24), "TAIPEI  53.7 – 45.7", font=SANS_B(20), fill=(255, 190, 40))
    d.rectangle([x, y + h - 30, x + w, y + h], fill=(20, 25, 55))
    for lx0 in (x + 120, x + 560):
        d.line([lx0, y + h - 30, lx0, y + h - 78], fill=(60, 60, 70), width=3)
        d.ellipse([lx0 - 18, y + h - 90, lx0 + 18, y + h - 70], fill=(255, 210, 100))
        d.ellipse([lx0 - 7, y + h - 84, lx0 + 7, y + h - 76], fill=(255, 232, 150))
    for j, sh in enumerate([(120, 120, 140), (90, 90, 120), (140, 110, 110), (110, 110, 130), (100, 100, 115), (130, 120, 140)]):
        person(d, x + 50 + j * 90, y + h - 8, 20, sh, pants=(25, 25, 35), hair=(20, 20, 20), pose="down", hair_style="short")

def ill9(x, y, w, h):
    # dramatic sky: sunset band on top, blue below
    d.rectangle([x, y, x + w, y + 80], fill=(148, 198, 230))
    d.rectangle([x, y, x + w, y + 30], fill=(220, 140, 80))
    d.rectangle([x, y + 30, x + w, y + 48], fill=(235, 175, 120))
    d.ellipse([x + 60, y + 14, x + 130, y + 40], fill=(255, 255, 255))
    d.ellipse([x + 100, y + 24, x + 170, y + 48], fill=(255, 255, 255))
    for bx0, by0 in [(x + 520, y + 30), (x + 560, y + 44), (x + 600, y + 28)]:
        d.arc([bx0, by0, bx0 + 14, by0 + 8], 180, 360, fill=(60, 60, 70), width=2)
    # ash column, tall and layered, above the crater
    for ax0, ay0, asz, acol in [(x + 300, y + 2, 46, (150, 150, 150)), (x + 340, y + 0, 40, (120, 120, 120)), (x + 270, y + 10, 36, (170, 170, 170)), (x + 385, y + 8, 30, (140, 140, 140)), (x + 318, y - 6, 34, (130, 130, 130))]:
        puff(d, ax0 + asz // 2, ay0 + asz // 3, asz // 2, acol)
    for ax0, ay0 in [(x + 430, y + 16), (x + 460, y + 26), (x + 495, y + 18)]:
        d.ellipse([ax0, ay0, ax0 + 6, ay0 + 5], fill=(150, 150, 150))
    # volcano, bigger: wide base, big snow cap, lava streams
    d.polygon([(x + 60, y + 110), (x + 330, y + 10), (x + 600, y + 110)], fill=(98, 108, 130))
    d.polygon([(x + 330, y + 10), (x + 600, y + 110), (x + 330, y + 110)], fill=(84, 94, 118))
    for lx0, ly0, lx1, ly1 in [(x + 180, y + 60, x + 210, y + 75), (x + 220, y + 45, x + 250, y + 60), (x + 420, y + 55, x + 450, y + 70), (x + 470, y + 75, x + 500, y + 88), (x + 150, y + 85, x + 185, y + 95), (x + 500, y + 95, x + 535, y + 105)]:
        d.line([lx0, ly0, lx1, ly1], fill=(78, 88, 104), width=3)
    d.polygon([(x + 330, y + 10), (x + 372, y + 48), (x + 288, y + 48)], fill=(255, 255, 255))
    d.polygon([(x + 312, y + 48), (x + 322, y + 48), (x + 317, y + 78)], fill=(255, 255, 255))
    d.polygon([(x + 340, y + 48), (x + 350, y + 48), (x + 345, y + 72)], fill=(255, 255, 255))
    d.polygon([(x + 330, y + 10), (x + 352, y + 32), (x + 312, y + 32)], fill=(192, 48, 32))
    # lava streams running down the slopes
    for (lx0, ly0, lx1, ly1) in [(x + 322, y + 34, x + 300, y + 92), (x + 338, y + 34, x + 360, y + 96), (x + 330, y + 40, x + 330, y + 104)]:
        d.line([lx0, ly0, lx1, ly1], fill=(255, 90, 30), width=5)
        d.line([lx0, ly0, lx1, ly1], fill=(255, 200, 60), width=2)
    for lx0, ly0 in [(x + 335, y + 34), (x + 345, y + 40), (x + 325, y + 44)]:
        d.ellipse([lx0, ly0, lx0 + 5, ly0 + 5], fill=(255, 126, 30))
    d.rectangle([x, y + 110, x + w, y + h], fill=(32, 104, 164))
    # seismic rings, five, red epicentre
    for r in [28, 52, 76, 100, 122]:
        d.ellipse([x + 480 - r, y + 150 - r * 0.45, x + 480 + r, y + 150 + r * 0.45], outline=(255, 255, 255), width=3)
    d.ellipse([x + 470, y + 140, x + 490, y + 160], fill=(192, 30, 32))
    d.ellipse([x + 475, y + 145, x + 485, y + 155], fill=(255, 255, 255))
    # research ship, bigger, with wake
    d.polygon([(x + 80, y + 150), (x + 220, y + 150), (x + 200, y + 175), (x + 100, y + 175)], fill=(40, 40, 50))
    for px0 in range(x + 120, x + 195, 28):
        d.ellipse([px0, y + 158, px0 + 8, y + 166], fill=(200, 220, 235), outline=(255, 255, 255), width=1)
    d.rectangle([x + 130, y + 125, x + 180, y + 150], fill=(255, 255, 255))
    for wx0 in range(x + 136, x + 176, 14):
        d.rectangle([wx0, y + 132, wx0 + 8, y + 140], fill=(60, 90, 120))
    d.rectangle([x + 185, y + 130, x + 200, y + 150], fill=(60, 60, 70))
    d.rectangle([x + 185, y + 130, x + 200, y + 136], fill=(255, 126, 30))
    d.ellipse([x + 188, y + 120, x + 198, y + 130], fill=(168, 168, 168))
    d.line([x + 150, y + 125, x + 150, y + 100], fill=(60, 60, 60), width=3)
    d.polygon([(x + 150, y + 100), (x + 168, y + 105), (x + 150, y + 111)], fill=(192, 30, 32))
    d.arc([x + 195, y + 172, x + 235, y + 190], 270, 90, fill=(255, 255, 255), width=3)
    # small fishing boat, right, with a fisher
    d.polygon([(x + 560, y + 195), (x + 640, y + 195), (x + 628, y + 212), (x + 572, y + 212)], fill=(200, 90, 50))
    d.line([x + 600, y + 195, x + 600, y + 172], fill=(80, 60, 40), width=3)
    d.polygon([(x + 600, y + 172), (x + 624, y + 195), (x + 600, y + 195)], fill=(255, 255, 255))
    person(d, x + 585, y + 194, 12, (240, 220, 60), pants=(40, 40, 50), hair=(20, 20, 20), pose="down", hair_style="short")
    for j in range(4):
        d.arc([x + 20 + j * 160, y + 185, x + 100 + j * 160, y + 215], 0, 180, fill=(255, 255, 255), width=4)
    for j in range(5):
        d.arc([x + 60 + j * 130, y + 235, x + 120 + j * 130, y + 258], 0, 180, fill=(190, 224, 242), width=4)
    # lighthouse, bigger, with a light beam over the sea
    d.polygon([(x + 200, y + 170), (x + 200, y + 210)], fill=(255, 232, 150))
    d.polygon([(x + 58, y + 190), (x + 210, y + 168), (x + 210, y + 212)], fill=(255, 232, 150))
    d.polygon([(x + 15, y + h), (x + 90, y + h), (x + 80, y + 240), (x + 25, y + 240)], fill=(110, 115, 120))
    d.polygon([(x + 38, y + 240), (x + 62, y + 240), (x + 58, y + 190), (x + 42, y + 190)], fill=(255, 255, 255))
    d.rectangle([x + 40, y + 205, x + 60, y + 215], fill=(192, 30, 32))
    d.rectangle([x + 41, y + 222, x + 59, y + 232], fill=(192, 30, 32))
    d.ellipse([x + 44, y + 182, x + 56, y + 194], fill=(255, 210, 100))
    d.ellipse([x + 36, y + 176, x + 64, y + 200], fill=(255, 232, 150))

def ill10(x, y, w, h):
    d.rectangle([x, y, x + w, y + 110], fill=(64, 130, 190))
    d.ellipse([x + 60, y + 18, x + 130, y + 42], fill=(255, 255, 255))
    d.ellipse([x + 100, y + 28, x + 170, y + 50], fill=(255, 255, 255))
    d.ellipse([x + 520, y + 14, x + 580, y + 36], fill=(255, 255, 255))
    d.ellipse([x + 300, y + 12, x + 336, y + 48], fill=(255, 208, 90))
    # grandstand: four stepped tiers with a dense crowd
    for tier in range(4):
        ty = y + 44 + tier * 16
        d.rectangle([x + 20, ty, x + 300, ty + 14], fill=(220, 220, 220) if tier % 2 == 0 else (200, 200, 200))
        for j in range(16):
            d.ellipse([x + 28 + j * 17, ty + 3, x + 36 + j * 17, ty + 11], fill=[(220, 60, 60), (40, 80, 160), (255, 255, 255), (255, 190, 40)][(j + tier) % 4])
    d.rectangle([x + 20, y + 44, x + 300, y + 48], fill=NAVY)
    # trackside board, bigger
    d.rectangle([x + 400, y + 40, x + 680, y + 105], fill=(15, 15, 20), outline=(255, 190, 40), width=3)
    d.text((x + 420, y + 48), "10TH WIN", font=SANS_B(34), fill=(255, 190, 40))
    d.text((x + 420, y + 84), "QATAR GP · LUSAIL", font=SANS_B(16), fill=(255, 255, 255))
    # track with kerb and lane dashes
    d.rectangle([x, y + 110, x + w, y + h], fill=(52, 52, 58))
    d.rectangle([x, y + 110, x + w, y + 122], fill=(255, 255, 255))
    for kx in range(x, x + w, 40):
        d.rectangle([kx, y + 122, kx + 20, y + 134], fill=(192, 30, 32))
        d.rectangle([kx + 20, y + 122, kx + 40, y + 134], fill=(255, 255, 255))
    for lx in range(x + 30, x + w, 90):
        d.rectangle([lx, y + 252, lx + 44, y + 258], fill=(255, 255, 255))
    # tyre stacks at the track edges
    for tx0 in (x + 24, x + 656):
        for ty0 in (y + 226, y + 240, y + 254):
            d.ellipse([tx0, ty0, tx0 + 22, ty0 + 14], fill=(15, 15, 15), outline=(60, 60, 60), width=2)
    # speed lines trailing the car
    d.line([x + 20, y + 165, x + 95, y + 165], fill=(255, 255, 255), width=4)
    d.line([x + 35, y + 185, x + 100, y + 185], fill=(255, 255, 255), width=3)
    d.line([x + 15, y + 205, x + 90, y + 205], fill=(255, 255, 255), width=4)
    # F1 car, bigger: low sleek body, big rear wing, halo, open wheels
    cx0, cy0 = x + 110, y + 150
    d.rectangle([cx0 + 300, cy0 - 18, cx0 + 332, cy0 + 34], fill=(178, 16, 42))
    d.rectangle([cx0 + 296, cy0 - 22, cx0 + 336, cy0 - 12], fill=(178, 16, 42))
    d.polygon([(cx0, cy0 + 30), (cx0 + 90, cy0 + 8), (cx0 + 260, cy0 + 2), (cx0 + 310, cy0 + 18), (cx0 + 300, cy0 + 44), (cx0 + 40, cy0 + 48)], fill=(178, 16, 42), outline=(20, 20, 30), width=2)
    d.polygon([(cx0 + 130, cy0 + 2), (cx0 + 190, cy0 - 14), (cx0 + 230, cy0 + 2)], fill=(255, 255, 255), outline=(20, 20, 30), width=2)
    d.ellipse([cx0 + 168, cy0 - 12, cx0 + 198, cy0 + 8], fill=(255, 255, 255), outline=(20, 20, 30), width=2)
    d.ellipse([cx0 + 176, cy0 - 8, cx0 + 192, cy0 + 4], fill=(30, 30, 40))
    d.rectangle([cx0 + 118, cy0 + 20, cx0 + 150, cy0 + 32], fill=(255, 190, 40))
    d.text((cx0 + 128, cy0 + 21), "7", font=SANS_B(13), fill=NAVY)
    d.rectangle([cx0 - 22, cy0 + 28, cx0 + 6, cy0 + 42], fill=(178, 16, 42), outline=(20, 20, 30), width=2)
    for wx in (cx0 + 60, cx0 + 250):
        d.ellipse([wx - 26, cy0 + 22, wx + 26, cy0 + 74], fill=(15, 15, 15), outline=(0, 0, 0), width=2)
        d.ellipse([wx - 10, cy0 + 38, wx + 10, cy0 + 58], fill=(120, 120, 120))
    d.ellipse([cx0 + 60, y + h - 18, cx0 + 420, y + h - 6], fill=(30, 30, 36))
    # checkered flag on a pole, right
    d.rectangle([x + 648, y + 140, x + 652, y + 245], fill=(90, 70, 40))
    for r in range(3):
        for c in range(3):
            d.rectangle([x + 652 + c * 14, y + 140 + r * 14, x + 666 + c * 14, y + 154 + r * 14], fill=(20, 20, 20) if (r + c) % 2 == 0 else (255, 255, 255))

def ill11(x, y, w, h):
    d.rectangle([x, y, x + w, y + 120], fill=(38, 90, 140))
    for cx0, cy0 in [(x + 50, y + 20), (x + 480, y + 16)]:
        d.ellipse([cx0, cy0, cx0 + 70, cy0 + 26], fill=(255, 255, 255))
    # crowd: two rows of heads
    for j in range(18):
        d.ellipse([x + 14 + j * 38, y + 78, x + 26 + j * 38, y + 90], fill=[(220, 60, 60), (255, 255, 255), (255, 190, 40)][j % 3])
    for j in range(16):
        d.ellipse([x + 30 + j * 42, y + 60, x + 40 + j * 42, y + 70], fill=[(255, 255, 255), (255, 190, 40), (220, 60, 60)][j % 3])
    d.rectangle([x, y + 96, x + w, y + 100], fill=(255, 255, 255))
    # board: QUALIFIED · 2027, right of the badge corner
    d.rectangle([x + 130, y + 28, x + 380, y + 80], fill=(15, 15, 20), outline=(255, 190, 40), width=3)
    d.text((x + 146, y + 34), "QUALIFIED", font=SANS_B(24), fill=(255, 190, 40))
    d.text((x + 146, y + 58), "WORLD CUP 2027", font=SANS_B(16), fill=(255, 255, 255))
    # court with plank lines, centre circle, painted key
    d.rectangle([x, y + 100, x + w, y + h], fill=(205, 120, 50))
    d.rectangle([x, y + 100, x + w, y + 112], fill=(190, 105, 40))
    for j in range(5):
        d.line([x + j * 140, y + 112, x + j * 140, y + h], fill=(180, 100, 38), width=2)
    d.ellipse([x + w // 2 - 90, y + 190, x + w // 2 + 90, y + 250], fill=None, outline=(255, 255, 255), width=4)
    d.line([x + w // 2, y + 112, x + w // 2, y + h], fill=(255, 255, 255), width=3)
    d.rectangle([x + 520, y + 112, x + 640, y + 200], fill=None, outline=(255, 255, 255), width=3)
    # hoop, right: backboard, rim, net, pole
    d.rectangle([x + 560, y + 96, x + 640, y + 150], fill=(255, 255, 255), outline=(178, 16, 42), width=3)
    d.rectangle([x + 580, y + 112, x + 620, y + 134], fill=None, outline=(178, 16, 42), width=3)
    d.rectangle([x + 644, y + 150, x + 652, y + h], fill=(60, 60, 70))
    d.ellipse([x + 540, y + 148, x + 600, y + 162], fill=None, outline=(255, 126, 30), width=5)
    d.line([x + 545, y + 160, x + 555, y + 186], fill=(255, 255, 255), width=2)
    d.line([x + 595, y + 160, x + 585, y + 186], fill=(255, 255, 255), width=2)
    d.line([x + 570, y + 160, x + 570, y + 186], fill=(255, 255, 255), width=2)
    # leaping player, black jersey, ball above the rim
    person(d, x + 380, y + 195, 60, (20, 20, 25), pants=(20, 20, 25), hair=(20, 20, 20), pose="raised", hair_style="short")
    person(d, x + 470, y + 215, 48, (255, 255, 255), pants=(30, 30, 40), hair=(20, 20, 20), pose="raised", hair_style="short")
    person(d, x + 170, y + 235, 38, (192, 24, 24), pants=(30, 30, 40), hair=(60, 40, 25), pose="down", hair_style="short")
    d.ellipse([x + 300, y + 248, x + 470, y + 262], fill=(160, 88, 32))
    d.ellipse([x + 525, y + 105, x + 565, y + 145], fill=(255, 126, 30), outline=(120, 60, 10), width=2)
    d.arc([x + 525, y + 105, x + 565, y + 145], 90, 270, fill=(120, 60, 10), width=2)
    d.line([x + 545, y + 105, x + 545, y + 145], fill=(120, 60, 10), width=2)

def ill12(x, y, w, h):
    d.rectangle([x, y, x + w, y + 120], fill=(240, 180, 90))
    d.ellipse([x + 560, y + 16, x + 606, y + 62], fill=(255, 224, 130))
    d.ellipse([x + 552, y + 8, x + 614, y + 70], fill=None, outline=(255, 232, 150), width=2)
    d.ellipse([x + 60, y + 20, x + 120, y + 40], fill=(255, 255, 255))
    d.ellipse([x + 100, y + 30, x + 160, y + 48], fill=(255, 255, 255))
    # seismogram ribbon across the sky, thicker, bigger spike
    pts = []
    for i in range(0, 701, 10):
        amp = [0, 5, -8, 16, -28, 44, -60, 34, -18, 10, -5, 2, 0][min(i // 55, 12)]
        pts.append((x + i, y + 84 + amp))
    d.line(pts, fill=(178, 16, 42), width=6)
    # downtown towers, nine, with lit windows; tallest with spire
    towers = [(x + 20, 70, 130), (x + 100, 90, 170), (x + 200, 60, 110), (x + 270, 110, 200), (x + 390, 80, 150), (x + 480, 100, 190), (x + 590, 70, 130), (x + 650, 50, 100)]
    for bi, (tx0, tw, th) in enumerate(towers):
        d.rectangle([tx0, y + 210 - th, tx0 + tw, y + 210], fill=(52, 68, 96), outline=(30, 40, 60), width=2)
        for k in range(th // 20):
            for m in range(tw // 20):
                if (bi + k + m) % 3 == 0:
                    d.rectangle([tx0 + 6 + m * 20, y + 210 - th + 8 + k * 20, tx0 + 13 + m * 20, y + 210 - th + 15 + k * 20], fill=(255, 200, 90))
    d.polygon([(x + 314, y + 12), (x + 326, y + 12), (x + 320, y - 4)], fill=(40, 54, 80))
    d.ellipse([x + 315, y + 2, x + 325, y + 12], fill=(255, 48, 48))
    # palm trees framing the street
    for px0, lean in [(x + 44, 1), (x + 636, -1)]:
        d.line([px0, y + 210, px0 + lean * 14, y + 150], fill=(90, 70, 40), width=5)
        for fa in (-50, -25, 0, 25, 50):
            rad = math.radians(fa)
            d.line([px0 + lean * 14, y + 150, px0 + lean * 14 + 34 * math.sin(rad), y + 150 - 26 * abs(math.cos(rad)) - 4], fill=(40, 120, 60), width=4)
    # cracked ground + dust puffs
    d.rectangle([x, y + 210, x + w, y + h], fill=(120, 118, 110))
    d.line([x + 40, y + 232, x + 180, y + 226, x + 300, y + 246, x + 430, y + 230, x + 560, y + 250, x + 680, y + 238], fill=(60, 55, 50), width=4)
    for (dx0, dy0, ds) in [(x + 200, y + 228, 18), (x + 350, y + 240, 16), (x + 500, y + 232, 18)]:
        puff(d, dx0, dy0, ds, (150, 145, 135))
    # tilted lamp post
    d.line([x + 620, y + 210, x + 600, y + 150], fill=(60, 60, 70), width=4)
    d.ellipse([x + 592, y + 140, x + 612, y + 158], fill=(255, 210, 100))
    # M5.0 board, in front of the towers
    d.rectangle([x + 150, y + 125, x + 340, y + 205], fill=(15, 15, 20), outline=(255, 190, 40), width=3)
    d.text((x + 164, y + 131), "M5.0", font=SANS_B(38), fill=(255, 190, 40))
    d.text((x + 164, y + 172), "OFF MANHATTAN BEACH", font=SANS_B(13), fill=(255, 255, 255))
    # four startled pedestrians
    person(d, x + 420, y + 250, 30, (40, 90, 140), pants=(45, 45, 55), hair=(20, 20, 20), pose="raised", hair_style="short")
    person(d, x + 480, y + 252, 28, (220, 120, 40), pants=(50, 50, 55), hair=(60, 40, 25), pose="raised", hair_style="long")
    person(d, x + 540, y + 252, 26, (60, 140, 80), pants=(45, 45, 55), hair=(20, 20, 20), pose="raised", hair_style="cap")
    person(d, x + 360, y + 254, 26, (220, 220, 220), pants=(45, 45, 55), hair=(190, 190, 190), pose="raised", hair_style="grey")

def ill13(x, y, w, h):
    d.rectangle([x, y, x + w, y + 130], fill=(150, 195, 230))
    d.ellipse([x + 60, y + 16, x + 130, y + 40], fill=(255, 255, 255))
    d.ellipse([x + 520, y + 22, x + 590, y + 46], fill=(255, 255, 255))
    d.ellipse([x + 300, y + 10, x + 336, y + 46], fill=(255, 208, 90))
    canopy_tree(d, x + 45, y + 150, 28)
    canopy_tree(d, x + 655, y + 150, 28)
    tree(d, x + 95, y + 170, 18)
    tree(d, x + 605, y + 170, 18)
    # parliament: plinth, seven columns, pediment, dome, flag
    d.rectangle([x + 110, y + 120, x + 590, y + 210], fill=(228, 214, 178), outline=(120, 100, 70), width=3)
    for cx0 in range(x + 140, x + 580, 66):
        d.rectangle([cx0, y + 128, cx0 + 26, y + 206], fill=(250, 244, 228), outline=(120, 100, 70), width=2)
        d.rectangle([cx0 - 4, y + 124, cx0 + 30, y + 130], fill=(250, 244, 228))
        d.rectangle([cx0 - 4, y + 204, cx0 + 30, y + 210], fill=(250, 244, 228))
        d.rectangle([cx0 + 34, y + 140, cx0 + 58, y + 196], fill=(70, 90, 120))
    d.polygon([(x + 110, y + 120), (x + 350, y + 62), (x + 590, y + 120)], fill=(200, 182, 140), outline=(120, 100, 70), width=2)
    d.ellipse([x + 330, y + 66, x + 370, y + 88], fill=(255, 190, 40), outline=(120, 100, 70), width=2)
    d.pieslice([x + 300, y + 28, x + 400, y + 86], 180, 360, fill=(52, 90, 140))
    d.line([x + 330, y + 30, x + 330, y + 80], fill=(40, 70, 110), width=2)
    d.line([x + 350, y + 28, x + 350, y + 84], fill=(40, 70, 110), width=2)
    d.line([x + 370, y + 30, x + 370, y + 80], fill=(40, 70, 110), width=2)
    d.rectangle([x + 346, y + 8, x + 354, y + 34], fill=(80, 80, 80))
    d.polygon([(x + 354, y + 8), (x + 396, y + 15), (x + 354, y + 23)], fill=(40, 80, 160))
    d.polygon([(x + 354, y + 15), (x + 396, y + 15), (x + 354, y + 23)], fill=(255, 255, 255))
    # gold ribbon board
    d.rectangle([x + 210, y + 148, x + 490, y + 192], fill=(15, 15, 20), outline=(255, 190, 40), width=3)
    d.text((x + 224, y + 154), "PREMIER WILSON", font=SANS_B(22), fill=(255, 190, 40))
    d.text((x + 224, y + 176), "FIRST WOMAN PREMIER", font=SANS_B(13), fill=(255, 255, 255))
    # steps, four
    for s in range(4):
        d.rectangle([x + 90 + s * 12, y + 210 + s * 12, x + 610 - s * 12, y + 222 + s * 12], fill=(176, 162, 140))
    # lawn + flower beds
    d.rectangle([x, y + 252, x + w, y + h], fill=(110, 150, 90))
    for fx0 in range(x + 120, x + 600, 40):
        d.ellipse([fx0, y + 246, fx0 + 8, y + 252], fill=(220, 120, 160))
        d.ellipse([fx0 + 16, y + 246, fx0 + 24, y + 252], fill=(255, 220, 90))
    # lamp posts flanking the steps
    for lx0 in (x + 130, x + 570):
        d.line([lx0, y + 252, lx0, y + 210], fill=(60, 60, 70), width=3)
        d.ellipse([lx0 - 8, y + 200, lx0 + 8, y + 214], fill=(255, 210, 100))
    # crowd on the steps, seven people
    for j, sh in enumerate([(192, 30, 32), (40, 60, 120), (60, 140, 80), (220, 180, 40), (120, 120, 120), (40, 90, 140), (200, 80, 60)]):
        person(d, x + 150 + j * 68, y + 258, 24, sh, pants=(45, 45, 55), hair=(40, 30, 25), pose="raised" if j % 2 == 0 else "down", hair_style=["short", "long", "bun", "cap", "short", "long", "short"][j])

ILLS = {1: ill1, 2: ill2, 3: ill3, 4: ill4, 5: ill5, 6: ill6, 7: ill7, 8: ill8, 9: ill9,
        10: ill10, 11: ill11, 12: ill12, 13: ill13}

img = Image.new("RGB", (W, H), PAPER)
d = ImageDraw.Draw(img)
MX = 28
CW = W - 2 * MX  # 1992

def draw_ill(n, x, y, w, h):
    global d
    tmp = Image.new("RGB", (700, 280), PAPER)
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
     "Reuters · El País", "OFFICIAL"),
    (2, "SHAN STATE, MYANMAR — WAR", "Air strike hits a wedding: 21 of 59 killed in junta raids",
     "Strikes over three days hit a wedding in Moe Bye, a market and a school-temple. Rescuers give the toll; the junta is silent.",
     "AFP · Reuters", "REPORTED"),
    (3, "KYIV — WAR", "1,017 drones in a single night over Russia",
     "Russia claims a second night of 1,000-plus interceptions. Ukraine says it downed 101 of 140 incoming; four civilians died.",
     "Russian Defence Ministry · AP", "CLAIM"),
    (4, "KUNAR, AFGHANISTAN — DISASTER", "Blast beside a school kills 10, hurts 110",
     "A mining explosives store next to a primary school in Asadabad blew up; most of the injured are children.",
     "AP · UNICEF", "OFFICIAL"),
    (5, "ILOCOS NORTE — MARITIME STANDOFF", "Philippines challenges Chinese survey ship",
     "Coast guard aircraft and ships confronted the research vessel Tan Suo Er Hao, accused of an illegal survey off Burgos.",
     "Reuters · Philippine Coast Guard", "OFFICIAL"),
    (6, "MANCHESTER — FOOTBALL", "Brentford rout United 4-0 at Old Trafford",
     "Callum Wilson scored twice on Pochettino's home debut. United sit 19th; Brentford's first win here since 1937.",
     "AP · The Times", "REPORTED"),
    (7, "TIRANA — PROTESTS", "Independence Day turns to clashes in Tirana",
     "Water cannon and tear gas against crowds demanding PM Rama quit; 12 more hurt on day two, after 30 on Saturday.",
     "Reuters · AP", "REPORTED"),
    (8, "TAIPEI — ELECTION", "Taiwan votes; Beijing answers back",
     "KMT holds Taipei 53.7–45.7; DPP doubles its local seats. Beijing calls reunification 'unstoppable'.",
     "CEC · BBC · Reuters", "ON RECORD"),
    (9, "KAMCHATKA — EARTHQUAKE", "M6.7 quake strikes Russia's far east",
     "An offshore tremor rattles the volcanic Kamchatka peninsula. Deep and far from towns, it caused no reported damage.",
     "USGS · GFZ", "ON RECORD"),
]

# ---- 1. Top bar ----
d.rectangle([0, 0, W, 40], fill=NAVY)
d.text((MX, 8), "THE WORLD IN ONE DAY", font=SANS_B(24), fill=(255, 255, 255))
rt = "41 STORIES  ·  9 REGIONS  ·  ALL FROM SUNDAY 29 NOVEMBER 2026"
d.text((W - MX - d.textlength(rt, font=SANS_B(22)), 9), rt, font=SANS_B(22), fill=GOLD)

# ---- 2. Masthead ----
textbox(d, "masthead", "Sunday 29 November 2026", SERIF_B(96), MX, 46, CW, NAVY2, lh=100, align="center")
# ---- 3. Deck ----
textbox(d, "deck", "Spain's right wins — Sánchez concedes after eight years  ·  a wedding bombed in Myanmar  ·  1,017 drones over Russia",
        SERIF_BI(27), MX + 40, 152, CW - 80, CRIMSON, lh=33, align="center")
d.line([MX, 192, W - MX, 192], fill=RULE, width=2)

# ---- 3b. Timeline strip ----
tl_y = 200
d.text((MX, tl_y), "SUNDAY IN UTC", font=SANS_B(22), fill=CRIMSON)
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
    _ew.append(_w)
    _tot += _w
_gap = (CW - _tot) / 6
_tx = MX + _lab_w + _gap
for (_t, _l), _w in zip(tl_entries, _ew):
    d.text((_tx, tl_y + 2), _t + " ", font=SANS_B(20), fill=NAVY)
    _tw = d.textlength(_t + " ", font=SANS_B(20))
    d.text((_tx + _tw, tl_y + 2), _l, font=SANS(20), fill=NAVY)
    _tx += _w + _gap
d.line([MX, 238, W - MX, 238], fill=RULE, width=2)
LOG.append({"box": "timeline", "lines": 1, "last_bottom": 238,
            "text": "SUNDAY IN UTC 08:00 Madrid polls open ~08:30 Russia claims 1,017 drones 19:00 Madrid polls close ~21:00 PP claims victory ~22:00 Sanchez concedes"})

# ---- 4. Numbers strip: big red numbers ----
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
    x0 = MX + i * cellw
    if i:
        d.line([x0, 248, x0, 322], fill=(165, 145, 115), width=2)
    f = SANS_B(54)
    d.text((x0 + (cellw - d.textlength(n, font=f)) / 2, 242), n, font=f, fill=BADGE)
    textbox(d, f"num{i + 1}", cap, SANS(19), x0 + 12, 300, cellw - 24, (72, 64, 52), lh=22, align="center")
d.line([MX, 328, W - MX, 328], fill=RULE, width=2)

# ---- 5. Region chips ----
chips = ["EUROPE 10", "MIDDLE EAST 11", "SE ASIA 5", "E ASIA 4", "S ASIA 3",
         "N AMERICA 3", "S AMERICA 2", "OCEANIA 2", "AFRICA 1"]
cx = MX
cf = SANS_B(21)
for c in chips:
    w, _ = pill(d, cx, 338, c, cf, NAVY)
    cx += w + 12
LOG.append({"box": "chips", "lines": 1, "last_bottom": 373,
            "text": " ".join(chips) + " = 41 stories, 9 regions"})

# ---- 6. Lead zone y 382-920 ----
LY = 382
s1w = 1210
d.rectangle([MX, LY, MX + s1w, LY + 538], outline=(165, 145, 115), width=2)
draw_ill(1, MX + 2, LY + 2, s1w - 4, 250)
badge_pill(d, MX + 2, LY + 2, s1w - 4, 250, 1, "OFFICIAL")
ty = LY + 260
ty = textbox(d, "s1-kicker", "MADRID — ELECTION", SANS_B(23), MX + 12, ty, s1w - 24, CRIMSON, lh=29)
ty = textbox(d, "s1-head", STORIES[0][2], SERIF_B(50), MX + 12, ty + 4, s1w - 24, NAVY2, lh=56)
ty = textbox(d, "s1-deck", STORIES[0][3], SERIF(24), MX + 12, ty + 4, s1w - 24, (48, 44, 38), lh=30)
ty = textbox(d, "s1-why", "WHY IT MATTERS   Spain could seat its first far-right ministers since Franco.", SANS_B(21), MX + 12, ty + 4, s1w - 24, GOLD2, lh=27)
textbox(d, "s1-src", "Reuters · El País (Interior Ministry results)", SANS(17), MX + 12, ty + 4, s1w - 24, GREY, lh=22)
# stories 2, 3 stacked right
rx = MX + s1w + 24
rw = W - MX - rx
for idx, (sy, sh, ih) in enumerate([(LY, 270, 100), (LY + 278, 260, 100)]):
    s = STORIES[1 + idx]
    n, kick, head, deck, src, status = s
    d.rectangle([rx, sy, rx + rw, sy + sh], outline=(165, 145, 115), width=2)
    draw_ill(n, rx + 2, sy + 2, rw - 4, ih)
    badge_pill(d, rx + 2, sy + 2, rw - 4, ih, n, status)
    ty2 = sy + ih + 6
    ty2 = textbox(d, f"s{n}-kicker", kick, SANS_B(18), rx + 10, ty2, rw - 20, CRIMSON, lh=23)
    ty2 = textbox(d, f"s{n}-head", head, SERIF_B(26), rx + 10, ty2 + 2, rw - 20, NAVY2, lh=32)
    ty2 = textbox(d, f"s{n}-deck", deck, SERIF(19), rx + 10, ty2 + 2, rw - 20, (48, 44, 38), lh=24)
    textbox(d, f"s{n}-src", src, SANS(15), rx + 10, ty2 + 2, rw - 20, GREY, lh=19)

# ---- 7. Grid 4-9 y 930-1500: solid category bar + illustration ----
GY = 930
gw = (CW - 48) // 3
BAR = {4: ("DISASTER", CRIMSON), 5: ("MARITIME", (30, 90, 150)),
       6: ("FOOTBALL", (34, 138, 58)), 7: ("PROTESTS", (200, 110, 30)),
       8: ("ELECTION", NAVY), 9: ("EARTHQUAKE", (96, 70, 130))}
for r in range(2):
    for c in range(3):
        s = STORIES[3 + r * 3 + c]
        gx = MX + c * (gw + 24)
        gy = GY + r * 290
        d.rectangle([gx, gy, gx + gw, gy + 280], outline=(165, 145, 115), width=2)
        n, kick, head, deck, src, status = s
        blab, bcol = BAR[n]
        d.rectangle([gx + 2, gy + 2, gx + gw - 2, gy + 22], fill=bcol)
        d.text((gx + 12, gy + 6), blab, font=SANS_B(15), fill=(255, 255, 255))
        draw_ill(n, gx + 2, gy + 22, gw - 4, 96)
        badge_pill(d, gx + 2, gy + 22, gw - 4, 96, n, status)
        ty3 = gy + 124
        ty3 = textbox(d, f"s{n}-kicker", kick, SANS_B(17), gx + 10, ty3, gw - 20, CRIMSON, lh=21)
        ty3 = textbox(d, f"s{n}-head", head, SERIF_B(24), gx + 10, ty3 + 2, gw - 20, NAVY2, lh=29)
        ty3 = textbox(d, f"s{n}-deck", deck, SERIF(17), gx + 10, ty3 + 2, gw - 20, (48, 44, 38), lh=20)
        textbox(d, f"s{n}-src", src, SANS(14), gx + 10, ty3 + 2, gw - 20, GREY, lh=18)

# ---- 8. MORE IN PICTURES 10-13, y 1510-1708 ----
MY = 1510
d.text((MX, MY), "MORE IN PICTURES", font=SANS_B(24), fill=NAVY)
d.line([MX, MY + 30, W - MX, MY + 30], fill=NAVY, width=3)
pics = [
    (10, "LUSAIL — MOTOR RACING", "Antonelli wins Qatar GP, his 10th win", "Reuters"),
    (11, "WELLINGTON — BASKETBALL", "Tall Blacks qualify for 2027 World Cup", "NZ Herald"),
    (12, "LOS ANGELES — EARTHQUAKE", "M5.0 quake off Manhattan Beach", "AP"),
    (13, "MELBOURNE — POLITICS", "Wilson sworn in as first female premier", "10 News"),
]
pw = (CW - 48) // 4
for i, (n, kick, head, src) in enumerate(pics):
    px = MX + i * (pw + 16)
    py = MY + 36
    d.rectangle([px, py, px + pw, py + 164], outline=(165, 145, 115), width=2)
    draw_ill(n, px + 2, py + 2, pw - 4, 100)
    badge_only(d, px + 2, py + 2, n)
    ty4 = py + 106
    ty4 = textbox(d, f"p{n}-kicker", kick, SANS_B(14), px + 8, ty4, pw - 16, CRIMSON, lh=18)
    ty4 = textbox(d, f"p{n}-head", head, SERIF_B(18), px + 8, ty4 + 1, pw - 16, NAVY2, lh=21, max_lines=2)
    textbox(d, f"p{n}-src", src, SANS(13), px + 8, ty4 + 1, pw - 16, GREY, lh=16)

# ---- 9. ALSO ON 14-41 + map / DATE CHECK, y 1718-1996 ----
AY = 1718
d.text((MX, AY), "ALSO ON SUNDAY 29 NOVEMBER", font=SANS_B(25), fill=NAVY)
d.line([MX, AY + 32, MX + 1420, AY + 32], fill=NAVY, width=3)
also = [
    (14, "Jerusalem — Netanyahu offers Eisenkot first term (BBC)"),
    (15, "Gaza — Israeli strike kills two MSF aid workers (Reuters)"),
    (16, "Riyadh — coalition strikes 19 Houthi targets (AP)"),
    (17, "Islamabad — Pakistan sends troops to Saudi Arabia (AP)"),
    (18, "Gulf of Oman — US disables ship in Iran blockade (AP)"),
    (19, "Bern — Swiss vote to ease arms export rules (Globe Recap)"),
    (20, "Moe Bye — rescuers search the wedding ruins (AFP)"),
    (21, "Mrauk-U — nine killed at a market in Rakhine (AFP)"),
    (22, "Madrid — polls close 20:00 CET; count tonight (Reuters)"),
    (23, "Taipei — KMT holds capital, Chiang 53.7–45.7 (Reuters)"),
    (24, "Tirana — students call day two of protests (Reuters)"),
    (25, "Kyiv — Zelensky: 1,960+ drones, 1,600+ bombs (AP)"),
    (26, "Beijing — China insists on reunification (BBC)"),
    (27, "Tehran — Iran 'used Starlink' for drones (Washington Post)"),
    (28, "Montevideo — Palmeiras lift a 4th Libertadores (Reuters)"),
    (29, "Tbilisi — tens of thousands rally for the EU (AFP)"),
    (30, "West Bank — Israeli forces fatally shoot a Palestinian (AP)"),
    (31, "Gaza — Hamas says strike targeted al-Hayya son (AP)"),
    (32, "California — Beach Boys' Mike Love dies at 85 (Zark)"),
    (33, "Hormuz — Iran: two tankers hit mines (Middle East Eye)"),
    (34, "Gaza — Israel approves pilot stabilisation force (France 24)"),
    (35, "Baghdad — seven French IS members jailed for life (AFP)"),
    (36, "Comayagua — bus plunges into ravine, nine dead (Reuters)"),
    (37, "Guayaquil — El Niño floods hit Peru and Ecuador (AP)"),
    (38, "London — Arsenal 2–2 Man City in title clash (Sportradar)"),
    (39, "West Kordofan — drone strikes kill 14 civilians (AFP)"),
    (40, "Gopalganj — two dead as Hasina return nears (The Hindu)"),
    (41, "Kuching — GPS wins record 29 seats unopposed (Bernama)"),
]
cols = [also[0:6], also[6:12], also[12:18], also[18:23], also[23:28]]
colw = 1420 // 5
BLUE = (30, 90, 150)
TEAL = (0, 90, 90)
SLATE_PURPLE = (70, 45, 110)
ORANGE = (170, 80, 10)
CATCOL = {14: BLUE, 15: CRIMSON, 16: CRIMSON, 17: CRIMSON, 18: TEAL, 19: BLUE,
          20: ORANGE, 21: CRIMSON, 22: BLUE, 23: BLUE, 24: ORANGE, 25: CRIMSON,
          26: BLUE, 27: CRIMSON, 28: (16, 96, 36), 29: ORANGE, 30: CRIMSON,
          31: CRIMSON, 32: SLATE_PURPLE, 33: TEAL, 34: CRIMSON, 35: BLUE,
          36: CRIMSON, 37: TEAL, 38: (16, 96, 36), 39: CRIMSON, 40: ORANGE, 41: BLUE}
for ci, col in enumerate(cols):
    cx0 = MX + ci * colw
    yy = AY + 40
    for n, t in col:
        textbox(d, f"also{n}", f"{n}  {t}", SANS(16), cx0, yy, colw - 14, (44, 38, 30), lh=19, max_lines=2)
        d.text((cx0, yy), str(n), font=SANS_B(16), fill=CRIMSON)
        place = t.split(" — ")[0]
        x_place = cx0 + d.textlength(f"{n} ", font=SANS(16))
        pw2 = d.textlength(place, font=SANS(16))
        d.rectangle([x_place - 1, yy - 2, x_place + pw2 + 1, yy + 19], fill=PAPER)
        d.text((x_place, yy), place, font=SANS_B(16), fill=CATCOL[n])
        yy += 40
    LOG.append({"box": f"also-col{ci}", "lines": len(col), "last_bottom": yy})

# Map + DATE CHECK, right column
mapx = MX + 1444
mapw = W - MX - mapx
d.text((mapx, AY), "WHERE IT HAPPENED — pins 1–9 as pictured", font=SANS_B(19), fill=NAVY)
mx0, my0, mw, mh = mapx, AY + 28, mapw, 108
d.rectangle([mx0, my0, mx0 + mw, my0 + mh], fill=(228, 236, 222), outline=(165, 145, 115), width=2)
conts = [
    [(-168, 66), (-140, 70), (-120, 72), (-95, 80), (-80, 73), (-55, 60), (-65, 45), (-75, 35), (-80, 25), (-97, 16), (-105, 20), (-125, 40), (-155, 58)],
    [(-80, 10), (-60, 5), (-35, -5), (-40, -25), (-55, -35), (-70, -40), (-75, -20), (-80, -5)],
    [(-10, 36), (-10, 58), (5, 58), (10, 55), (20, 54), (30, 60), (40, 68), (45, 55), (30, 45), (20, 40), (10, 38), (0, 36)],
    [(-18, 35), (-10, 30), (0, 35), (10, 37), (20, 32), (30, 31), (35, 28), (43, 12), (48, 11), (40, 0), (35, -20), (20, -35), (15, -30), (12, -18), (9, 4), (-8, 5), (-17, 15)],
    [(60, 70), (100, 77), (130, 72), (160, 70), (180, 66), (160, 60), (140, 40), (130, 33), (120, 20), (105, 10), (100, 15), (95, 5), (90, 22), (80, 8), (75, 20), (65, 25), (55, 25), (45, 30), (42, 40), (50, 55)],
    [(113, -22), (114, -32), (130, -32), (140, -38), (150, -37), (153, -27), (146, -19), (142, -11), (132, -12), (122, -14)],
]
def inside(px, py, poly):
    ins = False
    n = len(poly)
    for i in range(n):
        x1, y1 = poly[i]
        x2, y2 = poly[(i + 1) % n]
        if ((y1 > py) != (y2 > py)):
            xin = (x2 - x1) * (py - y1) / (y2 - y1) + x1
            if px < xin:
                ins = not ins
    return ins
for gx in range(mx0 + 6, mx0 + mw - 4, 8):
    for gy in range(my0 + 6, my0 + mh - 4, 8):
        lon = (gx - mx0) / mw * 360 - 180
        lat = 90 - (gy - my0) / mh * 180
        if any(inside(lon, lat, c) for c in conts):
            d.ellipse([gx - 2, gy - 2, gx + 2, gy + 2], fill=(128, 156, 116))
cities = [("Madrid", -3.7, 40.4, 1), ("Shan", 98, 21, 2), ("Kyiv", 30.5, 50.4, 3),
          ("Kunar", 71, 34.8, 4), ("Ilocos", 120.5, 18.2, 5), ("Manchester", -2.2, 53.5, 6),
          ("Tirana", 19.8, 41.3, 7), ("Taipei", 121.5, 25, 8), ("Kamchatka", 158, 53, 9)]
PIN_OFF = {1: (-8, 8), 3: (8, -6), 5: (-10, 14), 6: (8, -8), 7: (-8, 6), 8: (10, -8)}
for name, lon, lat, n in cities:
    dx, dy = PIN_OFF.get(n, (0, 0))
    px = mx0 + (lon + 180) / 360 * mw + dx
    py = my0 + (90 - lat) / 180 * mh + dy
    d.ellipse([px - 11, py - 11, px + 11, py + 11], fill=BADGE, outline=(255, 255, 255), width=2)
    f = SANS_B(15)
    d.text((px - d.textlength(str(n), font=f) / 2, py - 8), str(n), font=f, fill=(255, 255, 255))
textbox(d, "map-cities", "Madrid · Shan · Kyiv · Kunar · Ilocos · Manchester · Tirana · Taipei · Kamchatka",
        SANS(14), mapx, my0 + mh + 4, mapw, (66, 58, 46), lh=17)
dy = AY + 28 + 108 + 36
d.rectangle([mapx, dy, mapx + mapw, dy + 100], outline=CRIMSON, width=3)
d.rectangle([mapx, dy, mapx + mapw, dy + 28], fill=CRIMSON)
d.text((mapx + 10, dy + 3), "DATE CHECK", font=SANS_B(19), fill=(255, 255, 255))
textbox(d, "datecheck",
        "Every story happened on or was first reported on Sunday 29 Nov 2026. Late Saturday events — Kunar, Moe Bye, Brentford, Libertadores, Tbilisi, Honduras bus, Kuching — were Sunday's news. Left out: Black Friday sales ($13.1bn, Sat 28). Tonight: Spain's new government; LA aftershocks.",
        SANS(13), mapx + 10, dy + 32, mapw - 20, (44, 38, 30), lh=16, max_lines=4)

# ---- Footer ----
d.line([MX, 2006, W - MX, 2006], fill=RULE, width=2)
textbox(d, "footer-legend", "OFFICIAL authority's own word  ·  REPORTED named outlets  ·  CLAIM one side's account, unverified  ·  ON RECORD named official",
        SANS_B(17), MX, 2014, 1450, (66, 58, 46), lh=22)
ft = "NEWS-29 — THE WORLD IN ONE DAY"
d.text((W - MX - d.textlength(ft, font=SANS_B(17)), 2014), ft, font=SANS_B(17), fill=CRIMSON)

# ---- Save: 2048 master (internal), 1024 gate file, 300px judge copy ----
HERE = os.path.dirname(os.path.abspath(__file__))
img.save(os.path.join(HERE, "entry-ivory-rebuild-2048.png"))
final = img.resize((1024, 1024), Image.LANCZOS)
final.save(os.path.join(HERE, "entry-ivory-rebuild.png"), optimize=True)
final.resize((300, 300), Image.LANCZOS).save(os.path.join(HERE, "entry-ivory-rebuild-300px.jpg"), quality=92)
LOG.append({"box": "gate", "lines": 1, "last_bottom": 1024,
            "text": "entry-ivory-rebuild.png must be 1024x1024 and <= 1048576 bytes"})
with open(os.path.join(HERE, "measurement-log-ivory-rebuild.json"), "w") as f:
    json.dump({"boxes": LOG, "warnings": WARN,
               "stories": 41, "regions": 9, "panels": 13,
               "counts": {"EUROPE": 10, "MIDDLE EAST": 11, "SE ASIA": 5, "E ASIA": 4,
                          "S ASIA": 3, "N AMERICA": 3, "S AMERICA": 2, "OCEANIA": 2, "AFRICA": 1}},
              f, indent=2)
print("boxes:", len(LOG), "warnings:", WARN)
for e in LOG:
    print(e["box"], e["lines"], "bottom", e["last_bottom"])
