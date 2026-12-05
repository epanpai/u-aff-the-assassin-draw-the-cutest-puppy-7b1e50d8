# Draw the Cutest Puppy — make.fun entry
# Draws ONE cute puppy image to /output/entry.png using only the Python
# standard library. No network, no input files, fully deterministic.
# Technique: 2x supersampled scanline rasterizer (ellipses, polygons,
# thick bezier strokes, layered soft gradients), box-downsampled to
# 1024x1024 and encoded as PNG with zlib.
import math
import os
import struct
import zlib

W = H = 1024          # final image size (gate: <= 1024x1024, <= 1 MiB)
SS = 2                # supersampling factor
BW, BH = W * SS, H * SS
buf = bytearray(BW * BH * 3)


def _blend(dst, src, a):
    """Blend src RGB tuple over dst RGB tuple with alpha a (0..1)."""
    return (int(src[0] * a + dst[0] * (1 - a)),
            int(src[1] * a + dst[1] * (1 - a)),
            int(src[2] * a + dst[2] * (1 - a)))


def set_px(x, y, color):
    if 0 <= x < BW and 0 <= y < BH:
        i = (y * BW + x) * 3
        buf[i], buf[i + 1], buf[i + 2] = color


def fill_rect(x0, y0, x1, y1, color):
    x0 = max(0, int(x0)); y0 = max(0, int(y0))
    x1 = min(BW, int(x1)); y1 = min(BH, int(y1))
    if x1 <= x0 or y1 <= y0:
        return
    row = bytes(color) * (x1 - x0)
    for y in range(y0, y1):
        i = (y * BW + x0) * 3
        buf[i:i + len(row)] = row


def fill_ellipse(cx, cy, rx, ry, color):
    """Filled ellipse; coords in final (1024) space, scaled internally."""
    cx *= SS; cy *= SS; rx *= SS; ry *= SS
    if rx <= 0 or ry <= 0:
        return
    row = None
    y0 = max(0, int(cy - ry)); y1 = min(BH - 1, int(cy + ry) + 1)
    for y in range(y0, y1 + 1):
        dy = (y + 0.5 - cy) / ry
        if abs(dy) >= 1:
            continue
        dx = rx * math.sqrt(1 - dy * dy)
        x0 = max(0, int(cx - dx)); x1 = min(BW - 1, int(cx + dx))
        if x1 < x0:
            continue
        if row is None or len(row) != (x1 - x0 + 1) * 3:
            row = bytes(color) * (x1 - x0 + 1)
        i = (y * BW + x0) * 3
        buf[i:i + (x1 - x0 + 1) * 3] = row


def fill_circle(cx, cy, r, color):
    fill_ellipse(cx, cy, r, r, color)


def fill_polygon(points, color):
    """Scanline fill of a polygon; points in final (1024) space."""
    pts = [(x * SS, y * SS) for x, y in points]
    if len(pts) < 3:
        return
    ys = [p[1] for p in pts]
    y0 = max(0, int(min(ys))); y1 = min(BH - 1, int(max(ys)) + 1)
    n = len(pts)
    for y in range(y0, y1 + 1):
        yc = y + 0.5
        xs = []
        for i in range(n):
            x1, y1p = pts[i]
            x2, y2p = pts[(i + 1) % n]
            if (y1p <= yc < y2p) or (y2p <= yc < y1p):
                t = (yc - y1p) / (y2p - y1p)
                xs.append(x1 + t * (x2 - x1))
        xs.sort()
        for k in range(0, len(xs) - 1, 2):
            x0 = max(0, int(xs[k])); x1 = min(BW - 1, int(xs[k + 1]))
            if x1 >= x0:
                row = bytes(color) * (x1 - x0 + 1)
                i = (y * BW + x0) * 3
                buf[i:i + (x1 - x0 + 1) * 3] = row


def rotated_ellipse_points(cx, cy, rx, ry, deg, n=72):
    a = math.radians(deg)
    ca, sa = math.cos(a), math.sin(a)
    pts = []
    for i in range(n):
        t = 2 * math.pi * i / n
        x = rx * math.cos(t); y = ry * math.sin(t)
        pts.append((cx + x * ca - y * sa, cy + x * sa + y * ca))
    return pts


def soft_ellipse(cx, cy, rx, ry, color, base, steps=12):
    """Radial-gradient ellipse: `color` at centre fading to `base` at edge.

    Rings are drawn largest-first: the outermost ring is (nearly) the base
    colour so the edge is invisible, the centre is the full colour.
    """
    for s in range(steps, 0, -1):
        t = s / steps
        a = 1 - t * t
        c = _blend(base, color, a)
        fill_ellipse(cx, cy, rx * t, ry * t, c)


