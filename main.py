#!/usr/bin/env python3
"""The World in One Day - 28 November 2026.

A newspaper front page summing up Saturday 28 November 2026 in one
image. Pure Python 3.13 standard library only: a hand-written 5x7
bitmap font, a small canvas, and a zlib PNG encoder. No network, no
randomness, no timestamps - the same bytes on every run.

Writes /output/entry.png (1024x1024, well under 1 MiB).
"""

import os
import struct
import zlib

W, H = 1024, 1024
PAPER = (246, 241, 231)
INK = (17, 17, 17)
RED = (163, 18, 18)
GREY = (90, 86, 78)
LIGHT = (226, 219, 203)

# 5x7 bitmap font. Each glyph is 7 rows; each row is a 5-bit number,
# bit 4 = leftmost pixel. Only the characters the page needs.
FONT = {
    "A": (0x0E, 0x11, 0x11, 0x1F, 0x11, 0x11, 0x11),
    "B": (0x1E, 0x11, 0x11, 0x1E, 0x11, 0x11, 0x1E),
    "C": (0x0E, 0x11, 0x10, 0x10, 0x10, 0x11, 0x0E),
    "D": (0x1E, 0x11, 0x11, 0x11, 0x11, 0x11, 0x1E),
    "E": (0x1F, 0x10, 0x10, 0x1E, 0x10, 0x10, 0x1F),
    "F": (0x1F, 0x10, 0x10, 0x1E, 0x10, 0x10, 0x10),
    "G": (0x0E, 0x11, 0x10, 0x17, 0x11, 0x11, 0x0F),
    "H": (0x11, 0x11, 0x11, 0x1F, 0x11, 0x11, 0x11),
    "I": (0x0E, 0x04, 0x04, 0x04, 0x04, 0x04, 0x0E),
    "J": (0x07, 0x02, 0x02, 0x02, 0x02, 0x12, 0x0C),
    "K": (0x11, 0x12, 0x14, 0x18, 0x14, 0x12, 0x11),
    "L": (0x10, 0x10, 0x10, 0x10, 0x10, 0x10, 0x1F),
    "M": (0x11, 0x1B, 0x15, 0x15, 0x11, 0x11, 0x11),
    "N": (0x11, 0x19, 0x15, 0x13, 0x11, 0x11, 0x11),
    "O": (0x0E, 0x11, 0x11, 0x11, 0x11, 0x11, 0x0E),
    "P": (0x1E, 0x11, 0x11, 0x1E, 0x10, 0x10, 0x10),
    "Q": (0x0E, 0x11, 0x11, 0x11, 0x15, 0x12, 0x0D),
    "R": (0x1E, 0x11, 0x11, 0x1E, 0x14, 0x12, 0x11),
    "S": (0x0F, 0x10, 0x10, 0x0E, 0x01, 0x01, 0x1E),
    "T": (0x1F, 0x04, 0x04, 0x04, 0x04, 0x04, 0x04),
    "U": (0x11, 0x11, 0x11, 0x11, 0x11, 0x11, 0x0E),
    "V": (0x11, 0x11, 0x11, 0x11, 0x11, 0x0A, 0x04),
    "W": (0x11, 0x11, 0x11, 0x15, 0x15, 0x1B, 0x11),
    "X": (0x11, 0x11, 0x0A, 0x04, 0x0A, 0x11, 0x11),
    "Y": (0x11, 0x11, 0x0A, 0x04, 0x04, 0x04, 0x04),
    "Z": (0x1F, 0x01, 0x02, 0x04, 0x08, 0x10, 0x1F),
    "0": (0x0E, 0x11, 0x13, 0x15, 0x19, 0x11, 0x0E),
    "1": (0x04, 0x0C, 0x04, 0x04, 0x04, 0x04, 0x0E),
    "2": (0x0E, 0x11, 0x01, 0x06, 0x08, 0x10, 0x1F),
    "3": (0x1F, 0x02, 0x04, 0x02, 0x01, 0x11, 0x0E),
    "4": (0x02, 0x06, 0x0A, 0x12, 0x1F, 0x02, 0x02),
    "5": (0x1F, 0x10, 0x1E, 0x01, 0x01, 0x11, 0x0E),
    "6": (0x06, 0x08, 0x10, 0x1E, 0x11, 0x11, 0x0E),
    "7": (0x1F, 0x01, 0x02, 0x04, 0x08, 0x08, 0x08),
    "8": (0x0E, 0x11, 0x11, 0x0E, 0x11, 0x11, 0x0E),
    "9": (0x0E, 0x11, 0x11, 0x0F, 0x01, 0x02, 0x0C),
    " ": (0, 0, 0, 0, 0, 0, 0),
    ".": (0, 0, 0, 0, 0, 0x0C, 0x0C),
    ",": (0, 0, 0, 0, 0x0C, 0x04, 0x08),
    ":": (0, 0x0C, 0x0C, 0, 0x0C, 0x0C, 0),
    ";": (0, 0x0C, 0x0C, 0, 0x0C, 0x04, 0x08),
    "-": (0, 0, 0, 0x0E, 0, 0, 0),
    "!": (0x04, 0x04, 0x04, 0x04, 0x04, 0, 0x04),
    "?": (0x0E, 0x11, 0x01, 0x02, 0x04, 0, 0x04),
    "/": (0x01, 0x01, 0x02, 0x04, 0x08, 0x10, 0x10),
    "(": (0x02, 0x04, 0x08, 0x08, 0x08, 0x04, 0x02),
    ")": (0x08, 0x04, 0x02, 0x02, 0x02, 0x04, 0x08),
    "%": (0x19, 0x19, 0x02, 0x04, 0x08, 0x13, 0x13),
    "&": (0x0C, 0x12, 0x14, 0x08, 0x15, 0x12, 0x0D),
    "'": (0x04, 0x04, 0x08, 0, 0, 0, 0),
    "+": (0, 0x04, 0x04, 0x1F, 0x04, 0x04, 0),
    "=": (0, 0, 0x1F, 0, 0x1F, 0, 0),
    "$": (0x04, 0x0F, 0x14, 0x0E, 0x05, 0x1E, 0x04),
    "*": (0, 0x04, 0x15, 0x0E, 0x15, 0x04, 0),
}


