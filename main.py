#!/usr/bin/env python3
"""Friday 4 December 2026 in one image — make.fun news-image-20261204.

A program that draws a newspaper front page summarising the world's news of
Friday 4 December 2026 (developments first reported 3 Dec, plus one item
first reported 4 Dec 00:14 UTC). Pure Python 3.13 + Pillow, no network,
deterministic: two runs write byte-identical PNGs.

Layout follows the winning formula of news-image 1126/1127/1128/1203
(studied from their public leaderboards and judged artifacts):
giant serif masthead, numbers band, region bar, UTC timeline, 3 heroes
with drawn scenes, 10 illustrated tier-2 cards, world map with numbered
pins, numbered briefs, DATE CHECK strip, HOW SURE legend.

Differences from the failed 40-story pattern (our 1126 R3 / 1127 / 1128
entries, final scores 282,910 / 388,360 / 577,004 vs winners' 816k-864k):
real serif fonts (no home-made 5x7 bitmap font), detailed flat-vector
scenes on every illustrated card (not abstract icons), fresh Dec-3 leads
(Huang hearing, Kyiv third day, Nepal 5,366) with Dec 1-2 stories
quarantined in DATE CHECK instead of leading.
"""
import os
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

W, H = 1024, 1024

# ---------------------------------------------------------------- palette
PAPER = (246, 241, 231)
INK = (22, 19, 14)
NAVY = (22, 41, 77)
NAVY2 = (30, 55, 100)
RED = (176, 30, 40)
RED_DK = (140, 22, 32)
GOLD = (201, 162, 39)
CREAM = (250, 247, 240)
GREY = (110, 104, 92)
LGREY = (200, 193, 178)
LINE = (180, 172, 156)
WHITE = (255, 255, 255)
SKY = (168, 205, 228)
SKY_DK = (110, 160, 200)

REGION_COLORS = {
    "ASIA": (176, 30, 40),
    "EUROPE": (22, 41, 77),
    "MIDDLE EAST": (146, 94, 20),
    "GLOBAL": (60, 90, 60),
    "AMERICAS": (90, 60, 120),
    "AFRICA": (170, 90, 20),
    "OCEANIA": (20, 110, 120),
}

# ---------------------------------------------------------------- fonts
def _font(names, size):
    for name in names:
        for base in ("/usr/share/fonts/truetype/noto/",
                     "/usr/share/fonts/truetype/dejavu/",
                     "/usr/share/fonts/truetype/liberation/"):
            p = Path(base) / name
            if p.exists():
                return ImageFont.truetype(str(p), size)
    return ImageFont.load_default(size)


def serif_b(size):
    return _font(["NotoSerif-Bold.ttf", "DejaVuSerif-Bold.ttf"], size)


def serif(size):
    return _font(["NotoSerif-Regular.ttf", "DejaVuSerif.ttf"], size)


def serif_i(size):
    return _font(["NotoSerif-Italic.ttf", "DejaVuSerif-Italic.ttf"], size)


def sans_b(size):
    return _font(["NotoSans-Bold.ttf", "DejaVuSans-Bold.ttf"], size)


def sans(size):
    return _font(["NotoSans-Regular.ttf", "DejaVuSans.ttf"], size)


# ---------------------------------------------------------------- text help
def tw(draw, text, font):
    return draw.textlength(text, font=font)


def wrap(draw, text, font, width):
    """Greedy wrap; returns list of lines fitting width."""
    words = text.split()
    lines, cur = [], ""
    for w in words:
        trial = (cur + " " + w).strip()
        if draw.textlength(trial, font=font) <= width or not cur:
            cur = trial
        else:
            lines.append(cur)
            cur = w
    if cur:
        lines.append(cur)
    return lines


def para(draw, x, y, text, font, width, fill, max_lines=None, leading=None):
    """Draw wrapped paragraph; returns y after last line."""
    if leading is None:
        leading = font.size + 2
    lines = wrap(draw, text, font, width)
    if max_lines is not None:
        lines = lines[:max_lines]
    for ln in lines:
        draw.text((x, y), ln, font=font, fill=fill)
        y += leading
    return y


def chip(draw, x, y, text, font, bg, fg=WHITE, pad_x=5, pad_y=2):
    w = int(draw.textlength(text, font=font)) + 2 * pad_x
    h = font.size + 2 * pad_y
    draw.rounded_rectangle([x, y, x + w, y + h], radius=3, fill=bg)
    draw.text((x + pad_x, y + pad_y - 1), text, font=font, fill=fg)
    return w


def rrect(draw, box, fill=None, outline=None, width=1, radius=4):
    draw.rounded_rectangle(box, radius=radius, fill=fill, outline=outline,
                           width=width)


# ---------------------------------------------------------------- data
MASTHEAD_DATE = "Friday 4 December 2026"
SUBDECK = ("Senate grills Nvidia's chief  ·  Kyiv hit for a third day  "
           "·  Nepal counts 5,366 dead")
COUNT_LINE = "40 STORIES · 7 REGIONS · 13 DRAWN · EVERY STORY SOURCED"

NUMBERS = [
    ("5,366", "dead in Nepal's floods"),
    ("33", "civilians killed in Ukraine in 3 days"),
    ("+2.05°C", "November above pre-industrial"),
    ("5.5", "quake shakes Çorum, felt in Ankara"),
    ("177–65", "Delhi's Rajya Sabha passes delimitation"),
    ("500", "peacekeepers for Rafah in 60 days"),
]

TIMELINE = [
    ("OVERNIGHT", "Drones over Russia"),
    ("MORNING", "Kyiv mall hit"),
    ("12:01 UTC", "Quake in Türkiye"),
    ("AFTERNOON", "Nepal toll 5,366"),
    ("15:00 UTC", "Huang grilled"),
    ("EVENING", "Delhi votes 177–65"),
    ("00:14 UTC", "DOJ referral"),
]

# heroes: (num, region, topic, headline, deck, why, sources, proof, scene, chip_text)
HEROES = [
    (1, "AMERICAS", "TECH · CONGRESS",
     "Senate Grills Nvidia's Chief Over China Chips",
     "Three hours of bipartisan fire over smuggled chips and an affair "
     "with an alleged Chinese agent. Warren: he lied — send him to "
     "the Justice Department.",
     "The chips at issue power China's AI; the hearing tests whether "
     "export curbs work at all.",
     "REUTERS · CNN · TECHCRUNCH", "CONFIRMED", "senate",
     "3-HOUR GRILLING"),
    (2, "EUROPE", "WAR · UKRAINE",
     "Kyiv's Third Day of Fire: Mall Hit, 5 More Dead",
     "Missiles hit the Oasis mall in Kyiv: 4 killed, 12 hurt, a fifth dead "
     "elsewhere. 33 civilians have died in three days of strikes on homes "
     "and an opera house.",
     "Daylight strikes now hit embassies and cultural landmarks, not "
     "just power plants.",
     "AP · REUTERS", "CONFIRMED", "kyiv",
     "33 DEAD IN 3 DAYS"),
    (3, "ASIA", "DISASTER · NEPAL",
     "Nepal Names 3,915 Missing Dead; Toll 5,366",
     "Three months after the August glacial flood, Nepal declares the "
     "missing dead — 3,292 Nepali and 623 foreigners from 19 "
     "countries. 1,370 are still missing.",
     "Families can finally claim death certificates and compensation.",
     "AFP · CNN · BBC", "CONFIRMED", "nepal",
     "5,366 DEAD"),
]

