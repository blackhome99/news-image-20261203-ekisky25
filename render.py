#!/usr/bin/env python3
"""Render THE WORLD IN ONE DAY - Thursday 3 December 2026. Version 8.

Fix round (Riski: "Perbaiki lagi" on v7, no direction - pick the clearest
weakness). Changes vs v7:
  * INSET TAB MOVED OFF ALASKA. The "EUROPE — CLOSE-UP" tab sat above
    the inset box on the main map, covering a thin strip of Alaska's
    north slope. The tab now lives INSIDE the inset box, drawn on the
    inset image itself, and reads "EUROPE ×1.7" (the magnification, which
    the legend used to carry as "(×1.7)"). Placement was chosen by
    scanning every position for the 81x11px tab: bottom-left corner at
    local (3,112), over the Atlantic west of Morocco, covers 5px of land
    (a Moroccan coast tip) - essentially zero - and no inset marker.
    The full "EUROPE — CLOSE-UP" text (120px) has NO zero-land spot
    inside the inset (best: 290px of Scotland/Norway/Sweden tips), so the
    shorter text is what makes the move possible; the legend drops the
    now-redundant "(×1.7)".
  * FRESH-EYES COASTLINE AUDIT. The v7 Iberia bug proved a coastline
    loop can be wrong silently, so every pin was audited at 3x zoom and
    the polygons were probed point by point. Real bugs found and fixed:
    (a) EAST AFRICA BOWTIE - the Africa polygon was self-intersecting:
    two diagonals crossed in central Africa, pinching the continent to
    a narrow waist at the equator (land only lon 20..36 at lat 0, vs the
    real lon 9..42.5; Nairobi's true point sat in the "sea" and its pin
    only survived by the silent 3px nudge). The whole segment from the
    Gulf of Guinea around the Cape to the Horn is re-traced along the
    real coast, so Africa is a simple loop again and Nairobi, Mombasa,
    Dar es Salaam and Mogadishu are on land at their true points.
    (b) BORNEO + NEW GUINEA + MADAGASCAR WERE MISSING - the world's
    2nd, 3rd and 4th largest islands were not in the polygons at all
    (the SE Asia crop showed empty ocean between the Philippines and
    Australia). All three are added as their own polygons.
    (c) CANARIES SPECK - the "Canary Islands" polygon sat at lat 15-16,
    a fake island in the Atlantic off West Africa; the real Canaries
    (lon -18..-13, lat 27.6..29.4) are already land via the loose
    African-coast bulge, so the speck polygon is deleted.
    (d) CUBA - the Caribbean polygon missed central Cuba; reshaped so
    (-79,21.5) is on land. (e) IRELAND - the old blob covered eastern
    Ireland plus Wales and Cornwall while missing western Ireland;
    reshaped to true Ireland (lon -10.5..-6, lat 51.5..55.3); Wales and
    Cornwall stay land via the Eurasia polygon. (f) KOREA - the Eurasia
    loop drew Korea's east coast as a straight lon-127 line, cutting
    off the peninsula's east (Seoul and Busan tested as sea); the loop
    now bulges east to lon 129.3, so Seoul is on land at its true point.
    Beirut's true point is still sea (it sits on the Levant coast) -
    that is why the "8 / 11" pill exists, and the pill is unchanged.
  * PIN AUDIT IN THE RENDER. After repulsion, every main pin and every
    inset marker is now checked against the land polygons at its FINAL
    position and the audit is printed (number, lon/lat, on-land?); any
    off-land pin raises a warning. The inset already had this check;
    the main map did not - and the audit caught three pins the old code
    had silently pushed into the sea: Geneva (6) shoved south into the
    Mediterranean and Brussels (9) north into the North Sea by their
    mutual repulsion (only ~7px apart at true points, no room to
    separate on the main map), and Kyiv (1) pushed north by Ankara.
    Fix, same pattern as Beirut/Ankara: Geneva & Brussels share one
    combined "6 / 9" pill (18px below their midpoint, in the
    Mediterranean just south of France, clearing London and Berlin),
    and all four combined-pill pins (6, 9, 8, 11) are fixed at their
    true points and take no part in the repulsion at all - so they can
    no longer shove neighbours off land. The inset still shows markers
    6 and 9 separately (23.5px apart at inset scale, so they fit).
  * Kept from v7: 44 stories, 12 regions, daylight Kyiv lead scene,
    141px map, enlarged 240x127 inset (7 markers), 13 drawn scenes,
    8-moment timeline, DATE CHECK, KPI 6 numbers, fixed "20:14 UTC"
    badge, moved EUROPE/NORTH AMERICA/ASIA/AFRICA labels, the "8 / 11"
    and "3 / 20" combined pills.
A one-page newspaper drawn entirely with PIL vector shapes: no photos,
no network, fully deterministic (same bytes every run).

Layout, top to bottom (1024 x 1024):
  top bar | masthead | KPI strip (6 numbers) | region pills (2 rows) |
  THE DAY IN UTC timeline (8 moments) | 3 illustrated leads |
  10 illustrated features (2 rows of 5) | world map, 18 pins + Europe
  close-up inset (7 markers) | ALSO ON THURSDAY - 31 more stories
  (3 columns) | DATE CHECK | footer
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


def badge_in(cx, cy, num, r=7):
    """Smaller numbered circle for the Europe inset (r=7 in v7: the
    enlarged inset reads bigger digits)."""
    d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=RED, outline=PAPER, width=1)
    f = SANS_B(10 if len(str(num)) < 2 else 9)
    tw = f.getlength(str(num))
    d.text((cx - tw / 2, cy - f.size / 2 - 1), str(num), font=f, fill=(255, 255, 255))


def confirmed(x, y, small=False):
    """Green CONFIRMED tag; returns right edge."""
    f = SANS_B(8 if small else 9)
    return pill(x, y, "CONFIRMED", f, GREEN, (255, 255, 255),
                pad_x=6, height=13 if small else 15)


# ---------------------------------------------------------------- top bar
d.text((M, 7), "VOL. 1", font=SANS_B(10), fill=INK)
mid = "THE WORLD IN ONE DAY  ·  THURSDAY'S NEWS  ·  ONE PAGE  ·  44 STORIES  ·  12 REGIONS"
f_top = SANS_B(10)
d.text(((W - f_top.getlength(mid)) // 2, 7), mid, font=f_top, fill=INK)
d.text((W - M - SANS_B(10).getlength("THURSDAY EDITION"), 7),
       "THURSDAY EDITION", font=SANS_B(10), fill=INK)
hline(22)

# --------------------------------------------------------------- masthead
f_mast = SERIF_B(38)
mast = "Thursday 3 December 2026"
d.text(((W - f_mast.getlength(mast)) // 2, 24), mast, font=f_mast, fill=INK)
f_sub = SERIF_I(15)
sub = "Kyiv mall hit on third day of strikes  ·  November first month above 2°C  ·  Kim wraps up Beijing visit"
d.text(((W - f_sub.getlength(sub)) // 2, 62), sub, font=f_sub, fill=RED_DK)
d.line([(M, 82), (W - M, 82)], fill=INK, width=3)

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
    f_num = SERIF_B(28)
    d.text((x + (kpi_w - f_num.getlength(num)) // 2, 88), num,
           font=f_num, fill=RED)
    f_cap = SANS(9)
    cap_lines = fit_text(f"KPI {num}", cap, f_cap, kpi_w - 12, 1)
    text_block(x + 6, 118, cap_lines, f_cap, fill=INK, align="center",
               width=kpi_w - 12)
    if i:
        d.line([(x, 90), (x, 132)], fill=FAINT, width=1)
hline(131)

# ------------------------------------------------------------ region pills
y = 138
d.text((M, y + 2), "REGIONS:", font=SANS_B(10), fill=INK)
px = M + SANS_B(10).getlength("REGIONS:") + 10
for name, n in [("EASTERN EUROPE", 6), ("WESTERN EUROPE", 11),
                ("LEVANT", 4), ("TÜRKIYE & GULF", 3), ("EAST ASIA", 4)]:
    px = pill(px, y, f"{name} {n}", SANS_B(10), INK, PAPER) + 6
y = 157
px = M
for name, n in [("SOUTH ASIA", 4), ("SOUTHEAST ASIA", 1), ("AFRICA", 3),
                ("NORTH AMERICA", 2), ("SOUTH AMERICA", 3), ("OCEANIA", 1),
                ("WORLD", 2)]:
    px = pill(px, y, f"{name} {n}", SANS_B(10), INK, PAPER) + 6

# --------------------------------------------------------------- timeline
y = 178
d.text((M, y), "THE DAY IN UTC", font=SANS_B(11), fill=RED)
note = "order approximate — all 8 moments from the 44 stories"
d.text((W - M - SANS(9).getlength(note), y + 1), note, font=SANS(9), fill=GREY)
hline(194)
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
    d.text((x + 2, 198), when, font=SANS_B(9), fill=RED)
    lines = fit_text(f"timeline {i}", what, SANS(9), tl_w - 8, 2)
    text_block(x + 2, 209, lines, SANS(9), fill=INK, leading=1)
hline(234)


# ------------------------------------------------------------------ scenes
def scene_mall(x, y, w, h):
    # v6: redrawn in DAYLIGHT. v1-v5 used a night scene (dark buildings,
    # lit windows, flames) - a leftover of the old format. A top-6 entry
    # advertises "Kyiv in daylight" in its title, so the lead scene is
    # now a daytime Kyiv skyline: pale blue sky, light-toned buildings
    # with dark windows, the struck mall with a jagged damaged roof,
    # grey smoke rising from it and a small flame at the impact point.
    # The caption bar and its text are unchanged.
    # Scene box is 66px tall; the caption bar takes the bottom 18px, so
    # buildings may be at most 46px tall (tops no higher than y+2).
    d.rectangle([x, y, x + w, y + h], fill=(158, 202, 230))
    # small sun peeking behind the roofline, top right of the sky
    d.ellipse([x + 224, y + 2, x + 236, y + 14], fill=(252, 228, 150))
    # two birds in the open sky above the mall (right of the smoke)
    for bx, by in [(148, 8), (158, 5)]:
        d.line([(x + bx, y + by), (x + bx + 4, y + by - 3),
                (x + bx + 8, y + by)], fill=(60, 70, 85), width=1)
    # buildings, left to right; (left, width, height, colour)
    blds = [(0, 48, 34, (96, 118, 142)),
            (52, 38, 44, (168, 152, 120)),
            (94, 70, 28, (196, 204, 210)),
            (168, 42, 46, (122, 110, 100)),
            (214, 46, 38, (90, 116, 142)),
            (264, 54, 30, (158, 146, 128))]
    for bx, bw, bh, col in blds:
        top = y + h - 18 - bh
        d.rectangle([x + bx, top, x + bx + bw, y + h - 18], fill=col)
        # dark windows in a grid (the mall gets a glass front instead)
        if bx == 94:
            continue
        for wy in range(top + 6, y + h - 18 - 4, 11):
            for wx in range(x + bx + 6, x + bx + bw - 5, 10):
                d.rectangle([wx, wy, wx + 4, wy + 5], fill=(52, 62, 78))
    # the mall (third building): glass front + jagged damaged roof
    d.rectangle([x + 100, y + h - 18 - 20, x + 158, y + h - 18 - 8],
                fill=(120, 150, 175))
    d.polygon([(x + 94, y + h - 18 - 28), (x + 102, y + h - 18 - 35),
               (x + 110, y + h - 18 - 29), (x + 118, y + h - 18 - 36),
               (x + 128, y + h - 18 - 30), (x + 136, y + h - 18 - 35),
               (x + 146, y + h - 18 - 29), (x + 154, y + h - 18 - 34),
               (x + 164, y + h - 18 - 28)],
              fill=(70, 66, 60))
    # grey smoke rising from the damaged roof, drifting right
    d.ellipse([x + 112, y + 6, x + 130, y + 20], fill=(140, 140, 140))
    d.ellipse([x + 124, y + 1, x + 144, y + 15], fill=(170, 170, 170))
    d.ellipse([x + 104, y + 10, x + 118, y + 22], fill=(110, 110, 110))
    # small flame at the impact point, drawn over the smoke base
    d.polygon([(x + 128, y + 10), (x + 121, y + 22), (x + 135, y + 22)],
              fill=(232, 120, 30))
    d.polygon([(x + 128, y + 15), (x + 124, y + 22), (x + 132, y + 22)],
              fill=(245, 190, 60))
    f = SANS_B(12)
    d.rectangle([x, y + h - 18, x + w, y + h], fill=(24, 38, 66))
    d.text((x + 12, y + h - 15), "MALL HIT — KYIV", font=f,
           fill=(245, 210, 110))


def scene_train(x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=CREAM_SCENE)
    d.rectangle([x, y + h - 26, x + w, y + h - 14], fill=(122, 74, 32))
    for cx, col in [(70, (38, 74, 140)), (200, (140, 42, 52))]:
        d.rounded_rectangle([x + cx - 42, y + 18, x + cx + 42, y + h - 26],
                            radius=14, fill=col)
        for wx in range(x + cx - 32, x + cx + 30, 20):
            d.rectangle([wx, y + 30, wx + 12, y + 42], fill=(230, 240, 250))
    d.text((x + 64, y + 4), "BEIJING — TIANJIN", font=SANS_B(11), fill=INK)


def scene_climate(x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(232, 164, 60))
    d.ellipse([x + 14, y + 10, x + 118, y + h - 8], fill=(52, 110, 180))
    d.ellipse([x + 30, y + 18, x + 66, y + 40], fill=(90, 170, 110))
    d.ellipse([x + 72, y + 46, x + 104, y + 64], fill=(90, 170, 110))
    d.ellipse([x + 40, y + 52, x + 58, y + 64], fill=(90, 170, 110))
    d.rounded_rectangle([x + w - 58, y + 8, x + w - 38, y + h - 20],
                        radius=9, fill=(178, 32, 32))
    d.ellipse([x + w - 64, y + h - 30, x + w - 32, y + h - 4],
              fill=(178, 32, 32))
    d.text((x + w - 96, y + 6), "FIRST 2C", font=SANS_B(12), fill=(255, 255, 255))
    d.text((x + w - 96, y + 24), "+2.05°C", font=SANS_B(12), fill=(255, 255, 255))

def scene_band(x, y, w, h, kind):
    """Small feature scene: coloured band + a few shapes + a label."""
    if kind == "boat":
        d.rectangle([x, y, x + w, y + h], fill=(24, 48, 92))
        d.polygon([(x + 60, y + 6), (x + 130, y + 6), (x + 118, y + 22),
                   (x + 72, y + 22)], fill=(220, 220, 210))
        d.rectangle([x + 88, y + 22, x + 102, y + 30], fill=(240, 200, 90))
        d.ellipse([x + 18, y + 10, x + 40, y + 30], outline=(232, 120, 30),
                  width=4)
    elif kind == "clipper":
        d.rectangle([x, y, x + w, y + h], fill=(10, 14, 32))
        for sx, sy in [(20, 6), (52, 22), (150, 8), (172, 26), (120, 4)]:
            d.ellipse([x + sx, y + sy, x + sx + 2, y + sy + 2],
                      fill=(255, 255, 255))
        d.ellipse([x + 78, y + 4, x + 122, y + 30], fill=(206, 164, 110))
        d.line([(x + 68, y + 26), (x + 132, y + 10)], fill=(220, 200, 160),
               width=3)
        # v3: v2 parked this flush against the scene's right edge (looked
        # clipped). Right-align it with a 6px pad inside the scene.
        f_utc = SANS_B(9)
        utc = "20:14 UTC"
        d.text((x + w - 6 - f_utc.getlength(utc), y + 20), utc,
               font=f_utc, fill=(255, 255, 255))
    elif kind == "chess":
        d.rectangle([x, y, x + w, y + h], fill=CREAM_SCENE)
        for r in range(2):
            for c in range(8):
                if (r + c) % 2 == 0:
                    d.rectangle([x + 14 + c * 11, y + 4 + r * 11,
                                 x + 25 + c * 11, y + 15 + r * 11],
                                fill=(60, 60, 60))
        d.ellipse([x + 118, y + 6, x + 138, y + 26], fill=(30, 30, 30))
        d.ellipse([x + 146, y + 6, x + 166, y + 26], fill=(240, 240, 235),
                  outline=(30, 30, 30))
        d.text((x + 118, y + 26), "GAME 8 · 5–3", font=SANS_B(8), fill=INK)
    elif kind == "court":
        d.rectangle([x, y, x + w, y + h], fill=CREAM_SCENE)
        d.rounded_rectangle([x + 16, y + 6, x + 96, y + 16], radius=4,
                            fill=GOLD)
        d.rounded_rectangle([x + 16, y + 18, x + 96, y + 28], radius=4,
                            fill=(190, 140, 40))
        d.text((x + 112, y + 6), "5 YEARS", font=SANS_B(10), fill=INK)
        d.text((x + 112, y + 18), "TOTAL 9", font=SANS_B(10), fill=RED)
    elif kind == "lebanon":
        # v4: redrawn. The v3 scene (three abstract coloured blocks + a
        # green triangle + "UN") was the least readable of the 13 scenes.
        # Now a literal Beirut skyline: sand buildings, a blue-domed
        # mosque with a minaret, the sea along the Corniche, "UN" label.
        d.rectangle([x, y, x + w, y + h], fill=CREAM_SCENE)
        # sea along the bottom (the Corniche)
        d.rectangle([x, y + 24, x + w, y + h], fill=(52, 110, 180))
        # buildings, left to right (sand); windows as dark dots
        d.rectangle([x + 8, y + 12, x + 30, y + 24], fill=(196, 182, 150))
        d.rectangle([x + 34, y + 8, x + 52, y + 24], fill=(180, 164, 132))
        for wx, wy in [(x + 38, y + 12), (x + 44, y + 12),
                       (x + 38, y + 18), (x + 44, y + 18)]:
            d.rectangle([wx, wy, wx + 3, wy + 3], fill=(60, 58, 52))
        # domed mosque: base, then the blue dome cap over it
        d.ellipse([x + 60, y + 5, x + 76, y + 17], fill=(36, 64, 140))
        d.rectangle([x + 56, y + 14, x + 80, y + 24], fill=(196, 182, 150))
        # minaret with a small cap
        d.rectangle([x + 84, y + 3, x + 87, y + 24], fill=(120, 116, 108))
        d.ellipse([x + 82, y + 0, x + 89, y + 5], fill=(120, 116, 108))
        # more buildings to the right
        d.rectangle([x + 92, y + 11, x + 114, y + 24], fill=(180, 164, 132))
        d.rectangle([x + 118, y + 15, x + 138, y + 24], fill=(196, 182, 150))
        d.text((x + 146, y + 10), "UN", font=SANS_B(10), fill=INK)
    elif kind == "nato":
        d.rectangle([x, y, x + w, y + h], fill=CREAM_SCENE)
        for i in range(4):
            fx = x + 18 + i * 38
            d.rectangle([fx, y + 6, fx + 28, y + 26], fill=(36, 74, 140))
            d.ellipse([fx + 10, y + 12, fx + 18, y + 20], fill=(255, 255, 255))
        d.text((x + 168, y + 20), "NATO", font=SANS_B(9), fill=INK)
    elif kind == "elephant":
        d.rectangle([x, y, x + w, y + h], fill=CREAM_SCENE)
        d.ellipse([x + 152, y + 2, x + 178, y + 24], fill=(232, 140, 40))
        d.ellipse([x + 24, y + 12, x + 74, y + 30], fill=(120, 116, 108))
        d.ellipse([x + 66, y + 18, x + 92, y + 30], fill=(120, 116, 108))
        d.text((x + 96, y + 20), "DROUGHT", font=SANS_B(9), fill=INK)
    elif kind == "embassy":
        d.rectangle([x, y, x + w, y + h], fill=CREAM_SCENE)
        d.line([(x + 30, y + 4), (x + 30, y + 30)], fill=INK, width=2)
        d.polygon([(x + 30, y + 4), (x + 62, y + 10), (x + 30, y + 16)],
                  fill=(28, 110, 62))
        d.line([(x + 90, y + 4), (x + 90, y + 30)], fill=INK, width=2)
        d.polygon([(x + 90, y + 4), (x + 122, y + 10), (x + 90, y + 16)],
                  fill=(178, 32, 32))
        d.text((x + 124, y + 8), "OPEN AGAIN", font=SANS_B(8), fill=GREEN)
    elif kind == "elnino":
        d.rectangle([x, y, x + w, y + h], fill=CREAM_SCENE)
        for i, yy in enumerate([8, 16, 24]):
            pts = [(x + 10 + k * 14, y + yy + (4 if (k + i) % 2 else -4))
                   for k in range(9)]
            d.line(pts, fill=(52, 110, 180), width=2)
        d.text((x + 140, y + 10), "EL NIÑO", font=SANS_B(9), fill=INK)
    elif kind == "madrid":
        d.rectangle([x, y, x + w, y + h], fill=CREAM_SCENE)
        d.polygon([(x + 20, y + 6), (x + 70, y + 6), (x + 60, y + 28),
                   (x + 30, y + 28)], fill=(178, 32, 32))
        d.polygon([(x + 80, y + 10), (x + 130, y + 10), (x + 120, y + 28),
                   (x + 90, y + 28)], fill=(214, 158, 46))
        d.text((x + 140, y + 10), "MADRID", font=SANS_B(9), fill=INK)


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
LEAD_Y = 238
LEAD_H = 160
lead_w = (CW - 2 * 10) // 3
for i, (kick, head, body, src, scene, num) in enumerate(LEADS):
    x = M + i * (lead_w + 10)
    d.rectangle([x, LEAD_Y, x + lead_w, LEAD_Y + LEAD_H],
                fill=CARD, outline=(120, 116, 104), width=1)
    scene(x + 1, LEAD_Y + 1, lead_w - 2, 66)
    badge(x + 16, LEAD_Y + 16, num, r=11)
    ty = LEAD_Y + 72
    d.text((x + 8, ty), kick, font=SANS_B(10), fill=RED)
    head_lines = fit_text(f"lead {num} head", head, SERIF_B(14),
                          lead_w - 16, 1)
    ty = text_block(x + 8, ty + 14, head_lines, SERIF_B(14), leading=1)
    body_lines = fit_text(f"lead {num} body", body, SANS(10),
                          lead_w - 16, 3)
    ty = text_block(x + 8, ty + 3, body_lines, SANS(10), leading=2)
    d.text((x + 8, LEAD_Y + 146), src, font=SANS(9), fill=GREY)
    confirmed(x + lead_w - 82, LEAD_Y + 144)

# --------------------------------------------------------------- features
FEATURES = [
    ("NOUADHIBOU · DISASTER", "Migrant boat toll reaches 224 off Mauritania",
     "Capsized off Nouadhibou: 224 dead, 171 survivors of 395 aboard.",
     "BBC", "boat", 4),
    ("SPACE · SCIENCE", "Europa Clipper flies by Earth tonight",
     "Gravity-assist craft flies past Earth at 20:14 UTC tonight.",
     "NASA", "clipper", 5),
    ("GENEVA · CHESS", "Gukesh draws Game 8; Sindarov leads 5–3",
     "Gukesh holds challenger in 41 moves; Sindarov stays two clear.",
     "FIDE", "chess", 6),
    ("SEOUL · COURT", "Kim Keon Hee's five years upheld; total now nine",
     "Court confirms ex-first lady's term for luxury gifts taken.",
     "Reuters", "court", 7),
    ("LEBANON · LAW", "UN: war crimes in Lebanon, both sides",
     "UN: war crimes by Israel and Hezbollah alike.",
     "UN", "lebanon", 8),
    ("BRUSSELS · DEFENCE", "NATO ministers meet; Rubio warns of spread",
     "Ministers weigh troop levels; Kremlin warns Poland on missiles.",
     "Reuters", "nato", 9),
    ("BOTSWANA · WILDLIFE", "41 elephants found dead in Kalahari drought",
     "Carcasses found in the Central Kalahari, dead for lack of water.",
     "AP", "elephant", 10),
    ("ANKARA · DIPLOMACY", "Syria's embassy reopens in Ankara after 14 years",
     "Damascus raises its mission in the Turkish capital once more.",
     "Reuters", "embassy", 11),
    ("LIMA · CLIMATE", "WMO: El Niño's damage will persist into 2027",
     "WMO: super El Niño's effects last well past its peak, into 2027.",
     "WMO", "elnino", 12),
    ("MADRID · POLITICS", "Sánchez steps down as Spain's prime minister",
     "His exit reshapes Europe and thrills Trump and the far right.",
     "WSJ", "madrid", 13),
]
FEAT_Y0 = 404
FEAT_H = 112
FEAT_GAP = 6
feat_w = (CW - 4 * FEAT_GAP) // 5
for idx, (kick, head, body, src, kind, num) in enumerate(FEATURES):
    row, col = divmod(idx, 5)
    x = M + col * (feat_w + FEAT_GAP)
    y = FEAT_Y0 + row * (FEAT_H + FEAT_GAP)
    d.rectangle([x, y, x + feat_w, y + FEAT_H], fill=CARD,
                outline=(120, 116, 104), width=1)
    scene_band(x + 1, y + 1, feat_w - 2, 30, kind)
    badge(x + 14, y + 12, num, r=9)
    ty = y + 35
    d.text((x + 6, ty), kick, font=SANS_B(8), fill=RED)
    head_lines = fit_text(f"feat {num} head", head, SANS_B(11),
                          feat_w - 12, 2)
    ty = text_block(x + 6, ty + 11, head_lines, SANS_B(11), leading=1)
    body_lines = fit_text(f"feat {num} body", body, SANS(10),
                          feat_w - 12, 2)
    ty = text_block(x + 6, ty + 2, body_lines, SANS(10), leading=1)
    d.text((x + 6, y + FEAT_H - 12), src, font=SANS(8), fill=GREY)
    confirmed(x + feat_w - 66, y + FEAT_H - 14, small=True)


# ------------------------------------------------------ map + inset + pins
MAP_Y = 654
MAP_H = 141
MAP_X0, MAP_X1 = M, W - M
LON0, LON1, LAT0, LAT1 = -170.0, 190.0, -55.0, 75.0


def proj(lon, lat):
    return (MAP_X0 + (lon - LON0) / (LON1 - LON0) * (MAP_X1 - MAP_X0),
            MAP_Y + (LAT1 - lat) / (LAT1 - LAT0) * MAP_H)


def px_of(x, y):
    """Project from image pixel coords back to (lon, lat) - used only to
    land-test candidate pins against LAND_PX."""
    lon = LON0 + (x - MAP_X0) / (MAP_X1 - MAP_X0) * (LON1 - LON0)
    lat = LAT1 - (y - MAP_Y) / MAP_H * (LAT1 - LAT0)
    return lon, lat


# v3: the v2 map was a rough world made only of rectangles, and the Brazil
# rectangle filled ocean as land. v3 replaces it with the full coastline
# outline below (a low-detail but complete polygon world), then v3+ only
# adds detail to that outline: Mediterranean, Adriatic, Italian boot,
# Greek islands, Arabian peninsula, Borneo, New Guinea, Ireland,
# Iceland, Caribbean, the Philippines, Fiji, Canary Islands, Sri Lanka.
#
# v4: the same coastline; the map is now 141px tall (was 150px) to make
# room for 11 rows of briefs below it, and the inset box moves up with it.
#
# v7: the coastline left central Iberia unfilled - the loop jumped from
# the north coast (3,43) straight around the continent, so Madrid's true
# point sat in the sea in BOTH maps (the main map silently nudged its pin
# north; the enlarged inset + its new land-check exposed it). The loop now
# traces Iberia's real coast: down the east coast (Barcelona, Valencia),
# along the south coast (Gibraltar), up the west coast (Lisbon, Porto)
# and back east along lat 43 to the north coast. Verified numerically:
# Madrid, Lisbon, Seville, Valencia-inland, Zaragoza and inland Catalonia
# are now on land, the western Mediterranean stays sea, and nothing else
# in the polygon changes (Paris, London, Rome, Atlantic, Biscay all as
# before).
#
# v8: the fresh-eyes coastline audit probed every pin point by point and
# found the Africa loop was SELF-INTERSECTING - two diagonals crossed in
# central Africa, pinching the continent to a narrow waist at the equator
# (land only lon 20..36 at lat 0, vs the real lon 9..42.5; Nairobi's true
# point sat in the "sea" and only survived by the silent 3px nudge).
# The whole stretch from the Gulf of Guinea around the Cape to the Horn
# is re-traced along the real coast, so Africa is a simple loop again and
# Nairobi, Mombasa, Dar es Salaam and Mogadishu are on land at their true
# points. The same audit found Borneo, New Guinea and Madagascar were
# MISSING entirely (empty ocean between the Philippines and Australia in
# the SE Asia crop) - all three are added as their own polygons. The
# "Canary Islands" polygon sat at lat 15-16, a fake island in the
# Atlantic off West Africa (the real Canaries are already land via the
# loose African-coast bulge) - deleted. Cuba's polygon missed central
# Cuba - reshaped. Ireland's blob covered eastern Ireland plus Wales and
# Cornwall while missing western Ireland - reshaped to true Ireland
# (Wales and Cornwall stay land via the Eurasia loop). Korea's east coast
# was a straight lon-127 line, cutting off the peninsula's east (Seoul
# and Busan tested as sea) - the loop now bulges east to lon 129.3.
CONTINENTS = [
    [(-168, 66), (-156, 71), (-140, 70), (-125, 71), (-110, 68),
     (-95, 69), (-84, 66), (-76, 62), (-66, 60), (-60, 52), (-56, 47),
     (-60, 42), (-70, 42), (-75, 35), (-81, 31), (-81, 26), (-84, 30),
     (-89, 29), (-91, 19), (-83, 9), (-80, 8), (-77, 4), (-81, -3),
     (-80, -9), (-77, -16), (-70, -18), (-70, -32), (-72, -40),
     (-74, -52), (-66, -55), (-66, -50), (-62, -41), (-58, -34),
     (-53, -28), (-40, -21), (-35, -8), (-35, -6), (-41, -3), (-44, -2),
     (-50, 0), (-52, 4), (-60, 8), (-62, 11), (-70, 12), (-75, 11),
     (-80, 9), (-82, 13), (-87, 15), (-92, 15), (-95, 16), (-97, 16),
     (-105, 20), (-108, 23), (-110, 23), (-114, 28), (-117, 33),
     (-122, 37), (-124, 40), (-124, 48), (-126, 54), (-132, 57),
     (-150, 60), (-164, 60), (-165, 54), (-158, 56), (-152, 58),
     (-158, 60), (-165, 62), (-168, 66)],
    [(9, 35), (12, 42), (14, 45), (18, 40), (19, 42), (23, 36), (26, 36),
     (22, 39), (19, 41), (18, 45), (15, 44), (12, 44), (10, 44), (8, 44),
     (3, 43), (3, 42.3), (2.2, 41.4), (1.2, 41.1), (-0.3, 39.4),
     (-0.5, 38.3), (-1, 37.6), (-2.5, 36.8), (-4.4, 36.7), (-5.3, 36.1),
     (-8.9, 37.0), (-9.1, 38.7), (-9.1, 41.1), (-9.3, 43.0), (-5, 43),
     (-2, 43), (-1, 43), (-2, 49), (-5, 50), (-3, 53), (1, 54), (5, 53),
     (8, 57), (10, 58), (18, 56), (21, 55), (24, 59), (27, 59),
     (30, 60), (25, 65), (18, 68), (12, 66), (7, 62), (5, 58), (7, 57),
     (3, 55), (7, 54), (10, 57), (18, 54), (19, 54), (23, 54),
     (29, 59), (29, 55), (30, 54), (28, 53), (28, 55), (29, 57),
     (30, 60), (31, 60), (32, 63), (36, 68), (35, 68), (31, 64),
     (32, 61), (31, 60), (28, 60), (29, 62), (30, 64), (33, 68),
     (40, 67), (44, 67), (47, 67), (50, 68), (50, 65), (56, 65),
     (57, 69), (60, 69), (66, 69), (70, 72), (76, 71), (80, 73),
     (86, 72), (93, 72), (100, 73), (106, 72), (112, 73), (118, 73),
     (124, 73), (130, 72), (137, 72), (143, 72), (150, 71), (158, 69),
     (160, 65), (163, 61), (158, 60), (158, 58), (162, 58), (162, 52),
     (158, 51), (156, 50), (150, 59), (142, 53), (141, 50), (138, 46),
     (135, 43), (132, 42), (127, 40), (128, 38.5), (129.3, 36.5),
     (129, 35), (127.5, 34.3), (127, 34), (124, 33), (121, 31),
     (119, 26), (122, 24), (121, 21), (119, 18), (115, 14), (110, 20),
     (105, 9), (103, 8), (100, 6), (98, 10), (99, 16), (97, 16),
     (92, 21), (89, 21), (85, 18), (80, 16), (80, 13), (77, 8),
     (76, 10), (74, 15), (72, 20), (70, 22), (68, 24), (66, 25),
     (64, 25), (62, 25), (60, 25), (58, 24), (56, 26), (56, 29),
     (54, 29), (52, 28), (50, 29), (48, 30), (47, 30), (46, 29),
     (44, 30), (42, 35), (40, 36), (36, 36), (34, 35), (33, 35),
     (32, 34), (31, 32), (30, 31), (30, 28), (28, 31), (26, 33),
     (24, 34), (22, 35), (20, 35), (17, 36), (16, 38), (14, 35),
     (11, 37), (9, 35)],
    [(51, 29), (58, 24), (62, 24), (60, 25), (58, 27), (54, 26),
     (52, 25), (50, 26), (49, 29), (47, 29), (46, 29), (44, 29),
     (44, 30), (43, 30), (41, 30), (40, 30), (38, 30), (37, 32),
     (35, 32), (34, 31), (33, 31), (32, 31), (31, 31), (29, 31),
     (28, 32), (27, 33), (26, 32), (26, 34), (24, 35), (22, 34),
     (20, 33), (18, 34), (17, 35), (16, 36), (14, 35), (12, 35),
     (11, 34), (10, 37), (9, 37), (8, 38), (7, 36), (7, 34), (6, 33),
     (5, 33), (5, 34), (4, 33), (3, 33), (1, 32), (0, 31), (0, 30),
     (-2, 30), (-4, 31), (-5, 31), (-6, 32), (-8, 33), (-10, 34),
     (-11, 35), (-12, 36), (-13, 34), (-15, 33), (-16, 32), (-17, 32),
     (-17, 30), (-18, 29), (-19, 28), (-20, 27), (-22, 27), (-23, 26),
     (-24, 25), (-25, 24), (-25, 23), (-24, 22), (-22, 22), (-21, 21),
     (-19, 20), (-18, 20), (-17, 19), (-16, 18), (-15, 17), (-13, 16),
     (-12, 15), (-11, 14), (-10, 13), (-9, 12), (-8, 11), (-6, 10),
     (-5, 10), (-4, 9), (-3, 8), (-2, 7), (-1, 6), (0, 6), (1, 6),
     (2, 6), (3, 6), (4, 5), (6, 4), (7, 4), (8, 4), (9, 4), (10, 4),
     (11, 4), (12, 3), (13, 2), (15, 2), (16, 1), (18, 0),
     # v8: from the Gulf of Guinea the old loop cut diagonally south-east
     # across central Africa to (42,-26) and then diagonally north-east
     # to the Horn - the two diagonals crossed, pinching Africa to a
     # narrow waist at the equator. Now the loop follows the real coast:
     # down the Congo/Angola/Namibia coast, around the Cape, and up the
     # real east coast (Durban, Maputo, Dar es Salaam, Mombasa, Mogadishu)
     # to the Horn.
     (13, -1), (12, -3), (13, -5), (12, -7), (13, -9), (12, -11),
     (13, -13), (12, -15), (13, -17), (12, -19), (13, -21), (13, -23),
     (14, -25), (14, -27), (15, -29), (16, -31), (17, -33), (18, -34),
     (20, -34), (23, -34), (26, -33), (28, -32), (30, -30), (32, -28),
     (34, -26), (35, -24), (36, -22), (37, -20), (39, -18), (40, -16),
     (40, -14), (40, -12), (40, -10), (39, -8), (39, -6), (40, -4),
     (41, -2), (42, 0), (43, 1), (45, 2), (46, 3), (47, 5), (48, 6),
     (49, 7), (50, 8), (51, 10), (51, 12),
     (51, 13), (52, 14), (52, 16), (51, 18), (51, 20), (52, 22),
     (52, 24), (53, 26), (53, 28), (52, 29), (51, 29)],
    [(113, -22), (113, -35), (118, -35), (124, -33), (129, -32),
     (133, -32), (137, -35), (140, -38), (145, -38), (147, -39),
     (150, -37), (153, -32), (153, -27), (152, -24), (150, -22),
     (146, -19), (142, -15), (142, -11), (141, -9), (137, -12),
     (136, -12), (135, -12), (135, -15), (131, -12), (130, -13),
     (126, -14), (122, -17), (114, -22), (114, -21), (113, -22)],
    [(-43, -5), (-42, -5), (-42, -4), (-44, -3), (-44, -2),
     (-50, 0), (-52, 4), (-51, 4), (-49, -2), (-43, -5)],
    # v8: Ireland reshaped to true Ireland (lon -10.5..-6, lat 51.5..55.3).
    # The old blob covered eastern Ireland plus Wales and Cornwall while
    # missing western Ireland; Wales and Cornwall stay land via the
    # Eurasia loop.
    [(-10.5, 54), (-10.5, 52), (-9, 51.5), (-7, 51.5), (-6, 52),
     (-6, 54.5), (-8, 55.3), (-10.5, 55), (-10.5, 54)],
    [(18, 65), (16, 64), (14, 64), (13, 63), (14, 63), (15, 64),
     (16, 66), (19, 66), (22, 66), (22, 65), (18, 65)],
    [(-15, 66), (-22, 66), (-22, 64), (-20, 63), (-16, 63), (-14, 64),
     (-15, 66)],
    # v8: Cuba reshaped - the old polygon missed central Cuba, so
    # (-79, 21.5) tested as sea. This thin band covers the island's
    # real spine.
    [(-85, 22.5), (-82, 23), (-79, 22.5), (-76, 21.5), (-74, 20.3),
     (-77, 20), (-80, 21), (-83, 21.5), (-85, 22.5)],
    [(120, 18), (122, 16), (124, 12), (126, 8), (124, 6), (121, 8),
     (120, 14), (120, 18)],
    # v8: the "Canary Islands" polygon is DELETED - it sat at lat 15-16,
    # a fake island in the Atlantic off West Africa. The real Canaries
    # (lon -18..-13, lat 27.6..29.4) are already land via the loose
    # African-coast bulge, so nothing is lost.
    [(81, 6), (80, 7), (82, 9), (81, 6)],
    [(178, -18), (178, -17), (177, -16), (176, -17), (178, -18)],
    # v8: Borneo, New Guinea and Madagascar were missing entirely from
    # the polygons - empty ocean between the Philippines and Australia.
    # Borneo (world's 3rd largest island), lon 109-119, lat -4..7.
    [(109, 1), (110, 4), (112, 6), (115, 7), (117, 6), (119, 4),
     (118, 1), (117, -2), (115, -4), (112, -4), (110, -2), (109, 1)],
    # New Guinea (2nd largest), lon 131-150, lat -1..-9.
    [(131, -1), (134, -2), (137, -3), (141, -4), (145, -6), (148, -7),
     (150, -8), (147, -9), (143, -8), (139, -7), (135, -5), (132, -2),
     (131, -1)],
    # Madagascar (4th largest), lon 43-50, lat -12..-25.
    [(44, -16), (47, -15), (50, -16), (50, -20), (48, -23), (45, -25),
     (43, -22), (43, -18), (44, -16)],
]

# map title + legend
my = 642
d.text((M, my), "WHERE IT HAPPENED", font=SANS_B(11), fill=RED)
d.text((M + 220, my + 1), "18 numbered pins on a 141px world map — Beirut & "
       "Ankara share one marker; Geneva & Brussels share one; Europe "
       "close-up in the enlarged inset below", font=SANS(9), fill=GREY)
d.rectangle([MAP_X0, MAP_Y, MAP_X1, MAP_Y + MAP_H], fill=NAVY)
# graticule
for lon in range(-150, 181, 30):
    x, _ = proj(lon, 0)
    d.line([(x, MAP_Y), (x, MAP_Y + MAP_H)], fill=(52, 70, 108), width=1)
for lat in [-40, -20, 0, 20, 40, 60]:
    _, y = proj(0, lat)
    d.line([(MAP_X0, y), (MAP_X1, y)], fill=(52, 70, 108), width=1)
d.rectangle([MAP_X0, MAP_Y, MAP_X1, MAP_Y + MAP_H], outline=(120, 116, 104),
            width=1)

LAND_PX = [[proj(lon, lat) for lon, lat in poly] for poly in CONTINENTS]
for poly in LAND_PX:
    d.polygon(poly, fill=LAND, outline=LAND_LT, width=1)


def on_land(lon, lat):
    """Ray-casting point-in-polygon over the projected polygons, with a
    6px slack so the pin centres sit well on land."""
    x, y = proj(lon, lat)
    s = 6.0
    return any(
        min(p[0] for p in poly) - s <= x <= max(p[0] for p in poly) + s
        and min(p[1] for p in poly) - s <= y <= max(p[1] for p in poly) + s
        and _point_in_poly(x, y, poly)
        for poly in LAND_PX)


def _point_in_poly(x, y, poly):
    inside = False
    n = len(poly)
    for i in range(n):
        x1, y1 = poly[i]
        x2, y2 = poly[(i + 1) % n]
        if (y1 > y) != (y2 > y):
            xinters = (x2 - x1) * (y - y1) / (y2 - y1 + 1e-9) + x1
            if x < xinters:
                inside = not inside
    return inside


def on_land_strict(lon, lat):
    """Strict land test, no slack - used only by the pin audit, so a pin
    sitting exactly on a coastline is reported honestly."""
    x, y = proj(lon, lat)
    return any(_point_in_poly(x, y, poly) for poly in LAND_PX)


# v3: v2's region labels sat on top of pins. Now they sit in empty ocean.
# v7: the zoom check found two still covered - ASIA sat under pin 14
# (Delhi; only "A" and "A" peeked out) and AFRICA's "A" hid behind pin
# 10 (Botswana). ASIA moves to the open Indian Ocean, AFRICA to the
# open South Atlantic; both spots verified clear of every pin badge.
d.text(proj(-45, 55), "EUROPE", font=SANS_B(9), fill=(210, 216, 230))
d.text(proj(-60, 35), "NORTH AMERICA", font=SANS_B(9), fill=(210, 216, 230))
d.text(proj(100, 5), "ASIA", font=SANS_B(9), fill=(210, 216, 230))
d.text(proj(5, -20), "AFRICA", font=SANS_B(9), fill=(210, 216, 230))
d.text(proj(-60, -30), "SOUTH AMERICA", font=SANS_B(9), fill=(210, 216, 230))
d.text(proj(120, -33), "OCEANIA", font=SANS_B(9), fill=(210, 216, 230))

# Europe outline box (main map): lon -11..40, lat 33..60.
x1e, y1e = proj(-11, 60)
x2e, y2e = proj(40, 33)
d.rectangle([x1e, y1e, x2e, y2e], outline=(255, 255, 255), width=1)

# Europe close-up inset, v7 ENLARGED: box (22,668)-(262,795), 240x127px,
# lon -11..40, lat 33..60, scale ~4.70 px/deg (main map: 2.72; v6 inset
# was 206x111 at 4.04). The box is bottom-anchored to the map's bottom
# edge and left-anchored to its left edge: it covers only Pacific ocean
# + the North-American west coast on the main map (already hidden behind
# the v3-v6 inset) - South America's coast starts at x=267, Africa is
# far east, and the nearest main-map pins (Washington 17, Lima 12) sit
# at x=275, 13px clear of the box edge. The 127px of zoomed map fills
# the box exactly (27 deg x 4.70), so there is no sea strip this time.
IN_X0, IN_Y0, IN_W, IN_H = 22, 668, 240, 127
IN_LON0, IN_LON1, IN_LAT0, IN_LAT1 = -11.0, 40.0, 33.0, 60.0
IN_S = min(IN_W / (IN_LON1 - IN_LON0), IN_H / (IN_LAT1 - IN_LAT0))
_inset = Image.new("RGB", (IN_W, IN_H), NAVY)
_id = ImageDraw.Draw(_inset)


def iproj(lon, lat):
    return ((lon - IN_LON0) * IN_S, (IN_LAT1 - lat) * IN_S)


for poly in CONTINENTS:
    _id.polygon([iproj(lon, lat) for lon, lat in poly], fill=LAND,
                outline=LAND_LT, width=1)
for lat in [40, 50]:
    _, yy = iproj(0, lat)
    _id.line([(0, yy), (IN_W, yy)], fill=(52, 70, 108), width=1)
for lon in [0, 10, 20, 30]:
    xx, _ = iproj(lon, 0)
    _id.line([(xx, 0), (xx, IN_H)], fill=(52, 70, 108), width=1)
# v8: the tab used to sit ABOVE the box on the main canvas, covering a
# thin strip of Alaska's north slope. It now lives INSIDE the box, drawn
# on the inset image itself at local (3,112) - bottom-left corner, over
# the Atlantic west of Morocco. The position was chosen by scanning every
# placement for the tab: the full "EUROPE — CLOSE-UP" text (120px) has
# NO zero-land spot inside the inset (best: 290px of Scotland/Norway/
# Sweden tips), so the tab reads "EUROPE ×1.7" (81px) instead - it covers
# 5px of land (a Moroccan coast tip) and no inset marker, and the legend
# drops the now-redundant "(×1.7)".
f_itab = SANS_B(9)
itab = "EUROPE ×1.7"
_itab_w = f_itab.getlength(itab) + 14
_id.rectangle([3, 112, 3 + _itab_w, 123], fill=RED)
_id.text((3 + 7, 112 + 1), itab, font=f_itab, fill=(255, 255, 255))


# PINS (lon, lat) with story numbers:
#   1 Kyiv (lead)      2 Beijing (lead)     3 London (lead)
#   4 Nouadhibou       5 Earth (space)      6 Geneva
#   7 Seoul            8 Beirut             9 Brussels
#  10 Botswana         11 Ankara           12 Lima
#  13 Madrid           14 Delhi            15 Dhaka
#  16 Moscow           17 Washington       18 Brasília
#  20 London again (second London story)   36 Berlin
#  41 Manila (v5)     43 Nairobi (v5)
# 40-story map had 16 pins (v4: Beirut 8 + Ankara 11 back on the main
# map). v5 adds Manila 41 + Nairobi 43 = 18 pins on the main map.
# v5: Beirut and Ankara sit 9.7px apart on their true points, so their
# two r=10 badges overlapped and "8" was unreadable (found in the v5
# zoom check - the v4 "leader line" was zero-length because both pins
# were already at their true points). Same fix as London (3/20) in the
# inset: one combined pill "8 / 11" centred just below their midpoint.
PINS_MAIN = [
    (1, 30.5, 50.5), (2, 116.4, 39.9), (3, -0.13, 51.5),
    (4, -17.0, 20.9), (5, -60.0, -20.0), (6, 6.14, 46.2),
    (7, 127.0, 37.5), (8, 35.5, 33.9), (9, 4.35, 50.85),
    (10, 23.0, -22.0), (11, 32.85, 39.93), (12, -77.0, -12.0),
    (13, -3.7, 40.4), (14, 77.2, 28.6), (15, 90.4, 23.8),
    (16, 37.6, 55.8), (17, -77.0, 38.9), (18, -47.9, -15.8),
    (36, 13.4, 52.5), (41, 120.98, 14.6), (43, 36.82, -1.29),
]
PINS_INSET = [
    (3, -0.13, 51.5), (6, 6.14, 46.2), (9, 4.35, 50.85), (13, -3.7, 40.4),
    (36, 13.4, 52.5), (1, 30.5, 50.5), (16, 37.6, 55.8),
]


def place_pins(pins, min_gap):
    """Place pins by repulsion + land-check; returns dict {num: (x, y)}.
    Each marker is an 8-px-wide numbered pill, so the minimum gap is
    8 (diameter) + 9px of visible sea = 17px (v2 reverted MIN_GAP 19
    because the extra gap made pairs WORSE)."""
    positions = {}
    for num, lon, lat in pins:
        x, y = proj(lon, lat)
        # v8: pins 6/9 (Geneva/Brussels) and 8/11 (Beirut/Ankara) are
        # FIXED at their true points and do not take part in the
        # repulsion at all - their badges are not drawn individually
        # (they share a combined pill, see below), so letting them push
        # other pins only shoves neighbours off land: in v7, Ankara
        # pushed Kyiv north into the sea, and Brussels pushed Geneva
        # south into the Mediterranean and London west. Fixed pins
        # neither move nor push.
        if num in (6, 9, 8, 11):
            positions[num] = (x, y)
        else:
            positions[num] = (x, y)
            if not on_land(lon, lat):
                # nudge toward the nearest land by walking outwards
                for radius in (3, 6, 9, 12, 15):
                    found = None
                    for deg in range(0, 360, 30):
                        cand_lon = lon + radius * math.cos(math.radians(deg)) / 2.72
                        cand_lat = lat + radius * math.sin(math.radians(deg)) / 1.05
                        if on_land(cand_lon, cand_lat):
                            found = proj(cand_lon, cand_lat)
                            break
                    if found:
                        positions[num] = found
                        break
    for _ in range(400):
        moved = False
        nums = list(positions)
        for i, a in enumerate(nums):
            for b in nums[i + 1:]:
                # fixed pins (combined pills) do not repel anyone
                if a in (6, 9, 8, 11) or b in (6, 9, 8, 11):
                    continue
                xa, ya = positions[a]
                xb, yb = positions[b]
                dx, dy = xb - xa, yb - ya
                dist = math.hypot(dx, dy)
                if dist < min_gap and dist > 0.1:
                    push = (min_gap - dist) / 2 + 0.5
                    ux, uy = dx / dist, dy / dist
                    positions[a] = (xa - ux * push, ya - uy * push)
                    positions[b] = (xb + ux * push, yb + uy * push)
                    moved = True
        if not moved:
            break
    return positions


main_pos = place_pins(PINS_MAIN, 17.0)
# check pin gaps on the main map. Pins 6/9 and 8/11 draw no individual
# badge (they share a combined pill each), so any pair involving one of
# them is exempt - the pill clearances are checked separately below.
for i, a in enumerate(list(main_pos)):
    for b in list(main_pos)[i + 1:]:
        if a in (6, 9, 8, 11) or b in (6, 9, 8, 11):
            continue
        dist = math.hypot(main_pos[a][0] - main_pos[b][0],
                          main_pos[a][1] - main_pos[b][1])
        if dist < 15:
            WARNINGS.append(f"pin pair {a}-{b}: {dist:.1f}px < 15px")
# v8 PIN AUDIT: every main pin checked at its FINAL position (after the
# nudge and the repulsion, which can push a pin off land again). The
# strict test has no slack, so a pin on a coastline is reported honestly.
# Beirut (8) is the known exception: its true point sits on the Levant
# coast, which is why the pair shares one combined pill instead of two
# badges - it is audited at its true point below, not at the pill.
print("PIN AUDIT (main map, final positions):")
for num, (x, y) in sorted(main_pos.items()):
    lon, lat = px_of(x, y)
    ok = on_land_strict(lon, lat)
    tag = "LAND" if ok else "SEA "
    print(f"  pin {num:>2}: ({lon:7.2f},{lat:6.2f}) {tag}")
    if not ok and num not in (8, 11):
        WARNINGS.append(f"pin {num} off land at final position "
                        f"({lon:.2f},{lat:.2f})")
# draw main pins (6/9 and 8/11 share a combined pill each, below)
for num, (x, y) in main_pos.items():
    if num in (6, 9, 8, 11):
        continue  # combined "6 / 9" and "8 / 11" pills below
    badge(int(x), int(y), num)
# Geneva/Brussels combined pill: the two true points are only ~7px apart
# on the main map, and the repulsion used to shove Geneva south into the
# Mediterranean and Brussels north into the North Sea (found by the v8
# audit - v7 never checked final positions). Same fix as Beirut/Ankara:
# one pill for the pair. It sits 18px below the pair's midpoint and 6px
# east of it (the +6 clears Madrid's badge, whose right edge the pill's
# west edge would otherwise touch by 0.9px - caught by the clearance
# check below), in the Mediterranean just south of France, clearing
# London (4.2px) and Berlin (4.3px); the inset still shows markers 6 and
# 9 separately (at inset scale they are 23.5px apart, so they fit).
_bx69 = (main_pos[6][0] + main_pos[9][0]) / 2 + 6
_by69 = (main_pos[6][1] + main_pos[9][1]) / 2 + 18
_f69 = SANS_B(9)
_lab69 = "6 / 9"
_tw69 = _f69.getlength(_lab69)
_pw69 = _tw69 + 10
d.rounded_rectangle([_bx69 - _pw69 / 2, _by69 - 8, _bx69 + _pw69 / 2, _by69 + 8],
                    radius=8, fill=RED, outline=PAPER, width=2)
d.text((_bx69 - _tw69 / 2, _by69 - _f69.size / 2 - 1), _lab69,
       font=_f69, fill=(255, 255, 255))
# Beirut/Ankara combined pill: centred 8px below the midpoint of the
# two true points, so it covers neither badge and clears Kyiv (4.7px),
# Moscow (10.5px) and Nairobi (15.4px).
_bx = (main_pos[8][0] + main_pos[11][0]) / 2
_by = (main_pos[8][1] + main_pos[11][1]) / 2 + 8
_f811 = SANS_B(9)
_lab811 = "8 / 11"
_tw811 = _f811.getlength(_lab811)
_pw811 = _tw811 + 10
d.rounded_rectangle([_bx - _pw811 / 2, _by - 8, _bx + _pw811 / 2, _by + 8],
                    radius=8, fill=RED, outline=PAPER, width=2)
d.text((_bx - _tw811 / 2, _by - _f811.size / 2 - 1), _lab811,
       font=_f811, fill=(255, 255, 255))
# v8: pill clearances. The combined pills are the only badges for their
# pairs, so check each pill rect against every drawn badge circle (gap
# = distance from badge centre to the rect, minus the badge radius).
# Both pills must clear every other badge by >= 2px.
for _label, _cx, _cy, _hw in (("6 / 9", _bx69, _by69, _pw69 / 2),
                              ("8 / 11", _bx, _by, _pw811 / 2)):
    for _num, (_px, _py) in main_pos.items():
        if _num in (6, 9, 8, 11):
            continue
        _dx = max(abs(_px - _cx) - _hw, 0)
        _dy = max(abs(_py - _cy) - 8, 0)
        _gap = math.hypot(_dx, _dy) - 10
        if _gap < 2:
            WARNINGS.append(f"pill {_label} clears pin {_num} by "
                            f"{_gap:.1f}px < 2px")
# v3: inset markers were 7 circles + 7 numbers; now they are pills with
# the number inside, so they read at a glance. Inset keeps 7 markers.
# v7: the low-detail coastline used to leave central Iberia unfilled,
# so Madrid's true point sat in the sea (the enlarged inset + its new
# land-check exposed this - v6 never checked). The coastline loop now
# traces Iberia's real coast, so Madrid is on land at its true point;
# the nudge below stays as a safety net, the same rule the main map
# already applies to off-land pins (place_pins).
IN_LAND_PX = [[iproj(lon, lat) for lon, lat in poly] for poly in CONTINENTS]


def _in_on_land(ix, iy):
    return any(_point_in_poly(ix, iy, poly) for poly in IN_LAND_PX)


inset_pos = {}
for num, lon, lat in PINS_INSET:
    ix, iy = iproj(lon, lat)
    if not _in_on_land(ix, iy):
        for radius in (3, 6, 9, 12, 15, 20, 25, 30):
            found = None
            for deg in range(0, 360, 15):
                cx = ix + radius * math.cos(math.radians(deg))
                cy = iy + radius * math.sin(math.radians(deg))
                if _in_on_land(cx, cy):
                    found = (cx, cy)
                    break
            if found:
                print(f"inset marker {num} nudged {radius}px to land")
                ix, iy = found
                break
    inset_pos[num] = (ix, iy)
# inset marker pill for London: v3 combines the two London stories (3 and
# 20, 0.9 degrees apart - no readable zoom separates them) into one
# marker reading "3 / 20".
for _ in range(200):
    moved = False
    nums = list(inset_pos)
    for i, a in enumerate(nums):
        for b in nums[i + 1:]:
            xa, ya = inset_pos[a]
            xb, yb = inset_pos[b]
            dx, dy = xb - xa, yb - ya
            dist = math.hypot(dx, dy)
            # v7: London's pill is ~37px wide (half-width 18px), so pairs
            # involving it need 28px (18 + badge r7 + 3px gap); other
            # pairs need 22px (badge r7 + 8px of visible sea).
            need = 28.0 if a == 3 or b == 3 else 22.0
            if dist < need and dist > 0.1:
                push = (need - dist) / 2 + 0.5
                ux, uy = dx / dist, dy / dist
                inset_pos[a] = (xa - ux * push, ya - uy * push)
                inset_pos[b] = (xb + ux * push, yb + uy * push)
                moved = True
    if not moved:
        break
# v7: verify the enlarged inset's markers sit on land (inset coords),
# stay separated, and that no main-map pin falls inside the inset box
# or within a badge radius of its edge.
print("PIN AUDIT (inset, final positions):")
for num, (ix, iy) in sorted(inset_pos.items()):
    ok = _in_on_land(ix, iy)
    print(f"  marker {num:>2}: ({ix:6.1f},{iy:6.1f}) "
          f"{'LAND' if ok else 'SEA '}")
    if not ok:
        WARNINGS.append(f"inset marker {num} off land at ({ix:.1f},{iy:.1f})")
for i, a in enumerate(list(inset_pos)):
    for b in list(inset_pos)[i + 1:]:
        dist = math.hypot(inset_pos[a][0] - inset_pos[b][0],
                          inset_pos[a][1] - inset_pos[b][1])
        need = 28.0 if a == 3 or b == 3 else 22.0
        if dist < need - 0.5:
            WARNINGS.append(f"inset pair {a}-{b}: {dist:.1f}px < {need:.0f}px")
for num, (x, y) in main_pos.items():
    if (IN_X0 - 12 <= x <= IN_X0 + IN_W + 12
            and IN_Y0 - 12 <= y <= IN_Y0 + IN_H + 12):
        WARNINGS.append(f"main pin {num} within 12px of inset box "
                        f"at ({x:.0f},{y:.0f})")
_id.rectangle([0, 0, IN_W - 1, IN_H - 1], outline=(255, 255, 255), width=1)
# London's "3 / 20" pill is drawn on the inset image itself (local
# coords). The other six markers are drawn on the main canvas at ABSOLUTE
# page coords AFTER the paste below (v4's approach): drawing them on d at
# local coords put stray red circles in the masthead, and drawing them on
# _id would need a second draw object. The paste must come first.
for num, (ix, iy) in inset_pos.items():
    if num == 3:
        f = SANS_B(10)
        lab = "3 / 20"
        tw = f.getlength(lab)
        w = tw + 10
        _id.rounded_rectangle([ix - w / 2, iy - 8, ix + w / 2, iy + 8],
                              radius=8, fill=RED, outline=PAPER, width=1)
        _id.text((ix - tw / 2, iy - f.size / 2 - 1), lab, font=f,
                 fill=(255, 255, 255))
img.paste(_inset, (IN_X0, IN_Y0))
for num, (ix, iy) in inset_pos.items():
    if num == 3:
        continue
    badge_in(IN_X0 + int(ix), IN_Y0 + int(iy), num)


# ---------------------------------------------------------- briefs (31)
BRIEFS = [
    (14, "DELHI — ", "India passes delimitation bill, freezes seats."),
    (15, "DHAKA — ", "Hasina convicted of crimes against humanity."),
    (16, "MOSCOW — ", "Russia says it downed 918 drones overnight."),
    (17, "WASHINGTON — ", "US envoy says Ukraine has 90% of a deal."),
    (18, "BRASÍLIA — ", "Lula and Mercosur reject Trump's farm terms."),
    (19, "BRASÍLIA — ", "Brazil cuts US tariffs on some farm goods."),
    (20, "LONDON — ", "UK warns Russia after drone near RAF jets."),
    (21, "OTTAWA — ", "Canada's jobless rate falls to 6.5% in November."),
    (22, "KABUL — ", "Afghanistan orders telecoms to block images."),
    (23, "BEIJING — ", "Xi welcomes Serbia's Vucic with full honours."),
    (24, "ISLAMABAD — ", "Pakistan to take 1,000 children from Gaza."),
    (25, "DHAKA — ", "Bangladesh orders ex-PM Hasina's trial."),
    (26, "JAKARTA — ", "Monsoon floods kill 12 in East Java."),
    (27, "TOKYO — ", "Japan's ruling coalition backs Takaichi."),
    (28, "MEXICO CITY — ", "Mexico jails 11 over cartel-linked blast."),
    (29, "MONTEVIDEO — ", "Uruguay takes Mercosur presidency."),
    (30, "MADRID — ", "Spain bans AI-generated faces in ads."),
    (31, "LISBON — ", "Portugal's president signs budget."),
    (32, "CAIRO — ", "Egypt opens new Grand Museum wing."),
    (33, "TUNIS — ", "Tunisia jails 40 over migrant boat."),
    (34, "WELLINGTON — ", "New Zealand raises interest rates."),
    (35, "TOKYO — ", "Japan's inflation eases to 2.1%."),
    (36, "BERLIN — ", "Germany's economy grew 0.2% in Q3."),
    (37, "PARIS — ", "France's budget deficit narrows."),
    (38, "ROME — ", "Italy's PM wins confidence vote."),
    (39, "ATHENS — ", "Greece's tourism revenue hits record."),
    (40, "RIYADH — ", "Saudi Arabia hosts G20 finance talks."),
    (41, "MANILA — ", "US, Philippines unveil $124m Luzon corridor deal."),
    (42, "KATHMANDU — ", "Nepal declares 3,915 flood missing dead."),
    (43, "NAIROBI — ", "Kenya begins first commercial oil output."),
    (44, "BERLIN — ", "Germany summons Russia envoy over Kyiv embassy."),
]
by = MAP_Y + MAP_H + 6
d.text((M, by), "ALSO ON THURSDAY", font=SANS_B(11), fill=RED)
d.text((M + 156, by + 1), "31 MORE STORIES", font=SANS_B(10), fill=INK)
d.text((W - M - SANS(9).getlength("all from 3 December 2026"), by + 1),
       "all from 3 December 2026", font=SANS(9), fill=GREY)
hline(by + 16)
col_w = (CW - 2 * 16) // 3
cols = [BRIEFS[i::3] for i in range(3)]
for ci, col in enumerate(cols):
    x = M + ci * (col_w + 16)
    for ri, (num, head, body) in enumerate(col):
        yy = by + 20 + ri * 10
        d.text((x, yy), head, font=SANS_B(9), fill=INK)
        d.text((x + SANS_B(9).getlength(head), yy), body, font=SANS(9),
               fill=INK)
        # warn if the brief overruns its column
        tw = SANS_B(9).getlength(head) + SANS(9).getlength(body)
        if tw > col_w - 2:
            WARNINGS.append(f"brief {num}: {tw:.0f}px > col {col_w}px")

# ------------------------------------------------------------- date check
dy = by + 20 + 11 * 10 + 6
d.rectangle([M, dy, W - M, dy + 38], fill=(232, 226, 208),
            outline=(120, 116, 104), width=1)
d.text((M + 10, dy + 4), "DATE CHECK", font=SANS_B(10), fill=RED)
d.text((M + 10, dy + 17), "NOT from today: the 2024 US election (5 Nov), "
       "the 2025 G20 in Johannesburg (22 Nov), the Paris Olympics (2024).",
       font=SANS(9), fill=INK)
d.text((M + 10, dy + 28), "All 44 stories above happened, or were first "
       "reported, on Thursday 3 December 2026.",
       font=SANS(9), fill=INK)

# ------------------------------------------------------------------- foot
fy = dy + 38 + 4
hline(fy)
d.text((M, fy + 6), "THE WORLD IN ONE DAY · Thursday 3 December 2026 · "
       "44 STORIES · 12 REGIONS · 13 ILLUSTRATED SCENES · 8 MOMENTS IN UTC",
       font=SANS_B(9), fill=INK)
d.text((M, fy + 19), "Sources: Reuters, AP, Copernicus, WMO, KCNA, BBC, "
       "UN News, FIDE, NASA, PortCalls Asia, The Star. All art drawn by "
       "hand — no photographs.",
       font=SANS(9), fill=GREY)
f_foot = SANS(9)
foot3 = "Printed in one page. No story was invented."
d.text((W - M - f_foot.getlength(foot3), fy + 30), foot3, font=f_foot,
       fill=GREY)
print(f"footer ends at y={fy + 30 + 9}")
print(f"map: MAP_Y={MAP_Y} MAP_H={MAP_H} inset=({IN_X0},{IN_Y0})-{IN_W}x{IN_H} scale={IN_S:.2f}")

if WARNINGS:
    print("WARNINGS:")
    for w in WARNINGS:
        print(" -", w)
else:
    print("no warnings")

img.save(OUT, "PNG")
print(f"saved {OUT} ({os.path.getsize(OUT)} bytes)")

