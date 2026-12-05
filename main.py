#!/usr/bin/env python3
"""Sunday 6 December 2026 -- the day's news on one front page.

A pure-stdlib Python program. It draws a newspaper front page (1024x1024 PNG)
summarising real news from Sunday 6 December 2026, using a hand-written 5x7
bitmap font scaled up for readability. No network access, no randomness, no
third-party packages: two runs produce byte-identical output.

Run:  python3 main.py        (writes $MAKEFUN_OUTPUT_DIR/entry.png,
                              default /output/entry.png)

News facts embedded below were researched from live reporting on 6 Dec 2026
(USA Today, Reuters, Berkshire Hathaway, Jerusalem Post, Wall Street Journal,
Associated Press, The Hindu, Daily Jagran). Sources are named on the page.
"""

import os
import struct
import zlib

# ---------------------------------------------------------------------------
# 5x7 bitmap font. Each glyph is 7 rows of 5 characters: '#' = ink, '.' = blank.
# Lowercase letters sit on rows 2-6 (x-height) with descenders on row 6.
# ---------------------------------------------------------------------------
FONT = {
    "A": ("..#..", ".#.#.", "#...#", "#####", "#...#", "#...#", "#...#"),
    "B": ("####.", "#...#", "#...#", "####.", "#...#", "#...#", "####."),
    "C": (".####", "#....", "#....", "#....", "#....", "#....", ".####"),
    "D": ("####.", "#...#", "#...#", "#...#", "#...#", "#...#", "####."),
    "E": ("#####", "#....", "#....", "####.", "#....", "#....", "#####"),
    "F": ("#####", "#....", "#....", "####.", "#....", "#....", "#...."),
    "G": (".####", "#....", "#....", "#.###", "#...#", "#...#", ".###."),
    "H": ("#...#", "#...#", "#...#", "#####", "#...#", "#...#", "#...#"),
    "I": (".###.", "..#..", "..#..", "..#..", "..#..", "..#..", ".###."),
    "J": ("..###", "...#.", "...#.", "...#.", "...#.", "#..#.", ".##.."),
    "K": ("#...#", "#..#.", "#.#..", "##...", "#.#..", "#..#.", "#...#"),
    "L": ("#....", "#....", "#....", "#....", "#....", "#....", "#####"),
    "M": ("#...#", "##.##", "#.#.#", "#.#.#", "#...#", "#...#", "#...#"),
    "N": ("#...#", "##..#", "#.#.#", "#..##", "#...#", "#...#", "#...#"),
    "O": (".###.", "#...#", "#...#", "#...#", "#...#", "#...#", ".###."),
    "P": ("####.", "#...#", "#...#", "####.", "#....", "#....", "#...."),
    "Q": (".###.", "#...#", "#...#", "#...#", "#.#.#", "#..#.", ".##.#"),
    "R": ("####.", "#...#", "#...#", "####.", "#.#..", "#..#.", "#...#"),
    "S": (".####", "#....", "#....", ".###.", "....#", "....#", "####."),
    "T": ("#####", "..#..", "..#..", "..#..", "..#..", "..#..", "..#.."),
    "U": ("#...#", "#...#", "#...#", "#...#", "#...#", "#...#", ".###."),
    "V": ("#...#", "#...#", "#...#", "#...#", "#...#", ".#.#.", "..#.."),
    "W": ("#...#", "#...#", "#...#", "#.#.#", "#.#.#", "##.##", "#...#"),
    "X": ("#...#", ".#.#.", "..#..", "..#..", "..#..", ".#.#.", "#...#"),
    "Y": ("#...#", "#...#", ".#.#.", "..#..", "..#..", "..#..", "..#.."),
    "Z": ("#####", "....#", "...#.", "..#..", ".#...", "#....", "#####"),
    "a": (".....", ".....", ".####", "....#", ".####", "#...#", ".####"),
    "b": ("#....", "#....", "####.", "#...#", "#...#", "#...#", "####."),
    "c": (".....", ".....", ".####", "#....", "#....", "#....", ".####"),
    "d": ("....#", "....#", ".####", "#...#", "#...#", "#...#", ".####"),
    "e": (".....", ".....", ".###.", "#...#", "#####", "#....", ".###."),
    "f": ("..##.", ".#...", ".#...", "#####", ".#...", ".#...", ".#..."),
    "g": (".....", ".....", ".####", "#...#", "#...#", ".####", "....#"),
    "h": ("#....", "#....", "####.", "#...#", "#...#", "#...#", "#...#"),
    "i": (".....", "..#..", ".....", ".##..", "..#..", "..#..", ".###."),
    "j": (".....", "...#.", ".....", "..##.", "...#.", "...#.", "##..."),
    "k": ("#....", "#....", "#..#.", "#.#..", "##...", "#.#..", "#..#."),
    "l": (".##..", "..#..", "..#..", "..#..", "..#..", "..#..", ".###."),
    "m": (".....", ".....", "##.#.", "#.#.#", "#.#.#", "#.#.#", "#.#.#"),
    "n": (".....", ".....", "####.", "#...#", "#...#", "#...#", "#...#"),
    "o": (".....", ".....", ".###.", "#...#", "#...#", "#...#", ".###."),
    "p": (".....", ".....", "####.", "#...#", "#...#", "####.", "#...."),
    "q": (".....", ".....", ".####", "#...#", "#...#", ".####", "....#"),
    "r": (".....", ".....", "#.##.", "##..#", "#....", "#....", "#...."),
    "s": (".....", ".....", ".####", "#....", ".###.", "....#", "####."),
    "t": (".#...", ".#...", "#####", ".#...", ".#...", ".#...", "..##."),
    "u": (".....", ".....", "#...#", "#...#", "#...#", "#..##", ".##.#"),
    "v": (".....", ".....", "#...#", "#...#", "#...#", ".#.#.", "..#.."),
    "w": (".....", ".....", "#...#", "#...#", "#.#.#", "#.#.#", ".#.#."),
    "x": (".....", ".....", "#...#", ".#.#.", "..#..", ".#.#.", "#...#"),
    "y": (".....", ".....", "#...#", "#...#", "#...#", ".####", "....#"),
    "z": (".....", ".....", "#####", "...#.", "..#..", ".#...", "#####"),
    "0": (".###.", "#...#", "#..##", "#.#.#", "##..#", "#...#", ".###."),
    "1": ("..#..", ".##..", "..#..", "..#..", "..#..", "..#..", ".###."),
    "2": (".###.", "#...#", "....#", "...#.", "..#..", ".#...", "#####"),
    "3": ("####.", "....#", "....#", ".###.", "....#", "....#", "####."),
    "4": ("...#.", "..##.", ".#.#.", "#..#.", "#####", "...#.", "...#."),
    "5": ("#####", "#....", "####.", "....#", "....#", "#...#", ".###."),
    "6": (".###.", "#....", "#....", "####.", "#...#", "#...#", ".###."),
    "7": ("#####", "....#", "...#.", "...#.", "..#..", "..#..", "..#.."),
    "8": (".###.", "#...#", "#...#", ".###.", "#...#", "#...#", ".###."),
    "9": (".###.", "#...#", "#...#", ".####", "....#", "....#", ".###."),
    " ": (".....", ".....", ".....", ".....", ".....", ".....", "....."),
    ".": (".....", ".....", ".....", ".....", ".....", ".##..", ".##.."),
    ",": (".....", ".....", ".....", ".....", ".##..", "..#..", ".#..."),
    ":": (".....", ".##..", ".##..", ".....", ".##..", ".##..", "....."),
    ";": (".....", ".##..", ".##..", ".....", ".##..", "..#..", ".#..."),
    "!": ("..#..", "..#..", "..#..", "..#..", "..#..", ".....", "..#.."),
    "?": (".###.", "#...#", "....#", "...#.", "..#..", ".....", "..#.."),
    "'": ("..#..", "..#..", ".#...", ".....", ".....", ".....", "....."),
    '"': (".#.#.", ".#.#.", ".....", ".....", ".....", ".....", "....."),
    "-": (".....", ".....", ".....", "#####", ".....", ".....", "....."),
    "(": ("...#.", "..#..", ".#...", ".#...", ".#...", "..#..", "...#."),
    ")": (".#...", "..#..", "...#.", "...#.", "...#.", "..#..", ".#..."),
    "/": ("....#", "....#", "...#.", "..#..", ".#...", "#....", "#...."),
    "%": ("#...#", "#..#.", "...#.", "..#..", ".#...", "#..#.", "#...#"),
    "&": (".###.", "#...#", "#...#", ".#...", "#.#.#", "#..#.", ".##.#"),
    "$": ("..#..", ".####", "#.#..", ".###.", "..#.#", "####.", "..#.."),
    "@": (".###.", "#...#", "#.###", "#.#.#", "#.###", "#....", ".###."),
    "+": (".....", "..#..", "..#..", "#####", "..#..", "..#..", "....."),
    "=": (".....", ".....", "#####", ".....", "#####", ".....", "....."),
    "*": (".....", ".#.#.", "..#..", "#####", "..#..", ".#.#.", "....."),
    "#": (".#.#.", ".#.#.", "#####", ".#.#.", "#####", ".#.#.", ".#.#."),
    "_": (".....", ".....", ".....", ".....", ".....", ".....", "#####"),
    "[": (".###.", ".#...", ".#...", ".#...", ".#...", ".#...", ".###."),
    "]": (".###.", "...#.", "...#.", "...#.", "...#.", "...#.", ".###."),
    "\u2014": (".....", ".....", ".....", "#####", ".....", ".....", "....."),
    "\u2022": (".....", ".....", "..#..", ".###.", ".###.", "..#..", "....."),
}

