#!/usr/bin/env python3
"""Draw the card-catalog news image for make.fun news-image-20261203.

Concept: a library card-catalog cabinet. A brass header plate names the day,
five wooden drawers sit below it, one wide lead card files the biggest story,
and a grid of 35 index cards files the rest of the day's world news.
Every story is dated 3 DEC 2026 and comes from the verified news list
(Reuters-confirmed items, plus the 3 Dec AP update on the California floods).

Output: entry.png, exactly 1024x1024, well under 1 MiB.
Pure PIL, deterministic (fixed seed, no timestamps in the image).
"""

import math
import random

from PIL import Image, ImageDraw, ImageFont

W, H = 1024, 1024
FONT_DIR = "/usr/share/fonts/truetype/dejavu/"
DATE = "3 DEC 2026"

# ---------------------------------------------------------------- palette
WOOD_DARK = (84, 54, 28)
WOOD = (107, 68, 35)
WOOD_LIGHT = (139, 94, 52)
WOOD_LINE = (70, 44, 22)
CREAM = (253, 246, 227)
CREAM_ALT = (250, 240, 214)
CARD_BORDER = (185, 155, 94)
INK = (32, 24, 15)
INK_SOFT = (90, 74, 56)
RED = (139, 26, 26)
RED_SOFT = (165, 42, 42)
BRASS_TOP = (217, 180, 91)
BRASS_MID = (201, 162, 39)
BRASS_BOT = (156, 122, 30)
BRASS_DARK = (92, 67, 10)
GOLD = (212, 175, 55)
GOLD_DARK = (150, 118, 28)

random.seed(42)


def font(name, size):
    return ImageFont.truetype(FONT_DIR + name, size)


F_SERIF_B = lambda s: font("DejaVuSerif-Bold.ttf", s)
F_SERIF = lambda s: font("DejaVuSerif.ttf", s)
F_SANS_B = lambda s: font("DejaVuSans-Bold.ttf", s)
F_SANS = lambda s: font("DejaVuSans.ttf", s)


def wrap(draw, text, fnt, max_w):
    """Greedy word wrap; returns list of lines that fit max_w."""
    words = text.split()
    lines, cur = [], ""
    for word in words:
        trial = (cur + " " + word).strip()
        if draw.textlength(trial, font=fnt) <= max_w:
            cur = trial
        else:
            if cur:
                lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    return lines


def fit_lines(draw, text, fnt, max_w, max_lines):
    """Wrap text; if it overflows max_lines, shrink words from the end."""
    lines = wrap(draw, text, fnt, max_w)
    if len(lines) <= max_lines:
        return lines
    # drop trailing words until it fits, then add an ellipsis
    words = text.split()
    while words:
        words.pop()
        trial = " ".join(words) + " …"
        lines = wrap(draw, trial, fnt, max_w)
        if len(lines) <= max_lines:
            return lines
    return wrap(draw, text, fnt, max_w)[:max_lines]


# ---------------------------------------------------------------- stories
# (call number, headline, summary) -- every item verified as 3 Dec 2026.
LEAD = (
    "WORLD-01",
    "Warren Buffett dies aged 96",
    "Obama and Clinton lead tributes to the Berkshire Hathaway founder.",
)