# tier2: (num, region, topic, headline, deck, sources, proof, scene, chip_text)
TIER2 = [
    (4, "ASIA", "QUAKE",
     "Çorum Shakes; Ankara Feels It",
     "M5.5 at 15:01 in İskilip; a 3.8 aftershock follows. No casualties.",
     "AFAD · REUTERS", "CONFIRMED", "quake", "M5.5"),
    (5, "GLOBAL", "CLIMATE",
     "November: First Month Past 2°C",
     "WMO: super El Niño strongest on record; November ran +2.05°C.",
     "WMO · COPERNICUS", "OFFICIAL", "elnino", "+2.05°C"),
    (6, "ASIA", "INDIA",
     "Delhi Votes 177–65 to Redraw the Map",
     "Delimitation and women's quota pass; seats rise 550→850.",
     "JAGRAN JOSH · LE MONDE", "CONFIRMED", "parliament", "177–65"),
    (7, "EUROPE", "CHESS",
     "Game 8: Another Draw, Sindarov Leads 5–3",
     "41 moves; Gukesh still winless. Game 9 today, 14:00 GMT.",
     "CHESS.COM · FIDE", "CONFIRMED", "chess", "5–3"),
    (8, "ASIA", "CHINA",
     "Kim Leaves Beijing, Visit Over",
     "First state visit to China in 15 years ends after talks with Xi.",
     "AP · YONHAP", "REPORTED", "train", "VISIT ENDS"),
    (9, "MIDDLE EAST", "GAZA",
     "500 Peacekeepers for Rafah in 60 Days",
     "Pilot force to Rafah; mission: disarm Hamas. Three nations signed.",
     "REUTERS", "CONFIRMED", "gaza", "500 IN 60 DAYS"),
    (10, "AFRICA", "HUNGER",
     "UN: Famine Risk Rising in Africa",
     "Guterres seeks $2.8bn; Sudan has 19m acutely hungry, Somalia 1.5m.",
     "UN · AL JAZEERA", "OFFICIAL", "hunger", "$2.88BN GAP"),
    (11, "EUROPE", "GERMANY",
     "Germany's Electric November",
     "Pure EVs outsold hybrids in November; combustion sales fell.",
     "GERMANY ISSUE", "REPORTED", "ev", "EVS BEAT HYBRIDS"),
    (12, "ASIA", "S. KOREA",
     "Seoul Bets on 2 Million EVs by 2030",
     "Tax credits and battery subscriptions; parts 90% local.",
     "KOREA NEWS", "REPORTED", "ev2", "2M BY 2030"),
    (13, "EUROPE", "BRITAIN",
     "Asylum Rules ‘Could Cost £1bn’",
     "Refugee Council: the new rules could cost £1bn over ten years.",
     "REFUGEE COUNCIL", "REPORTED", "asylum", "£1BN"),
]

# briefs: (city, headline, source) — all first reported 3 Dec 2026
BRIEFS = [
    ("NEW DELHI", "Gagan Narang confirmed as next IOA president", "ANI"),
    ("MUMBAI", "Flipkart names Rohit Bhagat as new CEO", "ET"),
    ("NAGPUR", "Four tigers found dead at Umred-Pauni sanctuary", "PTI"),
    ("LONDON", "K Vijay Raghavan, first Indian Foreign Secretary of the Royal Society", "PTI"),
    ("DHAKA", "Sheikh Hasina plans return to Bangladesh before or after 16 Dec", "SELFSTUDYS"),
    ("DHAKA", "ADB lends $350m for schools in Bangladesh", "ADB"),
    ("KATHMANDU", "Nepal launches Kathmandu Valley Vision 2040", "GOVT"),
    ("JAKARTA", "Psychologists: bullying is systemic, not just misconduct", "WIRES"),
    ("PHNOM PENH", "Cambodia seizes 3 ships with N. Korean cargo", "US DOC"),
    ("TOKYO", "Japan rejects China's East China Sea claims", "SCMP"),
    ("STOCKHOLM", "Kristersson signals continued partnership with India", "GOVT"),
    ("TURIN", "Torino FC celebrate 120 years with a video", "CLUB"),
    ("PARIS", "Macron urges firms to keep hiring young workers", "ELYSEE"),
    ("ROME", "Salvini: ‘Islamic hatred’ is the top problem", "AJ"),
    ("WASHINGTON", "Family urges Congress to probe death of Nolan Wells, 18", "AP"),
    ("QUEBEC CITY", "Québec solidaire tables eviction bill; moratorium extended", "CBC"),
    ("KHARTOUM", "Sudan war: RSF defections thin the paramilitary ranks", "AP"),
    ("ADDIS ABABA", "Abiy's Eritrea remark draws fire in Ethiopia", "ADDIS"),
    ("VATICAN CITY", "Pope condemns West Bank church attacks as ‘racist’", "AP"),
    ("RIYADH", "Houthi missile debris hits Riyadh tower; 4 injured", "ARAB NEWS"),
    ("TEHRAN", "Iran vows to break the US naval blockade", "TOI"),
    ("SANAA", "Houthis claim 124 Saudi strikes in Yemen", "CLAIM"),
    ("NEW YORK", "UN: UAE candidate puts Sudan first in secretary-general race", "AJ"),
    ("CANBERRA", "Australia's spring was third-warmest on record", "BOM"),
    ("ORBIT", "Europa Clipper skimmed past Earth at 20:14 UTC", "NASA JPL"),
    ("WASHINGTON", "US NSA: AI finds threaten encryption", "K. HERALD"),
    ("NEW YORK", "Nvidia shares −2.4% premarket, $148.12", "FINNHUB"),
]

DATE_CHECK_OUT = [
    "Buffett dies 1 Dec", "Caine dies 1 Dec", "Kim arrives in Beijing 1 Dec",
    "Mexico M6.8 quake 1 Dec", "Aleutian M7.5 quake 30 Nov",
    "Myanmar school bus crash 29 Nov", "Epstein bill passes Senate 2 Dec",
    "UAE quits Sudan Quad 2 Dec", "Clay undecided on $1m Riemann prize 2 Dec",
    "Mauritania boat first reported 1 Dec (toll 224 on 2 Dec)",
    "Kim Keon Hee term upheld 19 Nov",
]
DATE_CHECK_NEXT = [
    "Chess Game 9 today 14:00 GMT", "RBI rate decision today 10:00 IST",
    "El Niño peak Dec–Jan",
]

