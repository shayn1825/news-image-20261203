#!/usr/bin/env python3
"""news-image-20261203: the day in eight stories, Thursday 3 Dec 2026.

Deterministic 1024x1024 PNG renderer (Python 3.12 stdlib only, no network).
Dark broadsheet: a numbered timeline of 8 verified stories from 3 Dec 2026.
Run twice -> identical bytes.
"""
import os
import struct
import zlib

W, H = 1024, 1024
BG = (16, 24, 40)
PANEL = (24, 34, 56)
CREAM = (240, 234, 214)
GOLD = (212, 175, 55)
RED = (224, 82, 60)
MUTE = (158, 168, 184)
LINE = (58, 74, 104)

# 5x7 font: each glyph is 7 ints, bit 4 = leftmost pixel column.
F = {
    'A': (0x0E, 0x11, 0x11, 0x1F, 0x11, 0x11, 0x11),
    'B': (0x1E, 0x11, 0x11, 0x1E, 0x11, 0x11, 0x1E),
    'C': (0x0E, 0x11, 0x10, 0x10, 0x10, 0x11, 0x0E),
    'D': (0x1E, 0x11, 0x11, 0x11, 0x11, 0x11, 0x1E),
    'E': (0x1F, 0x10, 0x10, 0x1E, 0x10, 0x10, 0x1F),
    'F': (0x1F, 0x10, 0x10, 0x1E, 0x10, 0x10, 0x10),
    'G': (0x0E, 0x11, 0x10, 0x17, 0x11, 0x11, 0x0F),
    'H': (0x11, 0x11, 0x11, 0x1F, 0x11, 0x11, 0x11),
    'I': (0x0E, 0x04, 0x04, 0x04, 0x04, 0x04, 0x0E),
    'J': (0x07, 0x02, 0x02, 0x02, 0x02, 0x12, 0x0C),
    'K': (0x11, 0x12, 0x14, 0x18, 0x14, 0x12, 0x11),
    'L': (0x10, 0x10, 0x10, 0x10, 0x10, 0x10, 0x1F),
    'M': (0x11, 0x1B, 0x15, 0x15, 0x11, 0x11, 0x11),
    'N': (0x11, 0x19, 0x15, 0x13, 0x11, 0x11, 0x11),
    'O': (0x0E, 0x11, 0x11, 0x11, 0x11, 0x11, 0x0E),
    'P': (0x1E, 0x11, 0x11, 0x1E, 0x10, 0x10, 0x10),
    'Q': (0x0E, 0x11, 0x11, 0x11, 0x15, 0x12, 0x0D),
    'R': (0x1E, 0x11, 0x11, 0x1E, 0x14, 0x12, 0x11),
    'S': (0x0F, 0x10, 0x10, 0x0E, 0x01, 0x01, 0x1E),
    'T': (0x1F, 0x04, 0x04, 0x04, 0x04, 0x04, 0x04),
    'U': (0x11, 0x11, 0x11, 0x11, 0x11, 0x11, 0x0E),
    'V': (0x11, 0x11, 0x11, 0x11, 0x11, 0x0A, 0x04),
    'W': (0x11, 0x11, 0x11, 0x15, 0x15, 0x1B, 0x11),
    'X': (0x11, 0x11, 0x0A, 0x04, 0x0A, 0x11, 0x11),
    'Y': (0x11, 0x11, 0x0A, 0x04, 0x04, 0x04, 0x04),
    'Z': (0x1F, 0x01, 0x02, 0x04, 0x08, 0x10, 0x1F),
    '0': (0x0E, 0x11, 0x13, 0x15, 0x19, 0x11, 0x0E),
    '1': (0x04, 0x0C, 0x04, 0x04, 0x04, 0x04, 0x0E),
    '2': (0x0E, 0x11, 0x01, 0x06, 0x08, 0x10, 0x1F),
    '3': (0x1F, 0x02, 0x04, 0x02, 0x01, 0x11, 0x0E),
    '4': (0x02, 0x06, 0x0A, 0x12, 0x1F, 0x02, 0x02),
    '5': (0x1F, 0x10, 0x1E, 0x01, 0x01, 0x11, 0x0E),
    '6': (0x06, 0x08, 0x10, 0x1E, 0x11, 0x11, 0x0E),
    '7': (0x1F, 0x01, 0x02, 0x04, 0x08, 0x08, 0x08),
    '8': (0x0E, 0x11, 0x11, 0x0E, 0x11, 0x11, 0x0E),
    '9': (0x0E, 0x11, 0x11, 0x0F, 0x01, 0x02, 0x0C),
    ' ': (0, 0, 0, 0, 0, 0, 0),
    '.': (0, 0, 0, 0, 0, 0x0C, 0x0C),
    ',': (0, 0, 0, 0, 0x0C, 0x04, 0x08),
    ':': (0, 0x0C, 0x0C, 0, 0x0C, 0x0C, 0),
    ';': (0, 0x0C, 0x0C, 0, 0x0C, 0x04, 0x08),
    "'": (0x04, 0x04, 0x08, 0, 0, 0, 0),
    '-': (0, 0, 0, 0x0E, 0, 0, 0),
    '\u2014': (0, 0, 0, 0x1F, 0, 0, 0),
    '$': (0x04, 0x0F, 0x14, 0x0E, 0x05, 0x1E, 0x04),
    '%': (0x19, 0x1A, 0x02, 0x04, 0x08, 0x16, 0x13),
    '/': (0x01, 0x02, 0x02, 0x04, 0x08, 0x08, 0x10),
    '(': (0x02, 0x04, 0x08, 0x08, 0x08, 0x04, 0x02),
    ')': (0x08, 0x04, 0x02, 0x02, 0x02, 0x04, 0x08),
    '&': (0x0C, 0x12, 0x14, 0x08, 0x15, 0x12, 0x0D),
    '!': (0x04, 0x04, 0x04, 0x04, 0x04, 0, 0x04),
    '?': (0x0E, 0x11, 0x01, 0x06, 0x04, 0, 0x04),
    '+': (0, 0x04, 0x04, 0x1F, 0x04, 0x04, 0),
    '=': (0, 0, 0x1F, 0, 0x1F, 0, 0),
    '\u2022': (0, 0, 0x0E, 0x0E, 0x0E, 0, 0),
}

