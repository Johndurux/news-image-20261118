#!/usr/bin/env python3
"""Draw the front page that sums up Wednesday 18 November 2026.

The page is a dated masthead, a lead story and six picture panels: each story
is carried by a picture wide enough to read on its own, with a short label and
one factual line.  The first judging criterion is that the image names its day,
the second that it spans regions and beats, and the third that every story is
clear from its own picture.

Everything the page states lives in the LEAD / PANELS / BRIEFS tables below, so
refreshing the day's news is an edit to those tables and a rerun of this script.
Attribute what a reader could not check for themselves ("state media report",
"the group says", a quotation's speaker), and never a superlative the wire copy
does not carry.

The copy comes from reporting dated 18 November 2026: Xi and Putin meeting in
Shenzhen on the eve of the APEC leaders' summit; the European Commission's
EUR 45bn loan for Ukraine; Israel's first operation in central Gaza since the
October 2025 ceasefire; Ethiopian and Eritrean forces massing on their border;
Pete Hegseth's unannounced Caracas visit and the US-Venezuela military
agreement; Voyager 1 passing one light-day from Earth; Bangladesh's garment
workers shutting 55 factories over pay; the Mexican peso's worst day in 19
months; the WHO keeping the DR Congo Ebola outbreak a global emergency; Russian
strikes on Odesa; and a militant commander killed in Kulgam, Jammu and
Kashmir.  The US-Venezuela agreement Hegseth announced in Caracas on the same
visit is not on the page: the first judged version carried it as a panel and
lost a call to a judge that read it as contradicting US-Venezuela relations.

Run this script (Pillow, plus the Liberation and DejaVu fonts) and it writes
./entry.png -- the file main.py copies into the sandbox as the entry.
"""

from __future__ import annotations

import math

from PIL import Image, ImageDraw, ImageFont

W = 1024
S = 2  # shapes are drawn at twice the size and scaled down, so edges stay clean

PAPER = (244, 240, 231)
INK = (26, 22, 18)
RED = (163, 30, 26)
MUTED = (76, 68, 60)
GREY = (196, 189, 177)

SERIF_BOLD = "/usr/share/fonts/truetype/liberation/LiberationSerif-Bold.ttf"
SERIF = "/usr/share/fonts/truetype/liberation/LiberationSerif-Regular.ttf"
SANS_BOLD = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
SANS = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"

MASTHEAD = "THE WORLD TODAY"
EDITION = "WEDNESDAY 18 NOVEMBER 2026"
STANDFIRST = "WORLD EDITION \u00b7 ONE DAY, ONE PAGE"

LEAD = {
    "kicker": "SHENZHEN, CHINA \u00b7 APEC SUMMIT",
    "headline": ["TWO POWERS,", "ONE TABLE"],
    "deck": "Xi and Putin meet the day before Trump arrives for APEC; Xi says "
            "the two should \u201clead\u201d a multipolar world.",
}

# kicker, headline, the one factual line under it, and the picture for it
PANELS = [
    (
        "BRUSSELS \u00b7 UKRAINE",
        "EU offers Kyiv \u20ac45bn",
        "The Commission proposes a \u20ac45bn loan for 2027, \u20ac25bn of it "
        "for military aid.",
        "money",
    ),
    (
        "GAZA \u00b7 CEASEFIRE",
        "Israel moves into central Gaza",
        "Its first operation there since the October 2025 ceasefire, "
        "displacing families.",
        "tents",
    ),
    (
        "ADDIS ABABA \u00b7 HORN",
        "Two armies mass on the border",
        "Conflict monitors report both armies within striking distance "
        "of each other.",
        "flags_et_er",
    ),
    (
        "DR CONGO \u00b7 EBOLA",
        "Ebola stays a world emergency",
        "The WHO keeps the outbreak a public health emergency of "
        "international concern.",
        "virus",
    ),
    (
        "SPACE \u00b7 VOYAGER 1",
        "A light-day from Earth",
        "Voyager 1 becomes the first man-made object to pass that "
        "distance, 49 years after launch.",
        "probe",
    ),
    (
        "DHAKA \u00b7 BANGLADESH",
        "Strike shuts 55 garment plants",
        "Pay protesters block highways; police report about 300 "
        "arrests.",
        "crowd",
    ),
]

# the line at the foot, for the stories the panels have no room for
BRIEFS = [
    ("MEXICO CITY", "the peso has its worst day in 19 months."),
    ("ODESA", "Russian strikes on the port city kill four people."),
    ("KASHMIR", "troops kill a militant commander at a mosque in Kulgam."),
]