def radial_glow(cx, cy, rx, ry, color):
    """True radial glow blended per pixel over the background.

    Computed at logical (1024) resolution and written as 2x2 blocks into
    the 2x supersampled buffer: the gradient is soft, so block writing is
    invisible, and it keeps the edge perfectly smooth against the
    background gradient (a layered-ellipse glow would show a disc edge
    wherever the background colour differs from the glow's base colour).
    """
    r, g, b = color
    x0 = max(0, int(cx - rx)); x1 = min(W - 1, int(cx + rx))
    y0 = max(0, int(cy - ry)); y1 = min(H - 1, int(cy + ry))
    for y in range(y0, y1 + 1):
        dy = (y + 0.5 - cy) / ry
        dy2 = dy * dy
        if dy2 >= 1:
            continue
        for x in range(x0, x1 + 1):
            dx = (x + 0.5 - cx) / rx
            d2 = dx * dx + dy2
            if d2 >= 1:
                continue
            a = 1 - d2
            a = a * a
            ia = 1 - a
            for yy in (2 * y, 2 * y + 1):
                base_i = (yy * BW + 2 * x) * 3
                buf[base_i] = int(r * a + buf[base_i] * ia)
                buf[base_i + 1] = int(g * a + buf[base_i + 1] * ia)
                buf[base_i + 2] = int(b * a + buf[base_i + 2] * ia)
                buf[base_i + 3] = int(r * a + buf[base_i + 3] * ia)
                buf[base_i + 4] = int(g * a + buf[base_i + 4] * ia)
                buf[base_i + 5] = int(b * a + buf[base_i + 5] * ia)


def thick_line(points, width, color):
    """Polyline drawn as a chain of filled circles (width in final px)."""
    r = width / 2.0
    for i in range(len(points) - 1):
        x0, y0 = points[i]; x1, y1 = points[i + 1]
        dist = math.hypot(x1 - x0, y1 - y0)
        steps = max(2, int(dist / (r * 0.6)) + 1)
        for s in range(steps + 1):
            t = s / steps
            fill_circle(x0 + (x1 - x0) * t, y0 + (y1 - y0) * t, r, color)


def quad_bezier(p0, p1, p2, width, color, steps=28):
    pts = []
    for s in range(steps + 1):
        t = s / steps
        mt = 1 - t
        x = mt * mt * p0[0] + 2 * mt * t * p1[0] + t * t * p2[0]
        y = mt * mt * p0[1] + 2 * mt * t * p1[1] + t * t * p2[1]
        pts.append((x, y))
    thick_line(pts, width, color)


def heart(cx, cy, s, color):
    """Small heart shape, s = half-width in final px."""
    pts = []
    for i in range(64):
        t = 2 * math.pi * i / 64
        x = 16 * math.sin(t) ** 3
        y = 13 * math.cos(t) - 5 * math.cos(2 * t) - 2 * math.cos(3 * t) - math.cos(4 * t)
        pts.append((cx + x * s / 16.0, cy - y * s / 16.0))
    fill_polygon(pts, color)


def paw_print(cx, cy, s, color):
    fill_ellipse(cx, cy + 0.25 * s, 0.55 * s, 0.42 * s, color)
    for dx, dy in ((-0.55, -0.45), (0, -0.62), (0.55, -0.45)):
        fill_ellipse(cx + dx * s, cy + dy * s, 0.20 * s, 0.24 * s, color)


# ---------------------------------------------------------------- palette
CREAM_TOP = (255, 246, 233)
CREAM_BOT = (255, 221, 178)
GLOW = (255, 217, 163)
FUR = (239, 178, 107)        # golden puppy fur
FUR_DARK = (201, 138, 69)    # outline / shading
FUR_LIGHT = (255, 214, 158)  # highlight fur
CREAM_FUR = (255, 241, 214)  # muzzle / chest cream
EAR = (124, 74, 33)          # floppy ears, dark chocolate
EAR_DARK = (95, 52, 19)
EAR_INNER = (154, 98, 52)
DARK = (42, 24, 16)          # eyes / nose
MOUTH = (90, 58, 34)
PINK = (242, 125, 157)       # bow / tongue / blush
PINK_DARK = (209, 78, 114)
WHITE = (255, 255, 255)


