#!/usr/bin/env python3
"""5 December 2026 - six world stories in one 1024x1024 image.

Pure Pillow, no network, no randomness: running it twice writes the same bytes.

    python3 main.py            -> output/entry.png

Design: a dark "night edition" board.  The day's heaviest toll (26 dead in a
Fujian tunnel fire) owns the full-width hero card, including a unit chart where
one dot is one person.  Five smaller cards follow, each with its own accent
colour, a big number, a geometric icon and its source.
"""

import os

from PIL import Image, ImageDraw, ImageFont

W = H = 1024
ROOT = os.path.dirname(os.path.abspath(__file__))
FONT_DIR = os.path.join(ROOT, "fonts")
OUT_DIR = os.path.join(ROOT, "output")
OUT = os.path.join(OUT_DIR, "entry.png")

# ---------------------------------------------------------------- palette --
BG_TOP = (8, 13, 26)
BG_BOT = (13, 21, 40)
CARD = (18, 26, 45)
CARD_HI = (23, 33, 57)
LINE = (40, 54, 84)
INK = (240, 244, 250)
INK2 = (163, 176, 199)
INK3 = (112, 128, 158)
AMBER = (255, 184, 48)
FIRE = (255, 122, 61)
SEA = (45, 212, 191)
GOLD = (242, 193, 78)
SKY = (96, 170, 255)
VIOLET = (184, 140, 255)
RED = (255, 84, 104)
GREEN = (72, 187, 120)
GREEN2 = (52, 150, 96)
WOOD = (124, 92, 60)


def mix(a, b, t):
    return tuple(int(round(a[i] + (b[i] - a[i]) * t)) for i in range(3))


# ------------------------------------------------------------------ fonts --
_FONTS = {}


def font(size, bold=False):
    key = (size, bold)
    if key not in _FONTS:
        name = "LiberationSans-Bold.ttf" if bold else "LiberationSans-Regular.ttf"
        _FONTS[key] = ImageFont.truetype(os.path.join(FONT_DIR, name), size)
    return _FONTS[key]


def wrap(text, fnt, maxw):
    lines, cur = [], ""
    for word in text.split():
        trial = word if not cur else cur + " " + word
        if not cur or fnt.getlength(trial) <= maxw:
            cur = trial
        else:
            lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    return lines


def fit_font(text, bold, start, min_size, maxw, maxlines):
    size = start
    while size >= min_size:
        fnt = font(size, bold)
        if len(wrap(text, fnt, maxw)) <= maxlines:
            return fnt
        size -= 1
    raise AssertionError("cannot fit %r in %dpx" % (text, maxw))


# ----------------------------------------------------------------- canvas --
BOXES = []  # (kind, label, bbox) of everything placed, for the overlap audit


class Canvas:
    def __init__(self):
        self.img = Image.new("RGB", (W, H), BG_TOP)
        self.d = ImageDraw.Draw(self.img)

    # -- text ---------------------------------------------------------------
    def text(self, x, y, s, fnt, fill, anchor="ls", label=None):
        self.d.text((x, y), s, font=fnt, fill=fill, anchor=anchor)
        bb = self.d.textbbox((x, y), s, font=fnt, anchor=anchor)
        BOXES.append(("text", label or s[:26], bb))
        return bb

    def tracked(self, x, y, s, fnt, fill, track=1.2, anchor="ls", label=None,
                kind="text"):
        widths = [fnt.getlength(ch) for ch in s]
        total = sum(widths) + track * (len(s) - 1)
        if anchor[0] == "r":
            x -= total
        elif anchor[0] == "m":
            x -= total / 2.0
        cx = x
        for ch, wd in zip(s, widths):
            self.d.text((cx, y), ch, font=fnt, fill=fill, anchor="l" + anchor[1])
            cx += wd + track
        asc, desc = fnt.getmetrics()
        BOXES.append((kind, label or s[:26], (x, y - asc, x + total, y + desc)))
        return total

    def para(self, x, y, s, fnt, fill, maxw, leading, maxlines, label=None):
        lines = wrap(s, fnt, maxw)
        if len(lines) > maxlines:
            raise AssertionError("%r needs %d lines, only %d fit" % (s, len(lines), maxlines))
        asc, _ = fnt.getmetrics()
        for i, ln in enumerate(lines):
            self.text(x, y + asc + i * leading, ln, fnt, fill, label=label or s[:26])
        return y + asc + (len(lines) - 1) * leading

    # -- shapes -------------------------------------------------------------
    def card(self, x, y, w, h, accent, fill=CARD):
        self.d.rounded_rectangle((x, y, x + w, y + h), radius=14, fill=fill,
                                 outline=LINE, width=1)
        self.d.rounded_rectangle((x + 20, y + 20, x + 56, y + 23), radius=2, fill=accent)
        BOXES.append(("card", "card", (x, y, x + w, y + h)))

    def icon(self, x, y, w, h, label):
        BOXES.append(("icon", label, (x, y, x + w, y + h)))