buf = bytearray(W * H * 3)


def dot(x, y, c):
    if 0 <= x < W and 0 <= y < H:
        i = (y * W + x) * 3
        buf[i], buf[i + 1], buf[i + 2] = c


def rect(x, y, w, h, c):
    for yy in range(max(y, 0), min(y + h, H)):
        for xx in range(max(x, 0), min(x + w, W)):
            dot(xx, yy, c)


def seg(x0, y0, x1, y1, c, t=1):
    dx, dy = abs(x1 - x0), abs(y1 - y0)
    sx = 1 if x0 < x1 else -1
    sy = 1 if y0 < y1 else -1
    e = dx - dy
    while True:
        rect(x0 - t // 2, y0 - t // 2, t, t, c)
        if x0 == x1 and y0 == y1:
            break
        e2 = 2 * e
        if e2 > -dy:
            e -= dy
            x0 += sx
        if e2 < dx:
            e += dx
            y0 += sy


def disc(cx, cy, r, c):
    for yy in range(cy - r, cy + r + 1):
        for xx in range(cx - r, cx + r + 1):
            if (xx - cx) ** 2 + (yy - cy) ** 2 <= r * r:
                dot(xx, yy, c)


def draw_text(s, x, y, sc, c=CREAM):
    cx = x
    for ch in s:
        g = F.get(ch.upper(), F[' '])
        for row in range(7):
            bits = g[row]
            for col in range(5):
                if bits & (1 << (4 - col)):
                    rect(cx + col * sc, y + row * sc, sc, sc, c)
        cx += 6 * sc
    return cx - x - sc


def text_w(s, sc):
    return len(s) * 6 * sc - sc


def flow(s, maxw, sc):
    out, cur = [], ''
    for w in s.split(' '):
        t = (cur + ' ' + w) if cur else w
        if text_w(t, sc) <= maxw:
            cur = t
        else:
            if cur:
                out.append(cur)
            cur = w
    if cur:
        out.append(cur)
    return out


# --- pictograms -----------------------------------------------------------
def pic_chip(x, y, s):
    rect(x + s // 4, y + s // 4, s // 2, s // 2, GOLD)
    rect(x + s // 3, y + s // 3, s // 3, s // 3, BG)
    for k in range(3):
        rect(x + k * s // 3, y, s // 6, s // 4, GOLD)
        rect(x + k * s // 3, y + s * 3 // 4, s // 6, s // 4, GOLD)


def pic_doc(x, y, s):
    rect(x + s // 4, y + s // 8, s // 2, s * 3 // 4, CREAM)
    rect(x + s // 3, y + s // 4, s // 3, 3, BG)
    rect(x + s // 3, y + s // 2, s // 3, 3, BG)
    rect(x + s // 3, y + s * 2 // 3, s // 4, 3, RED)


def pic_phone(x, y, s):
    seg(x + s // 4, y + s // 4, x + s * 3 // 4, y + s // 2, RED, 5)
    seg(x + s * 3 // 4, y + s // 2, x + s // 3, y + s * 3 // 4, RED, 5)
    disc(x + s // 4, y + s // 4, 4, CREAM)
    disc(x + s // 3, y + s * 3 // 4, 4, CREAM)


def pic_mine(x, y, s):
    disc(x + s // 2, y + s // 2, s // 4, RED)
    for k in range(8):
        import math
        a = k * math.pi / 4
        seg(x + s // 2, y + s // 2,
            x + s // 2 + int((s // 2) * math.cos(a)),
            y + s // 2 + int((s // 2) * math.sin(a)), RED, 3)


def pic_shield(x, y, s):
    pts = [(x + s // 2, y), (x + s, y + s // 4), (x + s, y + s // 2),
           (x + s // 2, y + s), (x, y + s // 2), (x, y + s // 4)]
    for a, b in zip(pts, pts[1:] + pts[:1]):
        seg(a[0], a[1], b[0], b[1], GOLD, 3)
    seg(x + s // 3, y + s // 2, x + s // 2, y + s * 2 // 3, GOLD, 3)
    seg(x + s // 2, y + s * 2 // 3, x + s * 2 // 3, y + s // 3, GOLD, 3)


def pic_chart(x, y, s):
    seg(x, y + s * 3 // 4, x + s // 3, y + s // 2, GOLD, 4)
    seg(x + s // 3, y + s // 2, x + s * 2 // 3, y + s * 2 // 3, GOLD, 4)
    seg(x + s * 2 // 3, y + s * 2 // 3, x + s, y + s // 5, GOLD, 4)
    seg(x + s, y + s // 5, x + s * 4 // 5, y + s // 5, GOLD, 4)
    seg(x + s, y + s // 5, x + s, y + s * 2 // 5, GOLD, 4)


def pic_atom(x, y, s):
    disc(x + s // 2, y + s // 2, 4, GOLD)
    for k in range(3):
        import math
        a = k * math.pi / 3
        x0 = x + s // 2 + int((s // 3) * math.cos(a))
        y0 = y + s // 2 + int((s // 3) * math.sin(a))
        x1 = x + s // 2 - int((s // 3) * math.cos(a))
        y1 = y + s // 2 - int((s // 3) * math.sin(a))
        seg(x0, y0, x1, y1, GOLD, 2)


def pic_flag(x, y, s):
    seg(x + s // 4, y + s // 8, x + s // 4, y + s * 7 // 8, CREAM, 3)
    rect(x + s // 4, y + s // 8, s * 5 // 8, s // 3, RED)
    rect(x + s // 4, y + s // 8 + s // 6, s * 5 // 8, 3, CREAM)


PICS = [pic_chip, pic_doc, pic_phone, pic_mine,
        pic_shield, pic_chart, pic_atom, pic_flag]

NEWS = [
    ("WASHINGTON", "SENATE GRILLS NVIDIA CHIEF HUANG",
     "Admits AI chips were smuggled into China; senators attack his credibility."),
    ("WASHINGTON", "SENATE VOTES TO FREE EPSTEIN FILES",
     "Unanimous vote forces release of more files on the late sex offender."),
    ("EUROPE", "RUSSIA SUMMONS UK AND FRENCH ENVOYS",
     "Moscow protests an alleged Burnham-Macron call both capitals call fake."),
    ("GULF", "TANKER HITS MINE IN HORMUZ STRAIT",
     "Iran says a tanker exploded on a sea mine; a US drone was downed nearby."),
    ("CARIBBEAN", "SALVADORAN TROOPS SECURE HAITI SITES",
     "Power plant and coast guard HQ retaken from gangs near Port-au-Prince."),
    ("WASHINGTON", "TRUMP: CUT RATES, WARSH CALLED ME",
     "President says the US should lower rates after a call from the Fed chair."),
    ("PARIS", "FRANCE PLANS EIGHT NEW REACTORS",
     "Macron to announce plans for eight new nuclear reactors next week."),
    ("MEXICO CITY", "MEXICO PROBES CITIZENS SENT TO WAR",
     "Sheinbaum in talks with Russia over Mexicans recruited to fight in Ukraine."),
]


def band(y, h, idx):
    kicker, head, deck = NEWS[idx]
    rect(24, y, W - 48, h, PANEL)
    rect(24, y, 4, h, GOLD if idx % 2 == 0 else RED)
    num = "%02d" % (idx + 1)
    draw_text(num, 40, y + 22, 5, GOLD if idx % 2 == 0 else RED)
    PICS[idx](118, y + (h - 56) // 2, 56)
    draw_text(kicker, 196, y + 12, 2, RED)
    draw_text(head, 196, y + 34, 3, CREAM)
    dl = flow(deck, W - 48 - 196 - 24, 2)
    yy = y + 62
    for ln in dl[:2]:
        draw_text(ln, 196, yy, 2, MUTE)
        yy += 16


def main():
    rect(0, 0, W, H, BG)
    title = "THE DAY IN EIGHT STORIES"
    draw_text(title, (W - text_w(title, 6)) // 2, 26, 6, CREAM)
    rect(28, 82, W - 56, 3, GOLD)
    date = "THURSDAY \u2014 3 DECEMBER 2026"
    draw_text(date, (W - text_w(date, 4)) // 2, 96, 4, GOLD)
    rect(28, 138, W - 56, 2, LINE)
    y = 152
    for i in range(8):
        band(y, 96, i)
        y += 96 + 8
    foot = "8 STORIES \u2022 ONE DAY \u2022 ALL FROM THURSDAY 3 DECEMBER 2026"
    draw_text(foot, (W - text_w(foot, 2)) // 2, 990, 2, MUTE)
    raw = bytearray()
    for yy in range(H):
        raw.append(0)
        raw += buf[yy * W * 3:(yy + 1) * W * 3]

    def chunk(t, data):
        c = struct.pack(">I", len(data)) + t + data
        return c + struct.pack(">I", zlib.crc32(t + data) & 0xffffffff)

    png = b"\x89PNG\r\n\x1a\n"
    png += chunk(b"IHDR", struct.pack(">IIBBBBB", W, H, 8, 2, 0, 0, 0))
    png += chunk(b"IDAT", zlib.compress(bytes(raw), 9))
    png += chunk(b"IEND", b"")
    out = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(out, exist_ok=True)
    with open(os.path.join(out, "entry.png"), "wb") as f:
        f.write(png)


if __name__ == "__main__":
    main()
