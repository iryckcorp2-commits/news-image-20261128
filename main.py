"""The World Today, front page for Saturday, 28 November 2026.

Draws a 1024x1024 newspaper front page entirely in code: a hand-built
5x7 bitmap font and a small PNG encoder written with struct and zlib.
Standard library only. No photos, no network, no randomness, no clock.
The output is byte-identical on every run.

Usage:
    MAKEFUN_OUTPUT_DIR=out python3 main.py
Writes out/entry.png (defaults to /output/entry.png).
"""

import os
import struct
import zlib

W = 1024
H = 1024

BLACK = (0, 0, 0)
WHITE = (255, 255, 255)

# 5x7 bitmap font. Each glyph is 7 rows; each row is a 5-bit number,
# bit 4 is the leftmost pixel. Only the characters the page needs.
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
    "2": (0x0E, 0x11, 0x01, 0x02, 0x04, 0x08, 0x1F),
    "3": (0x0E, 0x11, 0x01, 0x06, 0x01, 0x11, 0x0E),
    "4": (0x02, 0x06, 0x0A, 0x12, 0x1F, 0x02, 0x02),
    "5": (0x1F, 0x10, 0x1E, 0x01, 0x01, 0x11, 0x0E),
    "6": (0x06, 0x08, 0x10, 0x1E, 0x11, 0x11, 0x0E),
    "7": (0x1F, 0x01, 0x02, 0x04, 0x08, 0x08, 0x08),
    "8": (0x0E, 0x11, 0x11, 0x0E, 0x11, 0x11, 0x0E),
    "9": (0x0E, 0x11, 0x11, 0x0F, 0x01, 0x02, 0x0C),
    " ": (0x00, 0x00, 0x00, 0x00, 0x00, 0x00, 0x00),
    ".": (0x00, 0x00, 0x00, 0x00, 0x00, 0x0C, 0x0C),
    ",": (0x00, 0x00, 0x00, 0x00, 0x0C, 0x04, 0x08),
    "'": (0x04, 0x04, 0x08, 0x00, 0x00, 0x00, 0x00),
    ":": (0x00, 0x0C, 0x0C, 0x00, 0x0C, 0x0C, 0x00),
    ";": (0x00, 0x0C, 0x0C, 0x00, 0x0C, 0x04, 0x08),
    "-": (0x00, 0x00, 0x00, 0x1F, 0x00, 0x00, 0x00),
    "%": (0x19, 0x19, 0x02, 0x04, 0x08, 0x13, 0x13),
    "(": (0x02, 0x04, 0x08, 0x08, 0x08, 0x04, 0x02),
    ")": (0x08, 0x04, 0x02, 0x02, 0x02, 0x04, 0x08),
    "&": (0x0C, 0x12, 0x14, 0x08, 0x15, 0x12, 0x0D),
    "/": (0x01, 0x01, 0x02, 0x04, 0x08, 0x10, 0x10),
    '"': (0x0A, 0x0A, 0x0A, 0x00, 0x00, 0x00, 0x00),
    "+": (0x00, 0x04, 0x04, 0x1F, 0x04, 0x04, 0x00),
    "=": (0x00, 0x00, 0x1F, 0x00, 0x1F, 0x00, 0x00),
    "?": (0x0E, 0x11, 0x01, 0x02, 0x04, 0x00, 0x04),
    "!": (0x04, 0x04, 0x04, 0x04, 0x04, 0x00, 0x04),
    "$": (0x04, 0x0F, 0x14, 0x0E, 0x05, 0x1E, 0x04),
}


def new_canvas():
    return bytearray(b"\xff" * (W * H * 3))


def fill_rect(cv, x, y, w, h, color):
    r, g, b = color
    for yy in range(y, y + h):
        if yy < 0 or yy >= H:
            continue
        base = (yy * W + x) * 3
        for xx in range(max(x, 0), min(x + w, W)):
            i = (yy * W + xx) * 3
            cv[i] = r
            cv[i + 1] = g
            cv[i + 2] = b
    return cv


def hline(cv, x, y, w, thick, color=BLACK):
    fill_rect(cv, x, y, w, thick, color)


def draw_box(cv, x, y, w, h, thick=2):
    hline(cv, x, y, w, thick)
    hline(cv, x, y + h - thick, w, thick)
    fill_rect(cv, x, y, thick, h, BLACK)
    fill_rect(cv, x + w - thick, y, thick, h, BLACK)


def text_w(s, scale):
    if not s:
        return 0
    return len(s) * 6 * scale - scale