MARKETS = [
    ("SENSEX", "83,367  −263"),
    ("NIFTY", "25,649  −22"),
    ("BRENT", "$93.77  −1.64%"),
    ("KOSPI", "+3.17%  5,518"),
    ("NIKKEI", "+1.61%"),
    ("GOLD", "$3,724  +1.74%"),
    ("DOW FUTURES", "−208"),
]

# pin locations: (num, lon, lat)
PINS = [
    (1, -77, 39), (2, 30, 50), (3, 85, 28), (4, 35, 41), (5, 77, 29),
    (6, 6, 46), (7, 116, 40), (8, 34, 31), (9, 45, 2), (10, 13, 52),
    (11, 127, 38), (12, 0, 51), (13, -140, 0),
]

# rough continent polygons (lon, lat), equirectangular
CONTINENTS = [
    # North America
    [(-168, 66), (-140, 70), (-125, 72), (-110, 73), (-95, 80), (-85, 70),
     (-75, 72), (-65, 60), (-55, 52), (-60, 45), (-70, 42), (-75, 35),
     (-80, 32), (-85, 29), (-90, 21), (-95, 19), (-100, 16), (-105, 20),
     (-110, 23), (-115, 30), (-125, 40), (-125, 49), (-135, 58),
     (-150, 60), (-165, 60)],
    # Greenland
    [(-45, 60), (-30, 68), (-22, 70), (-30, 76), (-55, 76), (-58, 70)],
    # South America
    [(-80, 10), (-75, 10), (-65, 10), (-55, 5), (-50, 0), (-45, -5),
     (-35, -8), (-38, -15), (-40, -22), (-48, -28), (-55, -35), (-65, -40),
     (-70, -50), (-73, -53), (-70, -40), (-72, -30), (-75, -18), (-80, -5)],
    # Africa
    [(-18, 15), (-15, 27), (-10, 31), (-5, 35), (10, 37), (20, 32),
     (30, 31), (35, 28), (38, 22), (40, 15), (43, 11), (48, 10), (51, 12),
     (45, 0), (40, -10), (35, -18), (32, -26), (28, -33), (20, -35),
     (15, -30), (12, -18), (10, -5), (9, 4), (-8, 5), (-15, 10)],
    # Eurasia
    [(-10, 36), (-9, 43), (-2, 48), (-5, 50), (0, 51), (5, 53), (8, 57),
     (10, 59), (18, 56), (21, 55), (24, 59), (28, 60), (30, 62), (40, 68),
     (55, 68), (70, 72), (90, 75), (110, 76), (130, 72), (150, 70),
     (170, 67), (178, 65), (170, 60), (162, 56), (158, 52), (150, 59),
     (142, 55), (140, 50), (135, 43), (130, 38), (127, 35), (122, 32),
     (120, 28), (110, 20), (105, 10), (100, 8), (95, 15), (90, 22),
     (85, 20), (80, 15), (75, 8), (72, 20), (66, 25), (60, 25), (55, 26),
     (52, 28), (48, 30), (44, 29), (40, 31), (36, 36), (30, 36), (25, 36),
     (20, 40), (15, 44), (10, 44), (5, 43), (0, 40), (-2, 37), (-6, 36)],
    # Australia
    [(113, -22), (114, -30), (115, -35), (120, -34), (130, -32), (135, -35),
     (140, -38), (145, -38), (150, -37), (153, -32), (153, -27), (150, -23),
     (146, -19), (142, -15), (142, -11), (137, -12), (135, -15), (132, -12),
     (130, -13), (126, -14), (122, -17), (118, -20)],
    # Britain
    [(-5, 50), (-3, 53), (-5, 56), (-3, 58), (-1, 57), (0, 53), (1, 51)],
    # Japan
    [(130, 31), (133, 34), (137, 35), (140, 38), (141, 41), (143, 43),
     (145, 44), (141, 40), (139, 37)],
    # Indonesia (thin island chain)
    [(95, 5), (100, 0), (105, -5), (110, -7), (115, -8), (120, -10),
     (125, -9), (130, -3), (135, -2), (140, -8), (138, -8), (132, -4),
     (128, -6), (122, -8), (116, -8), (110, -6), (104, -2), (99, 2)],
    # New Zealand
    [(167, -45), (170, -42), (173, -40), (175, -38), (178, -37), (174, -41),
     (170, -43)],
]


# ---------------------------------------------------------------- scenes
def _sky(d, x, y, w, h, top, bottom):
    for i in range(h):
        t = i / max(1, h - 1)
        c = tuple(int(top[k] + (bottom[k] - top[k]) * t) for k in range(3))
        d.line([(x, y + i), (x + w, y + i)], fill=c)


def _windows(d, x, y, w, h, cols, rows, lit=(255, 214, 130), dark=(40, 48, 66)):
    cw, ch = w / cols, h / rows
    for r in range(rows):
        for c in range(cols):
            if (r * cols + c) % 3 != 0:
                col = lit
            else:
                col = dark
            d.rectangle([x + c * cw + 1, y + r * ch + 1,
                         x + (c + 1) * cw - 1, y + (r + 1) * ch - 1],
                        fill=col)


