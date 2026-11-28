#!/usr/bin/env python3
"""news-image-20261128: one image summing up the world's news of
Saturday 28 November 2026.

Pure Python 3 standard library (zlib, struct, os). No network, no
dependencies. Draws a 1024x1024 newspaper poster with a hand-built
5x7 bitmap font and writes it to /output/entry.png (or the directory
named by MAKEFUN_OUTPUT_DIR). Deterministic: two runs write identical
bytes.

Every story on the poster happened, or was first reported, on
Saturday 28 November 2026, verified against the day's reporting
(Reuters, AP, BBC, AFP, Al Jazeera, The Guardian, CNBC, SCMP and the
day summaries at oneturn.news and horizonapp.link).
"""

import os
import struct
import zlib

W = 1024
H = 1024

# ---------------------------------------------------------------- font
# A 5x7 bitmap font, drawn from scratch for this entry. Each glyph is
# seven rows of five bits; "#" is ink, "." is empty. Only capitals,
# digits and a small punctuation set are needed: all poster text is
# set in capitals.
FONT = {
    "A": ("01110", "10001", "10001", "11111", "10001", "10001", "10001"),
    "B": ("11110", "10001", "10001", "11110", "10001", "10001", "11110"),
    "C": ("01110", "10001", "10000", "10000", "10000", "10001", "01110"),
    "D": ("11110", "10001", "10001", "10001", "10001", "10001", "11110"),
    "E": ("11111", "10000", "10000", "11110", "10000", "10000", "11111"),
    "F": ("11111", "10000", "10000", "11110", "10000", "10000", "10000"),
    "G": ("01110", "10001", "10000", "10111", "10001", "10001", "01111"),
    "H": ("10001", "10001", "10001", "11111", "10001", "10001", "10001"),
    "I": ("01110", "00100", "00100", "00100", "00100", "00100", "01110"),
    "J": ("00111", "00010", "00010", "00010", "00010", "10010", "01100"),
    "K": ("10001", "10010", "10100", "11000", "10100", "10010", "10001"),
    "L": ("10000", "10000", "10000", "10000", "10000", "10000", "11111"),
    "M": ("10001", "11011", "10101", "10101", "10001", "10001", "10001"),
    "N": ("10001", "11001", "10101", "10011", "10001", "10001", "10001"),
    "O": ("01110", "10001", "10001", "10001", "10001", "10001", "01110"),
    "P": ("11110", "10001", "10001", "11110", "10000", "10000", "10000"),
    "Q": ("01110", "10001", "10001", "10001", "10101", "10010", "01101"),
    "R": ("11110", "10001", "10001", "11110", "10100", "10010", "10001"),
    "S": ("01111", "10000", "10000", "01110", "00001", "00001", "11110"),
    "T": ("11111", "00100", "00100", "00100", "00100", "00100", "00100"),
    "U": ("10001", "10001", "10001", "10001", "10001", "10001", "01110"),
    "V": ("10001", "10001", "10001", "10001", "10001", "01010", "00100"),
    "W": ("10001", "10001", "10001", "10101", "10101", "10101", "01010"),
    "X": ("10001", "10001", "01010", "00100", "01010", "10001", "10001"),
    "Y": ("10001", "10001", "01010", "00100", "00100", "00100", "00100"),
    "Z": ("11111", "00001", "00010", "00100", "01000", "10000", "11111"),
    "0": ("01110", "10001", "10011", "10101", "11001", "10001", "01110"),
    "1": ("00100", "01100", "00100", "00100", "00100", "00100", "01110"),
    "2": ("01110", "10001", "00001", "00110", "01000", "10000", "11111"),
    "3": ("11111", "00010", "00100", "00010", "00001", "10001", "01110"),
    "4": ("00010", "00110", "01010", "10010", "11111", "00010", "00010"),
    "5": ("11111", "10000", "11110", "00001", "00001", "10001", "01110"),
    "6": ("00110", "01000", "10000", "11110", "10001", "10001", "01110"),
    "7": ("11111", "00001", "00010", "00100", "01000", "01000", "01000"),
    "8": ("01110", "10001", "10001", "01110", "10001", "10001", "01110"),
    "9": ("01110", "10001", "10001", "01111", "00001", "00010", "01100"),
    " ": ("00000", "00000", "00000", "00000", "00000", "00000", "00000"),
    ".": ("00000", "00000", "00000", "00000", "00000", "01100", "01100"),
    ",": ("00000", "00000", "00000", "00000", "01100", "00100", "01000"),
    "!": ("00100", "00100", "00100", "00100", "00100", "00000", "00100"),
    "?": ("01110", "10001", "00001", "00110", "00100", "00000", "00100"),
    "-": ("00000", "00000", "00000", "01110", "00000", "00000", "00000"),
    "'": ("00100", "00100", "01000", "00000", "00000", "00000", "00000"),
    '"': ("01010", "01010", "00000", "00000", "00000", "00000", "00000"),
    "(": ("00010", "00100", "01000", "01000", "01000", "00100", "00010"),
    ")": ("01000", "00100", "00010", "00010", "00010", "00100", "01000"),
    "/": ("00001", "00010", "00010", "00100", "01000", "01000", "10000"),
    "%": ("11001", "11010", "00010", "00100", "01000", "01011", "10011"),
    "$": ("00100", "01111", "10100", "01110", "00101", "11110", "00100"),
    "&": ("01100", "10010", "10100", "01000", "10101", "10010", "01101"),
    "+": ("00000", "00100", "00100", "01110", "00100", "00100", "00000"),
    "=": ("00000", "00000", "11111", "00000", "11111", "00000", "00000"),
    ":": ("00000", "01100", "00000", "00000", "00000", "01100", "00000"),
    ";": ("00000", "01100", "00000", "01100", "00100", "01000", "00000"),
    "#": ("01010", "01010", "11111", "01010", "11111", "01010", "01010"),
    "@": ("01110", "10001", "10111", "10101", "10110", "10000", "01110"),
    "_": ("00000", "00000", "00000", "00000", "00000", "00000", "11111"),
    "*": ("00000", "00100", "10101", "01110", "10101", "00100", "00000"),
    "|": ("00100", "00100", "00100", "00100", "00100", "00100", "00100"),
    "<": ("00010", "00100", "01000", "10000", "01000", "00100", "00010"),
    ">": ("01000", "00100", "00010", "00001", "00010", "00100", "01000"),
}

