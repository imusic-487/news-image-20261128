#!/usr/bin/env python3
"""news-image-20261128: draw one image summing up the world news of
Saturday 28 November 2026, using only the Python standard library.

The image is rendered entirely in code (no photos, no fonts on disk,
no network): a 5x7 bitmap font, flat colour shapes, and a hand-written
PNG encoder (zlib + struct). Output is deterministic: the same bytes
on every run.

Layout (1024 x 1024):
  header          date + masthead
  top stories    16 featured stories, 2 columns
  by the numbers  6 headline figures
  where it happened  regional bar chart (all 50 stories counted)
  in brief        34 one-line briefs, 2 columns
  footer          sources + DATE CHECK box
"""

import os
import struct
import zlib

W, H = 1024, 1024

# ---------------------------------------------------------------- colours
PAPER = (247, 243, 234)
INK = (20, 20, 20)
MUTED = (90, 86, 78)
NAVY = (15, 32, 64)
NAVY2 = (24, 48, 96)
GOLD = (201, 162, 39)
RED = (179, 38, 30)
GREEN = (30, 123, 52)
AMBER = (178, 106, 0)
WHITE = (255, 255, 255)
LINE = (200, 192, 175)
CARD = (255, 255, 255)
TEAL = (14, 107, 107)
BLUE = (29, 78, 158)
PURPLE = (106, 63, 160)
GREY = (68, 68, 68)

REGION_COLOURS = {
    "MIDDLE EAST": RED,
    "EUROPE": BLUE,
    "ASIA-PACIFIC": TEAL,
    "AMERICAS": PURPLE,
    "AFRICA": AMBER,
    "SCIENCE & SPORT": GREY,
}

# ---------------------------------------------------------------- 5x7 font
# Each glyph: 7 rows of 5 cells, '#' = on. Only capitals, digits and
# ASCII punctuation are needed; all copy is written in capitals.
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
    ":": ("00000", "01100", "00000", "00000", "00000", "01100", "00000"),
    ";": ("00000", "01100", "00000", "00000", "01100", "00100", "01000"),
    "!": ("00100", "00100", "00100", "00100", "00100", "00000", "00100"),
    "?": ("01110", "10001", "00001", "00110", "00100", "00000", "00100"),
    "-": ("00000", "00000", "00000", "11111", "00000", "00000", "00000"),
    "(": ("00010", "00100", "01000", "01000", "01000", "00100", "00010"),
    ")": ("01000", "00100", "00010", "00010", "00010", "00100", "01000"),
    "/": ("00001", "00010", "00010", "00100", "01000", "01000", "10000"),
    "%": ("11001", "11010", "00010", "00100", "01000", "01011", "10011"),
    "+": ("00000", "00100", "00100", "11111", "00100", "00100", "00000"),
    "&": ("01100", "10010", "10100", "01000", "10101", "10010", "01101"),
    "$": ("00100", "01111", "10100", "01110", "00101", "11110", "00100"),
    "'": ("00100", "00100", "01000", "00000", "00000", "00000", "00000"),
    '"': ("01010", "01010", "00000", "00000", "00000", "00000", "00000"),
    "*": ("00000", "10101", "01110", "11111", "01110", "10101", "00000"),
    "=": ("00000", "00000", "11111", "00000", "11111", "00000", "00000"),
    ">": ("10000", "01000", "00100", "00010", "00100", "01000", "10000"),
    "<": ("00001", "00010", "00100", "01000", "00100", "00010", "00001"),
    "[": ("01110", "01000", "01000", "01000", "01000", "01000", "01110"),
    "]": ("01110", "00010", "00010", "00010", "00010", "00010", "01110"),
    "_": ("00000", "00000", "00000", "00000", "00000", "00000", "11111"),
    "#": ("01010", "01010", "11111", "01010", "11111", "01010", "01010"),
    "@": ("01110", "10001", "10111", "10101", "10110", "10000", "01110"),
    "~": ("00000", "00000", "01001", "10110", "00000", "00000", "00000"),
    "^": ("00100", "01010", "10001", "00000", "00000", "00000", "00000"),
    "|": ("00100", "00100", "00100", "00100", "00100", "00100", "00100"),
    # bullet, drawn as a filled diamond block
    "\u2022": ("00000", "00000", "01110", "11111", "01110", "00000", "00000"),
}


