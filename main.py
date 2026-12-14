#!/usr/bin/env python3
"""Loaf Achieved: A Flour-Dusted Robot's First Sourdough.

Stdlib-only, deterministic 1024x1024 PNG drawn with flat bold shapes
and a hand-rolled PNG encoder (zlib + struct). A tiny kitchen robot
in a red apron, face dusted with flour, one glowing eye squinted in
pride, holds up a tilted board whose first sourdough loaf is already
sliding toward the low edge. No text.
"""
import math
import os
import struct
import sys
import zlib

W = H = 1024
buf = bytearray(W * H * 3)


def clamp(v):
    return 0 if v < 0 else 255 if v > 255 else int(v)


def put(x, y, c, a=1.0):
    if 0 <= x < W and 0 <= y < H:
        i = (y * W + x) * 3
        if a >= 1.0:
            buf[i], buf[i + 1], buf[i + 2] = c
        else:
            buf[i] = clamp(buf[i] * (1 - a) + c[0] * a)
            buf[i + 1] = clamp(buf[i + 1] * (1 - a) + c[1] * a)
            buf[i + 2] = clamp(buf[i + 2] * (1 - a) + c[2] * a)


def rect(x0, y0, x1, y1, c, a=1.0):
    x0, y0 = max(0, int(x0)), max(0, int(y0))
    x1, y1 = min(W - 1, int(x1)), min(H - 1, int(y1))
    if a >= 1.0:
        row = bytes(c) * (x1 - x0 + 1)
        for y in range(y0, y1 + 1):
            i = (y * W + x0) * 3
            buf[i:i + len(row)] = row
    else:
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                put(x, y, c, a)


def rrect(x0, y0, x1, y1, r, c, a=1.0):
    for y in range(int(y0), int(y1) + 1):
        for x in range(int(x0), int(x1) + 1):
            dx = max(x0 + r - x, 0, x - (x1 - r))
            dy = max(y0 + r - y, 0, y - (y1 - r))
            if dx * dx + dy * dy <= r * r:
                put(x, y, c, a)


def ellipse(cx, cy, rx, ry, c, a=1.0):
    for y in range(int(cy - ry), int(cy + ry) + 1):
        t = (y - cy) / ry
        if abs(t) > 1:
            continue
        dx = rx * math.sqrt(1 - t * t)
        for x in range(int(cx - dx), int(cx + dx) + 1):
            put(x, y, c, a)


def circle(cx, cy, r, c, a=1.0):
    ellipse(cx, cy, r, r, c, a)


def ellipse_rot(cx, cy, rx, ry, ang, c, a=1.0):
    ca, sa = math.cos(ang), math.sin(ang)
    ext = max(rx, ry) + 2
    for y in range(int(cy - ext), int(cy + ext) + 1):
        for x in range(int(cx - ext), int(cx + ext) + 1):
            dx, dy = x - cx, y - cy
            u = dx * ca + dy * sa
            v = -dx * sa + dy * ca
            if (u / rx) ** 2 + (v / ry) ** 2 <= 1.0:
                put(x, y, c, a)


def poly(pts, c, a=1.0):
    ys = [p[1] for p in pts]
    for y in range(int(min(ys)), int(max(ys)) + 1):
        xs = []
        n = len(pts)
        for i in range(n):
            x1, y1 = pts[i]
            x2, y2 = pts[(i + 1) % n]
            if (y1 <= y < y2) or (y2 <= y < y1):
                xs.append(x1 + (y - y1) * (x2 - x1) / (y2 - y1))
        xs.sort()
        for i in range(0, len(xs) - 1, 2):
            for x in range(int(xs[i]), int(xs[i + 1]) + 1):
                put(x, y, c, a)


def line(x0, y0, x1, y1, wdt, c, a=1.0):
    dist = math.hypot(x1 - x0, y1 - y0)
    steps = max(1, int(dist / max(1.0, wdt * 0.3)))
    for s in range(steps + 1):
        t = s / steps
        circle(x0 + (x1 - x0) * t, y0 + (y1 - y0) * t, wdt / 2, c, a)