class Canvas:
    def __init__(self, w, h, bg):
        self.w = w
        self.h = h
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

    def frame(self, x, y, w, h, color, thick=1):
        self.hline(x, y, w, color, thick)
        self.hline(x, y + h - thick, w, color, thick)
        self.vline(x, y, h, color, thick)
        self.vline(x + w - thick, y, h, color, thick)


def text_width(s, scale):
    return len(s) * 6 * scale


def draw_text(cv, x, y, s, scale, color):
    s = s.upper()
    cx = x
    for ch in s:
        glyph = FONT.get(ch, FONT[" "])
        for row in range(7):
            bits = glyph[row]
            for col in range(5):
                if bits & (1 << (4 - col)):
                    cv.rect(cx + col * scale, y + row * scale,
                            scale, scale, color)
        cx += 6 * scale
    return cx


def draw_centered(cv, y, s, scale, color, x0=0, x1=W):
    w = text_width(s, scale)
    draw_text(cv, x0 + (x1 - x0 - w) // 2, y, s, scale, color)


def wrap(s, max_chars):
    """Greedy word wrap; returns a list of lines, each <= max_chars."""
    lines, cur = [], ""
    for word in s.split(" "):
        if not cur:
            cur = word
        elif len(cur) + 1 + len(word) <= max_chars:
            cur += " " + word
        else:
            lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    return lines


def draw_para(cv, x, y, s, scale, color, max_chars, leading=None):
    if leading is None:
        leading = 9 * scale
    for line in wrap(s, max_chars):
        draw_text(cv, x, y, line, scale, color)
        y += leading
    return y


def png_bytes(cv):
    raw = bytearray()
    stride = cv.w * 3
    for y in range(cv.h):
        raw.append(0)
        raw += cv.px[y * stride:(y + 1) * stride]
    comp = zlib.compress(bytes(raw), 9)

    def chunk(kind, data):
        out = struct.pack(">I", len(data)) + kind + data
        out += struct.pack(">I", zlib.crc32(kind + data) & 0xFFFFFFFF)
        return out

    ihdr = struct.pack(">IIBBBBB", cv.w, cv.h, 8, 2, 0, 0, 0)
    return (b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", ihdr)
            + chunk(b"IDAT", comp) + chunk(b"IEND", b""))


# ---- The day: Saturday 28 November 2026 (researched live) ----
LEAD_KICKER = "AFGHANISTAN - KUNAR PROVINCE"
LEAD_HEAD = "BLAST BESIDE SCHOOL KILLS SEVEN STUDENTS"
LEAD_BODY = ("AN EXPLOSIVES DEPOT BESIDE A MIDDLE SCHOOL IN ASADABAD BLEW UP "
             "ON SATURDAY MORNING, KILLING SEVEN STUDENTS AND WOUNDING NEARLY "
             "100 PEOPLE. OFFICIALS BLAME NEGLIGENCE AT THE DEPOT.")

PANELS = [
    ("UKRAINE - KYIV",
     "KYIV OFFERS BLACK SEA CEASEFIRE",
     "RUSSIA SAYS IT SHOT DOWN 1,246 UKRAINIAN DRONES OVERNIGHT, A RECORD "
     "CLAIM. KYIV SAYS 141 OF 162 RUSSIAN DRONES WERE DOWNED, AND PROPOSED "
     "A CEASEFIRE TO LET GRAIN SHIPS SAIL."),
    ("TAIWAN - TAIPEI",
     "TAIWAN VOTES AS CHINA SENDS WARPLANES",
     "VOTERS CAST BALLOTS IN LOCAL ELECTIONS ACROSS 22 CITIES, PLUS A VOTE "
     "ON NUCLEAR POWER. THE KMT HELD TAIPEI AS CHINA SENT 33 WARPLANES AND "
     "EIGHT WARSHIPS AROUND THE ISLAND."),
    ("AUSTRALIA - VICTORIA",
     "LABOR OUT AFTER 12 YEARS IN VICTORIA",
     "THE CONSERVATIVE COALITION WON A LANDSLIDE IN VICTORIA'S STATE "
     "ELECTION. JESS WILSON, 36, BECOMES THE STATE'S FIRST ELECTED FEMALE "
     "PREMIER AND ITS YOUNGEST."),
    ("SPAIN - MADRID",
     "SPAIN VOTES SUNDAY IN SNAP ELECTION",
     "SPANIARDS HEAD TO THE POLLS AFTER SANCHEZ CALLED A SNAP VOTE. FINAL "
     "POLLS PUT THE CONSERVATIVE PEOPLE'S PARTY AHEAD, WITH VOX CLOSE "
     "ENOUGH FOR A JOINT MAJORITY."),
]

MINI_LEFT = ("GAZA CITY",
             "ISRAELI STRIKE KILLS TWO MSF STAFF",
             "THE ARMY CONFIRMED THE STRIKE OUTSIDE A CLINIC IN GAZA CITY. "
             "IT BRINGS MSF STAFF KILLED IN GAZA TO 17.")
MINI_RIGHT = ("KENYA - MOMBASA",
              "CULT LEADER GUILTY OVER 123 DEATHS",
              "PAUL MACKENZIE WAS FOUND GUILTY OF MANSLAUGHTER OVER 123 "
              "FOLLOWERS TOLD TO FAST TO DEATH IN SHAKAHOLA FOREST.")
TICKER = "MARKETS: S&P 500 +1.6%  -  SHANGHAI +3.7%  -  BRENT OIL $91  -  FTSE +0.8%"


def build():
    cv = Canvas(W, H, PAPER)
    cv.frame(8, 8, W - 16, H - 16, INK, 4)

    # Masthead
    draw_centered(cv, 34, "THE WORLD IN ONE DAY", 6, INK)
    cv.hline(40, 108, W - 80, INK, 3)
    draw_centered(cv, 124, "SATURDAY, 28 NOVEMBER 2026", 3, RED)
    draw_centered(cv, 152, "SIX STORIES FROM AROUND THE GLOBE", 2, GREY)

    # Lead story
    y = 196
    draw_centered(cv, y, LEAD_KICKER, 2, RED)
    y += 30
    for line in wrap(LEAD_HEAD, 30):
        draw_centered(cv, y, line, 4, INK)
        y += 44
    y += 8
    draw_para(cv, 90, y, LEAD_BODY, 2, INK, 74)
    cv.hline(40, 396, W - 80, INK, 3)

    # 2x2 panel grid
    px0, py0 = 40, 420
    pw, ph = 462, 168
    gx, gy = 20, 20
    for i, (kicker, head, body) in enumerate(PANELS):
        x = px0 + (i % 2) * (pw + gx)
        yy = py0 + (i // 2) * (ph + gy)
        cv.frame(x, yy, pw, ph, INK, 2)
        cv.rect(x + 2, yy + 2, pw - 4, 26, LIGHT)
        draw_text(cv, x + 12, yy + 8, kicker, 2, RED)
        draw_para(cv, x + 12, yy + 40, head, 2, INK, 36, leading=18)
        draw_para(cv, x + 12, yy + 84, body, 1, INK, 68, leading=12)

    # Bottom band: two mini stories
    by = 800
    cv.hline(40, by, W - 80, INK, 3)
    draw_text(cv, 40, by + 16, MINI_LEFT[0], 2, RED)
    draw_para(cv, 40, by + 42, MINI_LEFT[1], 2, INK, 36, leading=18)
    draw_para(cv, 40, by + 84, MINI_LEFT[2], 1, INK, 68, leading=12)
    cv.vline(512, by + 12, 140, INK, 2)
    draw_text(cv, 532, by + 16, MINI_RIGHT[0], 2, RED)
    draw_para(cv, 532, by + 42, MINI_RIGHT[1], 2, INK, 36, leading=18)
    draw_para(cv, 532, by + 84, MINI_RIGHT[2], 1, INK, 68, leading=12)

    # Markets ticker + footer
    cv.hline(40, 956, W - 80, INK, 2)
    draw_centered(cv, 968, TICKER, 1, GREY)
    draw_centered(cv, 992, "SIX STORIES, ONE PLANET - 28 NOVEMBER 2026", 1, GREY)
    return cv


def main():
    cv = build()
    data = png_bytes(cv)
    os.makedirs("/output", exist_ok=True)
    with open("/output/entry.png", "wb") as f:
        f.write(data)
    os.chmod("/output/entry.png", 0o644)
    print("wrote /output/entry.png %d bytes %dx%d" % (len(data), W, H))


if __name__ == "__main__":
    main()
