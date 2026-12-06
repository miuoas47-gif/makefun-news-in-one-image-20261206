#!/usr/bin/env python3
"""The Single Sheet -- Sunday 6 December 2026, in one image.

A pure-stdlib program that renders a one-page newspaper front page as a
single PNG (1024x1024) summarising real world news from Sunday 6 December
2026. No network access, no randomness, no third-party packages: the PNG
encoder and the 5x7 bitmap font are written in this file.

Run:  python3 main.py
Writes: $MAKEFUN_OUTPUT_DIR/entry.png (default /output/entry.png)
"""

import os
import struct
import sys
import zlib

W, H = 1024, 1024

PAPER = (247, 242, 231)
INK = (26, 26, 26)
RED = (163, 22, 33)
BLUE = (31, 58, 95)
GREY = (110, 104, 90)
LIGHT = (232, 225, 208)
GOLD = (176, 132, 52)

# ---------------------------------------------------------------- font ----
# A 5x7 bitmap font, written here by hand. Each glyph is 7 rows of 5 bits,
# "1" = ink. Only the characters the page needs are defined.
_FONT = {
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
    "W": ("10001", "10001", "10001", "10101", "10101", "11011", "10001"),
    "X": ("10001", "10001", "01010", "00100", "01010", "10001", "10001"),
    "Y": ("10001", "10001", "01010", "00100", "00100", "00100", "00100"),
    "Z": ("11111", "00001", "00010", "00100", "01000", "10000", "11111"),
    "a": ("00000", "00000", "01110", "00001", "01111", "10001", "01111"),
    "b": ("10000", "10000", "11110", "10001", "10001", "10001", "11110"),
    "c": ("00000", "00000", "01110", "10001", "10000", "10001", "01110"),
    "d": ("00001", "00001", "01111", "10001", "10001", "10001", "01111"),
    "e": ("00000", "00000", "01110", "10001", "11111", "10000", "01110"),
    "f": ("00110", "01001", "01000", "11110", "01000", "01000", "01000"),
    "g": ("00000", "01111", "10001", "10001", "01111", "00001", "01110"),
    "h": ("10000", "10000", "11110", "10001", "10001", "10001", "10001"),
    "i": ("00100", "00000", "01100", "00100", "00100", "00100", "01110"),
    "j": ("00010", "00000", "00110", "00010", "00010", "00010", "01100"),
    "k": ("10000", "10000", "10010", "10100", "11000", "10100", "10010"),
    "l": ("01100", "00100", "00100", "00100", "00100", "00100", "01110"),
    "m": ("00000", "00000", "11010", "10101", "10101", "10101", "10101"),
    "n": ("00000", "00000", "11110", "10001", "10001", "10001", "10001"),
    "o": ("00000", "00000", "01110", "10001", "10001", "10001", "01110"),
    "p": ("00000", "00000", "11110", "10001", "10001", "11110", "10000"),
    "q": ("00000", "00000", "01111", "10001", "10001", "01111", "00001"),
    "r": ("00000", "00000", "10110", "11001", "10000", "10000", "10000"),
    "s": ("00000", "00000", "01111", "10000", "01110", "00001", "11110"),
    "t": ("01000", "01000", "11110", "01000", "01000", "01001", "00110"),
    "u": ("00000", "00000", "10001", "10001", "10001", "10011", "01101"),
    "v": ("00000", "00000", "10001", "10001", "10001", "01010", "00100"),
    "w": ("00000", "00000", "10001", "10101", "10101", "10101", "01010"),
    "x": ("00000", "00000", "10001", "01010", "00100", "01010", "10001"),
    "y": ("00000", "10001", "10001", "10001", "01111", "00001", "01110"),
    "z": ("00000", "00000", "11111", "00010", "00100", "01000", "11111"),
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
    ":": ("00000", "01100", "01100", "00000", "01100", "01100", "00000"),
    ";": ("00000", "01100", "01100", "00000", "01100", "00100", "01000"),
    "!": ("00100", "00100", "00100", "00100", "00100", "00000", "00100"),
    "?": ("01110", "10001", "00001", "00110", "00100", "00000", "00100"),
    "-": ("00000", "00000", "00000", "01110", "00000", "00000", "00000"),
    "'": ("00100", "00100", "01000", "00000", "00000", "00000", "00000"),
    '"': ("01010", "01010", "01010", "00000", "00000", "00000", "00000"),
    "(": ("00010", "00100", "01000", "01000", "01000", "00100", "00010"),
    ")": ("01000", "00100", "00010", "00010", "00010", "00100", "01000"),
    "/": ("00001", "00010", "00010", "00100", "01000", "01000", "10000"),
    "&": ("01100", "10010", "10100", "01000", "10101", "10010", "01101"),
    "%": ("11001", "11010", "00010", "00100", "01000", "01011", "10011"),
    "$": ("00100", "01111", "10100", "01110", "00101", "11110", "00100"),
    "#": ("01010", "01010", "11111", "01010", "11111", "01010", "01010"),
    "@": ("01110", "10001", "10111", "10101", "10110", "10000", "01110"),
    "+": ("00000", "00100", "00100", "11111", "00100", "00100", "00000"),
    "=": ("00000", "00000", "11111", "00000", "11111", "00000", "00000"),
    "*": ("00000", "10101", "01110", "10101", "00000", "00000", "00000"),
    "[": ("01110", "01000", "01000", "01000", "01000", "01000", "01110"),
    "]": ("01110", "00010", "00010", "00010", "00010", "00010", "01110"),
    "_": ("00000", "00000", "00000", "00000", "00000", "00000", "11111"),
    "\u00b7": ("00000", "00000", "00000", "01100", "01100", "00000", "00000"),
    "\u2014": ("00000", "00000", "00000", "11111", "00000", "00000", "00000"),
    "\u2019": ("00100", "00100", "01000", "00000", "00000", "00000", "00000"),
    "\u201c": ("01010", "01010", "00100", "00000", "00000", "00000", "00000"),
    "\u201d": ("01010", "01010", "00100", "00000", "00000", "00000", "00000"),
}

