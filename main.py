#!/usr/bin/env python3
"""World news image for Thursday 3 December 2026.

Pure standard-library generator: draws a 1024x1024 PNG with a small
built-in bitmap font and writes it to the output directory named by
MAKEFUN_OUTPUT_DIR (default /output). No network, no files read, no
dependence on the working directory. Output is deterministic.
"""
import json
import math
import os
import struct
import sys
import zlib

W = 1024
H = 1024

# Colours (RGB)
NAVY = (16, 36, 62)
NAVY2 = (24, 52, 88)
CREAM = (247, 243, 232)
PAPER = (255, 253, 247)
INK = (22, 26, 34)
MUTED = (92, 100, 114)
RED = (198, 40, 40)
GOLD = (232, 168, 32)
TEAL = (0, 128, 128)
GREEN = (46, 125, 50)
PURPLE = (106, 27, 154)
ORANGE = (230, 110, 20)
BLUE = (25, 90, 180)
PINK = (194, 24, 91)
BROWN = (121, 85, 72)
GREY_BG = (238, 235, 226)
LINE = (205, 200, 186)

FIELD_COLOURS = {
    "CONFLICT": RED,
    "CLIMATE": TEAL,
    "TECHNOLOGY": PURPLE,
    "MARKETS": ORANGE,
    "HUMANITARIAN": PINK,
    "DIPLOMACY": BLUE,
    "DISASTER": BROWN,
    "TRADE": GREEN,
    "ECONOMY": GOLD,
    "POLITICS": NAVY2,
    "MIGRATION": (0, 105, 146),
    "LAW": (69, 39, 160),
    "SOCIETY": (173, 20, 87),
    "NATURE": (56, 142, 60),
}

# 5x7 bitmap font, rows top to bottom, '1' = ink.
FONT = {
    "A": ("01110", "10001", "10001", "11111", "10001", "10001", "10001"),
    "B": ("11110", "10001", "10001", "11110", "10001", "10001", "11110"),
    "C": ("01110", "10001", "10000", "10000", "10000", "10001", "01110"),
    "D": ("11100", "10010", "10001", "10001", "10001", "10010", "11100"),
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
    "W": ("10001", "10001", "10001", "10101", "10101", "11011", "10001"),
    "X": ("10001", "01010", "00100", "00100", "00100", "01010", "10001"),
    "Y": ("10001", "01010", "00100", "00100", "00100", "00100", "00100"),
    "Z": ("11111", "00001", "00010", "00100", "01000", "10000", "11111"),
    "0": ("01110", "10001", "10011", "10101", "11001", "10001", "01110"),
    "1": ("00100", "01100", "00100", "00100", "00100", "00100", "01110"),
    "2": ("01110", "10001", "00001", "00110", "01000", "10000", "11111"),
    "3": ("11110", "00001", "00001", "01110", "00001", "00001", "11110"),
    "4": ("00010", "00110", "01010", "10010", "11111", "00010", "00010"),
    "5": ("11111", "10000", "11110", "00001", "00001", "10001", "01110"),
    "6": ("00110", "01000", "10000", "11110", "10001", "10001", "01110"),
    "7": ("11111", "00001", "00010", "00100", "01000", "01000", "01000"),
    "8": ("01110", "10001", "10001", "01110", "10001", "10001", "01110"),
    "9": ("01110", "10001", "10001", "01111", "00001", "00010", "01100"),
    " ": ("00000", "00000", "00000", "00000", "00000", "00000", "00000"),
    ".": ("00000", "00000", "00000", "00000", "00000", "01100", "01100"),
    ",": ("00000", "00000", "00000", "00000", "01100", "00100", "01000"),
    ":": ("00000", "01100", "01100", "00000", "01100", "01100", "00000"),
    ";": ("00000", "01100", "01100", "00000", "01100", "00100", "01000"),
    "-": ("00000", "00000", "00000", "01110", "00000", "00000", "00000"),
    "'": ("00100", "00100", "01000", "00000", "00000", "00000", "00000"),
    "%": ("11001", "11010", "00010", "00100", "01000", "01011", "10011"),
    "$": ("00100", "01111", "10100", "01110", "00101", "11110", "00100"),
    "+": ("00000", "00100", "00100", "01110", "00100", "00100", "00000"),
    "/": ("00001", "00010", "00010", "00100", "01000", "01000", "10000"),
    "(": ("00010", "00100", "01000", "01000", "01000", "00100", "00010"),
    ")": ("01000", "00100", "00010", "00010", "00010", "00100", "01000"),
    "&": ("01100", "10010", "10100", "01000", "10101", "10010", "01101"),
    "!": ("00100", "00100", "00100", "00100", "00100", "00000", "00100"),
    "?": ("01110", "10001", "00001", "00110", "00100", "00000", "00100"),
    "=": ("00000", "00000", "11111", "00000", "11111", "00000", "00000"),
    ">": ("01000", "00100", "00010", "00001", "00010", "00100", "01000"),
    "<": ("00010", "00100", "01000", "10000", "01000", "00100", "00010"),
    "#": ("01010", "01010", "11111", "01010", "11111", "01010", "01010"),
    "*": ("00000", "10101", "01110", "10101", "00000", "00000", "00000"),
}