def arc(cx, cy, rx, ry, a0, a1, wdt, c, alpha=1.0):
    steps = max(8, int(abs(a1 - a0) * max(rx, ry) / max(1.0, wdt * 0.3)))
    px = py = None
    for s in range(steps + 1):
        t = a0 + (a1 - a0) * s / steps
        x, y = cx + rx * math.cos(t), cy + ry * math.sin(t)
        if px is not None:
            line(px, py, x, y, wdt, c, alpha)
        px, py = x, y


# ---------------- palette ----------------
INK = (74, 44, 28)
WALL = (252, 232, 199)
WALL2 = (244, 214, 168)
FLOOR = (196, 138, 88)
FLOOR_D = (168, 112, 68)
TEAL = (84, 178, 168)
TEAL_D = (52, 138, 132)
MINT = (178, 226, 210)
SCREEN = (34, 48, 66)
GLOW = (255, 196, 64)
APRON = (214, 82, 70)
APRON_D = (178, 58, 50)
CREAM = (255, 244, 220)
FLOUR = (255, 255, 252)
WOOD = (222, 170, 106)
WOOD_D = (184, 128, 72)
CRUST = (206, 128, 54)
CRUST_D = (164, 92, 36)
CRUST_L = (240, 178, 96)
PINK = (248, 154, 140)


def background():
    rect(0, 0, W - 1, 800, WALL)
    rect(0, 800, W - 1, H - 1, FLOOR)
    for y in (860, 930):
        rect(0, y, W - 1, y + 6, FLOOR_D, 0.7)
    rect(0, 792, W - 1, 806, (150, 102, 62))
    # arched window, left, kept quiet
    rrect(70, 110, 300, 470, 110, (150, 104, 66))
    rrect(86, 126, 284, 454, 96, (198, 228, 234))
    circle(222, 205, 38, (252, 220, 130))
    poly([(104, 438), (104, 398), (160, 360), (230, 400), (266, 386), (266, 438)], (164, 202, 152))
    rect(178, 132, 190, 448, CREAM)
    rect(92, 282, 278, 294, CREAM)
    # shelf right with two jars
    rect(724, 300, 968, 320, WOOD_D)
    for x, c in ((762, (240, 200, 140)), (856, (250, 240, 220))):
        rrect(x, 206, x + 72, 300, 14, INK)
        rrect(x + 6, 212, x + 66, 294, 10, c)
        rect(x + 2, 196, x + 70, 214, APRON)
    # warm glow behind robot
    ellipse(512, 500, 360, 360, (255, 240, 205), 0.55)


def flour_puff(cx, cy, s=1.0):
    # flat smear, not a cloud: wide low ellipses plus speckles
    for dx, dy, rx, ry in ((-24, 3, 24, 13), (2, -6, 30, 16), (26, 4, 22, 12)):
        ellipse(cx + dx * s, cy + dy * s, rx * s, ry * s, FLOUR, 0.95)
    for dx, dy, r in ((-40, -8, 6), (42, -10, 5), (12, 14, 5)):
        circle(cx + dx * s, cy + dy * s, r * s, FLOUR)


