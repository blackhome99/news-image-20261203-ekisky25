#!/usr/bin/env python3
"""Render THE WORLD IN ONE DAY - Thursday 3 December 2026.

A one-page newspaper drawn entirely with PIL vector shapes: no photos,
no network, fully deterministic (same bytes every run).

Layout, top to bottom (1024 x 1024):
  top bar | masthead | KPI strip (6 numbers) | region pills |
  THE DAY IN UTC timeline (8 moments) | 3 illustrated leads |
  10 illustrated features (2 rows of 5) | world map, 19 pins |
  ALSO ON THURSDAY - 23 more stories | DATE CHECK box | footer
"""

import math
import os

from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "entry.png")

W, H = 1024, 1024
M = 22                      # side margin
CW = W - 2 * M              # content width: 980

PAPER = (246, 241, 226)     # warm newsprint
CARD = (253, 251, 243)      # card face, a touch lighter
INK = (28, 28, 28)
GREY = (90, 88, 80)
FAINT = (150, 146, 134)
RED = (158, 28, 28)
RED_DK = (122, 18, 18)
NAVY = (24, 38, 66)         # map ocean
LAND = (96, 128, 168)       # continents
LAND_LT = (140, 165, 196)
GREEN = (28, 110, 62)
GOLD = (214, 158, 46)
CREAM_SCENE = (243, 233, 200)

FONT_DIR = "/usr/share/fonts/truetype/dejavu"


def font(name, size):
    return ImageFont.truetype(os.path.join(FONT_DIR, name), size)


SERIF_B = lambda s: font("DejaVuSerif-Bold.ttf", s)
SERIF = lambda s: font("DejaVuSerif.ttf", s)
SERIF_I = lambda s: ImageFont.truetype(
    "/usr/share/fonts/truetype/liberation/LiberationSerif-Italic.ttf", s)
SANS = lambda s: font("DejaVuSans.ttf", s)
SANS_B = lambda s: font("DejaVuSans-Bold.ttf", s)

img = Image.new("RGB", (W, H), PAPER)
d = ImageDraw.Draw(img)

WARNINGS = []


def wrap(text, fnt, maxw):
    """Greedy word wrap; returns list of lines."""
    lines, cur = [], ""
    for word in text.split():
        trial = (cur + " " + word).strip()
        if fnt.getlength(trial) <= maxw:
            cur = trial
        else:
            if cur:
                lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    return lines


def text_block(x, y, lines, fnt, fill=INK, leading=0, align="left", width=None):
    """Draw lines; returns y just below the last line."""
    lh = fnt.size + leading
    for i, line in enumerate(lines):
        xx = x
        if align == "center" and width is not None:
            xx = x + (width - fnt.getlength(line)) // 2
        elif align == "right" and width is not None:
            xx = x + width - fnt.getlength(line)
        d.text((xx, y + i * lh), line, font=fnt, fill=fill)
    return y + len(lines) * lh


def fit_text(tag, text, fnt, maxw, cap):
    """Wrap and warn (stdout) if the text needs more lines than the cap."""
    lines = wrap(text, fnt, maxw)
    if len(lines) > cap:
        WARNINGS.append(f"{tag}: {len(lines)} lines, cap {cap}: {text!r}")
    return lines[:cap]


def hline(y, fill=INK, width=1, x0=None, x1=None):
    d.line([(x0 if x0 is not None else M, y),
            (x1 if x1 is not None else W - M, y)], fill=fill, width=width)