# ------------------------------------------------------------------ icons --
def icon_jet(c, bx, by, s, acc):
    """Fighter nose-down over the sea, parachute in the corner."""
    d = c.d
    for yy, col in ((by + 68, acc), (by + 78, mix(acc, BG_TOP, 0.5))):
        pts, x = [], bx + 2
        while x <= bx + s - 6:
            pts += [(x, yy), (x + 5, yy - 4)]
            x += 10
        d.line(pts, fill=col, width=2, joint="curve")
    px, py = bx + 64, by + 12
    d.pieslice((px - 11, py - 10, px + 11, py + 12), 180, 360, fill=acc)
    for dx in (-11, 0, 11):
        d.line([(px + dx, py + 1), (px, py + 16)], fill=INK2, width=1)
    d.ellipse((px - 3, py + 15, px + 3, py + 21), fill=INK)
    body = [(bx + 80, by + 50), (bx + 62, by + 44), (bx + 34, by + 42),
            (bx + 18, by + 30), (bx + 12, by + 30), (bx + 20, by + 44),
            (bx + 8, by + 48), (bx + 8, by + 54), (bx + 28, by + 56),
            (bx + 64, by + 56)]
    d.polygon(body, fill=(214, 224, 240))
    d.polygon([(bx + 50, by + 48), (bx + 36, by + 62), (bx + 46, by + 62),
               (bx + 64, by + 52)], fill=(214, 224, 240))
    d.ellipse((bx + 62, by + 46, bx + 74, by + 52), fill=BG_TOP)


def icon_mine(c, bx, by, s, acc):
    """Mountain with a mine portal and an ore cart."""
    d = c.d
    d.polygon([(bx + 2, by + 78), (bx + 32, by + 16), (bx + 50, by + 46),
               (bx + 62, by + 28), (bx + 82, by + 78)], fill=(72, 62, 36))
    d.polygon([(bx + 32, by + 16), (bx + 25, by + 29), (bx + 32, by + 26),
               (bx + 39, by + 30)], fill=mix(acc, BG_TOP, 0.35))
    d.rounded_rectangle((bx + 20, by + 50, bx + 42, by + 78), radius=11, fill=BG_TOP)
    d.rectangle((bx + 20, by + 64, bx + 42, by + 78), fill=BG_TOP)
    d.polygon([(bx + 48, by + 56), (bx + 80, by + 56), (bx + 75, by + 71),
               (bx + 53, by + 71)], fill=acc)
    for wx in (bx + 51, bx + 69):
        d.ellipse((wx, by + 69, wx + 8, by + 77), fill=INK2)
    d.line([(bx + 42, by + 79), (bx + 82, by + 79)], fill=INK3, width=2)