class Canvas:
    def __init__(self, width, height, colour):
        self.w = width
        self.h = height
        self.px = bytearray(bytes(colour) * (width * height))

    def set(self, x, y, colour):
        if 0 <= x < self.w and 0 <= y < self.h:
            i = (y * self.w + x) * 3
            self.px[i:i + 3] = bytes(colour)

    def rect(self, x, y, w, h, colour):
        x0 = max(0, x)
        y0 = max(0, y)
        x1 = min(self.w, x + w)
        y1 = min(self.h, y + h)
        if x1 <= x0 or y1 <= y0:
            return
        row = bytes(colour) * (x1 - x0)
        for yy in range(y0, y1):
            i = (yy * self.w + x0) * 3
            self.px[i:i + len(row)] = row

    def border(self, x, y, w, h, colour, t=2):
        self.rect(x, y, w, t, colour)
        self.rect(x, y + h - t, w, t, colour)
        self.rect(x, y, t, h, colour)
        self.rect(x + w - t, y, t, h, colour)

    def line(self, x0, y0, x1, y1, colour, t=2):
        dx = abs(x1 - x0)
        dy = -abs(y1 - y0)
        sx = 1 if x0 < x1 else -1
        sy = 1 if y0 < y1 else -1
        err = dx + dy
        x, y = x0, y0
        while True:
            self.rect(x - t // 2, y - t // 2, t, t, colour)
            if x == x1 and y == y1:
                break
            e2 = 2 * err
            if e2 >= dy:
                err += dy
                x += sx
            if e2 <= dx:
                err += dx
                y += sy

    def circle(self, cx, cy, r, colour, fill=True, t=2):
        for yy in range(cy - r, cy + r + 1):
            for xx in range(cx - r, cx + r + 1):
                d2 = (xx - cx) * (xx - cx) + (yy - cy) * (yy - cy)
                if fill:
                    if d2 <= r * r:
                        self.set(xx, yy, colour)
                else:
                    if (r - t) * (r - t) <= d2 <= r * r:
                        self.set(xx, yy, colour)

    def polygon(self, points, colour):
        ys = [p[1] for p in points]
        for yy in range(min(ys), max(ys) + 1):
            nodes = []
            n = len(points)
            for i in range(n):
                x0, y0 = points[i]
                x1, y1 = points[(i + 1) % n]
                if y0 == y1:
                    continue
                if min(y0, y1) <= yy < max(y0, y1):
                    nodes.append(x0 + (yy - y0) * (x1 - x0) / (y1 - y0))
            nodes.sort()
            for i in range(0, len(nodes) - 1, 2):
                self.rect(int(nodes[i]), yy, int(nodes[i + 1]) - int(nodes[i]) + 1, 1, colour)

    def text(self, x, y, s, scale, colour, bold=False):
        cx = x
        for ch in s.upper():
            glyph = FONT.get(ch, FONT["?"])
            for gy, row in enumerate(glyph):
                for gx, bit in enumerate(row):
                    if bit == "1":
                        self.rect(cx + gx * scale, y + gy * scale, scale, scale, colour)
                        if bold:
                            self.rect(cx + gx * scale + 1, y + gy * scale, scale, scale, colour)
            cx += 6 * scale
        return cx - x

    def text_width(self, s, scale):
        return len(s) * 6 * scale

    def text_centred(self, cx, y, s, scale, colour, bold=False):
        w = self.text_width(s, scale)
        return self.text(cx - w // 2, y, s, scale, colour, bold)


def wrap(s, max_chars):
    words = s.split()
    lines = []
    cur = ""
    for word in words:
        trial = word if not cur else cur + " " + word
        if len(trial) <= max_chars:
            cur = trial
        else:
            if cur:
                lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    return lines


GLYPH_H = 7


def line_height(scale, leading=4):
    """Vertical advance for one text line: glyph height plus leading."""
    return GLYPH_H * scale + leading


def wrapped_lines(s, max_chars, max_lines, label):
    """Wrap text for a fixed card box; never silently truncate a story."""
    lines = wrap(s, max_chars)
    if len(lines) > max_lines:
        raise ValueError("%s needs %d lines, box allows %d" % (label, len(lines), max_lines))
    return lines

DATE_LABEL = "THURSDAY 3 DECEMBER 2026"
DATE_SHORT = "3 DEC 2026"

# Every story below was reported on 3 December 2026 (UTC day, any time
# zone). Sources are the wire or official body named in the badge.
# Stories 1-13 are drawn cards; 14-33 are one-line briefs.
STORIES = [
    {"n": 1, "drawn": True, "lead": True, "icon": "building", "region": "EUROPE", "field": "CONFLICT",
     "head": "KYIV MALL HIT AGAIN",
     "detail": "KYIV MALL HIT AGAIN AS DAYTIME STRIKES ENTER DAY 3; 4 KILLED.",
     "source": "AP/REUTERS", "status": "CONFIRMED", "utc": "", "lon": 30.5, "lat": 50.4},
    {"n": 2, "drawn": True, "lead": True, "icon": "chip", "region": "NORTH AMERICA", "field": "TECHNOLOGY",
     "head": "NVIDIA CHIPS SMUGGLED",
     "detail": "HUANG TOLD SENATORS SMUGGLED NVIDIA COMPUTERS REACHED CHINA.",
     "source": "SENATE", "status": "TESTIMONY", "utc": "", "lon": -88.0, "lat": 44.0},
    {"n": 3, "drawn": True, "lead": True, "icon": "boat", "region": "AFRICA", "field": "MIGRATION",
     "head": "100+ DEAD OFF MAURITANIA",
     "detail": "A BOAT FROM SENEGAL SANK OFF MAURITANIA; OVER 100 DIED, TOLL RISING.",
     "source": "REUTERS+AP", "status": "REPORTED", "utc": "", "lon": -17.0, "lat": 20.8},
    {"n": 4, "drawn": True, "lead": False, "icon": "wave", "region": "GLOBAL", "field": "CLIMATE",
     "head": "NOVEMBER PAST 2C",
     "detail": "NOVEMBER FIRST ABOVE 2C ON RECORD; EL NINO CITED.",
     "source": "WMO", "status": "DATA", "utc": "", "lon": -160.0, "lat": -5.0},
    {"n": 5, "drawn": True, "lead": False, "icon": "burst", "region": "MIDDLE EAST", "field": "CONFLICT",
     "head": "4 SYRIAN OFFICERS KILLED",
     "detail": "4 SYRIAN OFFICERS DIED; ACCOUNTS CLASH ON CAUSE.",
     "source": "AP", "status": "DISPUTED", "utc": "", "lon": 46.7, "lat": 24.6},
    {"n": 6, "drawn": True, "lead": False, "icon": "scales", "region": "NORTH AMERICA", "field": "LAW",
     "head": "COURT DOUBTS RIFLE BANS",
     "detail": "JUDGES DOUBT AR-15 RIFLE BANS AT COURT HEARING.",
     "source": "REUTERS", "status": "HEARING", "utc": "", "lon": -77.0, "lat": 38.9},
    {"n": 7, "drawn": True, "lead": False, "icon": "train", "region": "ASIA", "field": "DIPLOMACY",
     "head": "KIM ENDS CHINA VISIT",
     "detail": "KIM ENDS CHINA VISIT; FIRST SUCH VISIT IN 44 YRS.",
     "source": "REUTERS", "status": "CONFIRMED", "utc": "", "lon": 117.2, "lat": 39.1},
    {"n": 8, "drawn": True, "lead": False, "icon": "tent", "region": "MIDDLE EAST", "field": "HUMANITARIAN",
     "head": "GAZA: 500 IN 60 DAYS",
     "detail": "500 DEAD IN 60 DAYS; RAINS FLOOD GAZA TENTS.",
     "source": "AP+REUTERS", "status": "ANNOUNCED", "utc": "", "lon": 34.3, "lat": 28.5},
    {"n": 9, "drawn": True, "lead": False, "icon": "flood", "region": "ASIA", "field": "DISASTER",
     "head": "NEPAL: 3,915 DEAD",
     "detail": "NEPAL DECLARED 3,915 FLOOD MISSING NOW DEAD.",
     "source": "AP+REUTERS", "status": "OFFICIAL", "utc": "", "lon": 85.3, "lat": 27.7},
    {"n": 10, "drawn": True, "lead": False, "icon": "flag", "region": "CARIBBEAN", "field": "CONFLICT",
     "head": "TROOPS RETAKE CARREFOUR",
     "detail": "TROOPS RETAKE BASE AT CARREFOUR, NOW CONFIRMED.",
     "source": "REUTERS+AP", "status": "CONFIRMED", "utc": "", "lon": -72.4, "lat": 18.5},
    {"n": 11, "drawn": True, "lead": False, "icon": "sun", "region": "AFRICA", "field": "HUMANITARIAN",
     "head": "FAMINE WARNINGS FLASH RED",
     "detail": "UN WARNS SUDAN AND SOMALIA FACE FAMINE RISK.",
     "source": "UN", "status": "WARNING", "utc": "", "lon": 32.5, "lat": 15.6},
    {"n": 12, "drawn": True, "lead": False, "icon": "doc", "region": "EUROPE", "field": "SOCIETY",
     "head": "VATICAN: 24,000 CASES",
     "detail": "REPORT COUNTS 24,000 NUNS AND FRIARS ABUSED.",
     "source": "F24", "status": "REPORT", "utc": "17:45", "lon": 12.5, "lat": 41.9},
    {"n": 13, "drawn": True, "lead": False, "icon": "bridge", "region": "NORTH AMERICA", "field": "NATURE",
     "head": "WILDLIFE CROSSING OPENS",
     "detail": "LA WILDLIFE CROSSING, $114M, OPENS TO ANIMALS.",
     "source": "BBC+AP", "status": "OPENED", "utc": "", "lon": -118.7, "lat": 34.1},
    {"n": 14, "drawn": False, "lead": False, "icon": "chart", "region": "GLOBAL", "field": "MARKETS",
     "head": "BITCOIN FALLS 14%", "detail": "TO ABOUT $52K AFTER NSA WARNING",
     "source": "REUTERS", "status": "MARKET", "utc": "", "lon": -35.0, "lat": 15.0},
    {"n": 15, "drawn": False, "lead": False, "icon": "scales", "region": "NORTH AMERICA", "field": "TRADE",
     "head": "TARIFF SUIT $31B", "detail": "REFUNDS SOUGHT; TARIFF RULED ILLEGAL",
     "source": "REUTERS", "status": "FILED", "utc": "18:19", "lon": -87.6, "lat": 41.9},
    {"n": 16, "drawn": False, "lead": False, "icon": "percent", "region": "NORTH AMERICA", "field": "ECONOMY",
     "head": "TRUMP: CUT RATES", "detail": "SPOKE WITH FED CHAIR WARSH",
     "source": "REUTERS", "status": "STATEMENT", "utc": "20:07", "lon": -73.0, "lat": 33.5},
    {"n": 17, "drawn": False, "lead": False, "icon": "flag", "region": "AFRICA", "field": "POLITICS",
     "head": "SA COALITION RISK", "detail": "RAMAPHOSA: BALL IN DA COURT",
     "source": "REUTERS", "status": "REPORTED", "utc": "12:50", "lon": 28.2, "lat": -25.7},
    {"n": 18, "drawn": False, "lead": False, "icon": "plane", "region": "SOUTH AMERICA", "field": "ECONOMY",
     "head": "BRAZIL AID $540M", "detail": "LULA SIGNS AIRLINE SUPPORT",
     "source": "REUTERS", "status": "SIGNED", "utc": "22:54", "lon": -52.0, "lat": -10.0},
    {"n": 19, "drawn": False, "lead": False, "icon": "doc", "region": "ASIA", "field": "TRADE",
     "head": "ISRAEL-INDIA FTA", "detail": "FTA TALKS RESUME IN JERUSALEM",
     "source": "REUTERS", "status": "ANNOUNCED", "utc": "14:45", "lon": 35.2, "lat": 34.5},
    {"n": 20, "drawn": False, "lead": False, "icon": "flag", "region": "EUROPE", "field": "DIPLOMACY",
     "head": "ENVOYS SUMMONED", "detail": "UK, FRANCE ENVOYS SUMMONED",
     "source": "REUTERS", "status": "REPORTED", "utc": "", "lon": 37.6, "lat": 55.8},
    {"n": 21, "drawn": False, "lead": False, "icon": "doc", "region": "NORTH AMERICA", "field": "POLITICS",
     "head": "EPSTEIN VOTE", "detail": "SENATE VOTES TO FORCE RELEASE",
     "source": "REUTERS", "status": "VOTED", "utc": "", "lon": -77.0, "lat": 38.9},
    {"n": 22, "drawn": False, "lead": False, "icon": "chip", "region": "ASIA", "field": "TECHNOLOGY",
     "head": "INDIA AI LAB PLAN", "detail": "ANTHROPIC LAB OPENS EARLY 2027",
     "source": "REUTERS", "status": "ANNOUNCED", "utc": "12:10", "lon": 77.2, "lat": 28.6},
    {"n": 23, "drawn": False, "lead": False, "icon": "chart", "region": "SOUTH AMERICA", "field": "ECONOMY",
     "head": "BRAZIL OUTPUT DIP", "detail": "OCTOBER OUTPUT FALLS 0.2%",
     "source": "REUTERS", "status": "DATA", "utc": "13:23", "lon": -46.6, "lat": -23.5},
    {"n": 24, "drawn": False, "lead": False, "icon": "percent", "region": "AFRICA", "field": "ECONOMY",
     "head": "CAMEROON GAP $6B", "detail": "2027 FINANCING NEEDS CLIMB",
     "source": "REUTERS", "status": "FORECAST", "utc": "17:47", "lon": 11.5, "lat": 3.9},
    {"n": 25, "drawn": False, "lead": False, "icon": "flag", "region": "EUROPE", "field": "DIPLOMACY",
     "head": "GERMANY PROTESTS", "detail": "SUMMONS RUSSIA ENVOY ON KYIV",
     "source": "REUTERS", "status": "CONFIRMED", "utc": "", "lon": 13.4, "lat": 52.5},
    {"n": 26, "drawn": False, "lead": False, "icon": "chart", "region": "ASIA", "field": "MARKETS",
     "head": "KOSPI +3.2% RALLY", "detail": "NIKKEI +1.6% ON CHIP BUYING",
     "source": "AP", "status": "MARKET", "utc": "", "lon": 127.0, "lat": 37.5},
    {"n": 27, "drawn": False, "lead": False, "icon": "flag", "region": "EUROPE", "field": "POLITICS",
     "head": "NOBEL CHAIR OUT", "detail": "NORWAY DROPS PEACE PRIZE CHIEF",
     "source": "BBC", "status": "CONFIRMED", "utc": "", "lon": 10.7, "lat": 59.9},
    {"n": 28, "drawn": False, "lead": False, "icon": "plane", "region": "SOUTH AMERICA", "field": "POLITICS",
     "head": "GONZALEZ RETURNS", "detail": "VENEZUELA EXILE ENDS AFTER 2 YEARS",
     "source": "NYT", "status": "REPORTED", "utc": "19:18", "lon": -66.9, "lat": 10.5},
    {"n": 29, "drawn": False, "lead": False, "icon": "flag", "region": "EUROPE", "field": "DIPLOMACY",
     "head": "RUBIO WARNS NATO", "detail": "DOUBTS RUSSIA READY FOR PEACE",
     "source": "AP", "status": "REPORTED", "utc": "", "lon": 4.4, "lat": 50.8},
    {"n": 30, "drawn": False, "lead": False, "icon": "scales", "region": "NORTH AMERICA", "field": "LAW",
     "head": "FORT HOOD APPEAL", "detail": "GUNMAN SEEKS TO STOP EXECUTION",
     "source": "AP", "status": "APPEAL", "utc": "", "lon": -97.7, "lat": 31.1},
    {"n": 31, "drawn": False, "lead": False, "icon": "percent", "region": "ASIA", "field": "ECONOMY",
     "head": "KOREA BUDGET", "detail": "RECORD 825T WON FOR CHIPS, DEFENCE",
     "source": "BLOOMBERG", "status": "APPROVED", "utc": "", "lon": 127.0, "lat": 37.5},
    {"n": 32, "drawn": False, "lead": False, "icon": "doc", "region": "AFRICA", "field": "SOCIETY",
     "head": "PAPER BAN LIFTED", "detail": "ETHIOPIA ENDS PAPER SUSPENSION",
     "source": "BBC", "status": "REPORTED", "utc": "", "lon": 38.7, "lat": 9.0},
    {"n": 33, "drawn": False, "lead": False, "icon": "chip", "region": "EUROPE", "field": "SOCIETY",
     "head": "UK GLASSES BAN", "detail": "SMART GLASSES BARRED IN PARLIAMENT",
     "source": "REUTERS", "status": "REPORTED", "utc": "", "lon": -0.1, "lat": 51.5},
]

NUMBERS = [
    ("100+", "DEAD OFF MAURITANIA"),
    ("+2.05C", "NOVEMBER RECORD"),
    ("3,915", "NEPAL DECLARED DEAD"),
    ("500", "GAZA TROOPS/60 DAYS"),
    ("-14%", "BITCOIN TO $52K"),
    ("24,000", "VATICAN CASES"),
]

EXCLUDED = "LEFT OUT (NOT 3 DEC): BUFFETT DIED 1 DEC - KIM ARRIVED 1 DEC"

WORLD = [
    "   #####                 ###  ####################   ",
    " ###############        ##### ######################  ",
    "################        #### ######################## ",
    " ################        ###  #######################  ",
    "  ##############          ##    #####################   ",
    "   #########                     ##################     ",
    "    #######         ##            ################      ",
    "     #####         ####            ##############       ",
    "      ###         ######            ############        ",
    "      ##         ########           ##########         ",
    "                 ######              ########    ##    ",
    "                  ####                ######    ####   ",
    "                   ##                  ####      ###   ",
    "                    #                   ##        #    ",
    "                                                       ",
]


def counts():
    regions = sorted({s["region"] for s in STORIES})
    fields = sorted({s["field"] for s in STORIES})
    drawn = [s for s in STORIES if s["drawn"]]
    return {
        "stories": len(STORIES),
        "regions": len(regions),
        "fields": len(fields),
        "drawn": len(drawn),
        "briefs": len(STORIES) - len(drawn),
        "region_names": regions,
        "field_names": fields,
    }


def draw_icon(c, kind, x, y, colour):
    """Draw a simple 44x44 pictogram with its top-left at (x, y)."""
    if kind == "building":
        c.rect(x + 8, y + 10, 28, 30, colour)
        c.polygon([(x + 4, y + 10), (x + 22, y + 2), (x + 40, y + 10)], colour)
        for wy in (16, 24, 32):
            for wx in (13, 21, 29):
                c.rect(x + wx, y + wy, 4, 4, PAPER)
        c.polygon([(x + 30, y + 2), (x + 36, y + 10), (x + 30, y + 14), (x + 26, y + 8)], RED)
    elif kind == "wave":
        for row in range(3):
            yy = y + 12 + row * 10
            for xx in range(44):
                c.set(x + xx, yy + int(3 * math.sin(xx / 5.0 + row)), colour)
                c.set(x + xx, yy + 1 + int(3 * math.sin(xx / 5.0 + row)), colour)
        c.circle(x + 34, y + 9, 6, GOLD)
    elif kind == "chip":
        c.rect(x + 10, y + 10, 24, 24, colour)
        c.rect(x + 17, y + 17, 10, 10, PAPER)
        for p in (14, 22, 30):
            c.rect(x + p, y + 4, 3, 6, colour)
            c.rect(x + p, y + 34, 3, 6, colour)
            c.rect(x + 4, y + p, 6, 3, colour)
            c.rect(x + 34, y + p, 6, 3, colour)
    elif kind == "chart":
        c.line(x + 6, y + 6, x + 6, y + 38, INK, 2)
        c.line(x + 6, y + 38, x + 40, y + 38, INK, 2)
        c.line(x + 8, y + 12, x + 18, y + 20, colour, 3)
        c.line(x + 18, y + 20, x + 26, y + 17, colour, 3)
        c.line(x + 26, y + 17, x + 38, y + 32, colour, 3)
        c.polygon([(x + 38, y + 32), (x + 30, y + 30), (x + 36, y + 24)], colour)
    elif kind == "tent":
        c.polygon([(x + 22, y + 8), (x + 42, y + 36), (x + 2, y + 36)], colour)
        c.polygon([(x + 22, y + 22), (x + 30, y + 36), (x + 14, y + 36)], PAPER)
        c.line(x + 22, y + 8, x + 22, y + 3, INK, 2)
        c.rect(x + 2, y + 39, 40, 3, TEAL)
    elif kind == "train":
        c.rect(x + 8, y + 8, 28, 24, colour)
        c.rect(x + 13, y + 13, 18, 8, PAPER)
        c.circle(x + 15, y + 36, 4, INK)
        c.circle(x + 29, y + 36, 4, INK)
        c.line(x + 4, y + 42, x + 40, y + 42, INK, 2)
    elif kind == "flood":
        c.polygon([(x + 4, y + 26), (x + 22, y + 10), (x + 40, y + 26)], colour)
        c.rect(x + 10, y + 26, 24, 10, colour)
        for row in range(2):
            yy = y + 38 + row * 4
            for xx in range(44):
                c.set(x + xx, yy + int(1.5 * math.sin(xx / 4.0 + row * 2)), TEAL)
    elif kind == "scales":
        c.line(x + 22, y + 6, x + 22, y + 36, colour, 3)
        c.line(x + 6, y + 12, x + 38, y + 12, colour, 3)
        c.polygon([(x + 6, y + 12), (x + 2, y + 24), (x + 10, y + 24)], colour)
        c.polygon([(x + 38, y + 12), (x + 34, y + 24), (x + 42, y + 24)], colour)
        c.rect(x + 14, y + 38, 16, 3, colour)
    elif kind == "percent":
        c.circle(x + 13, y + 13, 6, colour, fill=False, t=3)
        c.circle(x + 31, y + 31, 6, colour, fill=False, t=3)
        c.line(x + 34, y + 6, x + 10, y + 38, colour, 3)
    elif kind == "flag":
        c.line(x + 10, y + 4, x + 10, y + 40, INK, 3)
        c.polygon([(x + 12, y + 5), (x + 38, y + 11), (x + 12, y + 18)], colour)
        c.rect(x + 4, y + 40, 14, 3, INK)
    elif kind == "plane":
        c.polygon([(x + 4, y + 26), (x + 40, y + 10), (x + 30, y + 34), (x + 22, y + 28)], colour)
        c.polygon([(x + 22, y + 28), (x + 14, y + 38), (x + 26, y + 36)], colour)
    elif kind == "doc":
        c.rect(x + 10, y + 5, 24, 34, PAPER)
        c.border(x + 10, y + 5, 24, 34, colour, 2)
        for row in range(4):
            c.rect(x + 15, y + 12 + row * 6, 14, 2, colour)
        c.circle(x + 28, y + 32, 5, RED)
    elif kind == "boat":
        c.polygon([(x + 4, y + 26), (x + 40, y + 26), (x + 34, y + 36), (x + 10, y + 36)], colour)
        c.line(x + 22, y + 8, x + 22, y + 26, INK, 2)
        c.polygon([(x + 24, y + 9), (x + 24, y + 24), (x + 36, y + 24)], PAPER)
        c.border(x + 24, y + 9, 12, 15, colour, 1)
        for xx in range(44):
            c.set(x + xx, y + 40 + int(1.5 * math.sin(xx / 4.0)), TEAL)
    elif kind == "burst":
        c.circle(x + 22, y + 22, 7, RED)
        for ang in range(8):
            dx = int(16 * math.cos(ang * math.pi / 4))
            dy = int(16 * math.sin(ang * math.pi / 4))
            c.line(x + 22, y + 22, x + 22 + dx, y + 22 + dy, colour, 3)
        c.circle(x + 22, y + 22, 4, GOLD)
    elif kind == "sun":
        c.circle(x + 22, y + 20, 9, GOLD)
        for ang in range(8):
            dx = int(16 * math.cos(ang * math.pi / 4))
            dy = int(16 * math.sin(ang * math.pi / 4))
            c.line(x + 22 + dx * 2 // 3, y + 20 + dy * 2 // 3, x + 22 + dx, y + 20 + dy, colour, 3)
        c.rect(x + 4, y + 38, 36, 3, BROWN)
    elif kind == "bridge":
        c.rect(x + 2, y + 30, 40, 4, colour)
        c.polygon([(x + 8, y + 30), (x + 22, y + 14), (x + 36, y + 30)], colour)
        c.polygon([(x + 16, y + 30), (x + 22, y + 21), (x + 28, y + 30)], PAPER)
        c.circle(x + 22, y + 10, 4, GREEN)
        c.rect(x + 6, y + 38, 32, 3, INK)
    else:
        c.circle(x + 22, y + 22, 14, colour, fill=False, t=3)


def badge(c, x, y, text, colour, text_colour=PAPER, h=13):
    w = c.text_width(text, 1) + 10
    c.rect(x, y, w, h, colour)
    c.rect(x, y + h - 2, w, 2, tuple(max(0, v - 45) for v in colour))
    c.text(x + 5, y + (h - 7) // 2, text, 1, text_colour)
    return w


def sky(c, x, y, w, h):
    """Banded sky with clouds and horizon for scene strips."""
    c.rect(x, y, w, h, (224, 234, 244))
    c.rect(x, y, w, max(2, h // 3), (206, 224, 240))
    c.rect(x, y + h - 6, w, 6, (208, 224, 204))
    c.rect(x, y + h - 6, w, 1, (176, 200, 172))
    for cx2 in (x + w // 5, x + w // 2, x + (4 * w) // 5):
        c.circle(cx2, y + 5, 4, PAPER)
        c.circle(cx2 + 6, y + 6, 3, PAPER)


def draw_map(c, x, y, w, h):
    c.rect(x, y, w, h, (225, 236, 242))
    for gx2 in range(x + 60, x + w - 10, 60):
        c.rect(gx2, y + 38, 1, h - 46, (200, 216, 228))
    for gy2 in range(y + 70, y + h - 10, 40):
        c.rect(x + 10, gy2, w - 20, 1, (200, 216, 228))
    c.border(x, y, w, h, NAVY, 2)
    c.polygon([(x + w - 24, y + 12), (x + w - 18, y + 26), (x + w - 30, y + 26)], RED)
    c.text(x + w - 28, y + 28, "N", 1, NAVY, bold=True)
    c.text(x + 10, y + 7, "WHERE IT HAPPENED", 2, NAVY, bold=True)
    c.text(x + 10, y + 25, "PINS = STORY NUMBERS", 1, MUTED, bold=True)
    cols = len(WORLD[0])
    rows = len(WORLD)
    cw = (w - 20) / cols
    ch = (h - 56) / rows
    for r, line in enumerate(WORLD):
        for i, ch2 in enumerate(line):
            if ch2 == "#":
                c.rect(int(x + 10 + i * cw), int(y + 38 + r * ch), max(2, int(cw) - 1), max(2, int(ch) - 1), (150, 175, 150))
    for s in STORIES:
        if not s["drawn"]:
            px = int(x + 10 + (s["lon"] + 180.0) / 360.0 * (w - 20))
            py = int(y + 38 + (75.0 - s["lat"]) / 150.0 * (h - 56))
            px = min(max(px, x + 8), x + w - 8)
            py = min(max(py, y + 42), y + h - 8)
            c.circle(px, py, 3, FIELD_COLOURS[s["field"]])
            continue
        px = int(x + 10 + (s["lon"] + 180.0) / 360.0 * (w - 20))
        py = int(y + 38 + (75.0 - s["lat"]) / 150.0 * (h - 56))
        px = min(max(px, x + 8), x + w - 8)
        py = min(max(py, y + 42), y + h - 8)
        c.circle(px + 2, py + 2, 8, (170, 185, 195))
        c.circle(px, py, 8, FIELD_COLOURS[s["field"]])
        c.circle(px, py, 8, PAPER, fill=False, t=1)
        label = str(s["n"])
        c.text(px - c.text_width(label, 1) // 2, py - 3, label, 1, PAPER, bold=True)


def draw_scene(c, kind, x, y, w, h, colour):
    sky(c, x, y, w, h)
    if kind == "building":
        c.rect(x + 30, y + 12, 60, 22, colour)
        c.rect(x + 110, y + 8, 46, 26, NAVY2)
        c.rect(x + 190, y + 14, 70, 20, colour)
        for bx in (40, 58, 76, 120, 138, 200, 220, 240):
            for by in (16, 24):
                c.rect(x + bx, y + by, 6, 5, PAPER)
        c.polygon([(x + 128, y + 2), (x + 138, y + 12), (x + 128, y + 16), (x + 120, y + 8)], RED)
        c.circle(x + w - 30, y + 12, 7, GOLD)
        c.circle(x + 132, y + 6, 6, MUTED); c.circle(x + 142, y + 2, 5, MUTED)
        c.polygon([(x + 124, y + 20), (x + 132, y + 8), (x + 140, y + 20)], GOLD)
    elif kind == "chip":
        c.polygon([(x + 30, y + 24), (x + 70, y + 8), (x + 110, y + 24)], NAVY2)
        c.rect(x + 36, y + 24, 68, 10, NAVY2)
        for px in (44, 60, 76, 92):
            c.rect(x + px, y + 26, 5, 6, PAPER)
        c.line(x + 130, y + 18, x + 180, y + 18, RED, 3)
        c.polygon([(x + 180, y + 18), (x + 168, y + 11), (x + 168, y + 25)], RED)
        for cx2 in (196, 208, 220, 232):
            c.rect(x + cx2, y + 12, 5, 14, PAPER)
        c.rect(x + 192, y + 8, 48, 4, PAPER)
        c.rect(x + 256, y + 8, 20, 20, colour)
        for px in (260, 267, 274):
            c.rect(x + px, y + 13, 3, 3, PAPER); c.rect(x + px, y + 20, 3, 3, PAPER)
    elif kind == "boat":
        c.circle(x + 36, y + 12, 8, GOLD)
        c.polygon([(x + 90, y + 24), (x + 210, y + 24), (x + 192, y + 32), (x + 108, y + 32)], colour)
        c.line(x + 150, y + 4, x + 150, y + 24, INK, 2)
        c.polygon([(x + 153, y + 6), (x + 153, y + 22), (x + 176, y + 22)], PAPER)
        for fx in (120, 140, 165, 185):
            c.circle(x + fx, y + 20, 3, NAVY2)
        for xx in range(w):
            c.set(x + xx, y + h - 4 + int(1.5 * math.sin(xx / 6.0)), TEAL)
            c.set(x + xx, y + h - 3 + int(1.5 * math.sin(xx / 6.0)), TEAL)
    else:
        draw_icon(c, kind, x + w // 2 - 22, y + 2, colour)


def draw_story_scene(c, s, x, y, w, h, colour):
    """Compact specific mini scene per grid story (22px strip)."""
    n = s["n"]
    sky(c, x, y, w, h)
    if n == 4:  # thermometer past 2C over warming waves
        c.rect(x + 58, y + 1, 7, 14, PAPER); c.border(x + 58, y + 1, 7, 14, INK, 1)
        c.rect(x + 60, y + 5, 3, 10, RED); c.circle(x + 61, y + 16, 4, RED)
        c.line(x + 70, y + 6, x + 86, y + 6, RED, 2)
        c.circle(x + 110, y + 7, 6, GOLD)
        for xx in range(0, w, 3):
            c.set(x + xx, y + h - 3 + int(1.2 * math.sin(xx / 7.0)), TEAL)
    elif n == 5:  # burst over officer silhouettes
        c.circle(x + 80, y + 8, 5, RED); c.circle(x + 80, y + 8, 3, GOLD)
        for ang in range(8):
            c.line(x + 80, y + 8, x + 80 + int(11 * math.cos(ang * math.pi / 4)),
                   y + 8 + int(7 * math.sin(ang * math.pi / 4)), RED, 2)
        for bx in (56, 104):
            c.circle(x + bx, y + 15, 4, NAVY2); c.rect(x + bx - 5, y + 19, 10, 3, NAVY2)
    elif n == 6:  # scales with gavel
        c.line(x + 70, y + 2, x + 70, y + 16, colour, 2)
        c.line(x + 52, y + 5, x + 88, y + 5, colour, 2)
        c.polygon([(x + 52, y + 5), (x + 48, y + 13), (x + 56, y + 13)], colour)
        c.polygon([(x + 88, y + 5), (x + 84, y + 13), (x + 92, y + 13)], colour)
        c.rect(x + 62, y + 17, 16, 2, colour)
        c.line(x + 104, y + 16, x + 118, y + 6, NAVY2, 2); c.rect(x + 114, y + 2, 12, 6, NAVY2)
    elif n == 7:  # train under flag
        c.rect(x + 44, y + 8, 56, 9, colour); c.rect(x + 94, y + 4, 14, 13, NAVY2)
        for wx in (50, 61, 72, 83):
            c.rect(x + wx, y + 10, 6, 4, PAPER)
        c.line(x + 34, y + 19, x + 120, y + 19, INK, 2)
        c.line(x + 52, y + 1, x + 52, y + 9, INK, 2); c.polygon([(x + 52, y + 1), (x + 63, y + 3), (x + 52, y + 6)], RED)
    elif n == 8:  # tent in rain
        c.polygon([(x + 56, y + 18), (x + 80, y + 3), (x + 104, y + 18)], colour)
        c.polygon([(x + 73, y + 18), (x + 80, y + 8), (x + 87, y + 18)], NAVY2)
        for rx in (36, 52, 100, 120, 140):
            c.line(x + rx, y + 1, x + rx - 3, y + 7, TEAL, 2)
        for xx in range(0, w, 4):
            c.set(x + xx, y + h - 2, TEAL)
    elif n == 9:  # house in floodwater
        c.rect(x + 58, y + 8, 40, 9, NAVY2); c.polygon([(x + 53, y + 8), (x + 78, y + 1), (x + 103, y + 8)], RED)
        c.rect(x + 74, y + 12, 8, 5, PAPER)
        for xx in range(0, w, 3):
            c.set(x + xx, y + h - 4 + int(1.2 * math.sin(xx / 6.0)), TEAL)
            c.set(x + xx, y + h - 2 + int(1.2 * math.sin(xx / 6.0 + 1.0)), TEAL)
    elif n == 10:  # flag over secured base
        c.line(x + 80, y + 1, x + 80, y + 17, INK, 2)
        c.polygon([(x + 80, y + 1), (x + 100, y + 4), (x + 80, y + 7)], RED)
        c.rect(x + 46, y + 16, 68, 4, NAVY2)
        for bx in (56, 72, 98):
            c.circle(x + bx, y + 12, 3, colour); c.rect(x + bx - 3, y + 15, 6, 3, colour)
    elif n == 11:  # harsh sun over cracked ground
        c.circle(x + 80, y + 7, 6, GOLD)
        for ang in range(0, 360, 45):
            c.line(x + 80 + int(9 * math.cos(math.radians(ang))), y + 7 + int(6 * math.sin(math.radians(ang))),
                   x + 80 + int(13 * math.cos(math.radians(ang))), y + 7 + int(9 * math.sin(math.radians(ang))), GOLD, 2)
        c.line(x + 30, y + 19, x + 56, y + 16, NAVY2, 2); c.line(x + 56, y + 16, x + 82, y + 19, NAVY2, 2); c.line(x + 82, y + 19, x + 110, y + 16, NAVY2, 2)
    elif n == 12:  # church + report pages
        c.rect(x + 50, y + 9, 30, 9, NAVY2); c.polygon([(x + 46, y + 9), (x + 65, y + 3), (x + 84, y + 9)], colour)
        c.line(x + 65, y + 1, x + 65, y + 7, GOLD, 2); c.line(x + 62, y + 3, x + 68, y + 3, GOLD, 2)
        c.rect(x + 96, y + 3, 20, 15, PAPER); c.border(x + 96, y + 3, 20, 15, INK, 1)
        for ly in (7, 10, 13):
            c.line(x + 100, y + ly, x + 112, y + ly, MUTED, 1)
    elif n == 13:  # wildlife bridge over freeway
        c.rect(x + 20, y + 10, w - 40, 4, colour)
        c.line(x + 32, y + 14, x + 32, y + 20, NAVY2, 2); c.line(x + w - 32, y + 14, x + w - 32, y + 20, NAVY2, 2)
        c.circle(x + 84, y + 5, 3, NAVY2); c.rect(x + 79, y + 6, 12, 3, NAVY2)
        c.line(x + 81, y + 9, x + 81, y + 14, NAVY2, 2); c.line(x + 89, y + 9, x + 89, y + 14, NAVY2, 2)
        c.line(x + 44, y + 20, x + 62, y + 20, GOLD, 2); c.line(x + 98, y + 20, x + 116, y + 20, GOLD, 2)
    else:
        draw_icon(c, s["icon"], x + w // 2 - 22, y - 8, colour)


def draw_lead(c, s, x, y, w, h):
    colour = FIELD_COLOURS[s["field"]]
    c.rect(x + 3, y + 3, w, h, (214, 208, 192))
    c.rect(x, y, w, h, PAPER)
    c.border(x, y, w, h, LINE, 2)
    c.rect(x, y, w, 6, colour)
    draw_scene(c, s["icon"], x + 8, y + 8, w - 16, 36, colour)
    c.circle(x + 21, y + 21, 14, colour)
    label = str(s["n"])
    c.text(x + 21 - c.text_width(label, 2) // 2, y + 14, label, 2, PAPER, bold=True)
    c.rect(x + 12, y + 47, 5, 5, colour)
    c.text(x + 21, y + 46, s["region"] + " - " + s["field"], 1, colour, bold=True)
    hy = y + 56
    for line in wrapped_lines(s["head"], 16, 2, "lead headline"):
        c.text(x + 12, hy, line, 3, INK, bold=True)
        hy += line_height(3, 4)
    c.rect(x + 12, y + 106, 64, 3, GOLD)
    c.rect(x + 80, y + 107, w - 92, 1, LINE)
    dy = y + 111
    for line in wrapped_lines(s["detail"], 25, 3, "lead detail"):
        c.text(x + 12, dy, line, 2, (52, 58, 70))
        dy += line_height(2, 2)
    by = y + h - 14
    bw = badge(c, x + 8, by, s["field"], colour)
    src = s["source"] + ((" " + s["utc"] + " UTC") if s["utc"] else " 3 DEC")
    badge(c, x + 8 + bw + 6, by, src, NAVY)
    st_w = c.text_width(s["status"], 1) + 10
    badge(c, x + w - 8 - st_w, by, s["status"], GREY_BG, INK)


def draw_grid_card(c, s, x, y, w, h):
    colour = FIELD_COLOURS[s["field"]]
    c.rect(x + 3, y + 3, w, h, (214, 208, 192))
    c.rect(x, y, w, h, PAPER)
    c.border(x, y, w, h, LINE, 2)
    c.rect(x, y, w, 5, colour)
    draw_story_scene(c, s, x + 4, y + 7, w - 8, 22, colour)
    c.circle(x + 16, y + 17, 11, colour)
    c.circle(x + 16, y + 17, 11, PAPER, fill=False, t=1)
    label = str(s["n"])
    c.text(x + 16 - c.text_width(label, 1) // 2, y + 14, label, 1, PAPER, bold=True)
    c.rect(x + 6, y + 33, 5, 5, colour)
    c.text(x + 15, y + 32, s["region"] + " - " + s["status"], 1, colour, bold=True)
    hy = y + 42
    for line in wrapped_lines(s["head"], 15, 2, "grid headline"):
        c.text(x + 6, hy, line, 2, INK, bold=True)
        hy += line_height(2, 2)
    c.rect(x + 6, y + 74, 40, 2, GOLD)
    c.rect(x + 50, y + 75, w - 56, 1, LINE)
    dy = y + 77
    for line in wrapped_lines(s["detail"], 15, 4, "grid detail"):
        c.text(x + 6, dy, line, 2, (52, 58, 70))
        dy += line_height(2, 1)
    bw = badge(c, x + 8, y + h - 11, s["field"], colour, h=11)
    src = s["source"] + ((" " + s["utc"]) if s["utc"] else "")
    badge(c, x + 8 + bw + 6, y + h - 11, src, NAVY, h=11)


def draw_brief(c, s, x, y, w):
    colour = FIELD_COLOURS[s["field"]]
    c.rect(x, y + 3, 6, 6, colour)
    c.text(x + 12, y, str(s["n"]), 2, colour, bold=True)
    hw = c.text(x + 40, y, s["head"], 2, INK, bold=True)
    c.text(x + 40 + hw + 6, y + 3, s["source"], 1, MUTED, bold=True)
    for line in wrapped_lines(s["detail"], 42, 1, "brief detail"):
        c.text(x + 40, y + 15, line, 1, (52, 58, 70))
    c.rect(x + 40, y + 23, w - 44, 1, (228, 224, 210))


def render():
    c = Canvas(W, H, CREAM)
    k = counts()

    # Header
    c.rect(0, 0, W, 110, NAVY)
    c.rect(0, 104, W, 6, RED)
    c.text(28, 8, "WORLD NEWS", 6, PAPER, bold=True)
    c.text(28, 54, DATE_LABEL, 4, GOLD, bold=True)
    c.text(28, 86, "ONE DAY SUMMED UP - ALL TIMES UTC", 2, PAPER)
    c.rect(28, 50, 120, 2, RED)
    c.border(742, 8, 254, 88, GOLD, 3)
    c.border(748, 14, 242, 76, (90, 110, 140), 1)
    c.text_centred(869, 14, "3 DEC", 5, PAPER, bold=True)
    c.text_centred(869, 50, "2026", 5, PAPER, bold=True)
    c.text_centred(869, 87, "DATE CHECK", 1, GOLD, bold=True)

    # Stats strip (recomputed from STORIES)
    c.rect(0, 110, W, 24, GOLD)
    cells = ["%d STORIES" % k["stories"], "%d REGIONS" % k["regions"],
             "%d FIELDS" % k["fields"], "%d DRAWN" % k["drawn"], "%d BRIEFS" % k["briefs"]]
    cellw = W // 5
    for i, cell in enumerate(cells):
        c.text_centred(i * cellw + cellw // 2, 113, cell, 3, NAVY, bold=True)
        if i:
            c.rect(i * cellw, 114, 2, 16, NAVY)

    # Numbers strip
    c.rect(0, 134, W, 30, PAPER)
    c.border(0, 134, W, 30, LINE, 1)
    cell = W // 6
    for i, (big, small) in enumerate(NUMBERS):
        if i:
            c.rect(i * cell, 138, 1, 22, LINE)
        cx = i * cell + 14
        c.text(cx, 135, big, 3, RED, bold=True)
        c.text(cx, 157, small, 1, INK)

    # Lead cards
    leads = [s for s in STORIES if s["lead"]]
    for i, s in enumerate(leads):
        draw_lead(c, s, 16 + i * (324 + 8), 170, 324, 172)

    # Grid cards: 5 columns x 2 rows
    grid = [s for s in STORIES if s["drawn"] and not s["lead"]]
    for i, s in enumerate(grid):
        gx = 16 + (i % 5) * (192 + 8)
        gy = 348 + (i // 5) * (148 + 6)
        draw_grid_card(c, s, gx, gy, 192, 148)

    # Map and briefs
    draw_map(c, 16, 656, 392, 270)
    c.text(420, 656, "ALSO ON 3 DECEMBER", 2, NAVY, bold=True)
    c.text(420, 672, "LEGEND: CONFIRMED = VERIFIED - REPORTED = SINGLE SOURCE", 1, MUTED, bold=True)
    briefs = [s for s in STORIES if not s["drawn"]]
    for i, s in enumerate(briefs):
        bx = 420 + (i % 2) * (296 + 8)
        by = 682 + (i // 2) * 24
        draw_brief(c, s, bx, by, 296)

    # Footer: exclusion note, date check, sources
    fy = 926
    c.rect(0, fy, W, H - fy, NAVY)
    c.rect(180, fy + 24, W - 360, 1, (90, 110, 140))
    c.text_centred(W // 2, fy + 7, EXCLUDED, 2, GOLD, bold=True)
    c.text_centred(W // 2, fy + 29, "DATE CHECK: EVERY STORY DATED 3 DEC 2026", 3, PAPER, bold=True)
    c.text_centred(W // 2, fy + 56, "SOURCES: REUTERS - AP - BBC - WMO/UN - SENATE - NYT", 2, PAPER)
    c.text_centred(W // 2, fy + 78, "EACH CARD NAMES FIELD + SOURCE + STATUS - PINS MATCH STORY NUMBERS - DOTS = BRIEFS", 1, GOLD, bold=True)
    return c


def png_bytes(c):
    raw = bytearray()
    row_len = c.w * 3
    for yy in range(c.h):
        raw.append(0)
        raw += c.px[yy * row_len:(yy + 1) * row_len]
    compressed = zlib.compress(bytes(raw), 9)

    def chunk(tag, data):
        out = struct.pack(">I", len(data)) + tag + data
        out += struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF)
        return out

    ihdr = struct.pack(">IIBBBBB", c.w, c.h, 8, 2, 0, 0, 0)
    return (b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", ihdr)
            + chunk(b"IDAT", compressed) + chunk(b"IEND", b""))


def main(argv=None):
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(out_dir, exist_ok=True)
    canvas = render()
    data = png_bytes(canvas)
    target = os.path.join(out_dir, "entry.png")
    with open(target, "wb") as fh:
        fh.write(data)
    result = counts()
    result["bytes"] = len(data)
    result["width"] = W
    result["height"] = H
    sys.stdout.write(json.dumps(result, sort_keys=True) + "\n")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