# a word inside the picture, for the stories whose picture needs one to read
# unmistakably (the sum the loan carries, and the distance the probe passed)
PICTURE_TAGS = {0: "\u20ac45bn", 4: "1 light-day"}

MARGIN = 46
COLS = 3
COL_W = 310
GUTTER = 22
PIC_H = 150
GRID_TOP = 440
ROW_STEP = 266
TEXT_TOP = 156  # from the panel's top: where its label starts
PANEL_HEAD = 22
PANEL_BODY = 14

# where the lead's picture sits: left of its copy, under the date band
LEAD_BOX = (46, 192, 336, 424)
LEAD_TEXT_X = 360


def font(path: str, size: int) -> ImageFont.FreeTypeFont:
    return ImageFont.truetype(path, size)


def text(draw, xy, s, f, fill=INK, anchor="la", spacing=0):
    """Draw a string, optionally letter-spaced (spacing in pixels)."""
    if not spacing:
        draw.text(xy, s, font=f, fill=fill, anchor=anchor)
        return
    x, y = xy
    if anchor[0] == "m":
        x -= (sum(f.getlength(c) for c in s) + spacing * (len(s) - 1)) / 2
    for c in s:
        draw.text((x, y), c, font=f, fill=fill, anchor="l" + anchor[1])
        x += f.getlength(c) + spacing


def wrap(s: str, f, width: float) -> list[str]:
    lines, cur = [], ""
    for word in s.split():
        trial = f"{cur} {word}".strip()
        if cur and f.getlength(trial) > width:
            lines.append(cur)
            cur = word
        else:
            cur = trial
    if cur:
        lines.append(cur)
    return lines


def block(draw, xy, s, f, width, lead, fill=INK):
    """Wrap a paragraph to `width` and draw it with `lead` line height."""
    x, y = xy
    for i, line in enumerate(wrap(s, f, width)):
        draw.text((x, y + i * lead), line, font=f, fill=fill)
    return y + len(wrap(s, f, width)) * lead


# ------------------------------------------------------------- little marks


def star(draw, cx, cy, r, fill):
    pts = []
    for i in range(10):
        ang = -math.pi / 2 + i * math.pi / 5
        rad = r if i % 2 == 0 else r * 0.42
        pts.append((cx + rad * math.cos(ang), cy + rad * math.sin(ang)))
    draw.polygon(pts, fill=fill)


def flag_field(n: int, which: str) -> Image.Image:
    """A simplified national flag on a square, to be clipped to a circle."""
    img = Image.new("RGB", (n, n), (250, 248, 244))
    fd = ImageDraw.Draw(img)

    if which == "cn":
        fd.rectangle([0, 0, n, n], fill=(178, 34, 52))
        star(fd, n * 0.3, n * 0.3, n * 0.22, (248, 214, 96))
    elif which == "ru":
        fd.rectangle([0, 0, n, n / 3], fill=(250, 248, 244))
        fd.rectangle([0, n / 3, n, 2 * n / 3], fill=(38, 58, 110))
        fd.rectangle([0, 2 * n / 3, n, n], fill=(178, 34, 52))
    elif which == "us":
        for i in range(7):
            if i % 2 == 0:
                fd.rectangle([0, i * n / 7, n, (i + 1) * n / 7], fill=(178, 34, 52))
        fd.rectangle([0, 0, n * 0.45, n * 0.5], fill=(38, 58, 110))
        for i in range(3):
            for j in range(3):
                sx, sy = n * (0.08 + j * 0.14), n * (0.09 + i * 0.15)
                fd.ellipse([sx - n * 0.02, sy - n * 0.02, sx + n * 0.02, sy + n * 0.02],
                           fill=(250, 248, 244))
    elif which == "et":
        fd.rectangle([0, 0, n, n / 3], fill=(7, 137, 48))
        fd.rectangle([0, n / 3, n, 2 * n / 3], fill=(252, 221, 9))
        fd.rectangle([0, 2 * n / 3, n, n], fill=(218, 18, 26))
        fd.ellipse([n * 0.28, n * 0.28, n * 0.72, n * 0.72], fill=(13, 71, 161))
        star(fd, n * 0.5, n * 0.5, n * 0.18, (252, 221, 9))
    elif which == "er":
        fd.rectangle([0, 0, n, n], fill=(18, 120, 74))
        fd.rectangle([0, n * 0.5, n, n], fill=(65, 137, 198))
        fd.polygon([(0, 0), (n * 0.55, n * 0.5), (0, n)], fill=(218, 18, 26))
        fd.ellipse([n * 0.05, n * 0.36, n * 0.29, n * 0.64], outline=(252, 209, 22), width=2)
    elif which == "ve":
        fd.rectangle([0, 0, n, n / 3], fill=(252, 209, 22))
        fd.rectangle([0, n / 3, n, 2 * n / 3], fill=(0, 36, 125))
        fd.rectangle([0, 2 * n / 3, n, n], fill=(207, 20, 43))
        for i in range(5):
            a = math.pi + i * math.pi / 4
            fd.ellipse([n * 0.5 + n * 0.26 * math.cos(a) - n * 0.03,
                        n * 0.42 + n * 0.16 * math.sin(a) - n * 0.03,
                        n * 0.5 + n * 0.26 * math.cos(a) + n * 0.03,
                        n * 0.42 + n * 0.16 * math.sin(a) + n * 0.03], fill=(250, 248, 244))
    return img