CARDS = [
    ("WORLD-02", "S. Korea jails ex-first lady",
     "Kim Keon Hee gets 5 years over luxury gifts for favours."),
    ("WORLD-03", "Kim meets Xi in Beijing",
     "N. Korea leader pledges closer ties on a state visit."),
    ("WORLD-04", "Rubio warns war may spread",
     "NATO allies split over the US Ukraine initiative."),
    ("WORLD-05", "Russian strikes kill 25",
     "German embassy in Kyiv damaged; bus hit in Kharkiv."),
    ("WORLD-06", "Senate votes to release files",
     "Judge approves a $35m Epstein estate settlement."),
    ("WORLD-07", "China tested space weapon",
     "Pentagon confirms anti-satellite test in low orbit."),
    ("WORLD-08", "Oil rises as tankers burn",
     "Brent $95.53 after a mine strike in the Strait of Hormuz."),
    ("WORLD-09", "Huang back on Capitol Hill",
     "Dutch PM calls US chip curbs on China “very unwise”."),
    ("WORLD-10", "OpenAI models head to Grok",
     "Deal brings OpenAI models to Grok Build, ex-Cursor."),
    ("WORLD-11", "Tesla scraps AI4.5 chip",
     "Memory-bandwidth issues kill the new chip."),
    ("WORLD-12", "UK electric sales hit record",
     "Battery cars take 34.3% share in November; Tesla top."),
    ("WORLD-13", "Japan services slow to low",
     "Asia shares rise a 6th day; Fed hike seen 91.3% likely."),
    ("WORLD-14", "Trump pardons Joe Louis",
     "“Full and complete” pardon for the boxer over tax offences."),
    ("WORLD-15", "Trump clears Syria military aid",
     "US can now send military assistance to Damascus."),
    ("WORLD-16", "Blast rocks Riyadh",
     "Coalition says it downed Houthi drones."),
    ("WORLD-17", "UAE quits Sudan Quad",
     "Emirates withdraws from the mediation group."),
    ("WORLD-18", "Migrant boat capsizes",
     "At least 224 feared dead off Mauritania; 300 aboard."),
    ("WORLD-19", "Israel razes settler outposts",
     "Six outposts demolished; first Arrow 4 test succeeds."),
    ("WORLD-20", "Top court split on rifle bans",
     "US Supreme Court divided over assault-style rifles."),
    ("WORLD-21", "122 bodies in funeral probe",
     "S. Africa police investigate Cape Town funeral fraud."),
    ("WORLD-22", "Chile frees French athletes",
     "Pair held after posing at an off-limits geoglyph go free."),
    ("WORLD-23", "Trump defends John Wayne",
     "Condemns renaming a California airport."),
    ("WORLD-24", "Germany plans €6.7bn space defence",
     "$7.3bn package to shield satellites and orbit assets."),
    ("WORLD-25", "Nobel Peace chief ousted",
     "Nobel body chief denied a new term."),
    ("WORLD-26", "Hezbollah protests, 2nd night",
     "Cabinet sends explosives case to top court."),
    ("WORLD-27", "Mexico lawmakers camp in",
     "Protests planned as MPs occupy the electoral authority."),
    ("WORLD-28", "OPEC+ ends without targets",
     "No 2027 goals set as Iraq weighs freezing membership."),
    ("WORLD-29", "Senegal’s Faye threatens vote",
     "May dissolve parliament over budget deadlock."),
    ("WORLD-30", "Thaksin acquittal upheld",
     "Thai court clears the ex-PM of a royal-defamation charge."),
    ("WORLD-31", "US weighs new Arctic plan",
     "Washington pushes allies to raise security spending."),
    ("WORLD-32", "DayOne cuts MegaSpeed ties",
     "Data-centre firm acts after US chip curbs."),
    ("WORLD-33", "Wegovy backed for liver disease",
     "UK watchdog recommends Novo drug for fatty liver."),
    ("WORLD-34", "Democrats set early agenda",
     "Stock-trade ban, dreamers, food stamps top the list."),
    ("WORLD-35", "Albania denies ship strikes",
     "Russia summons Albanian and Libyan ambassadors."),
    ("WORLD-36", "California counts flood cost",
     "At least three dead; Long Beach breaks its rain record."),
]

DRAWERS = ["WORLD", "POLITICS", "MARKETS", "TECH", "CULTURE"]


# ---------------------------------------------------------------- helpers
def rounded(draw, box, radius, fill=None, outline=None, width=1):
    draw.rounded_rectangle(box, radius=radius, fill=fill, outline=outline,
                           width=width)


def vgrad(size, top, mid, bot):
    """Vertical three-stop gradient, returns an RGB image."""
    w, h = size
    img = Image.new("RGB", size)
    px = img.load()
    for y in range(h):
        t = y / max(1, h - 1)
        if t < 0.5:
            a, b, u = top, mid, t / 0.5
        else:
            a, b, u = mid, bot, (t - 0.5) / 0.5
        c = tuple(int(a[i] + (b[i] - a[i]) * u) for i in range(3))
        for x in range(w):
            px[x, y] = c
    return img


def paste_rotated(base, card_img, cx, cy, angle):
    """Paste card_img (RGBA) rotated by angle degrees around its centre."""
    rot = card_img.rotate(angle, resample=Image.BICUBIC, expand=False)
    base.paste(rot, (int(cx - rot.width / 2), int(cy - rot.height / 2)), rot)


# ---------------------------------------------------------------- background
img = Image.new("RGB", (W, H), WOOD_DARK)
d = ImageDraw.Draw(img)