def pill(x, y, text, fnt, fill, fg, pad_x=7, height=None):
    """Rounded label; returns its right edge."""
    tw = fnt.getlength(text)
    h = height if height is not None else fnt.size + 7
    d.rounded_rectangle([x, y, x + tw + 2 * pad_x, y + h],
                        radius=h // 2, fill=fill)
    d.text((x + pad_x, y + (h - fnt.size) // 2 - 1), text, font=fnt, fill=fg)
    return x + tw + 2 * pad_x


def badge(cx, cy, num, r=10):
    """Red numbered circle with a thin cream ring."""
    d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=RED, outline=PAPER, width=2)
    f = SANS_B(11 if len(str(num)) < 2 else 10)
    tw = f.getlength(str(num))
    d.text((cx - tw / 2, cy - f.size / 2 - 1), str(num), font=f, fill=(255, 255, 255))


def confirmed(x, y, small=False):
    """Green CONFIRMED tag; returns right edge."""
    f = SANS_B(8 if small else 9)
    return pill(x, y, "CONFIRMED", f, GREEN, (255, 255, 255),
                pad_x=6, height=13 if small else 15)


# ---------------------------------------------------------------- top bar
d.text((M, 7), "VOL. 1", font=SANS_B(10), fill=INK)
mid = "THE WORLD IN ONE DAY  ·  THURSDAY'S NEWS  ·  ONE PAGE  ·  36 STORIES  ·  7 REGIONS"
f_top = SANS_B(10)
d.text(((W - f_top.getlength(mid)) // 2, 7), mid, font=f_top, fill=INK)
d.text((W - M - SANS_B(10).getlength("THURSDAY EDITION"), 7),
       "THURSDAY EDITION", font=SANS_B(10), fill=INK)
hline(22)

# --------------------------------------------------------------- masthead
f_mast = SERIF_B(38)
mast = "Thursday 3 December 2026"
d.text(((W - f_mast.getlength(mast)) // 2, 26), mast, font=f_mast, fill=INK)
f_sub = SERIF_I(15)
sub = "Kyiv mall hit on third day of strikes  ·  November first month above 2°C  ·  Kim wraps up Beijing visit"
d.text(((W - f_sub.getlength(sub)) // 2, 68), sub, font=f_sub, fill=RED_DK)
d.line([(M, 88), (W - M, 88)], fill=INK, width=3)

# -------------------------------------------------------------- KPI strip
KPIS = [
    ("224", "dead off Mauritania, capsized"),
    ("2.05°C", "November: first month past 2°C"),
    ("9 yrs", "Kim Keon Hee's total prison term"),
    ("4", "killed in Kyiv mall strike"),
    ("20:14 UTC", "Europa Clipper flies by tonight"),
    ("5–3", "Sindarov leads Gukesh, Game 8"),
]
kpi_w = CW // 6
for i, (num, cap) in enumerate(KPIS):
    x = M + i * kpi_w
    f_num = SERIF_B(30)
    d.text((x + (kpi_w - f_num.getlength(num)) // 2, 94), num,
           font=f_num, fill=RED)
    f_cap = SANS(9)
    cap_lines = fit_text(f"KPI {num}", cap, f_cap, kpi_w - 12, 1)
    text_block(x + 6, 128, cap_lines, f_cap, fill=INK, align="center",
               width=kpi_w - 12)
    if i:
        d.line([(x, 96), (x, 140)], fill=FAINT, width=1)
hline(142)

# ------------------------------------------------------------ region pills
y = 146
d.text((M, y + 2), "STORIES BY REGION:", font=SANS_B(10), fill=INK)
px = M + SANS_B(10).getlength("STORIES BY REGION:") + 10
for name, n in [("EUROPE", 16), ("MIDEAST", 7), ("ASIA-PACIFIC", 5),
                ("WORLD", 3), ("AFRICA", 2), ("AMERICAS", 2), ("OCEANIA", 1)]:
    px = pill(px, y, f"{name} {n}", SANS_B(10), INK, PAPER) + 6

# --------------------------------------------------------------- timeline
y = 166
d.text((M, y), "THE DAY IN UTC", font=SANS_B(11), fill=RED)
note = "order approximate — all 8 moments from the 36 stories"
d.text((W - M - SANS(9).getlength(note), y + 1), note, font=SANS(9), fill=GREY)
hline(182)
TL = [
    ("OVERNIGHT", "Kyiv mall hit; Russia strikes 7 regions"),
    ("OVERNIGHT", "Moscow: 918 drones downed"),
    ("MORNING", "Seoul: Kim Keon Hee 5 years upheld"),
    ("MORNING", "Kim tours Tianjin dairy"),
    ("MIDDAY", "WMO warns El Niño will persist"),
    ("MIDDAY", "UN presses Israel on Lebanon findings"),
    ("AFTERNOON", "NATO ministers meet in Brussels"),
    ("EVENING", "Europa Clipper flies by, 20:14 UTC"),
]
tl_w = CW // 8
for i, (when, what) in enumerate(TL):
    x = M + i * tl_w
    d.text((x + 2, 186), when, font=SANS_B(9), fill=RED)
    lines = fit_text(f"timeline {i}", what, SANS(9), tl_w - 8, 2)
    text_block(x + 2, 197, lines, SANS(9), fill=INK, leading=1)
hline(221)

# ------------------------------------------------------------------ scenes
def scene_mall(x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(16, 22, 48))
    for bx, bw, bh in [(0, 52, 58), (58, 40, 76), (104, 46, 52),
                       (156, 44, 82), (206, 48, 60), (260, 44, 70)]:
        d.rectangle([x + bx, y + h - bh, x + bx + bw, y + h], fill=(8, 12, 30))
        for wy in range(y + h - bh + 8, y + h - 6, 14):
            for wx in range(x + bx + 7, x + bx + bw - 6, 13):
                d.rectangle([wx, wy, wx + 4, wy + 5], fill=(240, 200, 90))
    for fx, fy, fs in [(120, 30, 16), (238, 22, 20), (285, 42, 13)]:
        d.polygon([(x + fx, y + fy + fs), (x + fx - fs // 2, y + fy + fs * 2),
                   (x + fx + fs // 2, y + fy + fs * 2)], fill=(232, 120, 30))
        d.polygon([(x + fx, y + fy + fs + 6), (x + fx - 5, y + fy + fs * 2),
                   (x + fx + 5, y + fy + fs * 2)], fill=(245, 190, 60))
    f = SANS_B(13)
    d.text((x + 12, y + 34), "MALL HIT", font=f, fill=(245, 210, 110))
    d.text((x + 12, y + 52), "KYIV", font=SANS_B(11), fill=(245, 210, 110))


def scene_train(x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=CREAM_SCENE)
    d.rectangle([x, y + h - 26, x + w, y + h - 14], fill=(122, 74, 32))
    for cx, col in [(70, (38, 74, 140)), (200, (140, 42, 52))]:
        d.rounded_rectangle([x + cx - 42, y + 22, x + cx + 42, y + h - 26],
                            radius=14, fill=col)
        for wx in range(x + cx - 32, x + cx + 30, 20):
            d.rectangle([wx, y + 34, wx + 12, y + 46], fill=(230, 240, 250))
    d.text((x + 64, y + 6), "BEIJING — TIANJIN", font=SANS_B(11), fill=INK)


def scene_climate(x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(232, 164, 60))
    d.ellipse([x + 14, y + 12, x + 118, y + h - 8], fill=(52, 110, 180))
    d.ellipse([x + 30, y + 22, x + 66, y + 44], fill=(90, 170, 110))
    d.ellipse([x + 72, y + 52, x + 104, y + 72], fill=(90, 170, 110))
    d.ellipse([x + 40, y + 58, x + 58, y + 72], fill=(90, 170, 110))
    d.rounded_rectangle([x + w - 58, y + 10, x + w - 38, y + h - 22],
                        radius=9, fill=(178, 32, 32))
    d.ellipse([x + w - 64, y + h - 34, x + w - 32, y + h - 4],
              fill=(178, 32, 32))
    d.text((x + w - 96, y + 8), "FIRST 2C", font=SANS_B(12), fill=(255, 255, 255))
    d.text((x + w - 96, y + 26), "+2.05°C", font=SANS_B(12), fill=(255, 255, 255))


def scene_band(x, y, w, h, kind):
    """Small feature scene: coloured band + a few shapes + a label."""
    if kind == "boat":
        d.rectangle([x, y, x + w, y + h], fill=(24, 48, 92))
        d.polygon([(x + 60, y + 8), (x + 130, y + 8), (x + 118, y + 26),
                   (x + 72, y + 26)], fill=(220, 220, 210))
        d.rectangle([x + 88, y + 26, x + 102, y + 34], fill=(240, 200, 90))
        d.ellipse([x + 18, y + 14, x + 40, y + 34], outline=(232, 120, 30),
                  width=4)
    elif kind == "clipper":
        d.rectangle([x, y, x + w, y + h], fill=(10, 14, 32))
        for sx, sy in [(20, 8), (52, 26), (150, 10), (172, 30), (120, 6)]:
            d.ellipse([x + sx, y + sy, x + sx + 2, y + sy + 2],
                      fill=(255, 255, 255))
        d.ellipse([x + 78, y + 6, x + 122, y + 34], fill=(206, 164, 110))
        d.line([(x + 68, y + 30), (x + 132, y + 12)], fill=(220, 200, 160),
               width=3)
        d.text((x + 128, y + 24), "20:14 UTC", font=SANS_B(9),
               fill=(255, 255, 255))
    elif kind == "chess":
        d.rectangle([x, y, x + w, y + h], fill=CREAM_SCENE)
        for r in range(2):
            for c in range(8):
                if (r + c) % 2 == 0:
                    d.rectangle([x + 14 + c * 11, y + 6 + r * 11,
                                 x + 25 + c * 11, y + 17 + r * 11],
                                fill=(60, 60, 60))
        d.ellipse([x + 118, y + 8, x + 138, y + 28], fill=(30, 30, 30))
        d.ellipse([x + 146, y + 8, x + 166, y + 28], fill=(240, 240, 235),
                  outline=(30, 30, 30))
        d.text((x + 118, y + 28), "GAME 8 · 5–3", font=SANS_B(8), fill=INK)
    elif kind == "court":
        d.rectangle([x, y, x + w, y + h], fill=CREAM_SCENE)
        d.rounded_rectangle([x + 16, y + 8, x + 96, y + 18], radius=4,
                            fill=GOLD)
        d.rounded_rectangle([x + 16, y + 22, x + 96, y + 32], radius=4,
                            fill=(190, 140, 40))
        d.text((x + 112, y + 8), "5 YEARS", font=SANS_B(10), fill=INK)
        d.text((x + 112, y + 22), "TOTAL 9", font=SANS_B(10), fill=RED)
    elif kind == "lebanon":
        d.rectangle([x, y, x + w, y + h], fill=CREAM_SCENE)
        d.rectangle([x + 20, y + 12, x + 60, y + 34], fill=(36, 64, 110))
        d.rectangle([x + 70, y + 18, x + 104, y + 34], fill=(120, 40, 44))
        d.polygon([(x + 140, y + 8), (x + 128, y + 34), (x + 152, y + 34)],
                  fill=(28, 110, 62))
        d.text((x + 116, y + 24), "UN", font=SANS_B(10), fill=INK)
    elif kind == "nato":
        d.rectangle([x, y, x + w, y + h], fill=CREAM_SCENE)
        for i in range(4):
            fx = x + 18 + i * 38
            d.rectangle([fx, y + 8, fx + 28, y + 30], fill=(36, 74, 140))
            d.ellipse([fx + 10, y + 14, fx + 18, y + 22], fill=(255, 255, 255))
        d.text((x + 168, y + 24), "NATO", font=SANS_B(9), fill=INK)
    elif kind == "elephant":
        d.rectangle([x, y, x + w, y + h], fill=CREAM_SCENE)
        d.ellipse([x + 152, y + 4, x + 178, y + 28], fill=(232, 140, 40))
        d.ellipse([x + 24, y + 14, x + 74, y + 34], fill=(120, 116, 108))
        d.ellipse([x + 66, y + 20, x + 92, y + 34], fill=(120, 116, 108))
        d.text((x + 96, y + 24), "DROUGHT", font=SANS_B(9), fill=INK)
    elif kind == "embassy":
        d.rectangle([x, y, x + w, y + h], fill=CREAM_SCENE)
        d.line([(x + 30, y + 6), (x + 30, y + 34)], fill=INK, width=2)
        d.polygon([(x + 30, y + 6), (x + 62, y + 12), (x + 30, y + 18)],
                  fill=(28, 110, 62))
        d.line([(x + 90, y + 6), (x + 90, y + 34)], fill=INK, width=2)
        d.polygon([(x + 90, y + 6), (x + 122, y + 12), (x + 90, y + 18)],
                  fill=(178, 32, 32))
        d.text((x + 130, y + 10), "OPEN AGAIN", font=SANS_B(9), fill=GREEN)
    elif kind == "elnino":
        d.rectangle([x, y, x + w, y + h], fill=CREAM_SCENE)
        for i, yy in enumerate([10, 20, 30]):
            pts = [(x + 10 + k * 14, y + yy + (4 if (k + i) % 2 else -4))
                   for k in range(9)]
            d.line(pts, fill=(52, 110, 180), width=2)
        d.text((x + 140, y + 12), "EL NIÑO", font=SANS_B(9), fill=INK)
    elif kind == "madrid":
        d.rectangle([x, y, x + w, y + h], fill=CREAM_SCENE)
        d.polygon([(x + 20, y + 8), (x + 70, y + 8), (x + 60, y + 32),
                   (x + 30, y + 32)], fill=(178, 32, 32))
        d.polygon([(x + 80, y + 12), (x + 130, y + 12), (x + 120, y + 32),
                   (x + 90, y + 32)], fill=(214, 158, 46))
        d.text((x + 140, y + 12), "MADRID", font=SANS_B(9), fill=INK)


# ------------------------------------------------------------------- leads
LEADS = [
    ("KYIV · WAR", "Russian mall strike kills four in Kyiv",
     "A missile hit a shopping centre in Obolon, northern Kyiv; four killed, "
     "23 hurt. Wednesday's wave killed 24 across Ukraine and damaged the "
     "German embassy.",
     "Source: Reuters", scene_mall, 1),
    ("BEIJING & TIANJIN · DIPLOMACY", "Kim wraps up first state visit to China",
     "Kim toured Tianjin's port and a dairy, took a Hai River night cruise, "
     "then took his armoured train home — the first state visit by a North "
     "Korean leader.",
     "Source: Reuters, KCNA", scene_train, 2),
    ("WORLD · CLIMATE", "November first month ever above 2°C",
     "Copernicus puts November at 2.05°C above pre-industrial — the first "
     "month past 2°C. Fifteen days topped 2°C. WMO warns El Niño's effects "
     "will persist into 2027.",
     "Source: Copernicus, WMO", scene_climate, 3),
]
LEAD_Y = 225
LEAD_H = 176
lead_w = (CW - 2 * 10) // 3
for i, (kick, head, body, src, scene, num) in enumerate(LEADS):
    x = M + i * (lead_w + 10)
    d.rectangle([x, LEAD_Y, x + lead_w, LEAD_Y + LEAD_H],
                fill=CARD, outline=(120, 116, 104), width=1)
    scene(x + 1, LEAD_Y + 1, lead_w - 2, 80)
    badge(x + 16, LEAD_Y + 16, num, r=11)
    ty = LEAD_Y + 86
    d.text((x + 8, ty), kick, font=SANS_B(10), fill=RED)
    head_lines = fit_text(f"lead {num} head", head, SERIF_B(14),
                          lead_w - 16, 1)
    ty = text_block(x + 8, ty + 14, head_lines, SERIF_B(14), leading=1)
    body_lines = fit_text(f"lead {num} body", body, SANS(10),
                          lead_w - 16, 3)
    ty = text_block(x + 8, ty + 3, body_lines, SANS(10), leading=2)
    d.text((x + 8, LEAD_Y + 160), src, font=SANS(9), fill=GREY)
    confirmed(x + lead_w - 82, LEAD_Y + 158)

# --------------------------------------------------------------- features
FEATURES = [
    ("NOUADHIBOU · DISASTER", "Migrant boat toll reaches 224 off Mauritania",
     "Capsized off Nouadhibou: 224 dead, 171 survivors of 395 aboard.",
     "BBC", "boat", 4),
    ("SPACE · SCIENCE", "Europa Clipper flies by Earth tonight",
     "Gravity-assist craft flies past Earth at 20:14 UTC, 3,200 km west of Africa.",
     "NASA", "clipper", 5),
    ("GENEVA · CHESS", "Gukesh draws Game 8; Sindarov leads 5–3",
     "Gukesh holds challenger in 41 moves; Sindarov stays two clear at halfway.",
     "FIDE", "chess", 6),
    ("SEOUL · COURT", "Kim Keon Hee's five years upheld; total now nine",
     "Court confirms ex-first lady's term for luxury gifts taken for favours.",
     "Reuters", "court", 7),
    ("LEBANON · LAW", "UN: war crimes in Lebanon, both sides",
     "UN finds Israel committed war crimes; Hezbollah attacks could too.",
     "UN", "lebanon", 8),
    ("BRUSSELS · DEFENCE", "NATO ministers meet; Rubio warns of spread",
     "Ministers weigh troop levels; Kremlin warns Poland on shooting down missiles.",
     "Reuters", "nato", 9),
    ("BOTSWANA · WILDLIFE", "41 elephants found dead in Kalahari drought",
     "Carcasses found in the Central Kalahari Game Reserve, dead for lack of water.",
     "AP", "elephant", 10),
    ("ANKARA · DIPLOMACY", "Syria's embassy reopens in Ankara after 14 years",
     "Damascus raises its mission in the Turkish capital for the first time since the war.",
     "Reuters", "embassy", 11),
    ("LIMA · CLIMATE", "WMO: El Niño's damage will persist into 2027",
     "WMO: super El Niño's effects last well past its peak, into 2027.",
     "WMO", "elnino", 12),
    ("MADRID · POLITICS", "Sánchez steps down as Spain's prime minister",
     "His departure reshapes Europe's political map and thrills Trump and the far right.",
     "WSJ", "madrid", 13),
]
FEAT_Y0 = 409
FEAT_H = 124
FEAT_GAP = 8
feat_w = (CW - 4 * FEAT_GAP) // 5
for idx, (kick, head, body, src, kind, num) in enumerate(FEATURES):
    row, col = divmod(idx, 5)
    x = M + col * (feat_w + FEAT_GAP)
    y = FEAT_Y0 + row * (FEAT_H + FEAT_GAP)
    d.rectangle([x, y, x + feat_w, y + FEAT_H], fill=CARD,
                outline=(120, 116, 104), width=1)
    scene_band(x + 1, y + 1, feat_w - 2, 36, kind)
    badge(x + 14, y + 14, num, r=9)
    ty = y + 41
    d.text((x + 6, ty), kick, font=SANS_B(8), fill=RED)
    head_lines = fit_text(f"feat {num} head", head, SANS_B(11),
                          feat_w - 12, 2)
    ty = text_block(x + 6, ty + 11, head_lines, SANS_B(11), leading=1)
    body_lines = fit_text(f"feat {num} body", body, SANS(10),
                          feat_w - 12, 3)
    ty = text_block(x + 6, ty + 2, body_lines, SANS(10), leading=1)
    d.text((x + 6, y + FEAT_H - 12), src, font=SANS(8), fill=GREY)
    confirmed(x + feat_w - 66, y + FEAT_H - 14, small=True)

# --------------------------------------------------------------------- map
MAP_Y = 684
MAP_H = 88
my = 668
d.text((M, my), "WHERE IT HAPPENED", font=SANS_B(11), fill=INK)
legend = "HOW SURE:   ● CONFIRMED = on the record   ● CLAIM = one side's account   ● ESTIMATE = official estimate"
d.text((M + 220, my + 1), legend, font=SANS(9), fill=GREY)
d.rectangle([M, MAP_Y, W - M, MAP_Y + MAP_H], fill=NAVY)


def proj(lon, lat):
    return (M + (lon + 170) / 360 * CW, MAP_Y + (75 - lat) / 130 * MAP_H)


CONTINENTS = [
    # North America
    [(-168, 66), (-156, 71), (-140, 70), (-128, 71), (-115, 73), (-100, 74),
     (-90, 74), (-82, 72), (-78, 68), (-72, 62), (-65, 60), (-60, 55),
     (-55, 52), (-60, 47), (-65, 44), (-70, 42), (-75, 38), (-76, 34),
     (-80, 32), (-81, 26), (-84, 30), (-90, 21), (-92, 15), (-97, 16),
     (-100, 18), (-105, 20), (-110, 23), (-114, 28), (-120, 34), (-124, 40),
     (-124, 48), (-130, 55), (-140, 60), (-150, 61), (-158, 58), (-165, 60)],
    # Greenland
    [(-58, 64), (-52, 60), (-44, 60), (-40, 64), (-42, 70), (-50, 74),
     (-58, 76), (-65, 76), (-68, 72), (-62, 68)],
    # South America
    [(-79, 9), (-77, 4), (-80, -3), (-81, -6), (-77, -12), (-72, -18),
     (-70, -24), (-70, -32), (-68, -40), (-66, -48), (-68, -54), (-71, -54),
     (-73, -44), (-73, -36), (-72, -28), (-71, -19), (-75, -15), (-79, -8),
     (-81, -4)],
    # Africa
    [(-17, 15), (-16, 21), (-10, 29), (-6, 33), (0, 36), (9, 37), (11, 34),
     (19, 32), (25, 32), (30, 31), (32, 28), (35, 28), (38, 22), (40, 15),
     (43, 11), (48, 11), (51, 10), (48, 4), (42, -2), (40, -8), (39, -15),
     (36, -22), (33, -26), (28, -33), (20, -35), (17, -32), (14, -22),
     (12, -16), (9, -1), (9, 4), (4, 6), (-4, 5), (-8, 5), (-13, 8),
     (-17, 12)],
    # Eurasia
    [(-10, 36), (-9, 39), (-9, 43), (-2, 44), (-1, 46), (-4, 48), (-1, 49),
     (2, 51), (4, 53), (7, 54), (8, 57), (10, 58), (12, 56), (18, 56),
     (21, 55), (24, 58), (26, 60), (28, 62), (30, 66), (32, 70), (40, 68),
     (50, 69), (60, 69), (68, 72), (75, 72), (85, 74), (95, 76), (105, 77),
     (115, 73), (125, 72), (135, 72), (145, 72), (155, 70), (162, 70),
     (170, 66), (178, 65), (178, 62), (170, 60), (162, 58), (158, 52),
     (156, 50), (150, 45), (142, 45), (141, 40), (139, 35), (135, 33),
     (130, 33), (127, 35), (126, 38), (122, 38), (120, 34), (122, 31),
     (120, 27), (118, 25), (112, 22), (109, 18), (108, 12), (106, 9),
     (104, 8), (102, 6), (100, 8), (98, 12), (97, 16), (94, 18), (92, 21),
     (89, 22), (87, 21), (85, 19), (82, 16), (80, 13), (78, 8), (76, 9),
     (75, 15), (73, 20), (70, 22), (67, 25), (63, 25), (60, 25), (57, 26),
     (54, 27), (51, 29), (49, 30), (48, 29), (44, 29), (42, 33), (40, 36),
     (36, 36), (33, 36), (30, 36), (27, 37), (26, 39), (23, 36), (21, 38),
     (19, 42), (15, 44), (12, 44), (10, 44), (8, 44), (6, 43), (3, 42),
     (0, 40), (-2, 37), (-6, 36), (-9, 37)],
    # Indonesia
    [(95, 5), (98, 3), (100, 0), (104, -3), (106, -6), (110, -7), (114, -8),
     (118, -9), (122, -10), (126, -9), (130, -8), (134, -7), (136, -4),
     (138, -3), (140, -2), (141, -1), (136, 0), (131, 1), (127, 1),
     (123, 1), (119, 0), (115, 1), (110, 2), (106, 4), (103, 5), (100, 5),
     (97, 6)],
    # Japan
    [(130, 31), (132, 33), (134, 34), (137, 35), (139, 36), (141, 38),
     (142, 41), (144, 43), (142, 44), (140, 42), (138, 38), (136, 35),
     (133, 34), (131, 32)],
    # Australia
    [(114, -22), (114, -30), (115, -34), (118, -35), (124, -33), (129, -32),
     (132, -32), (135, -35), (138, -35), (140, -38), (145, -38), (150, -37),
     (153, -32), (153, -27), (151, -24), (146, -19), (142, -15), (142, -11),
     (140, -17), (136, -15), (135, -12), (132, -11), (130, -13), (127, -14),
     (124, -15), (121, -17), (118, -20)],
    # New Zealand
    [(167, -45), (170, -43), (173, -41), (175, -38), (177, -38), (175, -40),
     (173, -42), (170, -44)],
    # Britain
    [(-5, 50), (-3, 53), (-5, 56), (-3, 58), (-1, 57), (0, 53), (-1, 51),
     (-3, 50)],
    # Madagascar
    [(44, -16), (47, -15), (50, -17), (48, -22), (45, -25), (44, -22),
     (43, -18)],
]
for poly in CONTINENTS:
    d.polygon([proj(lon, lat) for lon, lat in poly], fill=LAND)

# region labels (light, placed in empty ocean by lon/lat)
for label, llon, llat in [("NORTH AMERICA", -115, 65), ("SOUTH AMERICA", -60, -15),
                          ("EUROPE", -25, 60), ("AFRICA", 20, 5),
                          ("ASIA", 100, 55), ("OCEANIA", 140, -25)]:
    lx, ly = proj(llon, llat)
    d.text((lx, ly), label, font=SANS_B(9), fill=LAND_LT)

# Pins: (story, marker x, marker y, true lon, true lat).
# Marker centres were placed by hand on land, >=15 px apart; a leader line
# joins each nudged marker to its true spot.
PINS = [
    (1, 568, 694, 30.5, 50.4),
    (2, 803, 703, 116.4, 39.9),
    (3, 517, 691, -1.0, 51.5),
    (4, 462, 714, -17.0, 20.9),
    (5, 448, 726, -16.0, 28.0),
    (6, 530, 700, 6.1, 46.2),
    (7, 830, 704, 127.0, 37.5),
    (8, 588, 709, 35.5, 33.9),
    (9, 496, 700, 4.35, 50.85),
    (10, 607, 748, 23.0, -22.0),
    (11, 612, 716, 32.9, 39.9),
    (12, 275, 740, -77.0, -12.0),
    (13, 486, 712, -3.7, 40.4),
    (16, 587, 690, 37.6, 55.75),
    (20, 472, 700, -0.1, 51.5),
    (21, 275, 703, -77.0, 38.9),
    (26, 731, 714, 90.4, 23.8),
    (29, 630, 712, 48.0, 29.4),
    (36, 547, 698, 13.4, 52.5),
]
min_gap = 1e9
for i, (n1, x1, y1, _, _) in enumerate(PINS):
    for n2, x2, y2, _, _ in PINS[i + 1:]:
        gap = math.hypot(x1 - x2, y1 - y2)
        min_gap = min(min_gap, gap)
        if gap < 15:
            WARNINGS.append(f"pins {n1}-{n2} only {gap:.1f}px apart")
print(f"pins: {len(PINS)}, min pairwise gap {min_gap:.1f}px")
for num, mx, myy, tlon, tlat in PINS:
    tx, ty = proj(tlon, tlat)
    if math.hypot(mx - tx, myy - ty) > 4:
        d.line([(mx, myy), (tx, ty)], fill=(230, 230, 220), width=1)
        d.ellipse([tx - 2, ty - 2, tx + 2, ty + 2], fill=(255, 255, 255))
    badge(mx, myy, num, r=7)

# ------------------------------------------------------------------ briefs
by = MAP_Y + MAP_H + 6
d.text((M, by), "ALSO ON THURSDAY — 23 MORE STORIES",
       font=SANS_B(11), fill=INK)
hline(by + 16)
BRIEFS = [
    (14, "KYIV", "Fifth person killed in Kyiv's morning attacks, city says."),
    (15, "ZAPORIZHZHIA", "Death toll from Wednesday's strike rises to 5 dead, 14 hurt."),
    (16, "MOSCOW", "Russia says 918 Ukrainian drones shot down overnight."),
    (17, "BEIRUT", "Hezbollah protests; a soldier killed."),
    (18, "BEIRUT", "Syrian general who fled is sent to France."),
    (19, "BRUSSELS", "EU backs carbon market reform deal 'not perfect'."),
    (20, "LONDON", "UK moves to block Russia's Rassvet satellite network."),
    (21, "WASHINGTON", "Rubio warns Ukraine war risks spreading beyond Europe."),
    (22, "WARSAW", "Trump: US can defend Poland. Kremlin warns on intercepts."),
    (23, "KYIV", "Zelenskyy tours Zaporizhzhia front command posts."),
    (24, "BEIJING", "China rejects claims in London embassy row."),
    (25, "WASHINGTON", "US says China testing weapons beyond Earth."),
    (26, "DHAKA", "Hasina delays return to Bangladesh; flight Dec 16."),
    (27, "BRUSSELS", "EU: 'nudifier' ban in force; critics unpersuaded."),
    (28, "ERBIL", "Kurdish leaders agree 'three of four' issues in dialogue."),
    (29, "KUWAIT", "Army inquiry: defences missed drone that killed six US troops."),
    (30, "TEL AVIV", "Eisenkot close to forming government without Netanyahu."),
    (31, "LONDON", "Harry Potter series to premiere worldwide Dec 25."),
    (32, "TIANJIN", "Kim samples milk and yoghurt at Haida Dairy."),
    (33, "BRUSSELS", "NATO ministers weigh troop levels; Ukraine on agenda."),
    (34, "BRUSSELS", "EU leaders warn US-owned social media poses new risks."),
    (35, "SUVA", "Fiji declares disaster as drought grips South Pacific."),
    (36, "BERLIN", "Germany pledges €33m more arms for Ukraine via NATO."),
]
f_brief = SANS(10)
f_brief_b = SANS_B(10)
left = BRIEFS[:12]
right = BRIEFS[12:]
for col_i, col in enumerate([left, right]):
    cx = M + col_i * (CW // 2 + 8)
    for row_i, (num, place, text) in enumerate(col):
        yy = by + 20 + row_i * 11
        d.text((cx, yy), f"{num} {place} — ", font=f_brief_b, fill=INK)
        off = f_brief_b.getlength(f"{num} {place} — ")
        d.text((cx + off, yy), text, font=f_brief, fill=INK)

# -------------------------------------------------------------- date check
dy = by + 20 + 11 * 11 + 12
d.rectangle([M, dy, W - M, dy + 40], outline=RED, width=2)
d.text((M + 8, dy + 4), "DATE CHECK — famous news from OTHER days, deliberately NOT in this paper:",
       font=SANS_B(10), fill=RED)
dc = ("NOT 3 DECEMBER — left out on purpose: Warren Buffett dies aged 96 (1 Dec) · "
      "Epstein files bill passes House 419–4 (1 Dec) · Senate passes Epstein bill "
      "unanimously (2 Dec) · Storms flood 20,000 Gaza tents (2 Dec) · Chess Game 7 "
      "drawn; Sindarov leads 4.5–2.5 (2 Dec) · Kim arrives in Beijing (1 Dec) · "
      "Mauritania boat sinks (1 Dec).")
dc_lines = fit_text("date check", dc, SANS(10), CW - 16, 2)
text_block(M + 8, dy + 17, dc_lines, SANS(10), leading=1)

# ------------------------------------------------------------------ footer
fy = dy + 40 + 6
hline(fy, width=2)
d.text((M, fy + 6),
       "Every story here happened, or was first reported, on Thursday 3 December 2026, "
       "in at least one time zone. Claims are attributed, not stated as fact.",
       font=SERIF_I(11), fill=INK)
d.text((M, fy + 19),
       "Sources: Reuters · AP · Copernicus · WMO · KCNA · BBC · UN News · FIDE · NASA. "
       "Original drawings, no photos.",
       font=SANS(9), fill=GREY)
foot = "THE WORLD IN ONE DAY  ·  THURSDAY 3 DECEMBER 2026  ·  36 STORIES"
d.text(((W - SANS_B(9).getlength(foot)) // 2, fy + 32), foot,
       font=SANS_B(9), fill=INK)

img.save(OUT, optimize=True)
print(f"saved {OUT} ({os.path.getsize(OUT)} bytes)")
for w in WARNINGS:
    print("WARNING:", w)