def draw_text(cv, x, y, s, scale, color=BLACK):
    s = s.upper()
    cx = x
    for ch in s:
        glyph = FONT.get(ch, FONT[" "])
        for row in range(7):
            bits = glyph[row]
            for col in range(5):
                if bits & (1 << (4 - col)):
                    fill_rect(cv, cx + col * scale, y + row * scale,
                              scale, scale, color)
        cx += 6 * scale


def draw_centered(cv, cx, y, s, scale, color=BLACK):
    draw_text(cv, cx - text_w(s, scale) // 2, y, s, scale, color)


def wrap(text, max_w, scale):
    lines = []
    cur = ""
    for word in text.split(" "):
        trial = word if not cur else cur + " " + word
        if text_w(trial, scale) <= max_w or not cur:
            cur = trial
        else:
            lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    return lines


def draw_card(cv, x, y, w, h, tag, headline, body,
              tag_scale=2, head_scale=3, body_scale=2):
    draw_box(cv, x, y, w, h, 2)
    ix = x + 16
    iw = w - 32
    cy = y + 14
    draw_text(cv, ix, cy, tag, tag_scale)
    cy += 7 * tag_scale + 8
    for line in wrap(headline, iw, head_scale):
        draw_text(cv, ix, cy, line, head_scale)
        cy += 7 * head_scale + 6
    cy += 4
    for line in wrap(body, iw, body_scale):
        draw_text(cv, ix, cy, line, body_scale)
        cy += 7 * body_scale + 5
    return cy


def png_bytes(cv):
    raw = bytearray()
    stride = W * 3
    for y in range(H):
        raw.append(0)
        raw += cv[y * stride:(y + 1) * stride]
    comp = zlib.compress(bytes(raw), 9)

    def chunk(tag, data):
        out = struct.pack(">I", len(data)) + tag + data
        out += struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF)
        return out

    ihdr = struct.pack(">IIBBBBB", W, H, 8, 2, 0, 0, 0)
    return (b"\x89PNG\r\n\x1a\n"
            + chunk(b"IHDR", ihdr)
            + chunk(b"IDAT", comp)
            + chunk(b"IEND", b""))


def main():
    cv = new_canvas()

    # Masthead and date line.
    draw_centered(cv, W // 2, 26, "The World Today", 8)
    draw_centered(cv, W // 2, 94, "Saturday, 28 November 2026", 3)
    hline(cv, 40, 128, 944, 4)
    hline(cv, 40, 136, 944, 1)

    # Lead story, full width.
    draw_card(cv, 40, 152, 944, 180,
              "LEAD - AFGHANISTAN",
              "Blast beside school kills 10, wounds 110",
              "A blast beside a school in Asadabad, Kunar, killed "
              "10 students and wounded 110 others.",
              tag_scale=3, head_scale=3, body_scale=3)

    # Middle grid, two columns.
    draw_card(cv, 40, 348, 462, 252,
              "RIYADH",
              "Saudi defences stop missile aimed at Riyadh",
              "Saudi air defences intercepted a Houthi cruise missile "
              "aimed at Riyadh, the third weapon fired at the kingdom "
              "in 72 hours.")
    draw_card(cv, 522, 348, 462, 252,
              "UKRAINE",
              "Russia claims record 1,246 drones shot down",
              "Russia says it shot down 1,246 Ukrainian drones "
              "overnight, a record claim. Kyiv proposes a Black Sea "
              "ceasefire so food exports can flow.")
    draw_card(cv, 40, 616, 462, 252,
              "TAIWAN",
              "Taiwan votes as China sends warplanes",
              "Voters decide local elections in 22 cities and counties "
              "plus a referendum on reversing the nuclear-free policy, "
              "as China sends 33 warplanes and 8 warships around the "
              "island.")
    draw_card(cv, 522, 616, 462, 252,
              "MYANMAR",
              "Airstrikes kill dozens, about 20 at wedding",
              "Military airstrikes killed dozens, about 20 at a "
              "wedding venue.")

    # Markets strip, full width.
    draw_card(cv, 40, 884, 944, 116,
              "MARKETS",
              "Stocks climb as AI fears ease",
              "S&P 500 up 1.6 percent, Nasdaq up 2.3 percent as AI "
              "fears ease. US Black Friday online spend rises 11 "
              "percent to a record 13.1 billion dollars.",
              head_scale=3, body_scale=2)

    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(out_dir, exist_ok=True)
    path = os.path.join(out_dir, "entry.png")
    with open(path, "wb") as f:
        f.write(png_bytes(cv))
    print("wrote", path)


if __name__ == "__main__":
    main()