# wooden desk: planks with seams and a little grain
for x in range(0, W, 128):
    d.rectangle([x, 0, x + 127, H], fill=WOOD)
    d.line([(x, 0), (x, H)], fill=WOOD_LINE, width=2)
    d.line([(x + 2, 0), (x + 2, H)], fill=(122, 82, 46), width=1)
for _ in range(260):
    x = random.randint(0, W - 1)
    y = random.randint(0, H - 1)
    ln = random.randint(12, 60)
    shade = random.choice([(96, 60, 30), (118, 78, 42)])
    d.line([(x, y), (x, y + ln)], fill=shade, width=1)

# soft vignette: darken the four edges
vig = Image.new("L", (W, H), 0)
vd = ImageDraw.Draw(vig)
vd.rectangle([0, 0, W, 26], fill=70)
vd.rectangle([0, H - 26, W, H], fill=70)
vd.rectangle([0, 0, 26, H], fill=55)
vd.rectangle([W - 26, 0, W, H], fill=55)
dark = Image.new("RGB", (W, H), (20, 10, 4))
img.paste(Image.composite(dark, img, vig), (0, 0))
d = ImageDraw.Draw(img)

# ---------------------------------------------------------------- header plate
PX0, PX1 = 28, 996
plate = vgrad((PX1 - PX0, 78), BRASS_TOP, BRASS_MID, BRASS_BOT)
img.paste(plate, (PX0, 24))
d = ImageDraw.Draw(img)
d.rectangle([PX0, 24, PX1, 102], outline=BRASS_DARK, width=3)
d.line([(PX0 + 3, 26), (PX1 - 3, 26)], fill=(232, 200, 120), width=2)
# rivets
for rx in (PX0 + 14, PX1 - 14):
    d.ellipse([rx - 5, 57, rx + 5, 67], fill=GOLD_DARK, outline=(60, 44, 8))
    d.ellipse([rx - 2, 60, rx + 2, 64], fill=(232, 200, 120))
title = "CARD CATALOG"
tf = F_SERIF_B(38)
tw = d.textlength(title, font=tf)
d.text(((W - tw) / 2, 30), title, font=tf, fill=(58, 42, 8))
sub = "THE WORLD  ·  THURSDAY 3 DECEMBER 2026"
sf = F_SANS_B(15)
sw = d.textlength(sub, font=sf)
d.text(((W - sw) / 2, 76), sub, font=sf, fill=(74, 54, 8))

# ---------------------------------------------------------------- drawers
DY0, DY1 = 114, 198
dw = 187
gap = 8
for i, label in enumerate(DRAWERS):
    x0 = PX0 + i * (dw + gap)
    x1 = x0 + dw
    # drawer front
    d.rectangle([x0, DY0, x1, DY1], fill=WOOD_LIGHT, outline=WOOD_LINE,
                width=2)
    d.rectangle([x0 + 4, DY0 + 4, x1 - 4, DY1 - 4], outline=(164, 116, 66),
                width=1)
    d.line([(x0 + 2, DY0 + 2), (x1 - 2, DY0 + 2)], fill=(172, 124, 74),
           width=2)
    # label holder
    lx0 = x0 + (dw - 104) // 2
    d.rectangle([lx0, DY0 + 10, lx0 + 104, DY0 + 32], fill=CREAM,
                outline=(120, 92, 52), width=1)
    lf = F_SANS_B(13)
    lw = d.textlength(label, font=lf)
    d.text((lx0 + (104 - lw) / 2, DY0 + 13), label, font=lf, fill=(58, 40, 18))
    # brass pull
    px0 = x0 + (dw - 66) // 2
    d.rounded_rectangle([px0, DY0 + 46, px0 + 66, DY0 + 68], radius=9,
                        fill=GOLD, outline=GOLD_DARK, width=2)
    d.rounded_rectangle([px0 + 5, DY0 + 49, px0 + 61, DY0 + 57], radius=4,
                        fill=(232, 200, 120))
    d.ellipse([px0 + 30, DY0 + 56, px0 + 36, DY0 + 62], fill=GOLD_DARK)

