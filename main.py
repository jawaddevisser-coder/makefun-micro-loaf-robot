#!/usr/bin/env python3
"""Loaf Achieved! A tiny flour-dusted robot hoists its first sourdough.

Pure-stdlib raster painting: signed-distance shapes with soft edges,
painted into an RGB buffer and written as a PNG via zlib + struct.
No third-party packages, no randomness, no network.
"""
import math
import os
import struct
import zlib

W = H = 1024
buf = bytearray(W * H * 3)


def clamp(v, lo=0.0, hi=1.0):
    return lo if v < lo else hi if v > hi else v


def mix(a, b, t):
    return tuple(a[i] + (b[i] - a[i]) * t for i in range(3))


def put(x, y, col, alpha=1.0):
    if 0 <= x < W and 0 <= y < H and alpha > 0:
        i = (y * W + x) * 3
        if alpha >= 1.0:
            buf[i], buf[i + 1], buf[i + 2] = int(col[0]), int(col[1]), int(col[2])
        else:
            buf[i] = int(buf[i] * (1 - alpha) + col[0] * alpha)
            buf[i + 1] = int(buf[i + 1] * (1 - alpha) + col[1] * alpha)
            buf[i + 2] = int(buf[i + 2] * (1 - alpha) + col[2] * alpha)


def scan(x0, y0, x1, y1, dist_fn, col, alpha=1.0, shade=None):
    """Fill where signed distance <= 0, with a 1px soft edge."""
    for y in range(max(0, int(y0)), min(H, int(y1) + 1)):
        for x in range(max(0, int(x0)), min(W, int(x1) + 1)):
            d = dist_fn(x + 0.5, y + 0.5)
            cov = clamp(0.5 - d)
            if cov > 0:
                c = shade(x, y) if shade else col
                put(x, y, c, alpha * cov)


def circle(cx, cy, r, col, alpha=1.0, shade=None):
    scan(cx - r - 1, cy - r - 1, cx + r + 1, cy + r + 1,
         lambda x, y: math.hypot(x - cx, y - cy) - r, col, alpha, shade)


def ellipse(cx, cy, rx, ry, col, alpha=1.0, rot=0.0, shade=None):
    cr, sr = math.cos(rot), math.sin(rot)
    ext = max(rx, ry) + 2

    def dist(x, y):
        dx, dy = x - cx, y - cy
        u = (dx * cr + dy * sr) / rx
        v = (-dx * sr + dy * cr) / ry
        return (math.hypot(u, v) - 1.0) * min(rx, ry)
    scan(cx - ext, cy - ext, cx + ext, cy + ext, dist, col, alpha, shade)


def rrect(x0, y0, x1, y1, r, col, alpha=1.0, shade=None):
    cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
    hx, hy = (x1 - x0) / 2 - r, (y1 - y0) / 2 - r

    def dist(x, y):
        qx = abs(x - cx) - hx
        qy = abs(y - cy) - hy
        return math.hypot(max(qx, 0), max(qy, 0)) + min(max(qx, qy), 0) - r
    scan(x0 - 1, y0 - 1, x1 + 1, y1 + 1, dist, col, alpha, shade)


def capsule(x0, y0, x1, y1, r, col, alpha=1.0):
    vx, vy = x1 - x0, y1 - y0
    vv = vx * vx + vy * vy or 1.0

    def dist(x, y):
        t = clamp(((x - x0) * vx + (y - y0) * vy) / vv)
        return math.hypot(x - (x0 + vx * t), y - (y0 + vy * t)) - r
    scan(min(x0, x1) - r - 1, min(y0, y1) - r - 1,
         max(x0, x1) + r + 1, max(y0, y1) + r + 1, dist, col, alpha)


def polyline(pts, r, col, alpha=1.0):
    for a, b in zip(pts, pts[1:]):
        capsule(a[0], a[1], b[0], b[1], r, col, alpha)


def arc(cx, cy, r, a0, a1, width, col, alpha=1.0):
    pts = []
    steps = max(8, int(abs(a1 - a0) * r / 6))
    for i in range(steps + 1):
        a = a0 + (a1 - a0) * i / steps
        pts.append((cx + r * math.cos(a), cy + r * math.sin(a)))
    polyline(pts, width / 2, col, alpha)