# Character cell: 5 px glyph + 1 px gap, 7 px tall.
def text_w(s, scale):
    return len(s) * 6 * scale - scale


def draw_text(px, s, x, y, scale, color):
    """Draw upper-case text left-aligned at (x, y). Unknown chars
    are skipped as blanks."""
    cx = x
    for ch in s.upper():
        glyph = FONT.get(ch)
        if glyph is not None:
            for row in range(7):
                bits = glyph[row]
                for col in range(5):
                    if bits[col] == "1":
                        fill_rect(px, cx + col * scale, y + row * scale,
                                  scale, scale, color)
        cx += 6 * scale
    return cx


def draw_text_center(px, s, cx, y, scale, color):
    draw_text(px, s, cx - text_w(s, scale) // 2, y, scale, color)


def wrap(s, max_chars):
    """Greedy word wrap to lines of at most max_chars characters."""
    lines, cur = [], ""
    for word in s.split(" "):
        if cur and len(cur) + 1 + len(word) > max_chars:
            lines.append(cur)
            cur = word
        else:
            cur = cur + " " + word if cur else word
    if cur:
        lines.append(cur)
    return lines

# ---------------------------------------------------------------- canvas
# Framebuffer: one bytearray of RGB triples, row-major.

def new_canvas(w, h, color):
    buf = bytearray(w * h * 3)
    r, g, b = color
    for i in range(0, len(buf), 3):
        buf[i] = r
        buf[i + 1] = g
        buf[i + 2] = b
    return buf


def set_px(px, x, y, color):
    if 0 <= x < W and 0 <= y < H:
        i = (y * W + x) * 3
        px[i], px[i + 1], px[i + 2] = color


def fill_rect(px, x, y, w, h, color):
    x0 = max(0, x)
    y0 = max(0, y)
    x1 = min(W, x + w)
    y1 = min(H, y + h)
    if x1 <= x0 or y1 <= y0:
        return
    r, g, b = color
    for yy in range(y0, y1):
        base = (yy * W + x0) * 3
        for xx in range(x0, x1):
            i = base + (xx - x0) * 3
            px[i] = r
            px[i + 1] = g
            px[i + 2] = b


def hline(px, x0, x1, y, color, thick=1):
    fill_rect(px, x0, y, x1 - x0, thick, color)


def vline(px, x, y0, y1, color, thick=1):
    fill_rect(px, x, y0, thick, y1 - y0, color)


def disc(px, cx, cy, r, color):
    """Filled circle."""
    for yy in range(cy - r, cy + r + 1):
        dx = int((r * r - (yy - cy) * (yy - cy)) ** 0.5)
        hline(px, cx - dx, cx + dx + 1, yy, color)


def poly(px, points, color):
    """Filled polygon from a list of (x, y) vertices."""
    if not points:
        return
    ys = [p[1] for p in points]
    for y in range(min(ys), max(ys) + 1):
        xs = []
        n = len(points)
        for i in range(n):
            x0, y0 = points[i]
            x1, y1 = points[(i + 1) % n]
            if (y0 <= y < y1) or (y1 <= y < y0):
                t = (y - y0) / (y1 - y0)
                xs.append(x0 + t * (x1 - x0))
        xs.sort()
        for j in range(0, len(xs) - 1, 2):
            hline(px, int(xs[j]), int(xs[j + 1]) + 1, y, color)


def burst(px, cx, cy, r_out, r_in, spikes, color):
    """Starburst: alternating outer/inner points around a centre."""
    import math
    pts = []
    for k in range(spikes * 2):
        ang = math.pi * k / spikes - math.pi / 2
        r = r_out if k % 2 == 0 else r_in
        pts.append((int(cx + r * math.cos(ang)), int(cy + r * math.sin(ang))))
    poly(px, pts, color)


# ---------------------------------------------------------------- PNG
def _chunk(kind, data):
    out = struct.pack(">I", len(data)) + kind + data
    out += struct.pack(">I", zlib.crc32(kind + data) & 0xFFFFFFFF)
    return out


def write_png(px, w, h, path):
    raw = bytearray()
    for y in range(h):
        raw.append(0)  # filter: none
        raw += px[y * w * 3:(y + 1) * w * 3]
    png = b"\x89PNG\r\n\x1a\n"
    png += _chunk(b"IHDR", struct.pack(">IIBBBBB", w, h, 8, 2, 0, 0, 0))
    png += _chunk(b"IDAT", zlib.compress(bytes(raw), 9))
    png += _chunk(b"IEND", b"")
    with open(path, "wb") as f:
        f.write(png)
    return len(png)

# ---------------------------------------------------------------- palette
PAPER = (246, 241, 227)   # warm newsprint cream
INK = (20, 20, 22)
NAVY = (18, 34, 66)
NAVY2 = (28, 52, 96)
RED = (178, 34, 34)
GOLD = (201, 138, 30)
TEAL = (14, 94, 94)
CREAM = (246, 241, 227)
GREY = (92, 88, 80)
DUSK1 = (214, 96, 44)    # explosion dusk sky, top
DUSK2 = (156, 58, 64)    # dusk sky, middle
DUSK3 = (74, 44, 78)     # dusk sky, low
MOUNT = (52, 38, 60)
FLAME = (255, 176, 32)
FLAME2 = (255, 112, 32)
SMOKE = (120, 110, 108)
WHITE = (255, 255, 255)

# ---------------------------------------------------------------- stories
# The day's climax: the blast beside a school in Kunar, Afghanistan.
CLIMAX_HEAD = "BLAST BESIDE A SCHOOL KILLS 10"
CLIMAX_SUB = "110 WOUNDED, MOSTLY CHILDREN - ASADABAD, KUNAR"

# By-the-numbers strip inside the climax panel: (big figure, label).
NUMBERS = [
    ("1,246", "UKRAINIAN DRONES RUSSIA SAYS IT DOWNED OVERNIGHT"),
    ("33", "CHINESE WARPLANES AROUND TAIWAN ON ELECTION DAY"),
    ("$13.1BN", "US ONLINE BLACK FRIDAY SPENDING, UP 11%"),
    ("+1.6%", "S&P 500 REBOUND AS AI FEARS EASE"),
    ("$90.84", "BRENT CRUDE A BARREL AMID HORMUZ STRAIN"),
    ("123", "MORE SHAKAHOLA DEATHS: MACKENZIE CONVICTED"),
]

# The story index: 4 columns x 12 stories. Each story is (headline,
# fact line). Every one happened or was first reported on 28 Nov 2026.
COLUMNS = [
    ("ASIA-PACIFIC", TEAL, [
        ("TAIWAN: KMT HOLDS TAIPEI",
         "DPP NEARLY DOUBLES ITS SEATS"),
        ("TAIWAN VOTES ON NUCLEAR POWER",
         "REFERENDUM ON NUCLEAR-FREE RULE"),
        ("CHINA SENDS 33 WARPLANES",
         "8 WARSHIPS AROUND TAIWAN TOO"),
        ("MYANMAR: WEDDING STRIKE KILLS ~20",
         "AIRSTRIKE HITS VENUE; CHILDREN DEAD"),
        ("AUSTRALIA: LABOR LOSES VICTORIA",
         "JESS WILSON TO BE PREMIER"),
        ("AUSTRALIA: STORMS FLOOD EAST COAST",
         "ROADS CUT IN NSW AND VICTORIA"),
        ("INDIA REVIVES SEATS BILL",
         "FASTER WOMEN'S QUOTA TOO"),
        ("JAPAN: BIRTHS RISE FOR FIRST TIME",
         "FIRST INCREASE IN 11 YEARS"),
        ("SOUTH KOREA BREAKS GROUND ON AI HUB",
         "MAJOR DATA CENTRE IN GANGWON"),
        ("NORTH KOREA, RUSSIA BOOST TIES",
         "JOINT PROJECTS AGREED IN PYONGYANG"),
        ("DENISOVAN REMAINS FOUND IN CHINA",
         "UNKNOWN LINEAGE REPORTED IN SOUTH"),
        ("SHANGHAI STOCKS JUMP 3.7%",
         "HANG SENG +2.1% AS AI HOPES RISE"),
    ]),
    ("EUROPE", NAVY2, [
        ("SPAIN VOTES IN SNAP ELECTION",
         "PP AND VOX MAY WIN A MAJORITY"),
        ("GERMANY PASSES RECORD BUDGET",
         "EURO 556BN FOR 2027, 317 TO 260"),
        ("GERMANY BOOSTS DEFENCE SPENDING",
         "LARGEST SINCE THE COLD WAR"),
        ("EU FAILS TO AGREE 2028-34 BUDGET",
         "EURO 64BN UKRAINE LOANS AT ISSUE"),
        ("FRANCE: S&P CUTS OUTLOOK",
         "A+ KEPT, OUTLOOK NOW NEGATIVE"),
        ("FRANCE IN RECESSION, Q3 WORSE",
         "Q3 FELL MORE THAN FIRST THOUGHT"),
        ("UK ENERGY BILLS TO RISE 26%",
         "JANUARY RISE FOR MILLIONS"),
        ("UK NET MIGRATION FALLS TO 77,000",
         "DOWN 60%; LOWEST IN ~30 YEARS"),
        ("UK PENSIONS DEPT HIT BY CYBER ATTACK",
         "SERVICES OFFLINE SINCE FRIDAY"),
        ("ESTONIA TO CLOSE RUSSIA BORDER",
         "ALL 5 CROSSINGS SHUT FROM 1 DEC"),
        ("ALBANIA: PROTESTS TURN VIOLENT",
         "THOUSANDS DEMAND PM RAMA RESIGNS"),
        ("SERBIA STUDENTS NAME CANDIDATE",
         "CHEMIST NOMINATED; VOTE 27 DEC"),
    ]),
    ("MIDEAST & AFRICA", RED, [
        ("US DISABLES SHIP BREACHING BLOCKADE",
         "PALAU-FLAGGED SHIP HIT OFF IRAN"),
        ("IRAN: DRONE DOWNED OVER HORMUZ",
         "US DENIES LINCOLN WAS HIT"),
        ("HOUTHIS FIRE AT RIYADH AGAIN",
         "3RD WEAPON FIRED IN 72 HOURS"),
        ("SAUDI STRIKES HIT SANAA",
         "15 WOUNDED; 11 KILLED, HOUTHI SAY"),
        ("GAZA: STRIKE KILLS 2 MSF STAFF",
         "MSF TOLL IN GAZA NOW 17"),
        ("HAMAS: CHIEF'S SON SURVIVED STRIKE",
         "IZZELDEEN AL-HAYYA ALIVE"),
        ("NETANYAHU OFFERS ROTATING PREMIER",
         "EISENKOT FIRST; NO ANSWER YET"),
        ("ITALY: IRANIAN DRONE KILLED 2",
         "UN CHIEF CONDEMNS THE ATTACK"),
        ("BAGHDAD TAKES KURDISH OIL",
         "FEDERAL CONTROL OF OIL, BORDERS"),
        ("KENYA: CULT LEADER CONVICTED",
         "GUILTY OVER 123 MORE DEATHS"),
        ("UGANDA STARTS EBOLA VACCINE TRIAL",
         "AFRICA'S FIRST MRNA EBOLA TRIAL"),
        ("UN: HUNGER TO DEEPEN IN 16 STATES",
         "SUDAN AND YEMEN AMONG HOTSPOTS"),
    ]),
    ("AMERICAS & WORLD", GOLD, [
        ("WALL ST REBOUNDS ON BLACK FRIDAY",
         "S&P 500 +1.6%; NASDAQ +2.31%"),
        ("BLACK FRIDAY ONLINE: $13.1BN",
         "US SPENDING UP 11% ON LAST YEAR"),
        ("US STORMS CUT POWER TO 700,000",
         "PARADE POSTPONED FOR FIRST TIME"),
        ("US AIR FORCE CLOUD 'HACKED'",
         "PENTAGON DENIES ANY BREACH"),
        ("OPENAI COUNTERSUES APPLE",
         "FIGHT OVER AI DEVICES"),
        ("ARGENTINA BANS MONEY PRINTING",
         "BARS CENTRAL BANK FUNDING GOVT"),
        ("ARGENTINA BANS GAMBLING ADS",
         "SENATE PASSES ONLINE BETTING LAW"),
        ("VENEZUELA TO REPEAL OFFICE BAN",
         "OPPOSITION MAY RUN AGAIN"),
        ("MEXICO COMPLAINS OVER DEA TIP LINES",
         "SHEINBAUM CALLS IT INTERFERENCE"),
        ("PERU: HELICOPTER CRASH KILLS 8",
         "RESCUE MISSION; PILOT SURVIVES"),
        ("EL NINO FLOODS HIT PERU, ECUADOR",
         "34 DEAD IN ECUADOR; 47,000 HIT"),
        ("CANADA UPHOLDS SYMBOLS BAN",
         "TOP COURT BACKS QUEBEC BILL 21"),
    ]),
]


# ---------------------------------------------------------------- layout
def draw_masthead(px):
    fill_rect(px, 0, 0, W, 88, NAVY)
    draw_text_center(px, "SATURDAY 28 NOVEMBER 2026", W // 2, 12, 5, CREAM)
    draw_text_center(px, "THE WORLD IN ONE DAY - 49 VERIFIED STORIES",
                     W // 2, 58, 2, GOLD)
    fill_rect(px, 0, 88, W, 4, RED)


def draw_climax(px):
    # Scene: dusk sky over Kunar's mountains, schoolhouse, explosion.
    x0, y0, x1, y1 = 12, 96, 640, 268
    fill_rect(px, x0, y0, x1 - x0, 54, DUSK1)
    fill_rect(px, x0, y0 + 54, x1 - x0, 50, DUSK2)
    fill_rect(px, x0, y0 + 104, x1 - x0, 40, DUSK3)
    fill_rect(px, x0, y1 - 28, x1 - x0, 28, (38, 30, 44))
    # Mountain ridges.
    poly(px, [(x0, y1 - 28), (140, 168), (260, 216), (380, 178),
              (500, 226), (x1, 190), (x1, y1 - 28)], MOUNT)
    poly(px, [(x0, y1 - 28), (90, 200), (210, 232), (330, 196),
              (470, 238), (x1, 210), (x1, y1 - 28)], (44, 32, 50))
    # Schoolhouse, left of the blast.
    fill_rect(px, 52, 214, 96, 26, (232, 214, 170))
    poly(px, [(44, 214), (100, 190), (156, 214)], (146, 52, 40))
    fill_rect(px, 64, 224, 12, 12, (40, 30, 26))
    fill_rect(px, 92, 224, 12, 12, (40, 30, 26))
    fill_rect(px, 122, 224, 12, 16, (40, 30, 26))
    # Smoke puffs rising from the blast.
    disc(px, 420, 128, 16, SMOKE)
    disc(px, 452, 108, 20, SMOKE)
    disc(px, 486, 128, 14, SMOKE)
    disc(px, 470, 88, 12, SMOKE)
    # Explosion burst.
    burst(px, 452, 196, 82, 36, 12, FLAME)
    burst(px, 452, 196, 52, 24, 10, FLAME2)
    disc(px, 452, 196, 20, (255, 224, 130))
    disc(px, 452, 196, 9, WHITE)
    # BREAKING tag.
    fill_rect(px, x0 + 10, y0 + 10, 108, 20, RED)
    draw_text(px, "BREAKING", x0 + 16, y0 + 16, 1, CREAM)
    # Headline band under the scene.
    fill_rect(px, x0, 268, x1 - x0, 84, NAVY)
    draw_text(px, CLIMAX_HEAD, x0 + 14, 280, 3, CREAM)
    draw_text(px, CLIMAX_SUB, x0 + 14, 318, 2, GOLD)
    # Right column: by the numbers.
    nx = 648
    fill_rect(px, nx, 96, 364, 256, PAPER)
    hline(px, nx, nx + 364, 96, NAVY, 3)
    draw_text(px, "BY THE NUMBERS", nx + 8, 106, 2, RED)
    hline(px, nx + 8, nx + 356, 128, (214, 208, 192), 2)
    y = 136
    for big, label in NUMBERS:
        draw_text(px, big, nx + 8, y + 2, 3, NAVY)
        lx = nx + 152
        for j, line in enumerate(wrap(label, 33)):
            draw_text(px, line, lx, y + 3 + j * 13, 1, INK)
        hline(px, nx + 8, nx + 356, y + 34, (226, 220, 206), 1)
        y += 37
    # Thin frame around the whole climax block.
    hline(px, 12, 1012, 96, NAVY, 2)
    hline(px, 12, 1012, 352, NAVY, 2)
    vline(px, 12, 96, 352, NAVY, 2)
    vline(px, 1010, 96, 352, NAVY, 2)


def draw_index(px):
    col_xs = [12, 264, 516, 768]
    col_w = 236
    for (title, color, stories), cx in zip(COLUMNS, col_xs):
        fill_rect(px, cx, 360, col_w, 24, color)
        tcol = NAVY if color == GOLD else CREAM
        draw_text_center(px, title, cx + col_w // 2, 366, 2, tcol)
        y = 388
        for head, fact in stories:
            fill_rect(px, cx, y + 4, 8, 8, color)
            draw_text(px, head, cx + 14, y + 4, 1, INK)
            draw_text(px, fact, cx + 14, y + 19, 1, GREY)
            hline(px, cx, cx + col_w, y + 36, (226, 220, 206), 1)
            y += 40


def draw_markets(px):
    fill_rect(px, 12, 880, 1000, 56, NAVY)
    draw_text_center(
        px, "S&P 500 7,297 +1.60% - NASDAQ 24,130 +2.31% - FTSE 100 10,699 +0.84%",
        W // 2, 890, 2, CREAM)
    draw_text_center(
        px, "DAX 25,441 +0.90% - NIKKEI 58,711 +2.11% - BRENT $90.84 - VIX 23.81 -11.16%",
        W // 2, 912, 2, GOLD)


def draw_footer(px):
    hline(px, 12, 1012, 944, (214, 208, 192), 2)
    draw_text_center(
        px, "ALL 49 STORIES HAPPENED OR WERE FIRST REPORTED ON SATURDAY 28 NOVEMBER 2026",
        W // 2, 956, 1, GREY)
    draw_text_center(
        px, "VERIFIED AGAINST REUTERS - AP - BBC - AFP - AL JAZEERA - THE GUARDIAN - CNBC - SCMP",
        W // 2, 972, 1, GREY)
    draw_text_center(
        px, "DAY SUMMARIES: ONETURN.NEWS - HORIZON - IQMIA - DRAWN ENTIRELY IN CODE, NO PHOTOGRAPHS",
        W // 2, 988, 1, GREY)


def build():
    px = new_canvas(W, H, PAPER)
    draw_masthead(px)
    draw_climax(px)
    draw_index(px)
    draw_markets(px)
    draw_footer(px)
    return px


def main():
    outdir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(outdir, exist_ok=True)
    px = build()
    path = os.path.join(outdir, "entry.png")
    size = write_png(px, W, H, path)
    print(f"wrote {path} ({size} bytes, {W}x{H})")


if __name__ == "__main__":
    main()