def robot():
    cx = 512
    ellipse(cx, 932, 300, 36, (110, 70, 40), 0.28)  # ground shadow
    # legs + feet
    for sgn in (-1, 1):
        rrect(cx + sgn * 92 - 34, 796, cx + sgn * 92 + 34, 892, 24, INK)
        rrect(cx + sgn * 92 - 26, 796, cx + sgn * 92 + 26, 886, 18, TEAL_D)
        ellipse(cx + sgn * 100, 902, 72, 28, INK)
        ellipse(cx + sgn * 100, 896, 64, 24, APRON)
    # arms raised to the board (drawn before body so shoulders tuck in)
    line(378, 580, 252, 706, 76, INK)
    line(378, 580, 252, 706, 58, TEAL)
    line(646, 580, 772, 612, 76, INK)
    line(646, 580, 772, 612, 58, TEAL)
    # body
    rrect(356, 458, 668, 826, 84, INK)
    rrect(366, 468, 658, 816, 76, TEAL)
    ellipse(cx, 520, 130, 46, MINT, 0.7)
    # apron: red, with neck strap, waist ties, cream pocket
    line(452, 478, 486, 540, 20, APRON_D)
    line(572, 478, 538, 540, 20, APRON_D)
    poly([(428, 528), (596, 528), (642, 812), (382, 812)], INK)
    poly([(438, 538), (586, 538), (630, 802), (394, 802)], APRON)
    rect(394, 640, 630, 662, APRON_D, 0.55)
    # waist bow at the side
    poly([(640, 648), (700, 616), (700, 682)], APRON_D)
    poly([(640, 648), (696, 690), (652, 706)], APRON)
    circle(640, 650, 16, APRON_D)
    # pocket (partly behind the board later)
    rrect(462, 700, 562, 786, 16, CREAM)
    rrect(462, 700, 562, 726, 12, (240, 214, 170))
    # flour smears on the apron
    flour_puff(452, 596, 0.8)
    flour_puff(584, 742, 0.65)
    for x, y, r in ((500, 660, 9), (548, 612, 7), (470, 760, 8)):
        circle(x, y, r, FLOUR)
    # a floury handprint pressed into the apron skirt, below the board
    ellipse(438, 762, 17, 21, FLOUR, 0.9)
    for fx, fy in ((416, 732), (432, 724), (448, 726), (462, 736)):
        ellipse(fx, fy, 6, 11, FLOUR, 0.9)
    # head
    line(cx, 150, cx, 96, 14, INK)
    circle(cx, 84, 26, INK)
    circle(cx, 84, 19, GLOW)
    flour_puff(cx + 20, 70, 0.45)
    for sgn in (-1, 1):  # ear caps
        circle(cx + sgn * 208, 322, 44, INK)
        circle(cx + sgn * 208, 322, 35, (240, 150, 80))
        circle(cx + sgn * 208, 322, 17, APRON)
    rrect(304, 146, 720, 488, 96, INK)
    rrect(314, 156, 710, 478, 88, MINT)
    ellipse(cx - 110, 210, 120, 40, (255, 255, 255), 0.55)
    # face screen
    rrect(368, 212, 656, 428, 64, INK)
    rrect(378, 222, 646, 418, 56, SCREEN)
    # left eye: round and glowing; right eye: proud squint ( ^ )
    circle(456, 308, 34, GLOW)
    circle(444, 294, 11, (255, 255, 255))
    line(528, 326, 572, 282, 24, GLOW)
    line(572, 282, 616, 326, 24, GLOW)
    # proud little smirk + cheeks
    arc(500, 356, 34, 24, math.radians(20), math.radians(140), 10, GLOW)
    ellipse(420, 366, 30, 17, PINK, 0.85)
    ellipse(606, 366, 30, 17, PINK, 0.85)
    # flour dust all over the face: forehead, screen corner, cheek, chin
    flour_puff(392, 196, 1.0)
    flour_puff(646, 238, 0.85)
    flour_puff(404, 402, 0.75)
    flour_puff(618, 442, 0.7)
    for x, y, r in ((470, 182, 10), (560, 196, 8), (352, 300, 9),
                    (676, 348, 10), (512, 458, 8), (430, 248, 7)):
        circle(x, y, r, FLOUR)
    # (hands are drawn after the board, gripping its top edge)


