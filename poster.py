#!/usr/bin/env python3
"""Doppio poster generator — 1200x675 PNG for X.

Art direction ("Warm Signal"): a deep plum field with one warm coral
accent — a voice breaking through a quiet room. The logo's two
overlapping circles (two languages overlapping mid-sentence) are echoed
by large, faint overlapping circles in the background.

Only facts from the competition brief are used. The official Doppio
logo is drawn exactly per the SVG in competition.yaml (two circles +
peach overlap, Outfit 700 wordmark), with #3B2C56 swapped to #F3EEE9
because the background is dark.
"""
import math
import os
import random

from PIL import Image, ImageDraw, ImageFont

W, H = 1200, 675

PLUM_TOP = (43, 31, 66)        # #2B1F42
PLUM = (59, 44, 86)            # #3B2C56
CREAM = (243, 238, 233)        # #F3EEE9
CORAL = (240, 102, 74)         # #F0664A
PEACH = (244, 164, 126)        # #F4A47E
LAVENDER = (201, 191, 214)     # muted text
CARD = (247, 243, 236)         # card cream
CARD_TEXT = (59, 44, 86)

FONT_DIR = "/tmp/outfit"
FALLBACKS = [
    "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
    "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
]


def font(name, size):
    """Outfit first, then DejaVu, then PIL default."""
    candidates = [os.path.join(FONT_DIR, name)]
    if "Bold" in name or "800" in name:
        candidates += ["/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"]
    candidates += FALLBACKS
    for path in candidates:
        try:
            return ImageFont.truetype(path, size)
        except (OSError, IOError):
            continue
    return ImageFont.load_default(size)


OUTFIT_800 = lambda s: font("Outfit-800.ttf", s)
OUTFIT_700 = lambda s: font("Outfit-700.ttf", s)
OUTFIT_600 = lambda s: font("Outfit-600.ttf", s)
OUTFIT_500 = lambda s: font("Outfit-500.ttf", s)
OUTFIT_400 = lambda s: font("Outfit-400.ttf", s)
BEN = lambda s: font("NotoSansBengali-Regular.ttf", s)


def bengali_font(size):
    for path in [
        "/usr/share/fonts/truetype/noto/NotoSansBengali-Regular.ttf",
        "/usr/share/fonts/truetype/noto/NotoSansBengali.ttf",
    ]:
        try:
            return ImageFont.truetype(path, size)
        except (OSError, IOError):
            continue
    return ImageFont.load_default(size)


def draw_logo(draw, ox, oy, scale):
    """Official Doppio logo, unaltered, dark-background variant.

    SVG (viewBox 0 0 330 100): circle (42,46,r26) #3B2C56 -> #F3EEE9
    on dark; circle (62,58,r22) #F0664A; same circle #F4A47E clipped
    to the first circle; wordmark 'Dop' + orange 'p' + 'io', Outfit 700,
    size 50, baseline y=68.
    """
    def X(v):
        return ox + v * scale

    def Y(v):
        return oy + v * scale

    # dark circle (cream on dark background)
    draw.ellipse([X(42 - 26), Y(46 - 26), X(42 + 26), Y(46 + 26)], fill=CREAM)
    # coral circle
    draw.ellipse([X(62 - 22), Y(58 - 22), X(62 + 22), Y(58 + 22)], fill=CORAL)
    # peach overlap: the part of the coral circle that lies inside the
    # dark circle, via an intersection mask (paste a solid peach image
    # through it so the cream circle underneath stays intact)
    from PIL import ImageChops
    mask = Image.new("L", (W, H), 0)
    md = ImageDraw.Draw(mask)
    md.ellipse([X(42 - 26), Y(46 - 26), X(42 + 26), Y(46 + 26)], fill=255)
    inter = Image.new("L", (W, H), 0)
    idd = ImageDraw.Draw(inter)
    idd.ellipse([X(62 - 22), Y(58 - 22), X(62 + 22), Y(58 + 22)], fill=255)
    inter = ImageChops.multiply(inter, mask)
    base = draw._image
    base.paste(Image.new("RGB", (W, H), PEACH), (0, 0), inter)
    # wordmark
    f = OUTFIT_700(int(50 * scale))
    x = X(100)
    y = Y(68)
    for text, color in [("Dop", CREAM), ("p", CORAL), ("io", CREAM)]:
        draw.text((x, y), text, font=f, fill=color, anchor="ls")
        x += draw.textlength(text, font=f)


def rounded(draw, box, radius, fill=None, outline=None, width=1):
    draw.rounded_rectangle(box, radius=radius, fill=fill, outline=outline, width=width)


def wrap(draw, text, f, max_w):
    words, lines, cur = text.split(), [], ""
    for w in words:
        trial = (cur + " " + w).strip()
        if draw.textlength(trial, font=f) <= max_w:
            cur = trial
        else:
            lines.append(cur)
            cur = w
    if cur:
        lines.append(cur)
    return lines