def icon_tree_drone(c, bx, by, w, h, acc):
    """Christmas tree with a drone that came down beside it."""
    d = c.d
    gy = by + h - 8
    d.line([(bx + 4, gy), (bx + w - 4, gy)], fill=INK3, width=2)
    d.rectangle((bx + 39, gy - 16, bx + 47, gy), fill=WOOD)
    d.polygon([(bx + 20, gy - 14), (bx + 43, gy - 54), (bx + 66, gy - 14)], fill=GREEN2)
    d.polygon([(bx + 25, gy - 36), (bx + 43, gy - 72), (bx + 61, gy - 36)], fill=GREEN)
    d.polygon([(bx + 31, gy - 58), (bx + 43, gy - 90), (bx + 55, gy - 58)], fill=GREEN2)
    d.polygon([(bx + 43, gy - 100), (bx + 47, gy - 92), (bx + 43, gy - 84),
               (bx + 39, gy - 92)], fill=AMBER)
    for ox, oy, col in ((bx + 36, gy - 22, RED), (bx + 50, gy - 30, AMBER),
                        (bx + 43, gy - 48, RED)):
        d.ellipse((ox - 3, oy - 3, ox + 3, oy + 3), fill=col)
    # descent trail
    for i in range(7):
        t = i / 6.0
        tx = bx + 118 - 18 * t
        ty = by + 10 + (gy - 34 - by - 10) * t
        d.ellipse((tx - 2, ty - 2, tx + 2, ty + 2), fill=mix(acc, BG_TOP, 0.35))
    # drone on the ground
    dx, dy = bx + 98, gy - 14
    d.line([(dx - 16, dy - 6), (dx + 16, dy - 6)], fill=INK2, width=2)
    d.ellipse((dx - 24, dy - 11, dx - 8, dy - 5), fill=INK2)
    d.ellipse((dx + 8, dy - 11, dx + 24, dy - 5), fill=INK2)
    d.rounded_rectangle((dx - 9, dy - 4, dx + 9, dy + 5), radius=3, fill=(214, 224, 240))
    d.ellipse((dx - 3, dy + 1, dx + 3, dy + 7), fill=RED)
    d.line([(dx - 6, dy + 5), (dx - 10, dy + 14)], fill=INK2, width=2)
    d.line([(dx + 6, dy + 5), (dx + 10, dy + 14)], fill=INK2, width=2)


def icon_atom(c, bx, by, s, acc):
    """Three orbits around a nucleus."""
    import math
    d = c.d
    cx, cy = bx + s / 2.0, by + s / 2.0
    rx, ry = s / 2.0 - 6, s / 5.0
    for ang in (0, 60, 120):
        a = math.radians(ang)
        ca, sa = math.cos(a), math.sin(a)
        pts = []
        for step in range(0, 360, 6):
            t = math.radians(step)
            ex, ey = rx * math.cos(t), ry * math.sin(t)
            pts.append((cx + ex * ca - ey * sa, cy + ex * sa + ey * ca))
        d.line(pts + [pts[0]], fill=acc, width=2, joint="curve")
    d.ellipse((cx - 8, cy - 8, cx + 8, cy + 8), fill=RED)
    d.ellipse((cx - 3, cy - 3, cx + 3, cy + 3), fill=mix(RED, INK, 0.5))


def icon_chart(c, bx, by, w, h, acc):
    """Falling line with an arrow head."""
    d = c.d
    ax, ay = bx + 12, by + h - 16
    d.line([(ax, by + 10), (ax, ay)], fill=INK3, width=2)
    d.line([(ax, ay), (bx + w - 6, ay)], fill=INK3, width=2)
    pts = [(bx + 20, by + 30), (bx + 42, by + 38), (bx + 60, by + 33),
           (bx + 78, by + 56), (bx + 96, by + 66), (bx + 114, by + 86)]
    d.polygon(pts + [(bx + 114, ay), (bx + 20, ay)], fill=mix(acc, CARD, 0.78))
    d.line(pts, fill=acc, width=3, joint="curve")
    for px, py in pts[:-1]:
        d.ellipse((px - 4, py - 4, px + 4, py + 4), fill=acc)
    ex, ey = pts[-1]
    d.polygon([(ex + 6, ey + 8), (ex - 8, ey + 1), (ex + 1, ey - 8)], fill=acc)


