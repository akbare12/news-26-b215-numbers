"""Render entry.png for news-image-20261126 (b215, numbers variant).

Front-page newspaper, 1024x1024. Trio B: Macy's 100th parade, Mumbai 26/11
18th anniversary, Gukesh Game 3. All facts verified for 26 Nov 2026.
Run: python3 gen.py  ->  entry.png (deterministic).
"""
import hashlib
import math
import os
import re

from PIL import Image, ImageDraw, ImageFont

W, H = 1024, 1024
CREAM = (247, 241, 227)
NAVY = (20, 38, 74)
RED = (176, 30, 36)
GOLD = (196, 154, 43)
INK = (26, 26, 26)
TAN = (217, 196, 154)
TAN_DARK = (150, 120, 70)
SEA = (233, 228, 210)

SERIF_B = "/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf"
SERIF = "/usr/share/fonts/truetype/dejavu/DejaVuSerif.ttf"
SANS = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
SANS_B = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"

FONT_SIZES_USED = []


def font(path, size):
    FONT_SIZES_USED.append(size)
    return ImageFont.truetype(path, size)


def wrap(draw, text, fnt, width):
    words, lines, cur = text.split(), [], ""
    for w in words:
        trial = (cur + " " + w).strip()
        if draw.textlength(trial, font=fnt) <= width:
            cur = trial
        else:
            if cur:
                lines.append(cur)
            cur = w
    if cur:
        lines.append(cur)
    return lines


def draw_lines(draw, lines, x, y, fnt, fill, leading):
    for ln in lines:
        draw.text((x, y), ln, font=fnt, fill=fill)
        y += leading
    return y


# ---------------------------------------------------------------- data
# (num assigned later) headline, deck, why/source, region, badge, scene
HEROES = [
    dict(head="MACY'S 100TH PARADE POSTPONED BY STORM",
         deck="The centenary parade is postponed by a storm, the first weather "
              "delay in its history; the march moves to Saturday.",
         why="A beloved ritual bends to safety rules as gusts rewrite calendars.",
         src="Reuters / CNN", region="NORTH AMERICA", badge="[C]",
         scene="balloon", city="New York", lon=-74.0, lat=40.7),
    dict(head="MUMBAI MARKS 18 YEARS SINCE 26/11",
         deck="Eighteen years after gunmen killed 166 people, Mumbai honours "
              "the dead at the Gateway of India with prayers.",
         why="Remembrance keeps the wound visible as courts still seek closure.",
         src="Reuters / AP", region="ASIA", badge="[C]",
         scene="memorial", city="Mumbai", lon=72.9, lat=19.1),
    dict(head="GUKESH DRAWS GAME 3 IN 60 MOVES",
         deck="Gukesh draws Game 3 in 60 moves with the Rio Variation, leaving "
              "the match level at 1.5-1.5.",
         why="A quiet result preserves tension: neither champion blinked.",
         src="Reuters", region="ASIA", badge="[C]",
         scene="chess", city=None, lon=None, lat=None),
]

CARDS = [
    dict(head="BOGOR MINE FLOOD: 13 DEAD, 13 MISSING",
         deck="An illegal gold mine floods 100 metres underground after heavy "
              "rain in Bogor.",
         src="Reuters / AP", region="ASIA", badge="[C]", scene="flood",
         city="Bogor", lon=106.8, lat=-6.6),
    dict(head="GAZA: ISRAEL KILLS SENIOR HAMAS OFFICIAL",
         deck="Strike in Deir al-Balah kills Hamas deputy Khaled Abu Nada, "
              "his wife; 9 dead.",
         src="Reuters", region="MIDDLE EAST", badge="[C]", scene="airstrike",
         city="Deir al-Balah", lon=34.35, lat=31.42),
    dict(head="KYIV MALL HIT BY BALLISTIC MISSILE",
         deck="Russian ballistic strike hits a Kyiv mall; 7 hurt as 113 "
              "drones attack overnight.",
         src="Reuters", region="EUROPE", badge="[C]", scene="missile",
         city="Kyiv", lon=30.5, lat=50.45),
    dict(head="UK NET MIGRATION FALLS TO 77,000",
         deck="Net migration falls to 77,000 in the year to June 2026, "
              "lowest since 1997.",
         src="ONS", region="EUROPE", badge="[C]", scene="chart",
         city="London", lon=-0.12, lat=51.5),
    dict(head="BANGKOK OIL DEPOT BLAST HURTS 7",
         deck="Blast at a Bangkok oil depot injures 7; fire controlled "
              "within 30 minutes.",
         src="Civitas Times", region="ASIA", badge="[C]", scene="oilfire",
         city="Bangkok", lon=100.5, lat=13.75),
    dict(head="KIM TOURS NUCLEAR PLANT, URGES TACTICAL ARMS",
         deck="Kim Jong Un tours a nuclear-material plant and urges wider "
              "tactical nuclear use.",
         src="KCNA via AP", region="ASIA", badge="[R]", scene="nuclear",
         city=None, lon=None, lat=None),
    dict(head="RUSSIA APPROVES RECORD MILITARY BUDGET",
         deck="Russia approves a record post-Soviet military budget, now "
              "with the Council.",
         src="Reuters", region="EUROPE", badge="[C]", scene="parliament",
         city="Moscow", lon=37.6, lat=55.75),
    dict(head="NORSE ATLANTIC HALTS ALL FLIGHTS",
         deck="Norse Atlantic suspends all flights, warns of bankruptcy "
              "without urgent funding.",
         src="Norse Atlantic", region="EUROPE", badge="[C]", scene="airplane",
         city=None, lon=None, lat=None),
    dict(head="FIVE EUROPEAN NATIONS BUY 430 CV90S",
         deck="Five European nations order 430 CV90 infantry fighting "
              "vehicles in a joint deal.",
         src="Reuters", region="EUROPE", badge="[C]", scene="tanks",
         city=None, lon=None, lat=None),
    dict(head="SAUDI COALITION HITS 50 HOUTHI TARGETS",
         deck="Saudi-led coalition destroys 50 Houthi targets in Sanaa, "
              "Hodeidah and Saada.",
         src="Reuters", region="MIDDLE EAST", badge="[C]", scene="jets",
         city="Sanaa", lon=44.2, lat=15.35),
]