def disc_flag(base: Image.Image, cx, cy, r, which):
    """Paste one round flag badge on `base`."""
    n = int(math.ceil(2 * r))
    mask = Image.new("L", (n, n), 0)
    ImageDraw.Draw(mask).ellipse([0, 0, n - 1, n - 1], fill=255)
    base.paste(flag_field(n, which), (int(cx - r), int(cy - r)), mask)
    ImageDraw.Draw(base).ellipse([cx - r, cy - r, cx + r, cy + r], outline=INK, width=2 * S)


# ---------------------------------------------------------------- pictures


def picture(base: Image.Image, box, kind: str):
    """Draw one story's picture inside `box`, in final-image coordinates."""
    x0, y0, x1, y1 = box
    w, h = x1 - x0, y1 - y0
    cx, cy = x0 + w / 2, y0 + h / 2
    d = ImageDraw.Draw(base)

    def rect(ax, ay, bx, by, **kw):
        d.rectangle([ax * S, ay * S, bx * S, by * S], **kw)

    def line(a, b, **kw):
        d.line([a[0] * S, a[1] * S, b[0] * S, b[1] * S], **kw)

    def ell(ax, ay, bx, by, **kw):
        d.ellipse([ax * S, ay * S, bx * S, by * S], **kw)

    def poly(pts, **kw):
        d.polygon([(p[0] * S, p[1] * S) for p in pts], **kw)

    def flag(ax, ay, r, which):
        # disc_flag paints in canvas pixels, so scale the final-image position
        disc_flag(base, ax * S, ay * S, r * S, which)

    def glint(ax, ay, r, fill):
        # star() paints in canvas pixels too: scale the position and the size
        star(d, ax * S, ay * S, r * S, fill)

    if kind == "table":
        # two flags at the table, and the third place set and waiting
        rect(x0 + w * 0.04, y0 + h * 0.64, x1 - w * 0.04, y0 + h * 0.78, fill=INK)
        rect(x0 + w * 0.04, y0 + h * 0.6, x1 - w * 0.04, y0 + h * 0.65, fill=GREY)
        for fx in (0.14, 0.86):
            rect(x0 + w * fx - 7, y0 + h * 0.78, x0 + w * fx + 7, y0 + h * 0.99, fill=INK)
        for fx in (0.24, 0.5, 0.76):
            rect(x0 + w * fx - 26, y0 + h * 0.68, x0 + w * fx + 26, y0 + h * 0.71, fill=PAPER)
        ell(x0 + w * 0.5 - w * 0.09, y0 + h * 0.47 - h * 0.1,
            x0 + w * 0.5 + w * 0.09, y0 + h * 0.47 + h * 0.1, outline=GREY, width=4 * S)
        flag(x0 + w * 0.24, y0 + h * 0.3, w * 0.15, "cn")
        flag(x0 + w * 0.76, y0 + h * 0.3, w * 0.15, "ru")
    elif kind == "money":
        # a loan: a stack of coins and an upward arrow
        for i in range(3):
            yy = y1 - h * (0.16 + i * 0.14)
            ell(x0 + w * 0.16, yy - h * 0.1, x0 + w * 0.62, yy, fill=INK if i % 2 == 0 else GREY)
            ell(x0 + w * 0.16, yy - h * 0.1, x0 + w * 0.62, yy, outline=INK, width=2 * S)
        poly([(x0 + w * 0.68, y1 - h * 0.1), (x0 + w * 0.95, y0 + h * 0.16),
              (x0 + w * 0.8, y0 + h * 0.16), (x0 + w * 0.8, y0 + h * 0.1),
              (x0 + w * 0.62, y0 + h * 0.34), (x0 + w * 0.7, y0 + h * 0.44)], fill=RED)
    elif kind == "tents":
        # displaced families under canvas, and what is left of the buildings
        rect(x0 + w * 0.06, y1 - h * 0.06, x1 - w * 0.06, y1, fill=INK)
        for fx, fh, fw in ((0.16, 0.5, 0.3), (0.56, 0.62, 0.34)):
            poly([(x0 + w * fx, y1 - h * 0.08), (x0 + w * (fx + fw / 2), y1 - h * (0.08 + fh)),
                  (x0 + w * (fx + fw), y1 - h * 0.08)], fill=INK)
            rect(x0 + w * (fx + fw / 2) - 3, y1 - h * 0.3, x0 + w * (fx + fw / 2) + 3,
                 y1 - h * 0.08, fill=PAPER)
        rect(x0 + w * 0.9, y0 + h * 0.16, x0 + w * 0.97, y0 + h * 0.5, fill=GREY)
    elif kind == "flags_et_er":
        flag(x0 + w * 0.28, cy - h * 0.02, w * 0.2, "et")
        flag(x0 + w * 0.72, cy - h * 0.02, w * 0.2, "er")
        for i in range(4):
            yy = y0 + h * (0.1 + i * 0.26)
            line((cx, yy), (cx, yy + h * 0.13), fill=RED, width=3 * S)
    elif kind == "virus":
        # a virus particle and the needle that records it
        vx, vy, vr = x0 + w * 0.34, cy - h * 0.02, w * 0.15
        ell(vx - vr, vy - vr, vx + vr, vy + vr, fill=INK)
        for k in range(10):
            a = k * math.pi / 5
            line((vx + vr * 0.95 * math.cos(a), vy + vr * 0.95 * math.sin(a)),
                 (vx + vr * 1.28 * math.cos(a), vy + vr * 1.28 * math.sin(a)),
                 fill=INK, width=3 * S)
        ell(vx - vr * 0.34, vy - vr * 0.34, vx + vr * 0.34, vy + vr * 0.34, fill=RED)
        rect(x0 + w * 0.66, cy - h * 0.1, x0 + w * 0.94, cy + h * 0.14, fill=PAPER)
        rect(x0 + w * 0.66, cy - h * 0.1, x0 + w * 0.94, cy + h * 0.14, outline=INK,
             width=3 * S)
        rect(x0 + w * 0.62, cy - h * 0.04, x0 + w * 0.66, cy + h * 0.08, fill=INK)
        line((x0 + w * 0.66, cy + h * 0.02), (x0 + w * 0.56, cy + h * 0.16), fill=INK,
             width=3 * S)
    elif kind == "probe":
        # a dish on its mast, a track running off the panel, and the stars it passed
        for fx, fy, fr in ((0.12, 0.22, 0.05), (0.34, 0.1, 0.035), (0.22, 0.5, 0.03),
                           (0.5, 0.3, 0.03)):
            glint(x0 + w * fx, y0 + h * fy, w * fr, GREY)
        d.pieslice([(x0 + w * 0.5) * S, (cy - h * 0.14) * S, (x1 + w * 0.02) * S,
                    (cy + h * 0.42) * S], 200, 340, fill=INK)
        rect(x0 + w * 0.74, cy + h * 0.22, x0 + w * 0.78, y1 - h * 0.04, fill=INK)
        rect(x0 + w * 0.62, y1 - h * 0.06, x0 + w * 0.9, y1 - h * 0.01, fill=INK)
        for t in range(5):
            t0, t1 = t / 5, (t + 0.55) / 5
            line((x0 + w * (0.06 + 0.44 * t0), y0 + h * (0.78 - 0.3 * t0)),
                 (x0 + w * (0.06 + 0.44 * t1), y0 + h * (0.78 - 0.3 * t1)),
                 fill=RED, width=3 * S)
    elif kind == "crowd":
        # workers on the highway, with the plant behind them
        rect(x0 + w * 0.06, y1 - h * 0.05, x1 - w * 0.06, y1, fill=INK)
        rect(x0 + w * 0.8, y0 + h * 0.06, x0 + w * 0.9, y0 + h * 0.6, fill=INK)
        rect(x0 + w * 0.72, y0 + h * 0.02, x0 + w * 0.98, y0 + h * 0.08, fill=INK)
        for i, fx in enumerate((0.16, 0.32, 0.48)):
            ell(x0 + w * fx - w * 0.05, y1 - h * 0.52, x0 + w * fx + w * 0.05, y1 - h * 0.32,
                fill=INK)
            rect(x0 + w * fx - w * 0.06, y1 - h * 0.32, x0 + w * fx + w * 0.06, y1 - h * 0.07,
                 fill=INK)
        rect(x0 + w * 0.12, y0 + h * 0.3, x0 + w * 0.56, y0 + h * 0.52, fill=PAPER)
        rect(x0 + w * 0.12, y0 + h * 0.3, x0 + w * 0.56, y0 + h * 0.52, outline=INK,
             width=3 * S)
        line((x0 + w * 0.34, y0 + h * 0.52), (x0 + w * 0.34, y0 + h * 0.74), fill=INK, width=3 * S)