# Curly quotes and dashes typed as plain ASCII are normalised to the font.
_ALIASES = {"\u2018": "'", "\u201c": '"', "\u201d": '"', "\u2013": "-",
            "\u2014": "\u2014", "\u00e9": "e", "\u00e8": "e"}


def text_width(text, scale):
    return sum(6 for _ in text) * scale - scale


def wrap(text, scale, max_w):
    """Greedy word wrap; returns a list of lines that fit max_w pixels."""
    lines, cur = [], ""
    for word in text.split(" "):
        trial = word if not cur else cur + " " + word
        if text_width(trial, scale) <= max_w or not cur:
            cur = trial
        else:
            lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    return lines


# ---------------------------------------------------------------- canvas --
class Canvas:
    def __init__(self, w, h, bg):
        self.w, self.h = w, h
        self.px = bytearray(bg * (w * h))

    def set(self, x, y, color):
        if 0 <= x < self.w and 0 <= y < self.h:
            i = (y * self.w + x) * 3
            self.px[i:i + 3] = bytes(color)

    def rect(self, x, y, w, h, color):
        for yy in range(y, y + h):
            for xx in range(x, x + w):
                self.set(xx, yy, color)

    def hline(self, x, y, w, color, thick=1):
        self.rect(x, y, w, thick, color)

    def vline(self, x, y, h, color, thick=1):
        self.rect(x, y, thick, h, color)

    def box(self, x, y, w, h, color, thick=1):
        self.hline(x, y, w, color, thick)
        self.hline(x, y + h - thick, w, color, thick)
        self.vline(x, y, h, color, thick)
        self.vline(x + w - thick, y, h, color, thick)

    def disc(self, cx, cy, r, color):
        for yy in range(cy - r, cy + r + 1):
            dx = int((r * r - (yy - cy) ** 2) ** 0.5)
            for xx in range(cx - dx, cx + dx + 1):
                self.set(xx, yy, color)

    def glyph(self, x, y, ch, scale, color):
        ch = _ALIASES.get(ch, ch)
        rows = _FONT.get(ch)
        if rows is None:
            rows = _FONT["?"]
        for r, row in enumerate(rows):
            for c, bit in enumerate(row):
                if bit == "1":
                    self.rect(x + c * scale, y + r * scale, scale, scale, color)

    def text(self, x, y, s, scale, color):
        cx = x
        for ch in s:
            self.glyph(cx, y, ch, scale, color)
            cx += 6 * scale
        return cx

    def text_center(self, y, s, scale, color, x0=0, x1=None):
        x1 = self.w if x1 is None else x1
        w = text_width(s, scale)
        return self.text(x0 + (x1 - x0 - w) // 2, y, s, scale, color)

    def para(self, x, y, s, scale, color, max_w, leading=None):
        """Draw a wrapped paragraph; returns the y just below it."""
        lh = leading if leading is not None else 7 * scale + 4
        for line in wrap(s, scale, max_w):
            self.text(x, y, line, scale, color)
            y += lh
        return y


# ------------------------------------------------------------------ png ---
def _chunk(kind, data):
    out = struct.pack(">I", len(data)) + kind + data
    out += struct.pack(">I", zlib.crc32(kind + data) & 0xFFFFFFFF)
    return out


def write_png(path, canvas):
    raw = bytearray()
    stride = canvas.w * 3
    for y in range(canvas.h):
        raw.append(0)  # filter: none
        raw += canvas.px[y * stride:(y + 1) * stride]
    png = b"\x89PNG\r\n\x1a\n"
    png += _chunk(b"IHDR", struct.pack(">IIBBBBB", canvas.w, canvas.h,
                                       8, 2, 0, 0, 0))
    png += _chunk(b"IDAT", zlib.compress(bytes(raw), 6))
    png += _chunk(b"IEND", b"")
    with open(path, "wb") as f:
        f.write(png)


# -------------------------------------------------------------- the news --
# Facts as reported on Sunday 6 December 2026 (sources named on the page).
LEAD_KICKER = "FORT HOOD, TEXAS"
LEAD_HEAD = ["FIRST MILITARY", "EXECUTION IN", "65 YEARS"]
LEAD_DECK = ("A firing squad puts Nidal Hasan to death at the base where he "
             "killed 13 people in 2009.")
LEAD_BODY = [
    "Former Army Major Nidal Hasan, 56, was executed by firing squad on "
    "Saturday at Fort Hood, Texas, where he fatally shot 13 people in 2009.",
    "Fourteen soldiers made up the firing squad: four fired live rounds, "
    "nine fired blanks. The order came at 1:14 p.m.; Hasan was pronounced "
    "dead at 1:17 p.m.",
    "It was the first U.S. military execution since 1961, and the first by "
    "firing squad since World War II. Fifty-five survivors and family "
    "members watched.",
]

STORY_F16_KICKER = "THE GULF"
STORY_F16_HEAD = "JET DOWN IN THE GULF, PILOT SAVED BY A ROBOT BOAT"
STORY_F16_BODY = (
    "A U.S. F-16 went down near the Strait of Hormuz on Friday. Its pilot "
    "ejected and was pulled from the sea by an uncrewed drone boat, then "
    "flown to safety. He is in good condition; the cause is under "
    "investigation.")

STORY_TUNNEL_KICKER = "CHINA"
STORY_TUNNEL_HEAD = "TUNNEL FIRE KILLS 26 IN FUJIAN"
STORY_TUNNEL_BODY = (
    "A truck tyre caught fire in the Jikeng tunnel in Fujian on Friday "
    "night; 26 people died in the smoke.")

STORY_GAMBIA_KICKER = "THE GAMBIA"
STORY_GAMBIA_HEAD = "A VOTE CAST WITH MARBLES"
STORY_GAMBIA_BODY = (
    "Gambians voted by dropping glass marbles into drums instead of "
    "ballots. President Barrow led early returns in Banjul.")

STORY_NVIDIA_KICKER = "BUSINESS"
STORY_NVIDIA_HEAD = "NVIDIA DELAYS ITS FILINGS"
STORY_NVIDIA_BODY = (
    "Nvidia delayed its quarterly filing over significant weaknesses in its "
    "financial controls, after its chief faced Congress.")

STORY_JOBS_KICKER = "ECONOMY"
STORY_JOBS_HEAD = "U.S. JOBS SHRINK IN NOVEMBER"
STORY_JOBS_BODY = (
    "U.S. payrolls fell by 6,000 jobs in November, figures released this "
    "weekend showed. Economists had forecast about 90,000 new jobs.")

BRIEFS = [
    ("INDIA", "Reserve Bank lifts its repo rate half a point to 6% to fight inflation."),
    ("MARKETS", "U.S. stocks to trade 23 hours a day, five days a week, from tonight."),
    ("CRYPTO", "Bitcoin falls below $42,000 for the first time in three years."),
    ("GAZA", "Storms flood tent camps; a new storm is bearing down on the territory."),
    ("CULTURE", "Drake's Fortnite concert draws 19 million players, a record for the game."),
    ("HERITAGE", "India's mehndi joins UNESCO's intangible heritage list."),
]

SOURCES = ("Sources: Associated Press, CNN, The Wall Street Journal, Reuters, "
           "TRT World, The Kyiv Independent. Compiled Sunday 6 December 2026.")


# -------------------------------------------------------------- the page --
def draw_skyline(cv, x, y, w, h):
    """A small dawn illustration: sun over a Texas skyline, drawn in ink."""
    cv.box(x, y, w, h, INK, 2)
    cv.rect(x + 2, y + 2, w - 4, h - 4, (253, 238, 205))
    # sun and its glow bands
    cv.disc(x + w // 2, y + 46, 22, GOLD)
    cv.disc(x + w // 2, y + 46, 17, (214, 164, 74))
    cv.hline(x + 2, y + 70, w - 4, GOLD, 3)
    # skyline silhouettes
    base = y + h - 26
    towers = [(0, 30, 34), (40, 46, 30), (76, 26, 44), (126, 56, 28),
              (160, 34, 36), (202, 44, 30), (238, 28, 40), (284, 38, 26)]
    for tx, th, tw in towers:
        cv.rect(x + 2 + tx, base - th, tw, th + 24, INK)
    # lit windows
    for wx in range(x + 12, x + w - 12, 14):
        for wy in (base - 38, base - 20):
            if (wx * 7 + wy) % 3 == 0:
                cv.rect(wx, wy, 5, 6, GOLD)
    cv.rect(x + 2, base + 18, w - 4, 6, RED)


def render():
    cv = Canvas(W, H, PAPER)
    M = 36                      # margin
    R = W - M                   # right edge

    # ---- masthead ----
    cv.hline(M, 26, R - M, INK, 4)
    cv.text_center(40, "THE SINGLE SHEET", 5, INK)
    cv.text_center(84, "ALL THE NEWS THAT FITS ON ONE PAGE", 2, RED)
    cv.hline(M, 112, R - M, INK, 2)
    cv.text(M, 122, "SUNDAY 6 DECEMBER 2026", 2, INK)
    cv.text(R - text_width("NO. 1  -  ONE PAGE  -  PRICE: FREE", 2), 122,
            "NO. 1  -  ONE PAGE  -  PRICE: FREE", 2, INK)
    cv.hline(M, 146, R - M, RED, 5)

    # ---- lead story, left ----
    lx, lw = M, 596
    y = 162
    cv.text(lx, y, LEAD_KICKER, 2, RED)
    y += 28
    for line in LEAD_HEAD:
        cv.text(lx, y, line, 4, INK)
        y += 38
    y += 6
    y = cv.para(lx, y, LEAD_DECK, 2, BLUE, lw, leading=20)
    y += 4
    cv.hline(lx, y, lw, INK, 2)
    y += 12
    for p in LEAD_BODY:
        y = cv.para(lx, y, p, 2, INK, lw, leading=19)
        y += 8

    # ---- right column: illustration + F-16 story ----
    rx, rw = 668, R - 668
    draw_skyline(cv, rx, 162, rw, 120)
    cv.text(rx, 288, "Dawn over Fort Hood, Texas. Illustration.", 1, GREY)
    y = 308
    cv.text(rx, y, STORY_F16_KICKER, 2, RED)
    y += 28
    y = cv.para(rx, y, STORY_F16_HEAD, 3, INK, rw, leading=27)
    y += 6
    cv.hline(rx, y, rw, INK, 2)
    y += 10
    y = cv.para(rx, y, STORY_F16_BODY, 2, INK, rw, leading=19)

    # ---- divider ----
    cv.hline(M, 600, R - M, INK, 3)

    # ---- middle row: three stories ----
    cols = [(M, 300), (356, 300), (676, R - 676)]
    stories = [
        (STORY_TUNNEL_KICKER, STORY_TUNNEL_HEAD, STORY_TUNNEL_BODY),
        (STORY_GAMBIA_KICKER, STORY_GAMBIA_HEAD, STORY_GAMBIA_BODY),
        (STORY_NVIDIA_KICKER, STORY_NVIDIA_HEAD, STORY_NVIDIA_BODY),
    ]
    y = 616
    for (cx, cw), (kick, head, body) in zip(cols, stories):
        yy = y
        cv.text(cx, yy, kick, 2, RED)
        yy += 28
        yy = cv.para(cx, yy, head, 3, INK, cw, leading=27)
        yy += 6
        cv.hline(cx, yy, cw, INK, 2)
        yy += 10
        cv.para(cx, yy, body, 2, INK, cw, leading=17)

    # ---- jobs story: full-width band ----
    y = 812
    cv.hline(M, y, R - M, INK, 2)
    y += 12
    cv.text(M, y, STORY_JOBS_KICKER + "  -  ", 2, RED)
    x = M + text_width(STORY_JOBS_KICKER + "  -  ", 2)
    cv.text(x, y, STORY_JOBS_HEAD, 2, INK)
    y += 26
    cv.para(M, y, STORY_JOBS_BODY, 2, INK, R - M, leading=19)

    # ---- in brief strip ----
    y = 894
    cv.hline(M, y, R - M, RED, 4)
    y += 10
    cv.text(M, y, "IN BRIEF", 2, RED)
    y += 26
    bx, bw = M, (R - M) // 3
    for i, (tag, item) in enumerate(BRIEFS):
        cx = bx + (i % 3) * bw
        cy = y + (i // 3) * 28
        cv.text(cx, cy, tag + ": ", 1, RED)
        cv.para(cx + text_width(tag + ": ", 1), cy, item, 1, INK,
                bw - text_width(tag + ": ", 1) - 8, leading=12)

    # ---- footer ----
    cv.text(M, 986, SOURCES, 1, GREY)
    return cv


def main():
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR") or "/output"
    os.makedirs(out_dir, exist_ok=True)
    path = os.path.join(out_dir, "entry.png")
    write_png(path, render())
    print("wrote", path)
    return 0


if __name__ == "__main__":
    sys.exit(main())