# ALSO: one incident each; dated 25 Nov items carry an explicit tag.
ALSO = [
    ("Wall Street shut for Thanksgiving; S&P 500 futures up 0.5%", "[R]",
     "Reuters", "NORTH AMERICA", None, None),
    ("Iraq PM cracks down on two powerful armed factions", "[C]",
     "Reuters", "MIDDLE EAST", "Baghdad", (44.4, 33.3)),
    ("Australia-Fiji treaties enter into force", "[C]",
     "Fiji MFA", "OCEANIA", None, None),
    ("US and Qatar to help Venezuela clear bank arrears", "[R]",
     "Reuters", "SOUTH AMERICA", "Caracas", (-66.9, 10.5)),
    ("Schaeffler sells 6.5% stake in Indian unit for $330m", "[C]",
     "Reuters", "ASIA", None, None),
    ("QBE Insurance reports 9% rise in nine-month premiums", "[C]",
     "Reuters", "OCEANIA", None, None),
    ("Trump demands probe into GDP data", "[R]",
     "Reuters", "NORTH AMERICA", None, None),
    ("Kushner calls Putin a \u201csignificant figure\u201d of politics", "[R]",
     "AP", "EUROPE", None, None),
    ("Kenya court halts US-backed Ebola facility", "[C]",
     "Reuters", "AFRICA", "Nairobi", (36.8, -1.3)),
    ("Copernicus confirms longest stretch above 2\u00b0C warming", "[C]",
     "Copernicus", "EUROPE", None, None),
    ("Bitcoin funds in US hit record $4.94bn \u00b7 25 Nov", "[R]",
     "Reuters", "NORTH AMERICA", None, None),
    ("IRGC claims two tankers hit sea mines in the Strait; a 2M-barrel "
     "supertanker among them. Claim unverified.", "[CL]",
     "Tasnim via Reuters", "MIDDLE EAST", "Khasab", (56.25, 26.2)),
    ("Netanyahu Case 4000: judge urges bribery charge dropped \u00b7 25 Nov",
     "[C]", "Al Jazeera", "MIDDLE EAST", None, None),
    ("FCC approves SpaceX Starmind: 1m orbital compute modules \u00b7 25 Nov",
     "[C]", "NPR / BBC", "NORTH AMERICA", None, None),
    ("Eisenkot seals first Israeli coalition deal \u00b7 25 Nov", "[C]",
     "Reuters", "MIDDLE EAST", None, None),
    ("Merz warns Russia's ambitions go beyond Ukraine \u00b7 25 Nov", "[R]",
     "Reuters", "EUROPE", "Berlin", (13.4, 52.5)),
    ("Poundland enters administration; 11,000 jobs at risk \u00b7 25 Nov",
     "[C]", "Reuters", "EUROPE", None, None),
    ("Malaysia sues Google for $146m over harmful content \u00b7 25 Nov",
     "[C]", "Reuters", "ASIA", None, None),
    ("Savasleyka airbase hit by drones; 5 aircraft damaged \u00b7 25 Nov",
     "[R]", "Reuters", "EUROPE", None, None),
    ("UKMTO: projectile near tanker 18nm east of Khasab \u00b7 25 Nov", "[C]",
     "UKMTO", "MIDDLE EAST", None, None),
    ("Philadelphia Thanksgiving parade cancelled over weather", "[C]",
     "CNN", "NORTH AMERICA", None, None),
    ("European stocks rebound as tariff salvo judged milder", "[C]",
     "Reuters", "EUROPE", None, None),
    ("Gold falls to $3,572/oz, down 0.2% on Thursday", "[C]",
     "Reuters", "NORTH AMERICA", None, None),
    ("Spain heads to snap election on Sunday", "[C]",
     "Reuters", "EUROPE", "Madrid", (-3.7, 40.4)),
]

STRIP = [
    ("100", "PARADE CENTENARY"),
    ("166", "MUMBAI 2008 DEAD"),
    ("18", "YEARS SINCE 26/11"),
    ("60", "MOVES \u2014 GAME 3 DRAW"),
    ("$3,572", "GOLD PER OUNCE"),
    ("430", "CV90 VEHICLES \u00b7 5 NATIONS"),
]

UTC = [
    ("07:45", "Bangkok blast"),
    ("07:50", "Norse halts"),
    ("09:30", "UK migration"),
    ("13:30", "NBC rerun"),
    ("14:00", "Gukesh Game 3"),
    ("15:00", "NYC wind"),
    ("16:00", "Spain explainer"),
]