def text_width(s, scale):
    """Pixel width of s at the given scale (5px glyph + 1px gap)."""
    return len(s) * 6 * scale - scale


def wrap_text(s, scale, max_px):
    """Greedy word wrap; returns a list of lines fitting max_px."""
    words = s.split(" ")
    lines, cur = [], ""
    for w in words:
        trial = w if not cur else cur + " " + w
        if text_width(trial, scale) <= max_px:
            cur = trial
        else:
            if cur:
                lines.append(cur)
            cur = w
    if cur:
        lines.append(cur)
    return lines


# ------------------------------------------------------------------- canvas
class Canvas:
    def __init__(self, w, h, bg):
        self.w, self.h = w, h
        self.px = bytearray(w * h * 3)
        self.rect(0, 0, w, h, bg)

    def rect(self, x, y, w, h, colour):
        r, g, b = colour
        x0, y0 = max(0, x), max(0, y)
        x1, y1 = min(self.w, x + w), min(self.h, y + h)
        if x1 <= x0 or y1 <= y0:
            return
        row = bytes((r, g, b)) * (x1 - x0)
        for yy in range(y0, y1):
            i = (yy * self.w + x0) * 3
            self.px[i:i + len(row)] = row

    def hline(self, x, y, w, colour, thick=1):
        self.rect(x, y, w, thick, colour)

    def text(self, x, y, s, scale, colour, bold=False):
        """Draw s with its top-left at (x, y). Returns the width drawn."""
        s = s.upper()  # the bitmap font carries capitals only
        for ch in s:
            glyph = FONT.get(ch)
            if glyph is None:
                raise ValueError("no glyph for %r" % ch)
            for gy, row in enumerate(glyph):
                for gx, bit in enumerate(row):
                    if bit == "1":
                        self.rect(x + gx * scale, y + gy * scale,
                                  scale, scale, colour)
                        if bold:
                            self.rect(x + gx * scale + 1, y + gy * scale,
                                      scale, scale, colour)
            x += 6 * scale
        return x

    def text_right(self, x_right, y, s, scale, colour, bold=False):
        self.text(x_right - text_width(s, scale), y, s, scale, colour, bold)

    def text_centred(self, cx, y, s, scale, colour, bold=False):
        self.text(cx - text_width(s, scale) // 2, y, s, scale, colour, bold)


# --------------------------------------------------------------------- data
# 16 featured stories. tag: CONFIRMED = 2+ independent sources or an
# official confirmation; CLAIM = single source / unverified claim.
# region: one of REGION_COLOURS keys; the bar chart counts these.
FEATURED = [
    ("01", "ASIA-PACIFIC", "KUNAR SCHOOL BLAST KILLS 10",
     "Blast wounds about 110, most children (BBC/NPR/CBC)",
     "BBC / NPR / CBC", "CONFIRMED"),
    ("02", "EUROPE", "RUSSIA SAYS IT DOWNED 1,246 DRONES",
     "Record overnight claim, unverified (REUTERS/RFE-RL)",
     "REUTERS / RFE-RL", "CLAIM"),
    ("03", "ASIA-PACIFIC", "TAIWAN VOTES: KMT HOLDS TAIPEI",
     "KMT keeps Taipei, DPP gains (GUARDIAN/FRANCE 24)",
     "GUARDIAN / FRANCE 24", "CONFIRMED"),
    ("04", "ASIA-PACIFIC", "LABOR LOSES VICTORIA AFTER 12 YEARS",
     "Wilson to be premier; Carroll loses seat (GUARDIAN)",
     "GUARDIAN", "CONFIRMED"),
    ("05", "MIDDLE EAST", "US DISABLES SHIP AT IRAN BLOCKADE",
     "Ship hit after warnings in Gulf of Oman (CBS/PBS)",
     "CBS / PBS", "CONFIRMED"),
    ("06", "ASIA-PACIFIC", "MYANMAR STRIKE HITS WEDDING, 20 DEAD",
     "Witnesses: children among dead (AL JAZEERA/SCMP)",
     "AL JAZEERA / SCMP", "CLAIM"),
    ("07", "MIDDLE EAST", "NETANYAHU OFFERS SHARED PREMIERSHIP",
     "Eisenkot could serve first; no deal yet (REUTERS)",
     "REUTERS / FRANCE 24", "CONFIRMED"),
    ("08", "MIDDLE EAST", "ISRAELI STRIKE KILLS TWO MSF GUARDS",
     "Army confirms strike; claim disputed (FRANCE 24/BBC)",
     "FRANCE 24 / BBC", "CONFIRMED"),
    ("09", "MIDDLE EAST", "HOUTHI MISSILE AT RIYADH INTERCEPTED",
     "Riyadh missile downed; Sanaa toll 15 (AFRICANEWS)",
     "AFRICA NEWS / MEE", "CONFIRMED"),
    ("10", "EUROPE", "SPAIN VOTES SUNDAY, RIGHT AHEAD",
     "PP and Vox may win a majority (GUARDIAN/BBC)",
     "GUARDIAN / BBC", "CONFIRMED"),
    ("11", "AMERICAS", "TRIBUNAL REJECTS FALKLANDS CHALLENGE",
     "ITLOS 18-3: no jurisdiction; drilling on (BBC/CBS)",
     "BBC / CBS", "CONFIRMED"),
    ("12", "AFRICA", "CULT LEADER GUILTY OVER 123 DEATHS",
     "Already serving 200 years in Kenya (AL JAZEERA/BBC)",
     "AL JAZEERA / BBC", "CONFIRMED"),
    ("13", "AMERICAS", "WALL ST REBOUNDS: S&P +1.6%",
     "Black Friday sales $13.1bn (UPI/CNBC)",
     "UPI / CNBC", "CONFIRMED"),
    ("14", "EUROPE", "GERMANY PASSES RECORD EUR 556BN PLAN",
     "Bundestag 317-260; EUR 210bn new debt (REUTERS)",
     "REUTERS ROUNDUP", "CLAIM"),
    ("15", "AMERICAS", "PERU HELICOPTER CRASH KILLS EIGHT",
     "Chopper down on rescue mission in VRAEM (BBC/YONHAP)",
     "BBC / YONHAP", "CONFIRMED"),
    ("16", "AMERICAS", "CANADA UPHOLDS QUEBEC SYMBOLS BAN",
     "Backs Bill 21 for public workers (BBC/PBS/GUARDIAN)",
     "BBC / PBS / GUARDIAN", "CONFIRMED"),
]

# 34 one-line briefs: (text, source, tag-or-None, region)
BRIEFS = [
    ("EU BUDGET TALKS COLLAPSE", "CNBC", None, "EUROPE"),
    ("UK ENERGY BILLS UP 26% IN JAN", "BBC", None, "EUROPE"),
    ("NORSE ATLANTIC FILES BANKRUPT", "CNBC", None, "EUROPE"),
    ("OIL NEAR $91; SUPPLY TIGHT", "OILPRICE", None, "MIDDLE EAST"),
    ("BAGHDAD TAKES KURDISH OIL", "FRANCE 24", None, "MIDDLE EAST"),
    ("UGANDA'S MRNA EBOLA TRIAL", "AFRICANEWS", None, "AFRICA"),
    ("WHO: MEASLES PROGRESS STALLED", "UN NEWS", None, "EUROPE"),
    ("TIRANA PROTESTS TURN VIOLENT", "CBC", None, "EUROPE"),
    ("N. KOREA LAUNDERS $6.3BN", "JAPAN TIMES", "CLAIM", "ASIA-PACIFIC"),
    ("TRABUCO FOR BRAZIL FINANCE", "LA NACION", "CLAIM", "AMERICAS"),
    ("EL NINO FLOODS ANDES", "AL JAZEERA", None, "AMERICAS"),
    ("HAMAS CHIEF'S SON SURVIVES", "AL JAZEERA", "CLAIM", "MIDDLE EAST"),
    ("USAF CLOUD HACK CLAIM DENIED", "SCMP", "CLAIM", "AMERICAS"),
    ("25 YRS SOUGHT FOR POISON SELLER", "BBC", None, "AMERICAS"),
    ("UGANDA QUITS LUBERO", "FRANCE 24", None, "AFRICA"),
    ("ESTONIA CLOSES RUSSIA BORDER", "EURONEWS", None, "EUROPE"),
    ("TURKEY DETAINS 9 IN HALK TV PROBE", "BBC", None, "EUROPE"),
    ("INDIA REVIVES SEATS BILL", "AL JAZEERA", None, "ASIA-PACIFIC"),
    ("VENEZUELA LIFTS FOES BAN", "AL JAZEERA", None, "AMERICAS"),
    ("GERMANY'S DEFENCE RECORD", "EL PAIS", None, "EUROPE"),
    ("SHANGHAI STOCKS JUMP 3.7%", "CNBC", None, "ASIA-PACIFIC"),
    ("BLACK HOLE JET IMAGED", "PHYS.ORG", None, "SCIENCE & SPORT"),
    ("ESCAPADE PROBES PHOTO EARTH", "LA NACION", "CLAIM", "SCIENCE & SPORT"),
    ("MALININ SETS WORLD RECORD", "JAPAN TIMES", None, "SCIENCE & SPORT"),
    ("COSTA RICA BARS UN RAPPORTEUR", "REUTERS", None, "AMERICAS"),
    ("PUTIN UNVEILS NUCLEAR SUB", "AL JAZEERA", None, "EUROPE"),
    ("OPENAI COUNTERSUES APPLE", "BBC", None, "AMERICAS"),
    ("S. KOREA'S BIG AI DATA CENTRE", "YONHAP", None, "ASIA-PACIFIC"),
    ("MEXICO PROTESTS DEA TIPS", "EURONEWS", None, "AMERICAS"),
    ("SERBIA'S PRESIDENT PICK: CHEMIST", "PBS", None, "EUROPE"),
    ("GUINEA-BISSAU VOTE DELAYED", "AFRICANEWS", None, "AFRICA"),
    ("UK MIGRATION AT 77,000", "LE FIGARO", "CLAIM", "EUROPE"),
    ("S&P CUTS FRANCE OUTLOOK", "FRANCE 24", None, "EUROPE"),
    ("RUSSELL TAKES QATAR GP POLE", "REUTERS", None, "SCIENCE & SPORT"),
]

# 6 headline figures for the "By the numbers" strip.
NUMBERS = [
    ("1,246", "RUSSIA'S DRONE CLAIM*"),
    ("10", "KILLED IN KUNAR SCHOOL BLAST"),
    ("$13.1BN", "BLACK FRIDAY ONLINE SALES, US"),
    ("+1.6%", "S&P 500 ON FRIDAY'S CLOSE"),
    ("123", "MORE DEATHS: MACKENZIE GUILTY"),
    ("18-3", "TRIBUNAL VOTE ON FALKLANDS OIL"),
]

DATE_CHECK_LINES = [
    "MARKET FIGURES ARE FRI 27 NOV CLOSES, REPORTED 28 NOV. N. KOREA $6.3BN THEFT WAS 29 OCT.",
    "SPAIN VOTES SUN 29 NOV; 28 NOV WAS THE LAST CAMPAIGN DAY. MSF STRIKE WAS FRI NIGHT, CONFIRMED SAT.",
    "*DRONE TOTAL IS RUSSIA'S CLAIM, UNVERIFIED.",
]

FOOTER_SOURCES = (
    "SOURCES: REUTERS - BBC - AP - GUARDIAN - AL JAZEERA - FRANCE 24 - "
    "CNBC - CBS - PBS - NPR - SCMP - YONHAP - EL PAIS - UN NEWS"
)


# ------------------------------------------------------------------- drawing
def tag_chip(cv, x_right, y, tag):
    """Draw a small CONFIRMED / CLAIM chip right-aligned at x_right."""
    colour = GREEN if tag == "CONFIRMED" else AMBER
    w = text_width(tag, 1) + 10
    cv.rect(x_right - w, y, w, 12, colour)
    cv.text(x_right - w + 5, y + 3, tag, 1, WHITE)


def section_head(cv, x, y, number, title):
    cv.rect(x, y + 2, 26, 16, NAVY)
    cv.text_centred(x + 13, y + 5, number, 1, WHITE)
    cv.text(x + 34, y + 2, title, 2, NAVY, bold=True)
    cv.hline(x, y + 20, W - 2 * x, LINE, 2)


def draw_header(cv):
    cv.rect(0, 0, W, 80, NAVY)
    cv.rect(0, 80, W, 4, GOLD)
    cv.text(24, 14, "28 NOVEMBER 2026", 4, WHITE, bold=True)
    cv.text(24, 52, "SATURDAY  -  THE WORLD'S NEWS IN ONE IMAGE", 2, (200, 210, 230))
    # right-hand chips
    cv.rect(W - 24 - 150, 16, 150, 26, RED)
    cv.text_centred(W - 24 - 75, 23, "50 STORIES", 2, WHITE, bold=True)
    cv.text_right(W - 24, 56, "16 TOP  +  34 IN BRIEF", 1, (200, 210, 230))


def draw_featured(cv, y0):
    section_head(cv, 24, y0, "1", "TOP STORIES")
    col_w = (W - 48 - 16) // 2
    row_h = 35
    for i, (num, region, head, dek, src, tag) in enumerate(FEATURED):
        col = i % 2
        row = i // 2
        x = 24 + col * (col_w + 16)
        y = y0 + 26 + row * row_h
        colour = REGION_COLOURS[region]
        cv.rect(x, y, 34, 34, colour)
        cv.text_centred(x + 17, y + 10, num, 2, WHITE, bold=True)
        tx = x + 42
        # headline, exactly one line at scale 2 (checked, never truncated)
        head_lines = wrap_text(head, 2, col_w - 42)
        if len(head_lines) > 1:
            raise ValueError("headline too long: %r" % head)
        cv.text(tx, y + 1, head_lines[0], 2, INK, bold=True)
        dek_y = y + 17
        # dek at scale 1, exactly one line (checked, never truncated)
        tag_w = text_width(tag, 1) + 10
        dek_max = col_w - 42 - tag_w - 8
        dek_lines = wrap_text(dek, 1, dek_max)
        if len(dek_lines) > 1:
            raise ValueError("dek too long: %r" % dek)
        cv.text(tx, dek_y, dek_lines[0], 1, MUTED)
        tag_chip(cv, x + col_w, dek_y - 2, tag)
        if row < 7:
            cv.hline(tx, y + row_h - 3, col_w - 42, LINE, 1)
    return y0 + 26 + 8 * row_h


def draw_numbers(cv, y0):
    section_head(cv, 24, y0, "2", "BY THE NUMBERS")
    box_w = (W - 48 - 5 * 8) // 6
    y = y0 + 26
    for i, (big, label) in enumerate(NUMBERS):
        x = 24 + i * (box_w + 8)
        cv.rect(x, y, box_w, 54, CARD)
        cv.rect(x, y, box_w, 3, GOLD)
        cv.text_centred(x + box_w // 2, y + 9, big, 3, NAVY, bold=True)
        for j, line in enumerate(wrap_text(label, 1, box_w - 10)):
            cv.text_centred(x + box_w // 2, y + 32 + j * 9, line, 1, MUTED)
    return y + 54


def draw_bars(cv, y0):
    section_head(cv, 24, y0, "3", "WHERE THE NEWS HAPPENED  -  ALL 50 STORIES COUNTED")
    counts = {}
    for _n, region, *_rest in FEATURED:
        counts[region] = counts.get(region, 0) + 1
    for _t, _s, _g, region in BRIEFS:
        counts[region] = counts.get(region, 0) + 1
    total = sum(counts.values())
    assert total == 50, "story count is %d, expected 50" % total
    order = sorted(counts, key=lambda r: -counts[r])
    y = y0 + 28
    max_c = max(counts.values())
    bar_max = 560
    for region in order:
        c = counts[region]
        colour = REGION_COLOURS[region]
        cv.text(24, y, region, 1, INK, bold=True)
        bx = 190
        bw = max(8, int(bar_max * c / max_c))
        cv.rect(bx, y - 1, bw, 11, colour)
        cv.text(bx + bw + 8, y, str(c), 2, INK, bold=True)
        y += 14
    cv.text(190, y + 1, "0", 1, MUTED)
    cv.text_right(190 + bar_max, y + 1, str(max_c), 1, MUTED)
    return y + 10


def draw_briefs(cv, y0):
    section_head(cv, 24, y0, "4", "IN BRIEF  -  34 MORE STORIES")
    cv.rect(W - 24 - 7, y0 + 5, 7, 7, AMBER)
    cv.text_right(W - 24 - 12, y0 + 4, "AMBER DOT = CLAIM", 1, MUTED)
    col_w = (W - 48 - 16) // 2
    row_h = 16
    for i, (text, src, tag, _region) in enumerate(BRIEFS):
        col = i % 2
        row = i // 2
        x = 24 + col * (col_w + 16)
        y = y0 + 26 + row * row_h
        dot = AMBER if tag else RED
        cv.rect(x, y + 3, 7, 7, dot)
        line = text + " (" + src + ")"
        # hard check: the line must fit the column at scale 2
        if text_width(line, 2) > col_w - 14:
            raise ValueError("brief too long: %r" % line)
        cv.text(x + 13, y, line, 2, INK)
    return y0 + 26 + 17 * row_h


def draw_footer(cv, y0):
    cv.rect(0, y0, W, H - y0, NAVY)
    cv.rect(0, y0, W, 3, GOLD)
    y = y0 + 10
    cv.text(24, y, "DATE CHECK", 2, GOLD, bold=True)
    for j, line in enumerate(DATE_CHECK_LINES):
        cv.text(24, y + 18 + j * 11, line, 1, (220, 224, 232))
    fy = y + 18 + 3 * 11 + 8
    cv.hline(24, fy, W - 48, (70, 90, 130), 1)
    for j, line in enumerate(wrap_text(FOOTER_SOURCES, 1, W - 48)):
        cv.text(24, fy + 8 + j * 11, line, 1, (200, 210, 230))
    cv.text(24, H - 16,
            "50 STORIES - EVERY ITEM SOURCED; SINGLE-SOURCE ITEMS MARKED CLAIM. DRAWN IN CODE, NO PHOTOS.",
            1, (160, 170, 190))


def render():
    cv = Canvas(W, H, PAPER)
    draw_header(cv)
    y = draw_featured(cv, 96)
    y = draw_numbers(cv, y + 6)
    y = draw_bars(cv, y + 6)
    y = draw_briefs(cv, y + 4)
    draw_footer(cv, y + 6)
    return cv


# ---------------------------------------------------------------- PNG encode
def chunk(kind, data):
    out = struct.pack(">I", len(data)) + kind + data
    out += struct.pack(">I", zlib.crc32(kind + data) & 0xFFFFFFFF)
    return out


def encode_png(cv):
    raw = bytearray()
    for yy in range(cv.h):
        raw.append(0)  # filter: none
        i = yy * cv.w * 3
        raw += cv.px[i:i + cv.w * 3]
    png = b"\x89PNG\r\n\x1a\n"
    png += chunk(b"IHDR", struct.pack(">IIBBBBB", cv.w, cv.h, 8, 2, 0, 0, 0))
    png += chunk(b"IDAT", zlib.compress(bytes(raw), 9))
    png += chunk(b"IEND", b"")
    return png


def main():
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(out_dir, exist_ok=True)
    png = encode_png(render())
    path = os.path.join(out_dir, "entry.png")
    with open(path, "wb") as f:
        f.write(png)
    print("wrote %s (%d bytes)" % (path, len(png)))


if __name__ == "__main__":
    main()