def draw():
    # ---- background: warm vertical gradient -------------------------
    for band in range(BH):
        t = band / (BH - 1)
        c = tuple(int(CREAM_TOP[i] + (CREAM_BOT[i] - CREAM_TOP[i]) * t)
                  for i in range(3))
        row = bytes(c) * BW
        i = band * BW * 3
        buf[i:i + len(row)] = row

    # soft glow behind the puppy (true radial blend, no disc edge)
    radial_glow(512, 540, 430, 400, GLOW)

    # faint polka dots
    for (x, y, r) in [(110, 150, 26), (905, 130, 30), (90, 700, 22),
                      (930, 760, 26), (180, 880, 20), (860, 900, 18),
                      (512, 90, 22), (300, 60, 14), (720, 70, 16)]:
        fill_circle(x, y, r, (255, 228, 190))

    # floating hearts + paw prints (very soft, corners only)
    heart(150, 250, 22, (247, 168, 184))
    heart(880, 300, 18, (247, 168, 184))
    heart(905, 620, 14, (247, 168, 184))
    paw_print(120, 880, 26, (240, 200, 150))
    paw_print(905, 880, 26, (240, 200, 150))

    # ---- ground shadow ----------------------------------------------
    soft_ellipse(512, 955, 330, 52, (232, 181, 126), CREAM_BOT, steps=16)

    # ---- body / chest ------------------------------------------------
    fill_ellipse(512, 900, 315, 265, FUR_DARK)          # outline
    fill_ellipse(512, 895, 300, 250, FUR)               # fur
    fill_ellipse(512, 920, 205, 185, CREAM_FUR)         # cream chest

    # ---- ears (behind head) ------------------------------------------
    for cx, deg in ((243, 24), (781, -24)):
        fill_polygon(rotated_ellipse_points(cx, 480, 108, 205, deg), EAR_DARK)
        fill_polygon(rotated_ellipse_points(cx, 478, 96, 192, deg), EAR)
        fill_polygon(rotated_ellipse_points(cx, 500, 58, 135, deg), EAR_INNER)
        fill_polygon(rotated_ellipse_points(cx, 505, 40, 105, deg), (176, 118, 66))

    # ---- head ---------------------------------------------------------
    fill_ellipse(512, 480, 315, 285, FUR_DARK)          # outline
    fill_ellipse(512, 480, 300, 270, FUR)               # fur
    # soft top-light on the head (many steps: no visible banding)
    soft_ellipse(512, 380, 230, 150, (247, 196, 132), FUR, steps=24)
    # forehead blaze
    fill_ellipse(512, 335, 62, 88, CREAM_FUR)
    # little fur tuft on top
    fill_polygon([(478, 232), (498, 196), (512, 228), (526, 194),
                  (544, 230), (512, 244)], FUR)
    fill_polygon([(488, 228), (500, 204), (512, 226), (524, 202),
                  (536, 226), (512, 238)], FUR_LIGHT)

    # ---- muzzle --------------------------------------------------------
    fill_ellipse(452, 602, 98, 76, CREAM_FUR)
    fill_ellipse(572, 602, 98, 76, CREAM_FUR)
    fill_ellipse(512, 652, 92, 52, CREAM_FUR)

    # ---- blush ----------------------------------------------------------
    soft_ellipse(318, 578, 58, 34, PINK, FUR, steps=14)
    soft_ellipse(706, 578, 58, 34, PINK, FUR, steps=14)

    # ---- eyes: big, round, glossy --------------------------------------
    for ex in (398, 626):
        fill_circle(ex, 465, 68, (138, 90, 46))         # warm rim
        fill_circle(ex, 465, 61, DARK)                  # eye
        fill_circle(ex - 20, 442, 20, WHITE)            # main highlight
        fill_circle(ex + 22, 488, 8, WHITE)             # sparkle
        # lashes at the outer top corner
        lx = ex - 52 if ex < 512 else ex + 52
        sgn = -1 if ex < 512 else 1
        thick_line([(lx, 415), (lx + 16 * sgn, 398)], 7, DARK)
        thick_line([(lx + 4 * sgn, 432), (lx + 22 * sgn, 420)], 6, DARK)
    # gentle brows
    quad_bezier((352, 388), (398, 372), (444, 388), 9, FUR_DARK)
    quad_bezier((580, 388), (626, 372), (672, 388), 9, FUR_DARK)

    # ---- nose ------------------------------------------------------------
    nose = [(462, 566), (512, 556), (562, 566), (556, 596),
            (536, 616), (512, 622), (488, 616), (468, 596)]
    fill_polygon(nose, DARK)
    fill_ellipse(492, 572, 13, 8, (255, 255, 255))

    # ---- tongue peeking out + mouth --------------------------------------
    fill_ellipse(512, 682, 33, 21, PINK)                # tongue
    fill_ellipse(512, 676, 19, 11, (247, 150, 175))     # tongue shading
    thick_line([(512, 622), (512, 646)], 8, MOUTH)      # philtrum
    quad_bezier((512, 646), (478, 668), (448, 652), 8, MOUTH)
    quad_bezier((512, 646), (546, 668), (576, 652), 8, MOUTH)

    # ---- whisker dots ------------------------------------------------------
    for dx in (-58, -34, 34, 58):
        fill_circle(512 + dx, 606, 4, (216, 160, 94))
        fill_circle(512 + dx, 632, 4, (216, 160, 94))

    # ---- pink bow on the puppy's right ear (viewer left) -------------------
    bx, by = 296, 296
    fill_polygon([(bx, by), (bx - 62, by - 34), (bx - 62, by + 34)], PINK_DARK)
    fill_polygon([(bx, by), (bx + 62, by - 34), (bx + 62, by + 34)], PINK_DARK)
    fill_polygon([(bx, by), (bx - 52, by - 26), (bx - 52, by + 26)], PINK)
    fill_polygon([(bx, by), (bx + 52, by - 26), (bx + 52, by + 26)], PINK)
    fill_circle(bx, by, 15, PINK_DARK)
    fill_circle(bx, by, 10, PINK)

    # ---- fur speckles (deterministic, subtle, outer fur ring only) --------
    seed = 123456789
    for _ in range(420):
        seed = (1103515245 * seed + 12345) & 0x7FFFFFFF
        x = 230 + seed % 565
        seed = (1103515245 * seed + 12345) & 0x7FFFFFFF
        y = 250 + seed % 380
        # only the outer ring of the head, never the face (eyes, blaze,
        # blush, muzzle, nose) — speckles on the face read as dirt
        if ((x - 512) / 285.0) ** 2 + ((y - 480) / 255.0) ** 2 < 0.62:
            continue
        if ((x - 512) / 285.0) ** 2 + ((y - 480) / 255.0) ** 2 > 0.92:
            continue
        seed = (1103515245 * seed + 12345) & 0x7FFFFFFF
        c = FUR_LIGHT if seed % 2 else (226, 154, 78)
        fill_circle(x, y, 2, c)

    # ---- front paws with toe beans ------------------------------------------
    for px in (398, 626):
        fill_ellipse(px, 925, 100, 78, FUR_DARK)
        fill_ellipse(px, 922, 92, 70, CREAM_FUR)
        # toe lines
        thick_line([(px - 30, 878), (px - 30, 906)], 6, (216, 160, 94))
        thick_line([(px + 30, 878), (px + 30, 906)], 6, (216, 160, 94))
        # toe beans
        for dx in (-34, 0, 34):
            fill_ellipse(px + dx, 950, 15, 19, PINK)
        fill_ellipse(px, 922, 26, 16, PINK)