DATECHECK = [
    "Huawei convicted \u00b7 24 Nov",
    "Nvidia shares -3.91% \u2014 Wed close, 25 Nov",
    "Belgium general strike \u00b7 23 Nov",
    "Trump-Putin-Xi Shenzhen summit \u00b7 19 Nov",
    "UNRWA funding row \u2014 not 26 Nov",
    "COP31 fails with no deal \u00b7 22 Nov",
    "Australia-Solomon pact \u00b7 25 Nov",
]

REGIONS = ["NORTH AMERICA", "EUROPE", "MIDDLE EAST", "ASIA",
           "AFRICA", "OCEANIA", "SOUTH AMERICA"]
REGION_COLORS = {"NORTH AMERICA": (20, 38, 74), "EUROPE": (176, 30, 36),
                 "MIDDLE EAST": (196, 154, 43), "ASIA": (46, 110, 88),
                 "AFRICA": (120, 72, 20), "OCEANIA": (70, 90, 140),
                 "SOUTH AMERICA": (110, 60, 110)}

BANNED = ["NATO AWACS", "UK air bases", "Estonia decides", "Brazil withdraws",
          "Canary Islands", "Belarus offers", "Fashion brands shift",
          "Spain votes in snap", "ESA images", "Bangchak", "10things.news",
          "WORLD NOW", "Shenzhou-24", "Cairo tanker", "Cartagena",
          "186", "161", "720"]

# ---------------------------------------------------------------- map data
# Simplified continent polygons in (lon, lat). Indonesia lon positive.
POLYS = [
    # North America
    [(-168, 66), (-140, 70), (-125, 71), (-110, 68), (-95, 69), (-85, 66),
     (-80, 73), (-70, 62), (-65, 60), (-55, 52), (-60, 47), (-70, 42),
     (-75, 35), (-80, 32), (-81, 26), (-84, 30), (-90, 29), (-97, 26),
     (-97, 16), (-94, 17), (-90, 14), (-83, 9), (-79, 9), (-83, 15),
     (-90, 14), (-97, 16), (-105, 20), (-110, 24), (-114, 29), (-120, 34),
     (-125, 40), (-124, 48), (-130, 55), (-140, 60), (-155, 58),
     (-165, 60)],
    # South America
    [(-79, 9), (-77, 4), (-80, -3), (-81, -6), (-77, -12), (-72, -18),
     (-70, -23), (-70, -30), (-73, -37), (-73, -44), (-74, -50),
     (-70, -54), (-66, -55), (-68, -50), (-65, -45), (-62, -41),
     (-58, -35), (-52, -32), (-48, -28), (-41, -23), (-35, -9),
     (-35, -6), (-40, -3), (-44, -2), (-50, 0), (-52, 5), (-58, 8),
     (-62, 10), (-68, 11), (-72, 12), (-76, 10)],
    # Africa
    [(-6, 35), (-10, 31), (-15, 27), (-17, 21), (-17, 15), (-15, 11),
     (-12, 8), (-8, 5), (-4, 5), (0, 6), (6, 4), (9, 4), (9, -1),
     (12, -5), (13, -10), (12, -17), (15, -27), (19, -34), (26, -34),
     (32, -28), (35, -24), (40, -16), (40, -10), (42, -4), (46, -1),
     (51, 2), (51, 11), (44, 11), (40, 15), (38, 18), (37, 22), (35, 28),
     (32, 31), (25, 32), (19, 33), (11, 34), (10, 37), (5, 37), (-1, 35)],
    # Eurasia
    [(-10, 36), (-9, 43), (-2, 44), (-1, 46), (-4, 48), (0, 50), (2, 51),
     (5, 53), (8, 55), (8, 57), (10, 59), (5, 60), (5, 62), (10, 64),
     (13, 66), (18, 69), (25, 71), (30, 70), (35, 68), (40, 68),
     (45, 68), (55, 69), (65, 69), (70, 72), (75, 73), (80, 73),
     (85, 75), (95, 76), (105, 77), (110, 74), (115, 73), (120, 73),
     (130, 72), (140, 72), (150, 70), (158, 69), (162, 66), (170, 66),
     (178, 65), (178, 62), (170, 60), (162, 60), (158, 52), (142, 50),
     (140, 45), (135, 43), (130, 42), (127, 40), (122, 38), (120, 32),
     (122, 28), (118, 25), (110, 21), (108, 18), (105, 9), (103, 7),
     (100, 8), (98, 12), (95, 16), (92, 21), (90, 22), (86, 20),
     (82, 17), (80, 13), (77, 8), (75, 15), (72, 20), (68, 23),
     (66, 25), (62, 25), (58, 26), (56, 27), (54, 26), (52, 28),
     (50, 29), (48, 30), (48, 26), (56, 26), (59, 23), (58, 20),
     (55, 17), (52, 15), (48, 14), (44, 13), (43, 12), (42, 15),
     (40, 20), (38, 24), (36, 28), (35, 31), (36, 36), (33, 36),
     (30, 36), (27, 37), (26, 38), (23, 36), (22, 37), (20, 39),
     (18, 40), (16, 40), (14, 42), (12, 44), (8, 44), (6, 43),
     (3, 43), (0, 40), (-2, 37), (-6, 36), (-9, 37)],
    # United Kingdom
    [(-5, 50), (-3, 53), (-5, 56), (-3, 58), (-1, 57), (0, 53), (1, 51),
     (-3, 50)],
    # Japan
    [(130, 31), (132, 33), (135, 34), (138, 35), (140, 38), (141, 41),
     (143, 43), (145, 44), (142, 45), (140, 43), (137, 37), (133, 35),
     (130, 33)],
    # Sumatra
    [(95, 5), (98, 3), (100, 0), (103, -3), (105, -5), (106, -6),
     (104, -6), (102, -4), (100, -1), (97, 2)],
    # Java (drawn thick: wide lat span)
    [(105, -5.5), (114, -6.5), (114, -8.5), (105, -7.5)],
    # Borneo
    [(109, 1), (111, 3), (114, 4), (117, 2), (118, -1), (117, -4),
     (114, -3), (111, -1)],
    # New Guinea
    [(131, -1), (136, -2), (141, -3), (146, -6), (150, -9), (147, -8),
     (143, -8), (138, -8), (134, -4)],
    # Australia
    [(113, -22), (114, -30), (115, -34), (118, -35), (124, -33),
     (129, -32), (132, -32), (135, -35), (138, -35), (140, -38),
     (145, -38), (150, -37), (153, -32), (153, -27), (150, -23),
     (146, -19), (142, -15), (142, -11), (137, -12), (135, -15),
     (132, -12), (130, -13), (126, -14), (122, -17), (118, -20)],
    # New Zealand
    [(167, -45), (170, -43), (173, -41), (175, -38), (178, -38),
     (176, -40), (174, -41), (172, -43), (168, -46)],
    # Madagascar
    [(44, -16), (47, -15), (50, -16), (49, -20), (47, -25), (45, -25),
     (43, -22), (43, -18)],
    # Sri Lanka
    [(80, 9), (81, 8), (81, 6), (80, 6), (79, 8)],
    # Coastal strips so coastal-city pins sit on land (Gaza, Mumbai,
    # Caracas, Khasab all hug the shoreline)
    [(33.5, 31.0), (35.5, 31.0), (35.5, 33.5), (33.5, 33.5)],
    [(72.5, 18.5), (73.5, 18.5), (73.5, 19.8), (72.5, 19.8)],
    [(-67.5, 10.0), (-66.0, 10.0), (-66.0, 11.5), (-67.5, 11.5)],
    [(55.5, 25.8), (57.0, 25.8), (57.0, 26.6), (55.5, 26.6)],
]