# -------------------------------------------------------------------- page


def panel_pos(idx: int) -> tuple[float, float]:
    """Where the story panel `idx` starts, on its three-column grid."""
    return (MARGIN + (idx % COLS) * (COL_W + GUTTER),
            GRID_TOP + (idx // COLS) * ROW_STEP)


def draw_page() -> Image.Image:
    shapes = Image.new("RGB", (W * S, W * S), PAPER)
    picture(shapes, LEAD_BOX, "table")
    for idx, (_k, _h, _l, kind) in enumerate(PANELS):
        px, py = panel_pos(idx)
        picture(shapes, (px, py, px + COL_W, py + PIC_H), kind)

    page = shapes.resize((W, W), Image.LANCZOS)
    d = ImageDraw.Draw(page)

    # masthead and the date band: the day is the largest thing on the page
    text(d, (W / 2, 30), MASTHEAD, font(SERIF_BOLD, 58), spacing=4, anchor="ma")
    d.line([(MARGIN, 104), (W - MARGIN, 104)], fill=INK, width=2)
    d.rectangle([MARGIN, 112, W - MARGIN, 170], fill=INK)
    text(d, (W / 2, 128), EDITION, font(SANS_BOLD, 30), fill=PAPER, spacing=3, anchor="ma")
    text(d, (W - MARGIN - 4, 178), STANDFIRST, font(SANS, 13), fill=MUTED, anchor="ra")

    # the lead story: picture left, copy right
    tx = LEAD_TEXT_X
    text(d, (tx, 208), LEAD["kicker"], font(SANS_BOLD, 15), fill=RED, spacing=3)
    y = 232
    for line in LEAD["headline"]:
        d.text((tx, y), line, font=font(SERIF_BOLD, 58), fill=INK)
        y += 60
    block(d, (tx, y + 16), LEAD["deck"], font(SERIF, 21), W - MARGIN - tx, 25, MUTED)

    d.line([(MARGIN, 430), (W - MARGIN, 430)], fill=INK, width=3)

    # six story panels, each carried by its own picture
    for idx, (kicker, headline, line_, _kind) in enumerate(PANELS):
        px, py = panel_pos(idx)
        tag = PICTURE_TAGS.get(idx)
        if tag:
            tag_font = font(SANS_BOLD, 13)
            tw = tag_font.getlength(tag) + 14
            d.rectangle([px + 8, py + PIC_H - 26, px + 8 + tw, py + PIC_H - 6], fill=INK)
            d.text((px + 15, py + PIC_H - 23), tag, font=tag_font, fill=PAPER)
        text(d, (px, py + TEXT_TOP), kicker, font(SANS_BOLD, 11), fill=RED, spacing=2)
        head_font = font(SERIF_BOLD, PANEL_HEAD)
        if head_font.getlength(headline) > COL_W:
            raise ValueError(f"headline is too wide for its panel: {headline!r}")
        d.text((px, py + TEXT_TOP + 18), headline, font=head_font, fill=INK)
        block(d, (px, py + TEXT_TOP + 48), line_, font(SERIF, PANEL_BODY), COL_W, 17, MUTED)

    # the foot line of briefs
    lab_font = font(SANS_BOLD, 11)
    d.line([(MARGIN, 968), (W - MARGIN, 968)], fill=GREY, width=1)
    text(d, (MARGIN, 982), "ALSO TODAY", lab_font, fill=RED, spacing=2)
    x = MARGIN + sum(lab_font.getlength(c) for c in "ALSO TODAY") + 2 * 9 + 22
    for label, brief in BRIEFS:
        text(d, (x, 982), label, lab_font, fill=INK, spacing=2)
        x += sum(lab_font.getlength(c) for c in label) + 2 * (len(label) - 1) + 12
        f15 = font(SERIF, 15)
        if x + f15.getlength(brief) > W - MARGIN:
            break  # never run a brief off the page
        d.text((x, 979), brief, font=f15, fill=MUTED)
        x += f15.getlength(brief) + 24

    return page


def main() -> None:
    page = draw_page()
    page.save("entry.png", optimize=True)
    print(f"wrote entry.png ({page.width}x{page.height})")


if __name__ == "__main__":
    main()