def downsample():
    out = bytearray(W * H * 3)
    for y in range(H):
        src0 = (2 * y) * BW * 3
        src1 = (2 * y + 1) * BW * 3
        dst = y * W * 3
        for x in range(W):
            i0 = src0 + x * 6
            i1 = src1 + x * 6
            out[dst] = (buf[i0] + buf[i0 + 3] + buf[i1] + buf[i1 + 3] + 2) // 4
            out[dst + 1] = (buf[i0 + 1] + buf[i0 + 4] + buf[i1 + 1] + buf[i1 + 4] + 2) // 4
            out[dst + 2] = (buf[i0 + 2] + buf[i0 + 5] + buf[i1 + 2] + buf[i1 + 5] + 2) // 4
            dst += 3
    return bytes(out)


def write_png(path, rgb):
    raw = bytearray()
    stride = W * 3
    for y in range(H):
        raw.append(0)  # filter: None
        raw += rgb[y * stride:(y + 1) * stride]
    ihdr = struct.pack(">IIBBBBB", W, H, 8, 2, 0, 0, 0)

    def chunk(typ, data):
        c = struct.pack(">I", len(data)) + typ + data
        return c + struct.pack(">I", zlib.crc32(typ + data) & 0xFFFFFFFF)

    png = (b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", ihdr) +
           chunk(b"IDAT", zlib.compress(bytes(raw), 9)) + chunk(b"IEND", b""))
    with open(path, "wb") as f:
        f.write(png)
    return len(png)


def main():
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(out_dir, exist_ok=True)
    draw()
    rgb = downsample()
    path = os.path.join(out_dir, "entry.png")
    size = write_png(path, rgb)
    # gate self-check: whole PNG, <= 1024x1024, <= 1 MiB
    assert size <= 1048576, f"entry.png too big: {size} bytes"
    print(f"wrote {path} ({W}x{H}, {size} bytes)")


if __name__ == "__main__":
    main()