def scene_senate(d, x, y, w, h):
    _sky(d, x, y, w, h, (28, 52, 92), (52, 84, 130))
    # wood panel + flags
    d.rectangle([x, y + h - 46, x + w, y + h], fill=(96, 62, 32))
    d.rectangle([x, y + h - 46, x + w, y + h - 42], fill=(140, 96, 52))
    for i, fx in enumerate((x + 18, x + w - 52)):
        d.rectangle([fx, y + 10, fx + 34, y + 30], fill=(178, 34, 52))
        d.rectangle([fx, y + 10, fx + 34, y + 30], outline=WHITE, width=1)
        for s in range(4):
            d.line([(fx, y + 12 + s * 5), (fx + 34, y + 12 + s * 5)],
                   fill=WHITE, width=1)
        d.rectangle([fx, y + 10, fx + 14, y + 20], fill=(30, 50, 110))
    # witness table
    d.rectangle([x + w // 2 - 78, y + h - 78, x + w // 2 + 78, y + h - 46],
                fill=(70, 46, 26))
    d.rectangle([x + w // 2 - 78, y + h - 78, x + w // 2 + 78, y + h - 72],
                fill=(120, 84, 48))
    # nameplate
    d.rectangle([x + w // 2 - 26, y + h - 70, x + w // 2 + 26, y + h - 58],
                fill=(240, 235, 220))
    d.text((x + w // 2 - 20, y + h - 69), "HUANG", font=sans_b(9), fill=INK)
    # microphones
    for mx in (x + w // 2 - 52, x + w // 2 + 44):
        d.line([(mx, y + h - 78), (mx, y + h - 96)], fill=INK, width=2)
        d.ellipse([mx - 4, y + h - 102, mx + 4, y + h - 94], fill=INK)
    # witness + senators' heads
    d.ellipse([x + w // 2 - 12, y + h - 122, x + w // 2 + 12, y + h - 98],
              fill=(214, 178, 140))
    d.rectangle([x + w // 2 - 18, y + h - 100, x + w // 2 + 18, y + h - 78],
                fill=(58, 62, 74))
    d.polygon([(x + w // 2 - 6, y + h - 100), (x + w // 2 + 6, y + h - 100),
               (x + w // 2, y + h - 86)], fill=WHITE)
    for i in range(5):
        hx = x + 30 + i * ((w - 60) // 4)
        d.ellipse([hx - 9, y + 34, hx + 9, y + 52], fill=(198, 164, 128))
        d.rectangle([hx - 13, y + 52, hx + 13, y + 62], fill=(52, 52, 58))


def scene_kyiv(d, x, y, w, h):
    _sky(d, x, y, w, h, (64, 48, 84), (214, 122, 62))
    d.ellipse([x + w - 62, y + 8, x + w - 34, y + 36], fill=(250, 200, 110))
    # skyline
    for bx, bw, bh in ((0, 46, 58), (48, 34, 84), (84, 40, 66), (126, 30, 92),
                       (158, 44, 70), (204, 36, 88), (242, 42, 60),
                       (286, 34, 76)):
        d.rectangle([x + bx, y + h - bh, x + bx + bw, y + h],
                    fill=(38, 34, 52))
        _windows(d, x + bx + 3, y + h - bh + 4, bw - 6, bh - 8, 3, 4)
    # opera house: pediment + columns
    ox, oy = x + w // 2 - 52, y + h - 62
    d.polygon([(ox, oy + 14), (ox + 104, oy + 14), (ox + 52, oy - 8)],
              fill=(232, 222, 200))
    d.rectangle([ox + 4, oy + 14, ox + 100, oy + 62], fill=(240, 232, 212))
    for i in range(6):
        cx = ox + 12 + i * 16
        d.rectangle([cx, oy + 18, cx + 7, oy + 58], fill=(200, 188, 164))
    d.rectangle([ox, oy + 58, ox + 104, oy + 62], fill=(176, 30, 40))
    # smoke plumes + fire glow
    for sx, sy, sr in ((x + 40, y + 18, 16), (x + 70, y + 8, 12),
                       (x + w - 60, y + 26, 14)):
        d.ellipse([sx - sr, sy - sr, sx + sr, sy + sr],
                  fill=(120, 112, 104))
    d.ellipse([x + 150, y + h - 26, x + 190, y + h - 2], fill=(232, 110, 30))
    d.ellipse([x + 160, y + h - 18, x + 180, y + h - 2], fill=(250, 190, 60))
    # jet drones as small dots with trails
    for dx, dy in ((x + 90, y + 22), (x + 210, y + 14), (x + 260, y + 30)):
        d.line([(dx - 16, dy + 6), (dx, dy)], fill=WHITE, width=2)
        d.ellipse([dx - 2, dy - 2, dx + 2, dy + 2], fill=WHITE)


def scene_nepal(d, x, y, w, h):
    _sky(d, x, y, w, h, (140, 190, 225), (214, 228, 238))
    # Himalaya: three snow-capped peaks
    for px, pw, ph in ((0, 150, 58), (110, 170, 70), (250, 130, 48)):
        d.polygon([(x + px, y + h - 34), (x + px + pw // 2, y + h - 34 - ph),
                   (x + px + pw, y + h - 34)], fill=(96, 108, 128))
        d.polygon([(x + px + pw // 2 - 16, y + h - 34 - ph + 26),
                   (x + px + pw // 2, y + h - 34 - ph),
                   (x + px + pw // 2 + 16, y + h - 34 - ph + 26)],
                  fill=WHITE)
    # valley + river
    d.rectangle([x, y + h - 34, x + w, y + h], fill=(96, 140, 84))
    d.polygon([(x + 40, y + h - 34), (x + 150, y + h - 34), (x + 190, y + h),
               (x + 90, y + h)], fill=(120, 180, 215))
    # houses
    for hx, hy in ((x + 16, y + h - 26), (x + 250, y + h - 30),
                   (x + 290, y + h - 24)):
        d.rectangle([hx, hy, hx + 22, hy + 14], fill=(178, 90, 60))
        d.polygon([(hx - 2, hy), (hx + 11, hy - 8), (hx + 24, hy)],
                  fill=(120, 60, 40))
    # memorial candles
    for cx in (x + w // 2 - 24, x + w // 2, x + w // 2 + 24):
        d.rectangle([cx - 3, y + h - 12, cx + 3, y + h - 4], fill=WHITE)
        d.ellipse([cx - 3, y + h - 19, cx + 3, y + h - 12], fill=(250, 190, 60))


def scene_quake(d, x, y, w, h):
    _sky(d, x, y, w, h, (200, 214, 226), (238, 236, 228))
    d.rectangle([x, y + h - 22, x + w, y + h], fill=(150, 128, 100))
    # seismograph paper + zigzag
    d.rectangle([x + 8, y + 8, x + w - 8, y + h - 30], fill=WHITE,
                outline=(120, 110, 96))
    pts = []
    import math
    for i in range(41):
        px = x + 12 + i * (w - 24) / 40
        py = y + h // 2 - 8 + (18 if i % 4 == 0 else -14 if i % 4 == 2 else 0)
        if 14 <= i <= 22:
            py += (30 if i % 2 else -30)
        pts.append((px, py))
    d.line(pts, fill=RED, width=2)
    # cracked building
    d.rectangle([x + w - 52, y + h - 52, x + w - 16, y + h - 22],
                fill=(120, 110, 100))
    d.line([(x + w - 40, y + h - 52), (x + w - 34, y + h - 38),
            (x + w - 42, y + h - 28)], fill=INK, width=2)


def scene_elnino(d, x, y, w, h):
    _sky(d, x, y, w, h, (24, 60, 110), (60, 120, 170))
    # sun
    sx, sy = x + w - 34, y + 22
    d.ellipse([sx - 12, sy - 12, sx + 12, sy + 12], fill=(250, 200, 60))
    for a in range(8):
        import math
        ang = a * math.pi / 4
        d.line([(sx + 16 * math.cos(ang), sy + 16 * math.sin(ang)),
                (sx + 24 * math.cos(ang), sy + 24 * math.sin(ang))],
               fill=(250, 200, 60), width=2)
    # globe
    cx, cy, r = x + w // 2 - 18, y + h // 2 + 4, 30
    d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=(70, 140, 200))
    d.ellipse([cx - 18, cy - 14, cx + 2, cy + 2], fill=(80, 160, 90))
    d.ellipse([cx + 2, cy + 8, cx + 20, cy + 24], fill=(80, 160, 90))
    d.ellipse([cx - r, cy - r, cx + r, cy + r], outline=WHITE, width=2)
    # thermometer
    tx = x + 16
    d.rounded_rectangle([tx, y + 12, tx + 12, y + h - 14], radius=6,
                        fill=WHITE, outline=INK)
    d.ellipse([tx - 5, y + h - 26, tx + 17, y + h - 4], fill=RED)
    d.rectangle([tx + 3, y + 22, tx + 9, y + h - 14], fill=RED)
    # waves
    for wy in (y + h - 12, y + h - 6):
        for wx in range(0, w, 24):
            d.arc([x + wx, wy, x + wx + 24, wy + 10], 180, 360, fill=WHITE,
                  width=2)


def scene_parliament(d, x, y, w, h):
    _sky(d, x, y, w, h, (150, 190, 225), (228, 232, 236))
    # parliament building
    bx, by = x + w // 2 - 78, y + h - 58
    d.rectangle([bx, by, bx + 156, by + 58], fill=(214, 196, 160))
    d.rectangle([bx - 8, by - 6, bx + 164, by + 2], fill=(180, 160, 120))
    # dome
    d.pieslice([bx + 58, by - 34, bx + 98, by + 6], 180, 360, fill=(90, 120, 90))
    d.rectangle([bx + 76, by - 44, bx + 80, by - 34], fill=(90, 120, 90))
    d.ellipse([bx + 73, by - 48, bx + 83, by - 38], fill=GOLD)
    # columns
    for i in range(6):
        cx = bx + 12 + i * 26
        d.rectangle([cx, by + 8, cx + 8, by + 50], fill=(240, 230, 208))
    # flag
    d.line([(bx + 148, by - 22), (bx + 148, by + 2)], fill=INK, width=2)
    d.rectangle([bx + 148, by - 22, bx + 172, by - 10], fill=(255, 153, 51))
    d.rectangle([bx + 148, by - 18, bx + 172, by - 14], fill=WHITE)
    d.rectangle([bx + 148, by - 14, bx + 172, by - 10], fill=(19, 136, 8))
    # steps
    for i in range(3):
        d.rectangle([bx - 6 - i * 4, by + 58 + i * 4, bx + 162 + i * 4,
                     by + 62 + i * 4], fill=(160, 140, 104))


def scene_chess(d, x, y, w, h):
    # a two-rank strip of the board across the full scene width
    sq = w // 8
    ox, oy = x, y + (h - sq * 2) // 2
    d.rectangle([x, y, x + w, y + h], fill=(120, 96, 66))
    for r in range(2):
        for c in range(8):
            col = (238, 232, 216) if (r + c) % 2 == 0 else (52, 52, 60)
            d.rectangle([ox + c * sq, oy + r * sq, ox + (c + 1) * sq,
                         oy + (r + 1) * sq], fill=col)
    # pieces on the two ranks: white back rank + pawns, black back rank
    f = sans_b(max(10, sq - 8))
    back = ["R", "N", "B", "Q", "K", "B", "N", "R"]
    for c in range(8):
        for r, letter, white in ((0, back[c], False), (1, "P", False)):
            cx, cy = ox + c * sq + sq // 2, oy + r * sq + sq // 2
            rad = sq // 2 - 2
            d.ellipse([cx - rad, cy - rad, cx + rad, cy + rad], fill=INK,
                      outline=(150, 140, 120))
            twd = d.textlength(letter, font=f)
            d.text((cx - twd / 2, cy - f.size // 2 - 1), letter, font=f,
                   fill=WHITE)
    # one white knight advanced into the middle, as the game stands
    cx, cy = ox + 3 * sq + sq // 2, oy + sq + sq // 2
    d.ellipse([cx - sq // 2 + 2, cy - sq // 2 + 2, cx + sq // 2 - 2,
               cy + sq // 2 - 2], fill=WHITE, outline=(150, 140, 120))
    twd = d.textlength("N", font=f)
    d.text((cx - twd / 2, cy - f.size // 2 - 1), "N", font=f, fill=INK)


def scene_train(d, x, y, w, h):
    _sky(d, x, y, w, h, (150, 195, 225), (222, 232, 236))
    # mountains
    d.polygon([(x, y + h - 30), (x + 60, y + 6), (x + 120, y + h - 30)],
              fill=(110, 140, 110))
    d.polygon([(x + 90, y + h - 30), (x + 160, y + 2), (x + w, y + h - 30)],
              fill=(90, 120, 96))
    d.polygon([(x + 46, y + 20), (x + 60, y + 6), (x + 74, y + 20)],
              fill=WHITE)
    # train
    ty = y + h - 52
    d.rectangle([x + 14, ty, x + w - 14, ty + 30], fill=(30, 90, 60))
    d.rectangle([x + 14, ty, x + w - 14, ty + 8], fill=(250, 200, 60))
    for i in range(5):
        wx = x + 26 + i * 34
        d.rectangle([wx, ty + 12, wx + 22, ty + 26], fill=(200, 230, 245))
    for wx in (x + 30, x + 100, x + 170):
        d.ellipse([wx - 6, ty + 30, wx + 6, ty + 42], fill=INK)
    # tracks
    d.line([(x, ty + 46), (x + w, ty + 46)], fill=INK, width=2)
    for tx in range(0, w, 18):
        d.line([(x + tx, ty + 46), (x + tx + 8, ty + 52)], fill=INK, width=1)
    # flag
    d.line([(x + w - 26, y + 8), (x + w - 26, y + 30)], fill=INK, width=2)
    d.rectangle([x + w - 26, y + 8, x + w - 6, y + 22], fill=(220, 40, 50))
    d.rectangle([x + w - 26, y + 8, x + w - 6, y + 12], fill=(40, 80, 180))
    d.rectangle([x + w - 26, y + 18, x + w - 6, y + 22], fill=(40, 80, 180))


def scene_gaza(d, x, y, w, h):
    _sky(d, x, y, w, h, (200, 210, 225), (235, 228, 210))
    d.rectangle([x, y + h - 34, x + w, y + h], fill=(210, 186, 140))
    # tents / base buildings
    for tx, twd, th in ((10, 46, 22), (66, 40, 28), (116, 52, 20),
                        (178, 40, 26)):
        d.polygon([(x + tx, y + h - 34), (x + tx + twd // 2, y + h - 34 - th),
                   (x + tx + twd, y + h - 34)], fill=(240, 232, 210))
        d.rectangle([x + tx, y + h - 34, x + tx + twd, y + h - 30],
                    fill=(120, 100, 70))
    # helmet
    hx, hy = x + w - 52, y + 26
    d.pieslice([hx - 16, hy - 12, hx + 16, hy + 12], 180, 360,
               fill=(90, 110, 70))
    d.rectangle([hx - 18, hy - 2, hx + 18, hy + 2], fill=(70, 90, 55))
    # flags strip: Morocco / Kosovo / Albania (simplified bars)
    for i, col in enumerate(((200, 30, 40), (40, 80, 180), (220, 30, 30))):
        fx = x + 12 + i * 26
        d.rectangle([fx, y + 10, fx + 20, y + 26], fill=col,
                    outline=WHITE)
    # olive branch
    for i in range(4):
        lx, ly = x + 24 + i * 12, y + 44 + i * 6
        d.ellipse([lx, ly, lx + 10, ly + 5], fill=(80, 140, 70))


def scene_hunger(d, x, y, w, h):
    _sky(d, x, y, w, h, (235, 205, 140), (245, 225, 180))
    # simplified Africa silhouette
    d.polygon([(x + w // 2 - 34, y + 6), (x + w // 2 + 30, y + 6),
               (x + w // 2 + 40, y + 26), (x + w // 2 + 22, y + h - 8),
               (x + w // 2 - 6, y + h - 8), (x + w // 2 - 30, y + 30)],
              fill=(200, 170, 110))
    d.polygon([(x + w // 2 - 20, y + 14), (x + w // 2 + 16, y + 14),
               (x + w // 2 + 22, y + 30), (x + w // 2 - 10, y + 44)],
              fill=(150, 110, 60))
    # grain stalks
    for gx in (x + 14, x + 30, x + w - 30, x + w - 14):
        d.line([(gx, y + h - 6), (gx, y + h - 34)], fill=(170, 130, 40),
               width=2)
        for gy in range(0, 5):
            d.ellipse([gx - 4, y + h - 36 + gy * 5, gx + 4,
                       y + h - 30 + gy * 5], fill=(220, 180, 60))
    # sun
    d.ellipse([x + w - 30, y + 8, x + w - 10, y + 28], fill=(250, 190, 60))


def scene_ev(d, x, y, w, h):
    _sky(d, x, y, w, h, (140, 190, 225), (228, 236, 240))
    d.rectangle([x, y + h - 24, x + w, y + h], fill=(90, 100, 110))
    d.line([(x, y + h - 12), (x + w, y + h - 12)], fill=WHITE, width=2)
    # car body
    cx, cy = x + w // 2 - 62, y + h - 52
    d.rounded_rectangle([cx, cy, cx + 124, cy + 26], radius=10,
                        fill=(30, 90, 140))
    d.polygon([(cx + 22, cy), (cx + 38, cy - 16), (cx + 86, cy - 16),
               (cx + 100, cy)], fill=(30, 90, 140))
    d.rectangle([cx + 42, cy - 13, cx + 82, cy - 2], fill=(200, 230, 245))
    for wx in (cx + 24, cx + 100):
        d.ellipse([wx - 11, cy + 22, wx + 11, cy + 44], fill=INK)
        d.ellipse([wx - 5, cy + 28, wx + 5, cy + 38], fill=(180, 180, 180))
    # plug + bolt
    d.rectangle([x + 14, y + 14, x + 30, y + 34], fill=(40, 40, 48))
    d.polygon([(x + 20, y + 40), (x + 28, y + 52), (x + 22, y + 52),
               (x + 30, y + 66), (x + 16, y + 50), (x + 22, y + 50)],
              fill=GOLD)
    # flag strip (Germany)
    for i, col in enumerate(((0, 0, 0), (220, 0, 0), (255, 205, 0))):
        d.rectangle([x + w - 46, y + 12 + i * 7, x + w - 14, y + 18 + i * 7],
                    fill=col)


def scene_ev2(d, x, y, w, h):
    _sky(d, x, y, w, h, (150, 195, 230), (232, 238, 242))
    # city + road
    for bx, bw, bh in ((0, 30, 40), (34, 24, 58), (62, 30, 34),
                       (150, 28, 50), (182, 26, 36)):
        d.rectangle([x + bx, y + h - 30 - bh, x + bx + bw, y + h - 30],
                    fill=(120, 130, 145))
    d.rectangle([x, y + h - 30, x + w, y + h], fill=(70, 80, 92))
    for dx in range(0, w, 28):
        d.rectangle([x + dx, y + h - 16, x + dx + 14, y + h - 12],
                    fill=(250, 200, 60))
    # car
    cx, cy = x + w // 2 - 46, y + h - 56
    d.rounded_rectangle([cx, cy, cx + 92, cy + 22], radius=8,
                        fill=(180, 40, 50))
    d.polygon([(cx + 16, cy), (cx + 28, cy - 13), (cx + 64, cy - 13),
               (cx + 74, cy)], fill=(180, 40, 50))
    for wx in (cx + 18, cx + 74):
        d.ellipse([wx - 8, cy + 18, wx + 8, cy + 34], fill=INK)
    # sun
    d.ellipse([x + w - 34, y + 8, x + w - 12, y + 30], fill=(250, 200, 60))


def scene_asylum(d, x, y, w, h):
    _sky(d, x, y, w, h, (210, 214, 222), (240, 240, 236))
    # document
    dx, dy = x + w // 2 - 34, y + 8
    d.rectangle([dx, dy, dx + 68, dy + h - 20], fill=WHITE,
                outline=(120, 116, 108), width=2)
    d.rectangle([dx + 8, dy + 8, dx + 60, dy + 14], fill=RED)
    for i in range(4):
        d.line([(dx + 8, dy + 22 + i * 7), (dx + 60, dy + 22 + i * 7)],
               fill=(150, 146, 136), width=2)
    # pound coin
    cx, cy = x + w - 40, y + h - 26
    d.ellipse([cx - 16, cy - 16, cx + 16, cy + 16], fill=(212, 175, 55),
              outline=(140, 110, 20), width=2)
    f = serif_b(18)
    twd = d.textlength("£", font=f)
    d.text((cx - twd / 2, cy - 12), "£", font=f, fill=(120, 90, 10))
    # red stamp
    d.rounded_rectangle([x + 10, y + h - 26, x + 62, y + h - 10], radius=3,
                        outline=RED, width=2)
    d.text((x + 14, y + h - 24), "REVIEW", font=sans_b(9), fill=RED)


SCENES = {
    "senate": scene_senate, "kyiv": scene_kyiv, "nepal": scene_nepal,
    "quake": scene_quake, "elnino": scene_elnino,
    "parliament": scene_parliament, "chess": scene_chess, "train": scene_train,
    "gaza": scene_gaza, "hunger": scene_hunger, "ev": scene_ev,
    "ev2": scene_ev2, "asylum": scene_asylum,
}

PROOF_COLORS = {"CONFIRMED": (30, 110, 60), "REPORTED": (22, 41, 77),
                "OFFICIAL": (90, 60, 120), "CLAIM": (176, 30, 40),
                "FORECAST": (20, 110, 120), "TODAY": (176, 30, 40)}


# ---------------------------------------------------------------- map
def draw_map(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(214, 226, 232))
    d.rectangle([x, y, x + w, y + h], outline=LINE)
    lon0, lon1, lat0, lat1 = -180, 180, 84, -58

    def proj(lon, lat):
        px = x + (lon - lon0) / (lon1 - lon0) * w
        py = y + (lat0 - lat) / (lat0 - lat1) * h
        return px, py

    for poly in CONTINENTS:
        pts = [proj(lon, lat) for lon, lat in poly]
        d.polygon(pts, fill=(198, 182, 140), outline=(150, 132, 96))
    # graticule
    for lon in (-120, -60, 0, 60, 120):
        px, _ = proj(lon, 0)
        d.line([(px, y), (px, y + h)], fill=(190, 204, 212), width=1)
    for n, lon, lat in PINS:
        px, py = proj(lon, lat)
        d.ellipse([px - 8, py - 8, px + 8, py + 8], fill=RED,
                  outline=WHITE, width=1)
        f = sans_b(9)
        twd = d.textlength(str(n), font=f)
        d.text((px - twd / 2, py - 5), str(n), font=f, fill=WHITE)
    return proj


# ---------------------------------------------------------------- page
def build():
    img = Image.new("RGB", (W, H), PAPER)
    d = ImageDraw.Draw(img)
    MX = 16  # margin
    CW = W - 2 * MX  # 992 content width

    # ---- masthead (navy band)
    d.rectangle([0, 0, W, 104], fill=NAVY)
    d.rectangle([0, 104, W, 107], fill=RED)
    d.text((MX, 8), "THE WORLD IN ONE DAY", font=sans_b(11), fill=GOLD)
    cr = COUNT_LINE
    d.text((W - MX - d.textlength(cr, font=sans_b(11)), 8), cr,
           font=sans_b(11), fill=(200, 205, 220))
    d.text((MX, 16), MASTHEAD_DATE, font=serif_b(52), fill=WHITE)
    d.text((MX, 86), SUBDECK, font=serif_i(14), fill=(255, 200, 200))
    badge = "DEC 4 · FRI · 2026"
    bw = d.textlength(badge, font=sans_b(12)) + 16
    d.rounded_rectangle([W - MX - bw, 26, W - MX, 52], radius=4,
                        outline=GOLD, width=2)
    d.text((W - MX - bw + 8, 33), badge, font=sans_b(12), fill=GOLD)

    # ---- numbers band
    y = 110
    d.text((MX, y), "FRIDAY IN NUMBERS", font=sans_b(10), fill=RED)
    cell = CW // 6
    for i, (num, cap) in enumerate(NUMBERS):
        cx = MX + i * cell
        d.text((cx + 2, y + 12), num, font=serif_b(22), fill=NAVY)
        para(d, cx + 2, y + 36, cap, sans(9), cell - 8, GREY, max_lines=2,
             leading=11)
        if i:
            d.line([(cx - 4, y + 12), (cx - 4, y + 54)], fill=LGREY)
    d.line([(MX, 168), (W - MX, 168)], fill=LINE)

    # ---- region bar
    y = 172
    counts = {"ASIA": 15, "EUROPE": 8, "MIDDLE EAST": 6, "GLOBAL": 4,
              "AMERICAS": 3, "AFRICA": 3, "OCEANIA": 1}
    total = sum(counts.values())
    order = ["ASIA", "EUROPE", "MIDDLE EAST", "GLOBAL", "AMERICAS",
             "AFRICA", "OCEANIA"]
    widths = []
    for r in order:
        widths.append(max(58, int(CW * counts[r] / total)))
    scale = CW / sum(widths)
    widths = [max(52, int(wd * scale)) for wd in widths]
    widths[-1] += CW - sum(widths)
    rx = MX
    for r, wd in zip(order, widths):
        d.rectangle([rx, y, rx + wd - 1, y + 18], fill=REGION_COLORS[r])
        label = f"{r} {counts[r]}"
        f = sans_b(9)
        twd = d.textlength(label, font=f)
        if twd <= wd - 6:
            d.text((rx + (wd - twd) / 2, y + 4), label, font=f, fill=WHITE)
        rx += wd

    # ---- UTC strip: simple sequential draw, all 7 beats must fit
    y = 194
    d.rectangle([MX, y, W - MX, y + 20], fill=INK)
    tx = MX + 6
    f = sans(9)
    for i, (label, text) in enumerate(TIMELINE):
        d.text((tx, y + 4), label, font=sans_b(9), fill=GOLD)
        tx += d.textlength(label, font=sans_b(9)) + 3
        d.text((tx, y + 4), text, font=f, fill=WHITE)
        tx += d.textlength(text, font=f) + 8
        if i < len(TIMELINE) - 1:
            d.text((tx, y + 4), "·", font=f, fill=GOLD)
            tx += 8

    # ---- heroes
    y = 220
    hero_w = (CW - 16) // 3
    hero_h = 266
    for i, hero in enumerate(HEROES):
        (num, region, topic, headline, deck, why, sources, proof, scene,
         chip_text) = hero
        hx = MX + i * (hero_w + 8)
        d.rectangle([hx, y, hx + hero_w, y + hero_h], fill=CREAM,
                    outline=LINE)
        # scene
        SCENES[scene](d, hx + 1, y + 1, hero_w - 2, 108)
        d.ellipse([hx + 8, y + 8, hx + 26, y + 26], fill=RED,
                  outline=WHITE, width=2)
        nf = sans_b(11)
        twd = d.textlength(str(num), font=nf)
        d.text((hx + 17 - twd / 2, y + 11), str(num), font=nf, fill=WHITE)
        cf = sans_b(9)
        cw = d.textlength(chip_text, font=cf) + 10
        d.rounded_rectangle([hx + hero_w - cw - 6, y + 94, hx + hero_w - 6,
                             y + 108], radius=3, fill=RED)
        d.text((hx + hero_w - cw - 1, y + 96), chip_text, font=cf,
               fill=WHITE)
        ty = y + 114
        d.text((hx + 8, ty), f"{region} · {topic}", font=sans_b(10),
               fill=REGION_COLORS[region])
        pf = sans_b(9)
        pw = d.textlength(proof, font=pf) + 10
        d.rounded_rectangle([hx + hero_w - pw - 6, ty - 1,
                             hx + hero_w - 6, ty + 12], radius=3,
                            fill=PROOF_COLORS[proof])
        d.text((hx + hero_w - pw - 1, ty + 1), proof, font=pf, fill=WHITE)
        ty += 15
        ty = para(d, hx + 8, ty, headline, serif_b(20), hero_w - 16, INK,
                  max_lines=2, leading=21)
        ty += 2
        ty = para(d, hx + 8, ty, deck, serif(11), hero_w - 16, INK,
                  max_lines=3, leading=13)
        ty += 1
        d.text((hx + 8, ty), "WHY IT MATTERS", font=sans_b(9), fill=RED)
        ty += 11
        ty = para(d, hx + 8, ty, why, serif_i(10), hero_w - 16, GREY,
                  max_lines=2, leading=12)
        d.text((hx + 8, y + hero_h - 12), sources, font=sans(8), fill=GREY)

    # ---- tier-2 (two rows of five)
    y = 494
    card_w = (CW - 4 * 8) // 5
    card_h = 130
    for row in range(2):
        for col in range(5):
            t = TIER2[row * 5 + col]
            (num, region, topic, headline, deck, sources, proof, scene,
             chip_text) = t
            cx = MX + col * (card_w + 8)
            cy = y + row * (card_h + 8)
            d.rectangle([cx, cy, cx + card_w, cy + card_h], fill=CREAM,
                        outline=LINE)
            SCENES[scene](d, cx + 1, cy + 1, card_w - 2, 52)
            d.ellipse([cx + 6, cy + 6, cx + 22, cy + 22], fill=RED,
                      outline=WHITE, width=1)
            nf = sans_b(10)
            twd = d.textlength(str(num), font=nf)
            d.text((cx + 14 - twd / 2, cy + 8), str(num), font=nf,
                   fill=WHITE)
            cf = sans_b(8)
            cw = d.textlength(chip_text, font=cf) + 8
            d.rounded_rectangle([cx + card_w - cw - 4, cy + 38,
                                 cx + card_w - 4, cy + 50], radius=3,
                                fill=RED)
            d.text((cx + card_w - cw, cy + 40), chip_text, font=cf,
                   fill=WHITE)
            ty = cy + 56
            d.text((cx + 6, ty), f"{region} · {topic}", font=sans_b(8),
                   fill=REGION_COLORS[region])
            pf = sans_b(8)
            pw = d.textlength(proof, font=pf) + 8
            d.rounded_rectangle([cx + card_w - pw - 4, ty - 1,
                                 cx + card_w - 4, ty + 10], radius=3,
                                fill=PROOF_COLORS[proof])
            d.text((cx + card_w - pw, ty + 1), proof, font=pf, fill=WHITE)
            ty += 12
            ty = para(d, cx + 6, ty, headline, serif_b(13), card_w - 12,
                      INK, max_lines=2, leading=13)
            ty = para(d, cx + 6, ty, deck, serif(10), card_w - 12, INK,
                      max_lines=2, leading=11)
            d.text((cx + 6, cy + card_h - 11), sources, font=sans(8),
                   fill=GREY)

    # ---- map + briefs
    y = 770
    band_h = 138
    d.text((MX, y), "WHERE IT HAPPENED", font=sans_b(11), fill=RED)
    d.text((MX + 150, y), "PINS 1–13", font=sans_b(10), fill=GREY)
    bx0 = MX + 330
    d.text((bx0, y), "ALSO ON FRIDAY 4 DECEMBER", font=sans_b(11), fill=RED)
    d.text((W - MX - 60, y), "27 MORE", font=sans_b(10), fill=GREY)
    my = y + 18
    draw_map(d, MX, my, 300, 118)
    # pins are numbered 1-13 in the header; no room for a key line here
    # briefs: 3 columns x 10 rows
    col_w = (W - MX - bx0 - 16) // 3
    bf = sans(10)
    bf_b = sans_b(10)
    for i, (city, head, src) in enumerate(BRIEFS):
        col = i // 9
        row = i % 9
        bx = bx0 + col * (col_w + 8)
        by = my + row * 13
        num = 14 + i
        d.text((bx, by), f"{num}", font=sans_b(9), fill=RED)
        tx = bx + 16
        prefix = f"{city}: "
        avail = col_w - 16
        src_w = (d.textlength(src, font=sans(8)) + 5) if src else 0
        head_w = avail - d.textlength(prefix, font=bf_b) - src_w
        htext = head
        while (d.textlength(htext, font=bf) > head_w and len(htext) > 12):
            htext = htext.rsplit(" ", 1)[0]
        if htext != head:
            htext = htext.rstrip(".,;:") + " …"
        d.text((tx, by), prefix, font=bf_b, fill=RED)
        d.text((tx + d.textlength(prefix, font=bf_b), by), htext,
               font=bf, fill=INK)
        if src:
            d.text((tx + d.textlength(prefix, font=bf_b)
                    + d.textlength(htext, font=bf) + 5, by), src,
                   font=sans(8), fill=GREY)

    # ---- DATE CHECK
    y = 912
    d.rectangle([MX, y, W - MX, y + 46], outline=RED, width=2)
    d.text((MX + 6, y + 4), "DATE CHECK", font=sans_b(10), fill=RED)
    out_txt = "NOT 4 DECEMBER, LEFT OUT:  " + " · ".join(DATE_CHECK_OUT)
    para(d, MX + 6, y + 15, out_txt, sans(9), CW - 12, INK, max_lines=2,
         leading=11)
    nxt_txt = "NOT YET:  " + " · ".join(DATE_CHECK_NEXT)
    d.text((MX + 6, y + 38), nxt_txt, font=sans(9), fill=GREY)

    # ---- markets strip
    y = 962
    d.rectangle([MX, y, W - MX, y + 18], fill=NAVY)
    mx = MX + 6
    d.text((mx, y + 4), "MARKETS", font=sans_b(10), fill=GOLD)
    mx += d.textlength("MARKETS", font=sans_b(10)) + 12
    for name, val in MARKETS:
        seg = f"{name} {val}"
        d.text((mx, y + 4), name, font=sans_b(10), fill=GOLD)
        mx += d.textlength(name, font=sans_b(10)) + 4
        d.text((mx, y + 4), val, font=sans(10), fill=WHITE)
        mx += d.textlength(val, font=sans(10)) + 14

    # ---- footer
    y = 986
    d.text((MX, y), "HOW SURE:", font=sans_b(9), fill=INK)
    fx = MX + d.textlength("HOW SURE: ", font=sans_b(9))
    for tag, desc in (("CONFIRMED", "2+ outlets"), ("REPORTED", "1 outlet"),
                      ("OFFICIAL", "an authority's own word"),
                      ("CLAIM", "one side's word, unverified")):
        d.rounded_rectangle([fx, y, fx + d.textlength(tag, font=sans_b(8)) + 8,
                             y + 11], radius=3,
                            fill=PROOF_COLORS[tag])
        d.text((fx + 4, y + 1), tag, font=sans_b(8), fill=WHITE)
        fx += d.textlength(tag, font=sans_b(8)) + 12
        d.text((fx, y), desc, font=sans(9), fill=GREY)
        fx += d.textlength(desc, font=sans(9)) + 12
    scope = ("Every story above happened, or was first reported, on "
             "Thursday 3 December 2026 or Friday 4 December 2026. "
             "Scenes are drawn, not photographs.")
    para(d, MX, y + 14, scope, serif_i(10), CW, GREY, max_lines=1)
    srcs = ("Sources: Reuters · AP · AFP · BBC · CNN · "
            "TechCrunch · WMO · Copernicus · AFAD · FIDE · "
            "Chess.com · UN · Al Jazeera · Yonhap · Jagran Josh")
    para(d, MX, y + 26, srcs, sans(9), CW, GREY, max_lines=1)
    return img


def main():
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "")
    if out_dir:
        out = Path(out_dir)
    else:
        out = Path(__file__).resolve().parent / "out"
    out.mkdir(parents=True, exist_ok=True)
    img = build()
    path = out / "entry.png"
    img.save(path, format="PNG")
    os.chmod(path, 0o644)
    print(f"wrote {path} ({path.stat().st_size} bytes, {img.size[0]}x"
          f"{img.size[1]})")


if __name__ == "__main__":
    main()