# ------------------------------------------------------------------ cards --
def std_card(c, x, y, w, h, acc, tag, number, l1, l2, title, body, source, icon):
    c.card(x, y, w, h, acc)
    c.tracked(x + 20, y + 44, tag, font(13, True), acc, track=1.2)
    nb = c.text(x + 20, y + 100, number, font(54, True), acc)
    c.text(x + 20, y + 120, l1, font(13, True), INK)
    c.text(x + 20, y + 138, l2, font(12), INK2)
    ix, iy, isz = x + w - 20 - 84, y + 56, 84
    c.icon(ix, iy, isz, isz, "icon:" + tag)
    icon(c, ix, iy, isz, acc)
    assert nb[2] <= ix - 10, "number %r runs into the icon" % number
    tf = fit_font(title, True, 19, 15, w - 40, 2)
    last = c.para(x + 20, y + 146, title, tf, INK, w - 40, 23, 2)
    assert last <= y + 190
    last = c.para(x + 20, last + 12, body, font(14), INK2, w - 40, 18, 3)
    assert last <= y + 256
    c.text(x + 20, y + 272, "SOURCE  " + source, font(11), INK3)


def wide_card(c, x, y, w, h, acc, tag, number, l1, l2, title, body, source, icon):
    c.card(x, y, w, h, acc)
    c.tracked(x + 20, y + 44, tag, font(13, True), acc, track=1.2)
    c.text(x + w - 20, y + 44, "SOURCE  " + source, font(11), INK3, anchor="rs")
    iw, ih = 130, 120
    ix, iy = x + w - 20 - iw, y + 58
    c.icon(ix, iy, iw, ih, "icon:" + tag)
    icon(c, ix, iy, iw, ih, acc)
    tw = ix - 14 - (x + 20)
    nb = c.text(x + 20, y + 96, number, font(46, True), acc)
    c.text(nb[2] + 12, y + 80, l1, font(13, True), INK)
    c.text(nb[2] + 12, y + 96, l2, font(12), INK2)
    tf = fit_font(title, True, 18, 15, tw, 1)
    c.para(x + 20, y + 106, title, tf, INK, tw, 21, 1)
    last = c.para(x + 20, y + 136, body, font(13), INK2, tw, 17, 3)
    assert last <= y + h - 18