def board_and_loaf():
    ang = math.radians(-11)  # right side up, loaf slides to the left
    ca, sa = math.cos(ang), math.sin(ang)

    def rot(cx, cy, u, v):
        return cx + u * ca - v * sa, cy + u * sa + v * ca

    bcx, bcy = 512, 686
    # board: thick wooden plank, tilted
    pts = [rot(bcx, bcy, u, v) for u, v in ((-338, -20), (338, -20), (338, 22), (-338, 22))]
    poly(pts, INK)
    pts = [rot(bcx, bcy, u, v) for u, v in ((-330, -13), (330, -13), (330, 15), (-330, 15))]
    poly(pts, WOOD)
    for v in (-4, 7):
        x0, y0 = rot(bcx, bcy, -318, v)
        x1, y1 = rot(bcx, bcy, 318, v)
        line(x0, y0, x1, y1, 4, WOOD_D, 0.7)
    # flour scattered on the board, thickest at the low end
    for u, v, r in ((-300, -16, 16), (-252, -18, 12), (210, -16, 10), (292, -15, 8)):
        x, y = rot(bcx, bcy, u, v)
        circle(x, y, r, FLOUR, 0.95)
    # the loaf: a round boule, already past centre toward the low
    # (left) edge, nose dipping over the end of the board
    lx, ly = rot(bcx, bcy, -92, -126)
    ellipse_rot(lx, ly + 8, 198, 132, ang, INK)
    ellipse_rot(lx, ly, 190, 125, ang, CRUST)
    ellipse_rot(lx - 8, ly - 42, 152, 80, ang, CRUST_L)
    ellipse_rot(lx, ly + 74, 168, 50, ang, CRUST_D, 0.5)
    # light flour dusting on top of the crust (thin, broken patches)
    for u, v, rx in ((-84, -84, 52), (6, -98, 62), (88, -76, 42)):
        fx, fy = rot(lx, ly, u, v)
        ellipse_rot(fx, fy, rx, 15, ang, FLOUR, 0.85)
    # three short scoring slashes, inset in the crust
    for u in (-104, -6, 92):
        x0, y0 = rot(lx, ly, u - 30, -38)
        x1, y1 = rot(lx, ly, u + 30, -72)
        line(x0, y0, x1, y1, 17, CRUST_D)
        line(x0, y0 - 3, x1, y1 - 3, 12, CREAM)
    # two steam wisps curling off the crust: it just came out of the oven
    for sx, sy in ((lx - 118, ly - 132), (lx - 8, ly - 142)):
        arc(sx, sy, 19, 25, math.radians(200), math.radians(430), 8,
            (255, 255, 255), 0.6)
        arc(sx + 5, sy - 40, 14, 19, math.radians(160), math.radians(390), 7,
            (255, 255, 255), 0.45)
    # motion puffs trailing the slide + crumbs at the low corner
    flour_puff(196, 612, 0.7)
    flour_puff(150, 664, 0.55)
    for x, y, r in ((168, 726, 9), (206, 748, 7), (132, 700, 6)):
        circle(x, y, r, CRUST_L)
    # round gripper hands curled over the board's top edge, both ends
    for u in (-306, 306):
        x, y = rot(bcx, bcy, u, 6)
        circle(x, y + 16, 40, INK)
        circle(x, y + 16, 32, (240, 196, 150))
        for du in (-20, 0, 20):
            fx, fy = rot(bcx, bcy, u + du, -8)
            circle(fx, fy, 13, INK)
            circle(fx, fy, 9, (240, 196, 150))


def scene():
    background()
    robot()
    board_and_loaf()


def write_png(path):
    raw = bytearray()
    stride = W * 3
    for y in range(H):
        raw.append(0)
        raw += buf[y * stride:(y + 1) * stride]

    def chunk(tag, data):
        c = struct.pack(">I", len(data)) + tag + data
        return c + struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF)

    png = (b"\x89PNG\r\n\x1a\n"
           + chunk(b"IHDR", struct.pack(">IIBBBBB", W, H, 8, 2, 0, 0, 0))
           + chunk(b"IDAT", zlib.compress(bytes(raw), 9))
           + chunk(b"IEND", b""))
    assert W <= 1024 and H <= 1024, "image exceeds the 1024x1024 gate"
    assert len(png) <= 1024 * 1024, "PNG exceeds the 1 MiB gate"
    parent = os.path.dirname(path)
    if parent:
        os.makedirs(parent, exist_ok=True)
    with open(path, "wb") as f:
        f.write(png)


def main():
    out = (
        sys.argv[1]
        if len(sys.argv) > 1
        else os.environ.get("ENTRY_OUTPUT", "/output/entry.png")
    )
    scene()
    write_png(out)


if __name__ == "__main__":
    main()