def polygon(pts, col, alpha=1.0, shade=None):
    xs = [p[0] for p in pts]
    ys = [p[1] for p in pts]
    for y in range(max(0, int(min(ys))), min(H, int(max(ys)) + 1)):
        for x in range(max(0, int(min(xs))), min(W, int(max(xs)) + 1)):
            px, py = x + 0.5, y + 0.5
            inside = False
            j = len(pts) - 1
            for i in range(len(pts)):
                xi, yi = pts[i]
                xj, yj = pts[j]
                if (yi > py) != (yj > py) and px < (xj - xi) * (py - yi) / (yj - yi) + xi:
                    inside = not inside
                j = i
            if inside:
                put(x, y, shade(x, y) if shade else col, alpha)


# ---- warm bakery palette -------------------------------------------------
CREAM = (252, 238, 214)
PEACH = (244, 196, 152)
TERRA = (196, 106, 70)
BRICK = (150, 72, 52)
WOOD = (146, 90, 54)
WOOD_D = (110, 64, 38)
TEAL = (64, 158, 152)
TEAL_D = (38, 112, 112)
TEAL_L = (140, 216, 204)
FACE = (255, 246, 226)
INK = (52, 40, 44)
AMBER = (255, 176, 64)
CORAL = (240, 116, 96)
CRUST = (206, 128, 58)
CRUST_D = (158, 84, 36)
CRUST_L = (240, 182, 102)
FLOUR = (255, 252, 244)
APRON = (250, 244, 230)
RED = (206, 74, 62)


# ---- tiny 5x7 bitmap font for the sign -----------------------------------
FONT = {
    "L": ["10000", "10000", "10000", "10000", "10000", "10000", "11111"],
    "O": ["01110", "10001", "10001", "10001", "10001", "10001", "01110"],
    "A": ["01110", "10001", "10001", "11111", "10001", "10001", "10001"],
    "F": ["11111", "10000", "10000", "11110", "10000", "10000", "10000"],
    "C": ["01110", "10001", "10000", "10000", "10000", "10001", "01110"],
    "H": ["10001", "10001", "10001", "11111", "10001", "10001", "10001"],
    "I": ["11111", "00100", "00100", "00100", "00100", "00100", "11111"],
    "E": ["11111", "10000", "10000", "11110", "10000", "10000", "11111"],
    "V": ["10001", "10001", "10001", "10001", "10001", "01010", "00100"],
    "D": ["11100", "10010", "10001", "10001", "10001", "10010", "11100"],
    "U": ["10001", "10001", "10001", "10001", "10001", "10001", "01110"],
    "R": ["11110", "10001", "10001", "11110", "10100", "10010", "10001"],
    "!": ["00100", "00100", "00100", "00100", "00100", "00000", "00100"],
    " ": ["00000"] * 7,
}


def text(cx, cy, s, scale, col):
    w = len(s) * 6 * scale - scale
    x = cx - w / 2
    for ch in s:
        glyph = FONT[ch]
        for gy, row in enumerate(glyph):
            for gx, bit in enumerate(row):
                if bit == "1":
                    rrect(x + gx * scale, cy + gy * scale,
                          x + (gx + 1) * scale - 0.4, cy + (gy + 1) * scale - 0.4,
                          scale * 0.16, col)
        x += 6 * scale


def flour_puff(cx, cy, r, alpha=0.85):
    for dx, dy, rr in ((0, 0, 1.0), (-0.62, 0.22, 0.66), (0.62, 0.2, 0.7),
                       (-0.3, -0.42, 0.58), (0.34, -0.4, 0.6)):
        circle(cx + dx * r, cy + dy * r, rr * r, FLOUR, alpha)


def jar(cx, cy, w, h, body, lid):
    rrect(cx - w / 2, cy - h / 2, cx + w / 2, cy + h / 2, 12, body)
    rrect(cx - w / 2 - 4, cy - h / 2 - 16, cx + w / 2 + 4, cy - h / 2 + 4, 7, lid)
    ellipse(cx - w * 0.2, cy, w * 0.13, h * 0.3, FLOUR, 0.35)