def main():
    img = Image.new("RGB", (W, H), PLUM)
    draw = ImageDraw.Draw(img, "RGBA")

    # background: vertical plum gradient
    for y in range(H):
        t = y / H
        c = tuple(int(PLUM_TOP[i] + (PLUM[i] - PLUM_TOP[i]) * t) for i in range(3))
        draw.line([(0, y), (W, y)], fill=c)

    # faint giant overlapping circles, bottom-right (echo of the logo)
    draw.ellipse([880, 430, 1330, 880], fill=(243, 238, 233, 10))
    draw.ellipse([1010, 500, 1380, 870], fill=(240, 102, 74, 16))
    draw.ellipse([1010, 500, 1380, 870], outline=(244, 164, 126, 40), width=2)

    # ---- official logo, top-left ----
    draw_logo(draw, 56, 40, 1.45)

    # ---- headline, left ----
    f_head = OUTFIT_800(96)
    draw.text((58, 225), "Stop taking", font=f_head, fill=CREAM)
    draw.text((58, 322), "notes.", font=f_head, fill=CREAM)
    # coral underline under "notes."
    draw.rounded_rectangle([60, 428, 60 + 210, 438], radius=5, fill=CORAL)

    # ---- subhead ----
    f_sub = OUTFIT_500(27)
    sub = ("Doppio listens, transcribes & summarises your meetings in "
           "60+ languages \u2014 even Bangla + English, mid-sentence.")
    y = 456
    for line in wrap(draw, sub, f_sub, 590):
        draw.text((60, y), line, font=f_sub, fill=LAVENDER)
        y += 34

    # ---- chips ----
    f_chip = OUTFIT_700(20)
    chips = ["NO BOT JOINS", "AUDIO NEVER STORED"]
    cx = 60
    cy = 566
    for chip in chips:
        tw = draw.textlength(chip, font=f_chip)
        rounded(draw, [cx, cy, cx + tw + 28, cy + 40], 20,
                outline=PEACH, width=2)
        draw.text((cx + 14, cy + 20), chip, font=f_chip, fill=PEACH,
                  anchor="lm")
        cx += tw + 28 + 14

    # ---- summary card, right ----
    card_x, card_y, card_w, card_h = 700, 205, 444, 305
    rounded(draw, [card_x, card_y, card_x + card_w, card_y + card_h], 22,
            fill=CARD)
    f_card_head = OUTFIT_700(21)
    draw.text((card_x + 28, card_y + 26), "MEETING SUMMARY",
              font=f_card_head, fill=CORAL)
    draw.text((card_x + card_w - 28, card_y + 26), "JUST ENDED",
              font=f_card_head, fill=(150, 140, 160), anchor="ra")

    rows = [
        ("Summary", "ready right after the meeting"),
        ("Action items", "listed, with speaker labels"),
        ("Ask Doppio", "answers with timestamps"),
    ]
    f_row = OUTFIT_700(24)
    f_row2 = OUTFIT_400(21)
    ry = card_y + 68
    for title, desc in rows:
        # coral check square
        rounded(draw, [card_x + 28, ry + 2, card_x + 52, ry + 26], 6, fill=CORAL)
        draw.text((card_x + 40, ry + 14), "\u2713", font=OUTFIT_700(16),
                  fill=CARD, anchor="mm")
        draw.text((card_x + 66, ry + 2), title, font=f_row, fill=CARD_TEXT)
        draw.text((card_x + 66, ry + 32), desc, font=f_row2,
                  fill=(110, 100, 125))
        ry += 62

    # waveform strip at the card's foot
    rng = random.Random(7)
    heights = [9, 15, 21, 12, 24, 16, 10, 19, 13, 22, 9, 18, 12, 21,
               11, 15, 20, 10, 23, 14, 18, 9, 21, 12, 16, 10, 19, 15]
    bx = card_x + 28
    base_y = card_y + card_h - 18
    for h in heights:
        col = CORAL if h >= 24 else PEACH if h >= 16 else (190, 180, 200)
        draw.rounded_rectangle([bx, base_y - h, bx + 7, base_y], radius=3,
                               fill=col)
        bx += 14

    # ---- Bangla switch bubble, overlapping the card's top edge ----
    f_ben = bengali_font(24)
    f_en = OUTFIT_600(24)
    ben = "\u099a\u09b2\u09cb, "          # "Cholo, " in Bangla
    en = "let's start the meeting"
    bw = draw.textlength(ben, font=f_ben) + draw.textlength(en, font=f_en)
    bub_x, bub_y = 742, 168
    bub_w, bub_h = bw + 36, 48
    rounded(draw, [bub_x, bub_y, bub_x + bub_w, bub_y + bub_h], 24,
            fill=(43, 31, 66), outline=PEACH, width=2)
    # little tail
    draw.polygon([(bub_x + 40, bub_y + bub_h - 2), (bub_x + 58, bub_y + bub_h - 2),
                  (bub_x + 46, bub_y + bub_h + 14)], fill=(43, 31, 66),
                 outline=PEACH)
    tx = bub_x + 18
    draw.text((tx, bub_y + 24), ben, font=f_ben, fill=PEACH, anchor="lm")
    tx += draw.textlength(ben, font=f_ben)
    draw.text((tx, bub_y + 24), en, font=f_en, fill=CREAM, anchor="lm")

    # ---- bottom CTA strip ----
    f_cta = OUTFIT_800(34)
    draw.text((60, 648), "Try free: heydoppio.com", font=f_cta, fill=CREAM,
              anchor="ls")
    f_free = OUTFIT_600(26)
    draw.text((1140, 648), "2 hours a month \u00b7 No card", font=f_free,
              fill=PEACH, anchor="rs")

    out = os.path.join(os.path.dirname(os.path.abspath(__file__)),
                       "doppio-poster.png")
    img.save(out, "PNG")
    print(f"saved {out} {W}x{H} {os.path.getsize(out)} bytes")


if __name__ == "__main__":
    main()