# ---------------------------------------------------------------- lead card
LX0, LX1, LY0, LY1 = PX0, PX1, 210, 330
# drop shadow
d.rectangle([LX0 + 4, LY0 + 5, LX1 + 4, LY1 + 5], fill=(30, 18, 8))
d.rectangle([LX0, LY0, LX1, LY1], fill=CREAM, outline=CARD_BORDER, width=2)
d.line([(LX0, LY0 + 34), (LX1, LY0 + 34)], fill=(216, 196, 154), width=1)
# lead tag
tag = "★  LEAD STORY"
tgf = F_SANS_B(13)
d.text((LX0 + 16, LY0 + 10), tag, font=tgf, fill=RED)
call = LEAD[0]
cf = F_SANS_B(12)
cw = d.textlength(call, font=cf)
d.text((LX1 - 16 - cw, LY0 + 11), call, font=cf, fill=RED_SOFT)
# headline
hf = F_SERIF_B(33)
d.text((LX0 + 16, LY0 + 42), LEAD[1], font=hf, fill=INK)
# summary
sf2 = F_SANS(16)
d.text((LX0 + 16, LY0 + 88), LEAD[2], font=sf2, fill=INK_SOFT)
# red date stamp, rotated, at the right
stamp = Image.new("RGBA", (220, 64), (0, 0, 0, 0))
sd = ImageDraw.Draw(stamp)
stf = F_SANS_B(24)
sd.rectangle([4, 6, 214, 58], outline=RED, width=3)
sd.text((14, 18), DATE, font=stf, fill=RED)
stamp = stamp.rotate(-7, resample=Image.BICUBIC, expand=True)
img.paste(stamp, (LX1 - 250, LY0 + 52), stamp)
d = ImageDraw.Draw(img)

# ---------------------------------------------------------------- index cards
GX0, GY0 = PX0, 342
COLS, ROWS = 5, 7
CW, CH = 187, 88
GX, GY = 8, 6
warnings = []
for idx, (call_no, head, summ) in enumerate(CARDS):
    r, c = divmod(idx, COLS)
    x0 = GX0 + c * (CW + GX)
    y0 = GY0 + r * (CH + GY)
    # card canvas with a margin for rotation + shadow
    pad = 6
    card = Image.new("RGBA", (CW + 2 * pad, CH + 2 * pad), (0, 0, 0, 0))
    cd = ImageDraw.Draw(card)
    cd.rectangle([pad + 2, pad + 3, pad + CW + 2, pad + CH + 3],
                 fill=(30, 18, 8, 110))
    fill = CREAM if idx % 2 == 0 else CREAM_ALT
    cd.rectangle([pad, pad, pad + CW, pad + CH], fill=fill,
                 outline=CARD_BORDER, width=1)
    # top line: call number left, date stamp right
    cf2 = F_SANS_B(11)
    cd.text((pad + 8, pad + 7), call_no, font=cf2, fill=RED)
    df = F_SANS_B(9)
    dw_ = cd.textlength(DATE, font=df)
    cd.text((pad + CW - 8 - dw_, pad + 8), DATE, font=df, fill=RED_SOFT)
    cd.line([(pad + 8, pad + 24), (pad + CW - 8, pad + 24)],
            fill=(216, 196, 154), width=1)
    # headline, up to 2 lines
    hlines = fit_lines(cd, head, F_SANS_B(12), CW - 16, 2)
    if len(wrap(cd, head, F_SANS_B(12), CW - 16)) > 2:
        warnings.append(f"{call_no}: headline truncated")
    y = pad + 29
    for ln in hlines:
        cd.text((pad + 8, y), ln, font=F_SANS_B(12), fill=INK)
        y += 15
    # summary, up to 2 lines
    slines = fit_lines(cd, summ, F_SANS(11), CW - 16, 2)
    if len(wrap(cd, summ, F_SANS(11), CW - 16)) > 2:
        warnings.append(f"{call_no}: summary truncated")
    for ln in slines:
        cd.text((pad + 8, y), ln, font=F_SANS(11), fill=INK_SOFT)
        y += 13
    angle = (-1.0, 0.8, -0.6, 1.0, 0.0)[idx % 5] if idx % 2 == 0 else \
        (0.7, -0.9, 0.5, -0.7, 0.9)[idx % 5]
    paste_rotated(img, card, x0 + CW / 2, y0 + CH / 2, angle)

# ---------------------------------------------------------------- footer
d = ImageDraw.Draw(img)
foot = "CARD CATALOG  ·  36 STORIES FILED  ·  THURSDAY 3 DECEMBER 2026"
ff = F_SANS_B(12)
fw = d.textlength(foot, font=ff)
d.text(((W - fw) / 2, 1002), foot, font=ff, fill=(216, 196, 154))

img.save("entry.png", format="PNG", optimize=True)
print("saved entry.png", img.size)
print("stories:", 1 + len(CARDS))
if warnings:
    print("WARNINGS:")
    for wline in warnings:
        print(" ", wline)
else:
    print("no truncation warnings")