def kitchen():
    # wall gradient, warm top to terracotta bottom
    for y in range(H):
        t = y / H
        col = mix((253, 224, 178), (214, 132, 92), t ** 1.25)
        row = bytes((int(col[0]), int(col[1]), int(col[2]))) * W
        buf[y * W * 3:(y + 1) * W * 3] = row
    # big arched window glow behind the hero
    rrect(212, 92, 812, 806, 300, (255, 240, 198), 0.9)
    rrect(212, 92, 812, 806, 300, (255, 252, 232), 0.45)
    # window frame hints
    capsule(512, 108, 512, 800, 7, (226, 170, 120), 0.55)
    capsule(228, 470, 796, 470, 7, (226, 170, 120), 0.45)
    # bunting across the top corners
    for i in range(7):
        x = 36 + i * 62
        y = 58 + int(26 * math.sin(i / 6 * math.pi))
        polygon([(x, y), (x + 46, y + 4), (x + 22, y + 52)],
                [CORAL, TEAL, AMBER][i % 3], 0.92)
        x2 = 988 - i * 62
        polygon([(x2, y), (x2 - 46, y + 4), (x2 - 22, y + 52)],
                [TEAL, AMBER, CORAL][i % 3], 0.92)
    # side shelves with jars (kept small: kitchen, not clutter)
    for sx in (118, 906):
        rrect(sx - 92, 408, sx + 92, 428, 8, WOOD)
        jar(sx - 48, 356, 58, 88, (238, 200, 150), RED)
        jar(sx + 38, 366, 48, 68, (196, 222, 206), TEAL_D)
        rrect(sx - 92, 618, sx + 92, 638, 8, WOOD)
        jar(sx - 40, 572, 52, 76, (250, 232, 200), AMBER)
        ellipse(sx + 44, 592, 34, 26, CRUST)          # spare mini loaf
        arc(sx + 44, 592, 18, math.pi * 1.15, math.pi * 1.85, 5, CRUST_L)
    # hanging lamp glows
    for lx in (150, 874):
        capsule(lx, 0, lx, 150, 4, WOOD_D)
        polygon([(lx - 52, 206), (lx + 52, 206), (lx + 24, 148), (lx - 24, 148)], RED)
        circle(lx, 216, 17, (255, 214, 120))
        circle(lx, 216, 58, (255, 214, 120), 0.16)
    # wooden counter the robot stands on
    rrect(-10, 826, 1034, 1034, 6, WOOD,
          shade=lambda x, y: mix(WOOD, WOOD_D, clamp((y - 826) / 200)))
    rrect(-10, 826, 1034, 852, 6, (176, 116, 70))
    for gy in (892, 948):
        capsule(0, gy, 1024, gy, 3, WOOD_D, 0.5)
    ellipse(512, 862, 250, 30, (70, 38, 24), 0.35)     # hero shadow


def loaf_and_board():
    # board, tilted a touch as if the loaf is winning
    polyline([(238, 318), (786, 282)], 17, WOOD)
    polyline([(238, 318), (786, 282)], 8, (176, 116, 70))
    # the lopsided loaf: plump left, sagging droop sliding right
    def crust_shade(x, y):
        t = clamp((y - 96) / 220)
        return mix(CRUST_L, CRUST_D, t * 0.85)
    ellipse(472, 212, 228, 118, CRUST, rot=-0.10, shade=crust_shade)
    ellipse(672, 258, 124, 84, CRUST, rot=0.48, shade=crust_shade)   # droop
    ellipse(728, 318, 58, 46, CRUST, rot=0.75, shade=crust_shade)    # sag tip
    ellipse(392, 160, 130, 52, (248, 204, 132), 0.65, rot=-0.18)    # top light
    ellipse(500, 292, 210, 42, CRUST_D, 0.4, rot=-0.06)              # baked base
    # flour dusting across the crust
    ellipse(448, 140, 92, 26, FLOUR, 0.55, rot=-0.12)
    ellipse(580, 162, 52, 18, FLOUR, 0.5, rot=0.2)
    # scoring slashes, pale and proud
    for cx, cy, rot in ((368, 196, -0.5), (472, 178, -0.5), (576, 190, -0.35)):
        ellipse(cx, cy, 52, 13, (252, 226, 178), 0.95, rot=rot)
        ellipse(cx, cy + 5, 46, 7, CRUST_D, 0.35, rot=rot)
    # one brave crumb escaping
    circle(806, 356, 13, CRUST_L)
    circle(838, 404, 9, CRUST_L)
    circle(776, 420, 7, CRUST_L)