# ---------------------------------------------------------------------------
# Canvas: a plain RGB pixel buffer with tiny drawing helpers.
# ---------------------------------------------------------------------------
W, H = 1024, 1024
PAPER = (248, 243, 230)
INK = (20, 20, 20)
RED = (163, 22, 33)
GREY = (90, 84, 72)
LIGHT = (214, 205, 184)


class Page:
    def __init__(self):
        self.px = bytearray(PAPER * W * H)

    def set(self, x, y, color):
        if 0 <= x < W and 0 <= y < H:
            i = (y * W + x) * 3
            self.px[i:i + 3] = bytes(color)

    def rect(self, x, y, w, h, color):
        for yy in range(y, y + h):
            for xx in range(x, x + w):
                self.set(xx, yy, color)

    def hline(self, x, y, w, color, thick=1):
        self.rect(x, y, w, thick, color)

    def text(self, x, y, s, scale, color=INK):
        cx = x
        for ch in s:
            glyph = FONT.get(ch, FONT["?"])
            for r in range(7):
                row = glyph[r]
                for c in range(5):
                    if row[c] == "#":
                        self.rect(cx + c * scale, y + r * scale, scale, scale, color)
            cx += 6 * scale
        return cx

    def text_w(self, s, scale):
        return len(s) * 6 * scale - scale

    def center(self, y, s, scale, color=INK):
        self.text((W - self.text_w(s, scale)) // 2, y, s, scale, color)

    def wrap(self, s, width, scale):
        """Greedy word wrap; returns list of lines fitting `width` pixels."""
        lines, cur = [], ""
        for word in s.split(" "):
            trial = word if not cur else cur + " " + word
            if self.text_w(trial, scale) <= width:
                cur = trial
            else:
                if cur:
                    lines.append(cur)
                cur = word
        if cur:
            lines.append(cur)
        return lines

    def para(self, x, y, s, width, scale, color=INK, leading=None):
        lh = leading if leading is not None else 7 * scale + 4
        for line in self.wrap(s, width, scale):
            self.text(x, y, line, scale, color)
            y += lh
        return y


def png_bytes(page):
    def chunk(kind, data):
        out = struct.pack(">I", len(data)) + kind + data
        return out + struct.pack(">I", zlib.crc32(kind + data) & 0xFFFFFFFF)

    raw = bytearray()
    for y in range(H):
        raw.append(0)  # filter: none
        raw += page.px[y * W * 3:(y + 1) * W * 3]
    ihdr = struct.pack(">IIBBBBB", W, H, 8, 2, 0, 0, 0)
    return (b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", ihdr)
            + chunk(b"IDAT", zlib.compress(bytes(raw), 9))
            + chunk(b"IEND", b""))


# ---------------------------------------------------------------------------
# The news. Researched from live reporting on Sunday 6 December 2026.
# ---------------------------------------------------------------------------
LEAD_KICKER = "THE LEAD  --  UNITED STATES"
LEAD_HEADLINE = "FORT HOOD GUNMAN EXECUTED BY FIRING SQUAD"
LEAD_DECK = ("Nidal Hasan, who killed 13 people in the 2009 attack, was put to "
             "death on Saturday after the Supreme Court turned away his appeal.")
LEAD_BODY = (
    "Nidal Hasan, the former Army major who killed 13 people and wounded dozens "
    "in the 2009 shooting at Fort Hood, Texas, was executed by a firing squad "
    "of 14 soldiers on Saturday afternoon. He was 56 and was pronounced dead "
    "at 1:17 p.m. local time, after the Supreme Court again rejected a "
    "last-minute appeal. (USA Today, 5 Dec)"
)

STORIES = [
    ("BUFFETT DIES AT 96",
     "Warren Buffett, the legendary investor who built Berkshire Hathaway into "
     "a trillion-dollar conglomerate, died peacefully on Tuesday, 1 December. "
     "He was 96. (Reuters, 1 Dec)"),
    ("WALTZ IS PRESS SECRETARY",
     "President Donald Trump has picked UN Ambassador Mike Waltz, the official "
     "who added a journalist to a Signal chat this year, as his next White "
     "House press secretary. (AP, 5 Dec)"),
    ("MINE ATTACK KILLS EIGHT",
     "Gunmen stormed the Reko Diq copper-gold mining camp in Balochistan on "
     "Saturday, killing eight people, including three foreigners. Security "
     "forces rescued more than 950 workers. (Reuters, 5 Dec)"),
    ("GAMBIA VOTES FOR PRESIDENT",
     "Gambians voted on Saturday, with incumbent Adama Barrow favoured to win "
     "a third term despite anger over prices and jobs. Final results are due "
     "on Sunday night. (Reuters, 5 Dec)"),
]

MARKETS_HEAD = "MARKETS: STOCKS SLIDE AS AI FEVER COOLS"
MARKETS_BODY = (
    "U.S. stocks fell sharply on Friday after a revenue warning from OpenAI "
    "and bruising Senate testimony from Nvidia chief Jensen Huang. (WSJ, 4 Dec)"
)

ALSO = [
    ("ISRAEL", "Eisenkot may say on Sunday he has formed a government. (Jerusalem Post)"),
    ("CHESS", "Gukesh drew game eight vs. Sindarov at the World Championship."),
    ("CULTURE", "Henna joins UNESCO's Intangible Cultural Heritage list."),
    ("ART", "Monet died 100 years ago; his Water Lilies endure. (AP)"),
]

FOOTER = "Sources: USA Today, Reuters, Berkshire Hathaway, Jerusalem Post, WSJ, AP."


def draw_flag(page, x, y, w, h):
    """A small drawn Stars and Stripes to stand in for the lead photograph."""
    ix, iy, iw, ih = x + 3, y + 3, w - 6, h - 6
    for i in range(13):
        top = iy + round(i * ih / 13)
        bot = iy + round((i + 1) * ih / 13)
        page.rect(ix, top, iw, bot - top, RED if i % 2 == 0 else PAPER)
    cw, ch = iw * 2 // 5, round(7 * ih / 13)
    page.rect(ix, iy, cw, ch, (30, 40, 90))
    for r in range(5):
        for c in range(6):
            sx = ix + 10 + c * (cw - 20) // 5
            sy = iy + 8 + r * (ch - 16) // 4
            page.rect(sx, sy, 4, 4, PAPER)
    # frame outline
    page.rect(x, y, w, 3, INK)
    page.rect(x, y + h - 3, w, 3, INK)
    page.rect(x, y, 3, h, INK)
    page.rect(x + w - 3, y, 3, h, INK)


def build():
    p = Page()
    MX = 36                      # side margin
    CW = W - 2 * MX              # content width
    y = 26

    # Masthead
    p.center(y, "THE FRONT PAGE", 7)
    y += 7 * 7 + 6
    p.hline(MX, y, CW, INK, 4)
    y += 7
    p.hline(MX, y, CW, INK, 1)
    y += 10
    p.center(y, "SUNDAY, 6 DECEMBER 2026  -  ONE PAGE, THE WHOLE DAY  -  No. 340", 2, GREY)
    y += 7 * 2 + 10
    p.hline(MX, y, CW, INK, 1)
    y += 14

    # Lead story
    p.text(MX, y, LEAD_KICKER, 2, RED)
    y += 7 * 2 + 6
    y = p.para(MX, y, LEAD_HEADLINE, CW, 5, INK, leading=7 * 5 + 3)
    y += 6
    y = p.para(MX, y, LEAD_DECK, CW, 2, GREY, leading=7 * 2 + 3)
    y += 10
    p.hline(MX, y, CW, LIGHT, 1)
    y += 10
    # Lead body (left) + drawn flag (right)
    flag_w, flag_h = 280, 130
    fx = MX + CW - flag_w
    draw_flag(p, fx, y, flag_w, flag_h)
    p.text(fx, y + flag_h + 6, "FORT HOOD, TEXAS", 2, GREY)
    body_end = p.para(MX, y, LEAD_BODY, CW - flag_w - 28, 2, INK, leading=7 * 2 + 3)
    y = max(body_end, y + flag_h + 6 + 14) + 12
    p.hline(MX, y, CW, INK, 2)
    y += 14

    # 2 x 2 grid of stories
    gap = 28
    col_w = (CW - gap) // 2
    row_tops = [y]
    for row in range(2):
        top = row_tops[row]
        tallest = 0
        for col in range(2):
            head, body = STORIES[row * 2 + col]
            x = MX + col * (col_w + gap)
            yy = top
            yy = p.para(x, yy, head, col_w, 3, INK, leading=7 * 3 + 3)
            yy += 5
            yy = p.para(x, yy, body, col_w, 2, INK, leading=7 * 2 + 3)
            tallest = max(tallest, yy - top)
        row_tops.append(top + tallest + 12)
    y = row_tops[2]
    p.hline(MX, y, CW, INK, 2)
    y += 14

    # Markets strip
    y = p.para(MX, y, MARKETS_HEAD, CW, 3, RED, leading=7 * 3 + 3)
    y += 5
    y = p.para(MX, y, MARKETS_BODY, CW, 2, INK, leading=7 * 2 + 3)
    y += 12
    p.hline(MX, y, CW, INK, 1)
    y += 12

    # Also today: one line each
    p.text(MX, y, "ALSO TODAY", 2, RED)
    y += 7 * 2 + 7
    for label, item in ALSO:
        p.text(MX, y, label + ":", 2, INK)
        lx = MX + p.text_w(label + ": ", 2)
        y = p.para(lx, y, item, CW - (lx - MX), 2, INK, leading=7 * 2 + 3)
        y += 5
    y += 3
    p.hline(MX, y, CW, INK, 4)
    y += 9
    y = p.para(MX, y, FOOTER, CW, 2, GREY, leading=7 * 2 + 3)
    assert y <= H - 20, "layout overflow: y=%d" % y
    return p


def main():
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(out_dir, exist_ok=True)
    data = png_bytes(build())
    with open(os.path.join(out_dir, "entry.png"), "wb") as f:
        f.write(data)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