def hero_card(c, x, y, w, h):
    acc = FIRE
    c.card(x, y, w, h, acc, fill=CARD_HI)
    c.d.rounded_rectangle((x + 28, y + 24, x + 64, y + 27), radius=2, fill=acc)
    c.tracked(x + 28, y + 50, "CHINA · FUJIAN PROVINCE · SAT 5 DEC 2026",
              font(13, True), acc, track=1.2)
    c.text(x + w - 28, y + 50, "SOURCE  Xinhua / CCTV", font(11), INK3, anchor="rs")

    # column 1: the toll
    nb = c.text(x + 28, y + 148, "26", font(100, True), acc)
    c.text(x + 28, y + 182, "DEAD", font(26, True), INK)
    c.text(x + 28, y + 204, "10 INJURED", font(15), INK2)

    # column 2: headline + body
    x2 = nb[2] + 28
    x3 = x + 620
    tw = x3 - 24 - x2
    c.para(x2, y + 62, "TRUCK FIRE IN TUNNEL TRAPS BUS PASSENGERS",
           fit_font("TRUCK FIRE IN TUNNEL TRAPS BUS PASSENGERS", True, 30, 22, tw, 2),
           INK, tw, 34, 2)
    c.para(x2, y + 142, "A truck caught fire inside a highway tunnel. Thick smoke "
                        "trapped a bus and other vehicles; 26 people died and 10 "
                        "were injured.", font(15), INK2, tw, 20, 3)

    # column 3: unit chart, one dot = one person
    bx, by = x3, y + 62
    c.icon(bx, by, x + w - 28 - bx, y + 204 - by, "unit-chart")
    d = c.d
    lx = bx + 4
    for col, lab in ((FIRE, "26 DEAD"), (AMBER, "10 INJURED")):
        d.ellipse((lx, by + 4, lx + 8, by + 12), fill=col)
        lx += 13
        lx += c.tracked(lx, by + 12, lab, font(10, True), INK2, track=1.0,
                        label="unit-chart:" + lab, kind="icon") + 12
    c.tracked(x + w - 32, by + 12, "1 DOT = 1 PERSON", font(10), INK3, track=1.0,
              anchor="rs", label="unit-chart:legend", kind="icon")
    dot, gap = 18, 7
    cells = [FIRE] * 26 + [AMBER] * 10
    cols = 8
    rows = (len(cells) + cols - 1) // cols
    gw = cols * dot + (cols - 1) * gap
    ox = bx + (x + w - 28 - bx - gw) // 2
    oy = by + 22
    for i, col in enumerate(cells):
        r, q = divmod(i, cols)
        px = ox + q * (dot + gap)
        py = oy + r * (dot + gap)
        d.ellipse((px, py, px + dot, py + dot), fill=col)
    assert oy + rows * dot + (rows - 1) * gap <= y + 204


# ----------------------------------------------------------------- header --
def header(c):
    c.tracked(48, 56, "SATURDAY · 5 DECEMBER 2026 · WORLD NEWS DIGEST",
              font(14, True), AMBER, track=2.0)
    tb = c.text(48, 118, "ONE DAY, SIX STORIES", font(54, True), INK)
    c.text(48, 152, "Fire, war and a falling market — the world's headlines, "
                    "summed up in one image.", font(18), INK2)

    # right-hand key figure
    l2 = "AT LEAST · 4 OF 6 STORIES"
    l2w = font(11, True).getlength(l2) + 1.2 * (len(l2) - 1)
    c.tracked(976, 118, l2, font(11, True), INK2, track=1.2, anchor="rs")
    c.text(976, 100, "DEAD", font(18, True), INK, anchor="rs")
    nb = c.text(976 - l2w - 12, 118, "43", font(56, True), RED, anchor="rs")
    assert tb[2] < nb[0] - 24, "title collides with the key figure"

    c.d.line([(48, 174), (976, 174)], fill=LINE, width=1)
    c.d.line([(48, 174), (148, 174)], fill=AMBER, width=3)


def footer(c):
    c.d.line([(48, 964), (976, 964)], fill=LINE, width=1)
    c.d.line([(48, 964), (148, 964)], fill=AMBER, width=3)
    w = c.tracked(48, 986, "SOURCES", font(11, True), INK3, track=1.6)
    c.text(48 + w + 14, 986, "Xinhua/CCTV · Reuters · CENTCOM · Kyiv Post",
           font(14), INK2)
    c.tracked(976, 986, "6 STORIES · 1 DAY · 5 DEC 2026", font(11, True), INK3,
              track=1.6, anchor="rs")