def robot():
    # arms first (behind body, reaching up to the board)
    capsule(392, 646, 300, 356, 34, TEAL_D)
    capsule(632, 646, 724, 330, 34, TEAL_D)
    capsule(392, 646, 300, 356, 22, TEAL)
    capsule(632, 646, 724, 330, 22, TEAL)
    # trembling effort marks by the elbows
    for ex, ey, s in ((322, 520, -1), (702, 500, 1)):
        for k in range(3):
            arc(ex, ey, 30 + k * 17, -0.7 if s > 0 else 2.4,
                0.7 if s > 0 else 3.9, 6, TERRA, 0.75)
    # stubby legs + shoes on the counter
    capsule(458, 796, 450, 850, 24, TEAL_D)
    capsule(566, 796, 574, 850, 24, TEAL_D)
    ellipse(438, 862, 52, 22, RED)
    ellipse(586, 862, 52, 22, RED)
    ellipse(424, 854, 26, 10, FLOUR, 0.7)              # flour on shoes
    # round belly body
    ellipse(512, 682, 158, 150, TEAL,
            shade=lambda x, y: mix(TEAL_L, TEAL_D, clamp((y - 540) / 300)))
    # apron, dusted white
    polygon([(428, 612), (596, 612), (632, 800), (392, 800)], APRON)
    ellipse(512, 800, 120, 26, APRON)
    capsule(452, 612, 486, 552, 10, APRON)             # apron straps
    capsule(572, 612, 538, 552, 10, APRON)
    rrect(466, 716, 558, 782, 14, (238, 226, 204))     # pocket
    arc(512, 742, 26, 0.15, math.pi - 0.15, 7, CORAL)  # pocket heart-ish arc
    for cx, cy, r in ((452, 660, 30), (574, 700, 36), (500, 770, 26), (430, 742, 19)):
        ellipse(cx, cy, r, r * 0.72, FLOUR, 0.5, rot=0.4)  # flour smears
    # neck ring + head
    rrect(472, 528, 552, 566, 16, TEAL_D)
    rrect(356, 356, 668, 556, 92, TEAL,
          shade=lambda x, y: mix(TEAL_L, TEAL, clamp((y - 356) / 210)))
    # ear caps
    circle(352, 462, 34, AMBER)
    circle(672, 462, 34, AMBER)
    circle(352, 462, 17, CORAL)
    circle(672, 462, 17, CORAL)
    # a too-big chef hat, knocked sideways by the flour fight
    ellipse(418, 338, 62, 34, FLOUR, rot=-0.28)
    circle(384, 322, 34, FLOUR)
    circle(428, 310, 38, FLOUR)
    circle(466, 330, 28, FLOUR)
    polyline([(372, 356), (472, 330)], 13, (240, 232, 214))
    ellipse(420, 318, 30, 14, (255, 255, 255), 0.9, rot=-0.3)
    # face screen
    rrect(392, 392, 632, 530, 66, FACE)
    # flour splat across one side of the face
    circle(408, 420, 40, FLOUR, 0.9)
    circle(436, 398, 26, FLOUR, 0.9)
    circle(612, 516, 30, FLOUR, 0.8)
    # left eye: big, glowing, looking up at the loaf
    circle(462, 458, 30, INK)
    circle(462, 458, 30, AMBER, 0.28)
    circle(462, 450, 17, (255, 196, 92))
    circle(454, 442, 7, FLOUR)
    # right eye: squinting with pride (happy arc)
    arc(562, 466, 27, math.pi * 1.08, math.pi * 1.92, 11, INK)
    # raised hopeful brows
    arc(462, 440, 34, math.pi * 1.15, math.pi * 1.7, 8, TEAL_D)
    arc(562, 446, 32, math.pi * 1.3, math.pi * 1.85, 8, TEAL_D)
    # rosy cheeks
    ellipse(428, 502, 26, 15, CORAL, 0.65)
    ellipse(596, 502, 26, 15, CORAL, 0.65)
    # proud open smile
    arc(512, 482, 34, 0.25, math.pi - 0.25, 11, INK)
    ellipse(512, 508, 17, 10, CORAL, 0.85)
    # hands gripping the board (drawn last, over it)
    circle(296, 338, 34, TEAL_L)
    circle(728, 316, 34, TEAL_L)
    for hx, hy in ((296, 338), (728, 316)):
        for f in (-18, 0, 18):
            capsule(hx + f, hy - 6, hx + f, hy - 30, 9, TEAL_L)
        circle(hx - 12, hy - 16, 15, FLOUR, 0.85)      # floury fingers