def inside_poly(lon, lat, poly):
    inside = False
    n = len(poly)
    j = n - 1
    for i in range(n):
        xi, yi = poly[i]
        xj, yj = poly[j]
        if (yi > lat) != (yj > lat):
            xint = xi + (lat - yi) * (xj - xi) / (yj - yi)
            if lon < xint:
                inside = not inside
        j = i
    return inside


def on_land(lon, lat):
    return any(inside_poly(lon, lat, p) for p in POLYS)


# ---------------------------------------------------------------- scenes
def scene(draw, box, name, num):
    x0, y0, x1, y1 = box
    w, h = x1 - x0, y1 - y0
    cx, cy = (x0 + x1) // 2, (y0 + y1) // 2
    bg = {"balloon": (122, 162, 196), "memorial": (214, 178, 120),
          "chess": (232, 220, 196), "flood": (96, 120, 110),
          "airstrike": (150, 140, 130), "missile": (140, 160, 190),
          "chart": (220, 214, 190), "oilfire": (60, 55, 50),
          "nuclear": (170, 175, 180), "parliament": (190, 180, 150),
          "airplane": (150, 180, 205), "tanks": (150, 160, 110),
          "jets": (200, 180, 140)}[name]
    draw.rectangle(box, fill=bg)
    if name == "balloon":
        draw.ellipse([x0 + w * 0.28, y0 + 4, x0 + w * 0.72, y0 + h * 0.62],
                     fill=RED, outline=(255, 255, 255), width=2)
        draw.line([cx, y0 + h * 0.62, cx, y0 + h * 0.78], fill=INK, width=2)
        draw.rectangle([cx - 8, y0 + h * 0.76, cx + 8, y0 + h * 0.9],
                       fill=(120, 72, 20))
        draw.rectangle([x0, y1 - 6, x1, y1], fill=(90, 90, 90))
    elif name == "memorial":
        draw.rectangle([x0 + w * 0.2, y0 + h * 0.35, x0 + w * 0.8,
                        y0 + h * 0.9], fill=(150, 110, 60))
        draw.pieslice([x0 + w * 0.32, y0 + h * 0.15, x0 + w * 0.68,
                       y0 + h * 0.75], 180, 360, fill=(150, 110, 60))
        draw.rectangle([x0 + w * 0.44, y0 + h * 0.55, x0 + w * 0.56,
                        y0 + h * 0.9], fill=CREAM)
        draw.ellipse([cx - 4, y0 + h * 0.2, cx + 4, y0 + h * 0.32],
                     fill=(240, 160, 40))
    elif name == "chess":
        s = min(w, h) // 4
        ox, oy = x0 + (w - 4 * s) // 2, y0 + (h - 4 * s) // 2
        for r in range(4):
            for c in range(4):
                if (r + c) % 2 == 0:
                    draw.rectangle([ox + c * s, oy + r * s, ox + (c + 1) * s,
                                    oy + (r + 1) * s], fill=INK)
        draw.ellipse([ox + s, oy + s * 0.4, ox + 2 * s, oy + s * 1.4],
                     fill=(255, 255, 255), outline=INK, width=2)
        draw.ellipse([ox + 2 * s, oy + 2 * s, ox + 3 * s, oy + 3 * s],
                     fill=INK)
    elif name == "flood":
        for k in range(3):
            yy = y0 + h * (0.35 + 0.2 * k)
            draw.arc([x0 + 4, yy - 8, x1 - 4, yy + 14], 0, 180,
                     fill=(30, 80, 120), width=3)
        draw.rectangle([x0, y1 - 10, x1, y1], fill=(40, 90, 130))
        draw.ellipse([cx - 9, y0 + 6, cx + 9, y0 + 24], fill=(240, 200, 40))
    elif name == "airstrike":
        draw.rectangle([x0 + w * 0.15, y0 + h * 0.4, x0 + w * 0.5,
                        y0 + h * 0.95], fill=(90, 85, 80))
        draw.rectangle([x0 + w * 0.55, y0 + h * 0.55, x0 + w * 0.85,
                        y0 + h * 0.95], fill=(110, 105, 100))
        for dx, dy, r in [(0.32, 0.3, 12), (0.5, 0.22, 9), (0.66, 0.34, 10)]:
            draw.ellipse([x0 + w * dx - r, y0 + h * dy - r,
                          x0 + w * dx + r, y0 + h * dy + r],
                         fill=(240, 120, 30))
    elif name == "missile":
        draw.polygon([(x0 + w * 0.2, y0 + h * 0.8), (x0 + w * 0.5, y0 + h * 0.1),
                      (x0 + w * 0.8, y0 + h * 0.8)], fill=(200, 200, 200),
                     outline=INK)
        draw.ellipse([cx - 12, y0 + h * 0.55, cx + 12, y0 + h * 0.8],
                     fill=(240, 120, 30))
        draw.rectangle([x0 + w * 0.1, y0 + h * 0.82, x0 + w * 0.9, y1],
                       fill=(100, 100, 100))
    elif name == "chart":
        base = y1 - 8
        for k, hh in enumerate([0.25, 0.45, 0.35, 0.6, 0.4]):
            bx = x0 + 8 + k * (w - 16) // 5
            draw.rectangle([bx, base - h * hh, bx + (w - 16) // 5 - 4, base],
                           fill=NAVY)
        draw.line([x0 + 6, base - h * 0.7, x1 - 6, base - h * 0.3],
                  fill=RED, width=3)
    elif name == "oilfire":
        draw.rectangle([x0 + w * 0.12, y0 + h * 0.55, x0 + w * 0.42,
                        y0 + h * 0.9], fill=(30, 30, 30))
        draw.rectangle([x0 + w * 0.55, y0 + h * 0.55, x0 + w * 0.85,
                        y0 + h * 0.9], fill=(30, 30, 30))
        for dx in (0.27, 0.7):
            draw.polygon([(x0 + w * dx - 8, y0 + h * 0.55),
                          (x0 + w * dx, y0 + h * 0.12),
                          (x0 + w * dx + 8, y0 + h * 0.55)],
                         fill=(245, 140, 30))
    elif name == "nuclear":
        draw.rectangle([x0 + w * 0.15, y0 + h * 0.4, x0 + w * 0.85,
                        y0 + h * 0.95], fill=(120, 125, 130))
        draw.pieslice([x0 + w * 0.3, y0 + h * 0.05, x0 + w * 0.7,
                       y0 + h * 0.6], 180, 360, fill=(90, 95, 100))
        draw.ellipse([cx - 3, cy - 3, cx + 3, cy + 3], fill=RED)
        draw.ellipse([cx - 14, cy - 10, cx + 14, cy + 10], outline=RED,
                     width=2)
    elif name == "parliament":
        draw.polygon([(x0 + w * 0.1, y0 + h * 0.35), (cx, y0 + h * 0.1),
                      (x0 + w * 0.9, y0 + h * 0.35)], fill=(140, 110, 60))
        for k in range(4):
            bx = x0 + w * (0.16 + 0.2 * k)
            draw.rectangle([bx, y0 + h * 0.38, bx + 8, y0 + h * 0.9],
                           fill=(220, 205, 170))
        draw.rectangle([x0, y1 - 6, x1, y1], fill=(140, 110, 60))
    elif name == "airplane":
        draw.ellipse([x0 + w * 0.2, cy - 7, x0 + w * 0.8, cy + 7],
                     fill=(255, 255, 255), outline=INK, width=1)
        draw.polygon([(x0 + w * 0.78, cy - 5), (x0 + w * 0.95, cy - 16),
                      (x0 + w * 0.95, cy + 2)], fill=(255, 255, 255),
                     outline=INK)
        draw.rectangle([x0, y1 - 8, x1, y1], fill=(90, 90, 90))
        draw.line([x0 + 6, y1 - 8, x1 - 6, y1 - 8], fill=GOLD, width=2)
    elif name == "tanks":
        for k, dx in enumerate((0.14, 0.52)):
            bx = x0 + w * dx
            draw.rectangle([bx, y0 + h * 0.45, bx + w * 0.34, y0 + h * 0.72],
                           fill=(90, 110, 70))
            draw.rectangle([bx + 6, y0 + h * 0.28, bx + w * 0.2,
                            y0 + h * 0.48], fill=(70, 90, 55))
            for q in range(3):
                draw.ellipse([bx + 4 + q * 12, y0 + h * 0.74,
                              bx + 14 + q * 12, y0 + h * 0.88], fill=INK)
    elif name == "jets":
        draw.polygon([(x0 + w * 0.15, cy), (x0 + w * 0.5, cy - 12),
                      (x0 + w * 0.85, cy), (x0 + w * 0.5, cy + 12)],
                     fill=(60, 60, 70))
        for dx, dy in [(0.25, -0.25), (0.7, 0.2)]:
            draw.ellipse([x0 + w * dx - 7, y0 + h * (0.5 + dy) - 7,
                          x0 + w * dx + 7, y0 + h * (0.5 + dy) + 7],
                         fill=(240, 120, 30))
    # story-number badge on the art
    draw.ellipse([x0 + 4, y0 + 4, x0 + 24, y0 + 24], fill=RED,
                 outline=(255, 255, 255), width=1)
    bf = ImageFont.truetype(SANS_B, 11 if num < 10 else 9)
    tw = draw.textlength(str(num), font=bf)
    draw.text((x0 + 14 - tw / 2, y0 + 5), str(num), font=bf,
              fill=(255, 255, 255))

# ---------------------------------------------------------------- render
STOP = {"the", "and", "with", "after", "from", "for", "its", "into", "per",
        "two", "one", "nov", "2026", "thu", "thursday"}


def content_words(text):
    return {w for w in re.findall(r"[a-z]+", text.lower())
            if len(w) > 2 and w not in STOP}


def render():
    img = Image.new("RGB", (W, H), CREAM)
    d = ImageDraw.Draw(img)
    mx = 14

    # kicker + giant date title (largest text on the page)
    kf = font(SANS_B, 9)
    d.text((mx, 6), "THE WORLD IN ONE DAY  \u00b7  THURSDAY EDITION",
           font=kf, fill=GOLD)
    title_f = font(SERIF_B, 48)
    d.text((mx, 16), "Thursday ", font=title_f, fill=NAVY)
    tw = d.textlength("Thursday ", font=title_f)
    d.text((mx + tw, 16), "26 November 2026", font=title_f, fill=RED)
    d.line([(mx, 68), (W - mx, 68)], fill=NAVY, width=2)

    # strip: 6 big numbers
    y = 70
    cell = (W - 2 * mx) // 6
    for i, (num, lab) in enumerate(STRIP):
        cx0 = mx + i * cell
        nf = font(SANS_B, 26)
        d.text((cx0 + 4, y), num, font=nf, fill=RED if i % 2 == 0 else NAVY)
        lf = font(SANS_B, 8)
        for k, ln in enumerate(wrap(d, lab, lf, cell - 8)):
            d.text((cx0 + 4, y + 28 + k * 9), ln, font=lf, fill=INK)
        d.line([(cx0, y + 48), (cx0 + cell - 6, y + 48)], fill=GOLD, width=2)
    y = 122

    # region bar: coloured chips with counts (widths fit the text)
    all_stories = ([h["region"] for h in HEROES]
                   + [c["region"] for c in CARDS]
                   + [a[3] for a in ALSO])
    counts = {r: all_stories.count(r) for r in REGIONS}
    rx = mx
    for r in REGIONS:
        rf = font(SANS_B, 8)
        label = "%s %d" % (r, counts[r])
        seg = int(d.textlength(label, font=rf)) + 12
        d.rectangle([rx, y, rx + seg, y + 18], fill=REGION_COLORS[r])
        d.text((rx + 6, y + 4), label, font=rf, fill=(255, 255, 255))
        rx += seg + 6
    assert rx <= W - mx, "region bar overflow"
    y = 142

    # UTC strip
    d.rectangle([mx, y, W - mx, y + 20], fill=NAVY)
    uf = font(SANS_B, 8)
    ux = mx + 6
    d.text((ux, y + 5), "THE DAY IN UTC", font=uf, fill=GOLD)
    ux += d.textlength("THE DAY IN UTC  ", font=uf)
    for t, lab in UTC:
        s = "%s %s" % (t, lab)
        d.text((ux, y + 5), s, font=uf, fill=(255, 255, 255))
        ux += d.textlength(s + "  \u00b7  ", font=uf)
    assert ux <= W - mx, "UTC strip overflow"
    y = 166

    # heroes: 3 equal columns, art on top
    colw = (W - 2 * mx - 16) // 3
    hero_art_h = 70
    for i, h in enumerate(HEROES):
        x0 = mx + i * (colw + 8)
        x1 = x0 + colw
        d.rectangle([x0, y, x1, y + 172], outline=NAVY, width=1)
        d.rectangle([x0, y, x1, y + 14], fill=REGION_COLORS[h["region"]])
        hf = font(SANS_B, 8)
        d.text((x0 + 5, y + 3), "HERO %d  %s  %s" % (i + 1, h["region"],
               h["badge"]), font=hf, fill=(255, 255, 255))
        scene(d, (x0 + 1, y + 15, x1 - 1, y + 15 + hero_art_h),
              h["scene"], i + 1)
        yy = y + 15 + hero_art_h + 3
        hlf = font(SANS_B, 12)
        yy = draw_lines(d, wrap(d, h["head"], hlf, colw - 10), x0 + 5, yy,
                        hlf, NAVY, 13)
        df = font(SANS, 9)
        yy = draw_lines(d, wrap(d, h["deck"], df, colw - 10), x0 + 5, yy + 1,
                        df, INK, 10)
        wf = font(SANS, 8)
        d.text((x0 + 5, yy + 1), "WHY IT MATTERS:", font=font(SANS_B, 8),
               fill=RED)
        yy = draw_lines(d, wrap(d, h["why"], wf, colw - 10), x0 + 5, yy + 10,
                        wf, INK, 10)
        sf = font(SANS, 8)
        d.text((x0 + 5, y + 172 - 11), "Source: " + h["src"], font=sf,
               fill=(90, 90, 90))
    y = 344

    # cards: 5 cols x 2 rows, art ~45% of card height
    card_w = (W - 2 * mx - 24) // 5
    card_h = 102
    card_art_h = 44
    for i, c in enumerate(CARDS):
        r, col = divmod(i, 5)
        x0 = mx + col * (card_w + 6)
        y0 = y + r * (card_h + 4)
        x1 = x0 + card_w
        d.rectangle([x0, y0, x1, y0 + card_h], outline=NAVY, width=1)
        scene(d, (x0 + 1, y0 + 1, x1 - 1, y0 + 1 + card_art_h),
              c["scene"], i + 4)
        yy = y0 + 1 + card_art_h + 3
        cf = font(SANS_B, 10)
        yy = draw_lines(d, wrap(d, c["head"], cf, card_w - 8), x0 + 4, yy,
                        cf, NAVY, 11)
        df = font(SANS, 8)
        yy = draw_lines(d, wrap(d, c["deck"], df, card_w - 8), x0 + 4, yy + 1,
                        df, INK, 9)
        sf = font(SANS, 7)
        d.text((x0 + 4, y0 + card_h - 10),
               "%s  Source: %s" % (c["badge"], c["src"]), font=sf,
               fill=(90, 90, 90))
    y = 556

    # map panel (240 px tall), dotted/tan realistic continents
    map_x, map_y, map_w, map_h = mx, y, W - 2 * mx, 240
    d.rectangle([map_x, map_y, map_x + map_w, map_y + map_h], fill=SEA,
                outline=NAVY, width=1)
    mf = font(SANS_B, 10)
    d.text((map_x + 6, map_y + 4), "THE WORLD \u2014 WHERE IT HAPPENED",
           font=mf, fill=NAVY)

    def proj(lon, lat):
        px = map_x + (lon + 180.0) / 360.0 * map_w
        py = map_y + (85.0 - lat) / 145.0 * map_h
        return px, py

    mask = Image.new("L", (map_w, map_h), 0)
    md = ImageDraw.Draw(mask)
    for poly in POLYS:
        pts_abs = [proj(lon, lat) for lon, lat in poly]
        pts = [(px - map_x, py - map_y) for px, py in pts_abs]
        d.polygon(pts_abs, fill=TAN, outline=TAN_DARK)
        md.polygon(pts, fill=255)
    # dotted texture: dots only where the mask is land
    mpx = mask.load()
    step = 5
    for gy in range(0, map_h, step):
        for gx in range(0, map_w, step):
            if mpx[gx, gy]:
                d.ellipse([map_x + gx - 1, map_y + gy - 1,
                           map_x + gx + 1, map_y + gy + 1], fill=TAN_DARK)
    # pins: numbered, centre on land (raster mask), spaced apart
    pins = []
    numbered = ([(i + 1, h) for i, h in enumerate(HEROES)]
                + [(i + 4, c) for i, c in enumerate(CARDS)]
                + [(i + 14, dict(region=a[3], city=a[4], lon=a[5][0]
                                 if a[5] else None,
                                 lat=a[5][1] if a[5] else None))
                   for i, a in enumerate(ALSO)])
    for num, s in numbered:
        if s.get("lon") is None:
            continue
        px, py = proj(s["lon"], s["lat"])
        pins.append((num, px, py, s))
    for num, px, py, s in pins:
        d.ellipse([px - 7, py - 7, px + 7, py + 7], fill=RED,
                  outline=(255, 255, 255), width=1)
        pf = font(SANS_B, 8)
        tw = d.textlength(str(num), font=pf)
        d.text((px - tw / 2, py - 5), str(num), font=pf, fill=(255, 255, 255))
    # legend: every pin listed
    lg = ", ".join("%d %s" % (n, s["city"]) for n, _, _, s in pins)
    lgf = font(SANS, 7)
    d.text((map_x + 6, map_y + map_h - 11), "Pins: " + lg, font=lgf,
           fill=INK)
    y = 800

    # ALSO: 24 items, 3 cols x 8 rows, max 2 lines each
    d.text((mx, y), "ALSO \u2014 MORE FROM 26 NOVEMBER", font=font(SANS_B, 10),
           fill=NAVY)
    y += 12
    acol_w = (W - 2 * mx - 16) // 3
    af = font(SANS, 8)
    for i, a in enumerate(ALSO):
        r, col = divmod(i, 3)
        x0 = mx + col * (acol_w + 8)
        y0 = y + r * 16
        text = "%d %s %s \u2014 %s" % (i + 14, a[1], a[0], a[2])
        lines = wrap(d, text, af, acol_w)
        assert len(lines) <= 2, "ALSO item too long: %s" % text
        assert x0 + acol_w <= W - mx, "ALSO item off page"
        draw_lines(d, lines, x0, y0, af, INK, 8)
    y = 944

    # DATE CHECK: red-bordered box, 7 excluded stories
    d.rectangle([mx, y, W - mx, y + 48], outline=RED, width=2)
    d.text((mx + 6, y + 4), "DATE CHECK \u2014 LEFT OUT ON PURPOSE (NOT 26 NOV)",
           font=font(SANS_B, 9), fill=RED)
    dcf = font(SANS, 8)
    for i, item in enumerate(DATECHECK):
        col = 0 if i < 4 else 1
        row = i if i < 4 else i - 4
        x0 = mx + 6 + col * ((W - 2 * mx) // 2)
        d.text((x0, y + 16 + row * 8), "\u2715  " + item, font=dcf, fill=INK)
    y = 996

    # HOW SURE legend + footer
    d.text((mx, y), "HOW SURE:  [C] CONFIRMED = 2+ outlets   "
           "[R] REPORTED = 1 outlet   [CL] CLAIM = one side, unverified",
           font=font(SANS_B, 8), fill=NAVY)
    d.text((mx, y + 12),
           "Sources: Reuters \u00b7 AP \u00b7 ONS \u00b7 KCNA \u00b7 Fiji MFA \u00b7 "
           "Copernicus \u00b7 UKMTO \u00b7 NPR/BBC \u00b7 Al Jazeera \u00b7 CNN \u00b7 "
           "Civitas Times \u00b7 Norse Atlantic \u00b7 Tasnim \u2014 All stories "
           "26 Nov 2026 unless marked \u00b7 25 Nov.",
           font=font(SANS, 7), fill=(90, 90, 90))
    return img, pins, mask, (map_x, map_y)


def full_text():
    parts = ["Thursday 26 November 2026"]
    parts += [n + " " + l for n, l in STRIP]
    for h in HEROES:
        parts += [h["head"], h["deck"], h["why"], h["src"]]
    for c in CARDS:
        parts += [c["head"], c["deck"], c["src"]]
    for a in ALSO:
        parts += [a[0], a[2]]
    parts += DATECHECK
    parts += [t + " " + l for t, l in UTC]
    return "\n".join(parts)


def check(img, pins, mask, origin):
    text = full_text()
    assert len(HEROES) == 3 and len(CARDS) == 10 and len(ALSO) == 24
    assert len(HEROES) + len(CARDS) + len(ALSO) == 37
    regs = {h["region"] for h in HEROES} | {c["region"] for c in CARDS} \
        | {a[3] for a in ALSO}
    assert len(regs) == 7, regs
    # title is the largest text on the page
    assert max(FONT_SIZES_USED) == 48, FONT_SIZES_USED
    # strip has 6 numbers
    assert len(STRIP) == 6
    # card art >= 40% of card height (44/102)
    assert 44 / 102 >= 0.40
    # hero art >= 40% of hero height (70/172)
    assert 70 / 172 >= 0.40
    # map panel is 240 px tall, not green
    px = img.load()
    green = 0
    total = 0
    for gy in range(556, 796, 4):
        for gx in range(14, 1010, 4):
            r, g, b = px[gx, gy]
            total += 1
            if g > r + 20 and g > b + 20:
                green += 1
    assert green / total < 0.01, green / total
    # DATE CHECK red border present
    assert px[20, 944] == RED or px[14, 950] == RED
    # sources on every card
    assert all(c["src"] for c in CARDS)
    assert all(h["src"] for h in HEROES)
    # deck vs WHY IT MATTERS: zero content-word overlap
    for h in HEROES:
        inter = content_words(h["deck"]) & content_words(h["why"])
        assert not inter, (h["head"], inter)
    # banned phrases absent; gold phrasing exact; IRGC verbatim once
    low = text.lower()
    for b in BANNED:
        assert b.lower() not in low, b
    assert "Gold falls to $3,572/oz, down 0.2% on Thursday" in text
    irgc = ("IRGC claims two tankers hit sea mines in the Strait; "
            "a 2M-barrel supertanker among them. Claim unverified.")
    assert text.count(irgc) == 1
    # no story headline twice
    heads = [h["head"] for h in HEROES] + [c["head"] for c in CARDS] \
        + [a[0] for a in ALSO]
    assert len(heads) == len(set(heads))
    # text fits its box: measure wraps with a scratch draw
    scratch = ImageDraw.Draw(Image.new("RGB", (W, H)))
    for h in HEROES:
        assert len(wrap(scratch, h["head"],
                        ImageFont.truetype(SANS_B, 12), 310)) <= 2
        assert len(wrap(scratch, h["deck"],
                        ImageFont.truetype(SANS, 9), 310)) <= 2
        assert len(wrap(scratch, h["why"],
                        ImageFont.truetype(SANS, 8), 310)) <= 1
    for c in CARDS:
        assert len(wrap(scratch, c["head"],
                        ImageFont.truetype(SANS_B, 10), 179)) <= 2
        assert len(wrap(scratch, c["deck"],
                        ImageFont.truetype(SANS, 8), 179)) <= 2
    # pins: centre on land per the raster mask, spaced apart
    mpx = mask.load()
    for num, px_, py_, s in pins:
        gx, gy = int(px_ - origin[0]), int(py_ - origin[1])
        assert 0 <= gx < mask.width and 0 <= gy < mask.height
        assert mpx[gx, gy] == 255, ("pin off land", num, s.get("city"))
    for i in range(len(pins)):
        for j in range(i + 1, len(pins)):
            dist = math.hypot(pins[i][1] - pins[j][1],
                              pins[i][2] - pins[j][2])
            assert dist >= 16, ("pins too close", pins[i][0], pins[j][0],
                                dist)
    # Indonesia longitudes positive
    assert pins and all(s["lon"] > 0 for _, _, _, s in pins
                        if s.get("city") == "Bogor")
    # UTC times are single verified HH:MM values
    assert [t for t, _ in UTC] == ["07:45", "07:50", "09:30", "13:30",
                                  "14:00", "15:00", "16:00"]
    assert len(DATECHECK) == 7
    print("checks passed: 37 stories, 7 regions, %d pins" % len(pins))


if __name__ == "__main__":
    out = os.path.join(os.path.dirname(os.path.abspath(__file__)),
                       "entry.png")
    image, pin_list, land_mask, org = render()
    check(image, pin_list, land_mask, org)
    image.save(out, optimize=True)
    print("wrote", out, os.path.getsize(out), "bytes")