# ------------------------------------------------------------------- main --
def build():
    c = Canvas()
    d = c.d
    for y in range(H):
        d.line([(0, y), (W, y)], fill=mix(BG_TOP, BG_BOT, y / (H - 1.0)))
    for y in range(16, H, 32):
        for x in range(16, W, 32):
            d.rectangle((x, y, x + 1, y + 1), fill=(26, 37, 62))

    header(c)
    hero_card(c, 48, 194, 936, 232)
    footer(c)

    std_card(c, 48, 444, 300, 284, SEA, "STRAIT OF HORMUZ · 5 DEC", "F-16",
             "CRASHED AT SEA", "PILOT RESCUED", "U.S. F-16 DOWN AT SEA",
             "The jet crashed into the sea near the Strait of Hormuz. The pilot "
             "ejected and was rescued off Oman's coast.",
             "Reuters · CENTCOM", lambda cc, bx, by, s, a: icon_jet(cc, bx, by, s, a))

    std_card(c, 366, 444, 300, 284, GOLD, "PAKISTAN · REKO DIQ · 5 DEC", "~30",
             "TAKEN HOSTAGE", "5 DEAD · ~950 EVACUATED", "GUNMEN SEIZE MINE WORKERS",
             "Gunmen seized about 30 workers at the Reko Diq copper-gold mine. "
             "Five died; about 950 people were evacuated.",
             "Reuters", lambda cc, bx, by, s, a: icon_mine(cc, bx, by, s, a))

    std_card(c, 684, 444, 300, 284, VIOLET, "RUSSIA · SAROV · 5 DEC", "5",
             "DEAD", "NUCLEAR WEAPONS LAB", "BLAST AT NUCLEAR WEAPONS LAB",
             "An explosion at the Sarov nuclear weapons research centre killed "
             "five people.",
             "Reuters", lambda cc, bx, by, s, a: icon_atom(cc, bx, by, s, a))

    wide_card(c, 48, 746, 459, 204, SKY, "UKRAINE · KYIV & ZAPORIZHZHIA · 5 DEC",
              "7+", "DEAD", "DRONE BY A CHRISTMAS TREE", "KYIV & ZAPORIZHZHIA HIT",
              "Russian strikes hit Kyiv and Zaporizhzhia, killing at least seven. "
              "A drone came down beside a Christmas tree.",
              "Kyiv Post", icon_tree_drone)

    wide_card(c, 525, 746, 459, 204, RED, "WALL STREET · FRI 4 DEC CLOSE",
              "-7.8%", "NVIDIA", "NASDAQ -2.37%", "AI STOCKS SLIDE AT CLOSE",
              "AI stocks fell at Friday's close, 4 Dec: Nvidia -7.8%, Nasdaq "
              "-2.37%, and U.S. payrolls down 6,000 jobs.",
              "Reuters", icon_chart)
    return c.img


def audit():
    """Every text and icon box must sit inside the canvas and touch no other."""
    problems = []
    for kind, label, bb in BOXES:
        if bb[0] < 0 or bb[1] < 0 or bb[2] > W or bb[3] > H:
            problems.append("out of canvas: %s %s" % (kind, label))
    for i in range(len(BOXES)):
        for j in range(i + 1, len(BOXES)):
            k1, l1, a = BOXES[i]
            k2, l2, b = BOXES[j]
            if k1 == "card" or k2 == "card":
                continue
            if l1.startswith("unit-chart") and l2.startswith("unit-chart"):
                continue  # legend sits inside the unit chart by design
            ox = min(a[2], b[2]) - max(a[0], b[0])
            oy = min(a[3], b[3]) - max(a[1], b[1])
            if ox > 1 and oy > 1:
                problems.append("overlap: %s / %s" % (l1, l2))
    if problems:
        raise AssertionError("layout audit failed:\n  " + "\n  ".join(problems))
    return len(BOXES)


def main():
    img = build()
    n = audit()
    os.makedirs(OUT_DIR, exist_ok=True)
    img.save(OUT, format="PNG", optimize=True)
    size = os.path.getsize(OUT)
    assert img.size == (W, H), img.size
    assert size <= 1024 * 1024, size
    print("wrote %s  %dx%d  %d bytes (%.1f KiB)  layout boxes audited: %d"
          % (OUT, W, H, size, size / 1024.0, n))


if __name__ == "__main__":
    main()