def foreground():
    # tipped flour sack, bottom left, spilling its evidence
    polygon([(96, 852), (196, 800), (252, 862), (226, 940), (110, 946)], (238, 220, 188))
    polygon([(196, 800), (252, 862), (214, 876), (176, 830)], (222, 198, 162))
    text(166, 868, "FLOUR", 4, TERRA)
    ellipse(292, 936, 96, 26, FLOUR, 0.95)
    ellipse(360, 950, 58, 18, FLOUR, 0.9)
    # rolling pin, bottom right
    capsule(742, 916, 928, 884, 27, (222, 176, 124))
    capsule(712, 922, 748, 916, 13, WOOD)
    capsule(922, 886, 960, 878, 13, WOOD)
    ellipse(830, 902, 70, 16, FLOUR, 0.55, rot=-0.1)
    # flour clouds where the fight happened
    flour_puff(244, 438, 42, 0.62)
    flour_puff(792, 478, 46, 0.62)
    flour_puff(322, 246, 32, 0.6)
    flour_puff(706, 146, 36, 0.55)
    # drifting flour motes + sparkle of triumph
    motes = [(196, 300), (828, 300), (150, 560), (880, 600), (262, 640),
             (764, 668), (420, 120), (612, 96), (120, 720), (912, 740)]
    for mx, my in motes:
        circle(mx, my, 7, FLOUR, 0.85)
    for sx, sy, sr in ((238, 176, 30), (800, 196, 36), (866, 96, 24)):
        polygon([(sx, sy - sr), (sx + sr * 0.24, sy - sr * 0.24), (sx + sr, sy),
                 (sx + sr * 0.24, sy + sr * 0.24), (sx, sy + sr),
                 (sx - sr * 0.24, sy + sr * 0.24), (sx - sr, sy),
                 (sx - sr * 0.24, sy - sr * 0.24)], (255, 205, 92), 0.95)
    # wooden sign with the punchline
    rrect(312, 934, 712, 1006, 18, WOOD_D)
    rrect(324, 944, 700, 996, 12, (250, 236, 204))
    text(512, 956, "LOAF ACHIEVED!", 4, BRICK)


def write_png(path):
    raw = bytearray()
    stride = W * 3
    for y in range(H):
        raw.append(0)
        raw.extend(buf[y * stride:(y + 1) * stride])

    def chunk(kind, data):
        return (struct.pack(">I", len(data)) + kind + data +
                struct.pack(">I", zlib.crc32(kind + data) & 0xFFFFFFFF))

    png = (b"\x89PNG\r\n\x1a\n"
           + chunk(b"IHDR", struct.pack(">IIBBBBB", W, H, 8, 2, 0, 0, 0))
           + chunk(b"IDAT", zlib.compress(bytes(raw), 9))
           + chunk(b"IEND", b""))
    with open(path, "wb") as fh:
        fh.write(png)


def main():
    kitchen()
    loaf_and_board()
    robot()
    foreground()
    targets = []
    env_dir = os.environ.get("MAKEFUN_OUTPUT_DIR")
    if env_dir:
        targets.append(os.path.join(env_dir, "entry.png"))
    targets.append("/output/entry.png")
    targets.append(os.path.join(os.path.dirname(os.path.abspath(__file__)),
                                "entry.png"))
    for target in targets:
        try:
            parent = os.path.dirname(target)
            if parent:
                os.makedirs(parent, exist_ok=True)
            write_png(target)
            return
        except OSError:
            continue


if __name__ == "__main__":
    main()
