"""Joinery, metalwork, seating and street-facing ground floors."""

from math import ceil, cos, pi, sin

from atolye import (
    arc,
    arch,
    bar,
    blind,
    blue,
    box,
    cornice,
    drain,
    glass,
    ink,
    iron,
    ivory,
    letters,
    line,
    lip,
    night,
    old,
    pane,
    pot,
    quad,
    rail,
    rnd,
    shade,
    sign,
    steel,
    stone,
    sweep,
    tube,
)


def bench(x, y, z, w, c):
    for i in range(4):
        bar(x, y - 0.174 + 0.116 * i, z + 0.42, w, 0.107, 0.038, c)
    for i in range(3):
        bar(x, y - 0.196, z + 0.57 + i * 0.105, w, 0.044, 0.083, c)
    for s in [-1, 1]:
        q = x + s * (w * 0.5 - 0.069)
        for h in [-0.18, 0.18]:
            bar(q, y + h, z, 0.04, 0.04, 0.87 if h < 0 else 0.44, iron)
        bar(q, y, z + 0.354, 0.04, 0.45, 0.062, iron)


def cafe(l, r, y, Y, h, c, cloth, front="open", roof="flat", trim=None):
    # Y is the outer edge, the long side along the street. No photos on infill.
    trim = trim or c
    box(l, r, y, Y, 0.005, 0.099, 0x545154)
    n = ceil((r - l) / 1.89)
    bay = (r - l) / n
    for j in range(n + 1):
        x = l + bay * j
        for d in [y, Y]:
            bar(x, d, 0.08, 0.092, 0.1, h, c)
            bar(x, d, 0.094, 0.14, 0.15, 0.113, shade(c, 1.4))
            bar(x, d, h - 0.18, 0.14, 0.15, 0.15, shade(c, 1.15))
        if j < n:
            if front in ("screen", "mesh", "glass", "blue", "black"):
                box(x, x + bay, Y - 0.046, Y - 0.02, 0.12, 0.97, cloth if front != "glass" else night)
                lip(x, x + bay, Y - 0.052, 0.935, 0.124, 0.072, trim)
                if front != "glass":
                    box(
                        x,
                        x + bay,
                        Y - 0.036,
                        Y - 0.024,
                        1.01,
                        h - 0.09,
                        glass(0x565D64) if front != "black" or j in (1, 2) else cloth,
                    )
                for v in [0.17, h - 0.2]:
                    lip(x, x + bay, Y - 0.04, v, 0.097, 0.043, c)
            if front == "blue":
                box(x, x + bay, Y - 0.026, Y + 0.015, 0.96, 1.19, 0x2145A6)
        if j % 2 == 0:
            tube((x, y, h), (x, (y + Y) * 0.5, h + 0.72), 0.028, c)
            tube((x, Y, h), (x, (y + Y) * 0.5, h + 0.72), 0.028, c)
            tube((x, (y + Y) * 0.5, h), (x, (y + Y) * 0.5, h + 0.72), 0.026, c)
        tube((x, y, h), (x, Y, h), 0.057, c)
    if roof == "round":
        count = max(1, round((r - l) / 4.2))
        for i in range(count):
            x = l + (i + 0.5) * (r - l) / count
            rad = (r - l) / count * 0.5
            path = arc(x, y, h, rad, 0.68, 0, pi, 36)
            out = arc(x, Y, h, rad, 0.68, 0, pi, 36)
            for k in range(36):
                quad(path[k], out[k], out[k + 1], path[k + 1], cloth)
                quad(path[k], path[k + 1], out[k + 1], out[k], shade(cloth, 0.81))
                quad(out[k + 1], out[k], (x, Y, h), (x, Y, h), cloth)
            line(out, 0.032, steel)
            for d in [l + i * (r - l) / count, l + (i + 1) * (r - l) / count]:
                tube((d, y, h), (d, Y, h), 0.064, c)
    elif roof == "barrel":
        # Pasaport has a single barrel parallel to the promenade.
        profile = [
            ((y + Y) * 0.5 + 0.5 * (Y - y) * cos(pi * j / 48), h + 1.04 * sin(pi * j / 48)) for j in range(49)
        ]
        sweep(l, r, profile, cloth)
        for j in range(7):
            x = l + (r - l) * j / 6
            line([(x, a, b + 0.021) for a, b in profile], 0.039, steel, 10)
        for a in [y, Y]:
            lip(l, r, a - 0.08, h - 0.07, 0.19, 0.14, ivory)
    elif roof == "pitched":
        sweep(l, r, [(y, h), (Y, h), (Y, h + 0.063), ((y + Y) / 2, h + 0.75), (y, h + 0.063)], cloth)
    else:
        box(l, r, y, Y, h - 0.035, h + 0.03, cloth)
    for x in [l, r]:
        for j in range(5):
            a = y + (Y - y) * j / 5
            b = y + (Y - y) * (j + 1) / 5
            bar(x, a, 0.12, 0.062, 0.062, h - 0.12, c)
            if front != "open":
                bar(x, (a + b) / 2, 0.09, 0.035, b - a, 0.86, cloth if front != "glass" else night)
                if front != "glass":
                    bar(
                        x,
                        (a + b) / 2,
                        0.95,
                        0.022,
                        b - a,
                        h - 1.01,
                        glass(0x4E5B67) if front != "black" else cloth,
                    )
                    if front == "blue":
                        bar(x, (a + b) / 2, 1.17, 0.062, b - a, 0.24, 0x194A96)
                        bar(x, (a + b) / 2, 0.41, 0.067, b - a, 0.47, 0x627281)
            bar(x, (a + b) / 2, h - 0.21, 0.1, b - a, 0.214, trim)
            bar(x, (a + b) / 2, 0.94, 0.071, b - a, 0.057, c)
    lip(l, r, Y - 0.086, h - 0.195, 0.18, 0.216, trim)
    for i in range(max(1, int((r - l) / 2.3))):
        x = l + 1.1 + i * 2.3
        for d in [y + 1.48, Y - 1.43] if Y - y > 5 else [(y + Y) / 2]:
            bar(x, d, 0.11, 0.112, 0.1, 0.72, iron)
            bar(x, d, 0.82, 1.1, 0.68, 0.067, 0xB4926F if front != "mesh" else 0x302E32)
            bench(x, d - 0.74, 0.1, 1.22, 0x60402B)
    if front == "black":
        for x in [l + 0.85, r - 0.86]:
            for rad in [0.29, 0.347]:
                line(arc(x, Y + 0.012, 1.95, rad, rad), 0.012, ivory)
            letters("KAFE", x, Y + 0.015, 1.88, 0.51, 0.136, ivory)


def shadehouse(l, r, y, h, d, c):
    sweep(l, r, [(y, h + 0.03), (y + d, h - 0.47), (y + d, h - 0.424), (y, h + 0.1)], c)
    box(l, r, y + d - 0.027, y + d, h - 0.72, h - 0.46, c)
    for x in [l + 0.09, r - 0.09]:
        tube((x, y, h - 1), (x, y + d, h - 0.51), 0.025, steel)


def store(b, l, r, n, skin, frame, header=None, text="", y=-0.76, door=0, plinth=0.18):
    t = b.ground
    box(l, r, y - 0.38, y - 0.21, -0.38, t, ink)
    for x in (l + 0.119, r - 0.119):
        bar(x, y - 0.064, 0, 0.24, 0.65, t, skin)
    box(l, r, y - 0.31, y, -0.14, plinth, skin)
    top = t - (0.54 if header is not None else 0.13)
    pitch = (r - l - 0.48) / n
    for j in range(n):
        x = l + 0.24 + j * pitch
        pane(
            x,
            x + pitch,
            y - 0.11,
            0.05 if j == door else plinth,
            top,
            1,
            rnd.choice([night, glass(0x37444F), glass(0x514A41)]),
            frame,
            0.81,
        )
        if j == door:
            tube((x + 0.13, y, 1.01), (x + 0.13, y, 1.63), 0.021, steel)
            for a in [1.01, 1.63]:
                tube((x + 0.13, y - 0.14, a), (x + 0.13, y, a), 0.018, steel)
    if header is not None:
        sign(l, r, y + 0.12, top, t - top, header, text, ivory if (header & 255) < 128 else ink)
    else:
        lip(l, r, y - 0.26, t - 0.13, 0.31, 0.13, skin)


def window(l, r, z, h, y, c, material, n=3, sill=0.83, height=1.68, frame=ivory, transom=0):
    # Mass only beside and above the void. Recess and bottom drip are solid.
    a = l + min(0.28, (r - l) * 0.118)
    b = r - (a - l)
    top = min(z + h - 0.122, z + sill + height)
    for x, X in [(l, a), (b, r)]:
        box(x, X, y - 0.41, y, z, z + h, c)
    box(a, b, y - 0.41, y, z, z + sill, c)
    box(a, b, y - 0.41, y, top, z + h, c)
    pane(a, b, y - 0.15, z + sill, top, n, material, frame, transom)
    lip(a - 0.045, b + 0.045, y - 0.19, z + sill - 0.075, 0.28, 0.073, shade(c, 0.88))


def opening(l, r, z, h, depth, code, c, frame=ivory, d=0):
    # Architectural symbols are individually set out by storey and bay in elevations.
    if code in "wWnmv":
        window(
            l,
            r,
            z,
            h,
            d,
            c,
            {"w": blue, "W": night, "n": glass(0x354862), "m": glass(0x868D99), "v": glass(0x444556)}[code],
            1 if code == "n" else 2 if code == "v" else max(2, round((r - l) / 1.08)),
            0.88 if code != "W" else 1.19,
            1.71 if code != "W" else 1.07,
            frame,
            0.79 if code == "m" else 0,
        )
        return
    if code == "#":
        box(l, r, d - 0.55, d, z, z + h, c)
        return
    step = depth
    y = d - step
    box(l, r, y - 0.19, d + 0.013, z, z + 0.199, c)
    lip(l, r, d - 0.08, z + 0.015, 0.126, 0.165, shade(c, 0.95))
    box(l, r, y - 0.105, d, z + h - 0.19, z + h, c)
    for x in [l + 0.041, r - 0.041]:
        bar(x, y + 0.01, z, 0.081, 0.39, h, c)
    n = max(2, round((r - l) / 1.12))
    if code in "BcGZ":
        # Enclosed balcony, with individually sliding windows and a gasket channel.
        box(l, r, d - 0.14, d, z, z + 0.91, c if code != "G" else glass(0x9FAABA))
        pane(
            l + 0.028,
            r - 0.028,
            d - 0.058,
            z + 0.91,
            z + h - 0.13,
            n,
            glass(0x68849D if code != "Z" else 0x3F4755),
            frame,
            0.76 if code == "c" else 0,
        )
        lip(l, r, d - 0.07, z + 0.91, 0.18, 0.038, steel)
        if code == "B":
            rail(l, r, d + 0.057, z + 0.2, "horiz", steel, 0.79)
        return
    window(
        l,
        r,
        z + 0.201,
        h - 0.201,
        y,
        shade(c, 0.86),
        rnd.choice([blue, night, glass(0x817870)]),
        n,
        0.081,
        2.44,
        frame,
    )
    if code in "rtjuko":
        col = {"r": 0x81372C, "t": 0xB88858, "j": 0xC49948, "u": 0xBDB5A4, "k": 0x4E3432, "o": 0x643A2D}[code]
        for i in range(max(1, round((r - l) / 2.56))):
            width = (r - l) / max(1, round((r - l) / 2.56))
            a = l + width * i
            blind(
                a + 0.032,
                a + width - 0.032,
                d - 0.164,
                z + (0.24 if code in "kr" else 0.67 if code != "u" else 1.11),
                z + h - 0.201,
                shade(col, rnd.uniform(0.9, 1.04)),
            )
    typ = {
        "p": "post",
        "g": "glass",
        "s": "solid",
        "x": "cross",
        "a": "scroll",
        "h": "horiz",
        "r": "post",
        "t": "glass",
        "j": "solid",
        "u": "horiz",
        "k": "post",
        "o": "horiz",
        "i": "post",
    }[code]
    rail(
        l + 0.053,
        r - 0.053,
        d - 0.014,
        z + 0.2,
        typ,
        iron if code in "ai" else steel if code in "xgho" else c if code == "s" else frame,
        1.02,
    )
    if code in "psgi" and r - l > 2.28:
        bar(r - 0.68, y + 0.43, z + h - 0.24, 0.22, 0.22, 0.051, 0x706C62)
    if code in "ht" and r - l > 3.1:
        pot(l + 0.34, d - 0.39, z + 0.2, 0.195)


def elevation(b, rows, c, frame=ivory, offsets=None, cap=(0.29, 0.32), seams=()):
    assert len(rows) == len(b.levels) and all(len(row) == len(b.bays) for row in rows), b.code
    z = b.ground
    for i, (row, h) in enumerate(zip(rows, b.levels)):
        x = 0
        for j, (width, k) in enumerate(zip(b.bays, row)):
            d = offsets[j] if offsets else 0
            tone = shade(c, rnd.uniform(0.963, 1.018))
            opening(x, x + width, z, h, b.over, k, tone, frame, d)
            if j in seams:
                bar(x, d + 0.044, z, 0.13, 0.179, h, frame)
            x += width
        z += h
    cornice(-0.048, b.width + 0.048, -0.214, z - 0.036, *cap, c)


def course(l, r, y, z, t, w, h, c, stagger=True):
    # Hand-set ashlar with individual stone shades and rolled top arrises.
    for i in range(ceil((t - z) / h)):
        a = z + i * h
        x = l - w * 0.5 * (i % 2) if stagger else l
        while x < r:
            L = max(l, x) + 0.004
            R = min(x + w, r) - 0.004
            if R > L:
                d = rnd.uniform(-0.009, 0.009)
                col = shade(c, rnd.uniform(0.925, 1.05))
                box(L, R, y - 0.15, y + d, a + 0.005, min(a + h, t) - 0.006, col)
                lip(L, R, y + d - 0.009, a + 0.006, 0.012, 0.018, shade(col, 1.06), 3)
            x += w


def gable(x, y, z, w, h, c):
    for s in [-1, 1]:
        tube((x - w * 0.5 * s, y, z), (x, y, z + h), 0.061, c, 8)
        tube((x - w * 0.5 * s, y, z + 0.061), (x, y, z + h + 0.066), 0.029, ivory, 10)
    lip(x - w * 0.53, x + w * 0.53, y - 0.16, z - 0.084, 0.24, 0.094, c)
    quad(
        (x, y - 0.026, z + h),
        (x + w * 0.5, y - 0.026, z),
        (x - w * 0.5, y - 0.026, z),
        (x - w * 0.5, y - 0.026, z),
        c,
    )


def leaf(l, r, y, z, t, c, frame, slats=True):
    n = 2
    for j in range(n):
        x = l + (r - l) * j / 2
        X = x + (r - l) / 2
        box(x, X, y - 0.06, y, z, t, shade(c, 0.7))
        for m in (x + 0.035, X - 0.035):
            bar(m, y + 0.017, z, 0.068, 0.067, t - z, frame)
            for a in [z + 0.26, t - 0.29]:
                tube((m, y + 0.056, a), (m, y + 0.056, a + 0.127), 0.016, iron, 12)
        for a in (z, (z + t) / 2, t - 0.057):
            lip(x, X, y, a, 0.055, 0.057, frame)
        if slats:
            for a, b in [(z + 0.068, (z + t) / 2), ((z + t) / 2 + 0.061, t - 0.067)]:
                for k in range(int((b - a) / 0.047)):
                    H = a + 0.047 * k
                    sweep(
                        x + 0.05,
                        X - 0.05,
                        [(y, H), (y + 0.044, H), (y + 0.012, H + 0.047), (y, H + 0.047)],
                        c,
                    )
        else:
            for a in (z + 0.083, (z + t) / 2 + 0.08):
                box(x + 0.068, X - 0.068, y, y + 0.02, a, a + (t - z) / 2 - 0.146, c)


def heritage(b):
    k = b.code
    w = b.width
    z = b.ground
    h = b.height
    wall = old(0xD9CFC0 if k != "K02" else 0xE8E6DB)
    edge = 0x29282D if k == "K02" else 0xE3DFD6
    trim = 0x342326 if k == "K02" else 0xCAC7BC
    wood = 0x35211C if k in ["MU", "K02"] else 0xD8DCDA
    col = 0x848C9F if k == "MU" else 0x8E5742 if k == "K02" else 0xE6E3DC
    if k == "K00":
        wall, edge = 0xFCFCF7, 0xF3F3EF
    if k == "K01":
        wall = old(0xDECFB4)
    if k == "MU":
        wall = old(0xC9C3BA)
        edge = 0xD2CCC2
    # The door and shutters have independent reveals, no front-facing wallpaper.
    box(0, w, -0.96, -0.53, -0.22, h, 0x302D2C)
    mid = w * 0.5 if k not in ["K02", "K01"] else w - 0.35 * w if k == "K01" else w * 0.48
    if k == "MU":
        lower = [
            (2.04, 1.25),
            (4.54, 1.26),
            (6.89, 0.95),
            (mid, 1.73),
            (w - 6.89, 0.95),
            (w - 4.54, 1.26),
            (w - 2.04, 1.25),
        ]
        upper = [
            (2.04, 1.41),
            (4.54, 1.42),
            (6.79, 1.05),
            (mid, 2.81),
            (w - 6.79, 1.05),
            (w - 4.54, 1.42),
            (w - 2.04, 1.41),
        ]
        door = 3
    elif k == "K02":
        lower = [(1.59, 1.21), (4.48, 1.27), (7.64, 1.52)]
        upper = [(1.47, 1.12), (mid, 3.27), (8.0, 1.15)]
        door = 2
    elif k == "K01":
        lower = [(1.35, 1.21), (3.25, 1.29), (5.11, 1.22), (7.99, 1.26)]
        upper = [(1.31, 1.11), (4.51, 3.97), (7.99, 1.37)]
        door = -1
        mid = 4.51
    else:
        lower = [(w * 0.19, 1.33), (w * 0.49, 1.49), (w * 0.8, 1.33)]
        upper = (
            [(1.41, 1.22), (4.15, 1.35), (7.05, 1.23), (10.03, 1.26)]
            if k == "K00"
            else [(w * 0.19, 1.39), (w * 0.49, 1.47), (w * 0.8, 1.39)]
        )
        door = 1
    for f, (openings, base, top) in enumerate([(lower, 0, z), (upper, z, h)]):
        x0 = 0
        for j, (x, span) in enumerate(openings):
            l = x - span * 0.5
            r = l + span
            gate = not f and j == door
            bay = f and x == mid and k in ["MU", "K01", "K02"]
            niche = f and k == "MU" and j in (2, 4)
            a = base + (0.06 if gate else 0.39 if f else 1.36 if k == "MU" else 1.05)
            t = top - (1.34 if k == "MU" else 0.78)
            for L, B, A, T in [(x0, l, base, top), (l, r, base, a), (l, r, t, top)]:
                box(L, B, -0.58, -0.021, A, T, wall)
                if k in ["MU", "K01", "S01"]:
                    course(L, B, -0.013, A, T, 1.22, 0.486, wall)
            x0 = r
            for X in (l - 0.064, r + 0.064):
                bar(X, -0.072, a - 0.12, 0.14, 0.42, t - a + 0.24, edge)
                for Z in (a - 0.08, t - 0.02):
                    bar(X, 0.044, Z, 0.228, 0.29, 0.13, trim)
            if gate:
                pane(l, r, -0.31, a, t, 2, glass(0x121826), wood, 0.83)
                if k in ["MU", "S01"]:
                    for u in range(3):
                        arch(
                            l - u * 0.073,
                            r + u * 0.073,
                            0.028 + 0.04 * u,
                            0.13,
                            t - 0.53,
                            0.138 - u * 0.023,
                            edge,
                        )
                    for i in range(11):
                        p = i * pi / 10
                        tube(
                            (x, -0.19, t - 0.55),
                            (x + span * 0.48 * cos(p), -0.19, t - 0.55 + span * 0.48 * sin(p)),
                            0.018,
                            iron,
                        )
                for i in range(3):
                    box(l - 0.14, r + 0.14, -0.57, 0.56 - i * 0.151, 0.01, i * 0.058 + 0.064, stone)
            elif niche:
                box(l, r, -0.31, -0.181, a, t, wall)
                arch(l, r, 0.018, a, t - 0.52, 0.105, edge)
                for i in range(7):
                    bar(l + 0.14 + i * 0.125, -0.124, a, 0.058, 0.11, t - a - 0.32, trim)
            elif bay:
                d = b.over
                for i in range(4):
                    p = l + 0.17 + i * (span - 0.34) / 3
                    tube((p, 0.018, a - 0.78), (p, d - 0.048, a - 0.06), 0.091, trim, 12)
                    line(arc(p, d - 0.08, a - 0.2, 0.067, 0.131), 0.028, trim)
                cornice(l - 0.11, r + 0.11, -0.39, a - 0.23, d + 0.48, 0.241, edge)
                pane(l, r, d, a, t, 3, glass(0x6D7986), wood, 0.69)
                if k == "K02":
                    leaf(l + 0.055, r - 0.055, d + 0.025, a + 0.06, t - 0.09, col, wood)
                for p in [l, r]:
                    bar(p, d / 2, a, 0.11, d, t - a, wood)
                cornice(l - 0.094, r + 0.094, -0.1, t, d + 0.25, 0.31, wood)
                if k == "MU":
                    for p in [l, l + span / 3, r - span / 3, r]:
                        bar(p, d + 0.075, a, 0.099, 0.16, t - a, wood)
                    rail(l, r, d + 0.11, a, "scroll", iron, 0.98)
            else:
                if k == "K00":
                    pane(l, r, -0.213, a, t, 2, glass(0x263139), ivory, 0.74)
                    lip(l - 0.146, r + 0.146, -0.075, t + 0.17, 0.22, 0.143, ivory)
                else:
                    leaf(l, r, -0.137, a, t, col, shade(col, 0.83), k != "MU")
                if f and k in ["MU", "S01"]:
                    box(l - 0.13, r + 0.13, -0.11, 0.64, a - 0.11, a, edge)
                    rail(l - 0.101, r + 0.101, 0.621, a, "scroll", iron, 0.88)
                    gable(x, 0.148, t + 0.23, span + 0.49, 0.21, edge)
                    for X in (l + 0.1, r - 0.1):
                        tube((X, 0, a - 0.54), (X, 0.56, a - 0.08), 0.077, edge, 10)
                elif k != "K00":
                    cornice(l - 0.19, r + 0.19, -0.05, t, 0.26, 0.241, edge)
                lip(l - 0.14, r + 0.14, -0.09, a - 0.088, 0.31, 0.083, edge)
            if not f and j != door and k in ["MU", "K01"]:
                bar(x, 0.014, 0.18, 0.71, 0.074, 0.35, ink)
                for i in range(7):
                    bar(x - 0.28 + 0.093 * i, 0.055, 0.18, 0.02, 0.051, 0.35, iron)
        box(x0, w, -0.56, -0.022, base, top, wall)
        if k in ["MU", "K01", "S01"]:
            course(x0, w, -0.015, base, top, 1.22, 0.486, wall)
    for a in [z - 0.32, z - 0.03, h - 0.32]:
        cornice(-0.057, w + 0.057, -0.105, a, 0.31, 0.216, edge)
    if k == "MU":
        for i in range(31):
            x = 0.26 + i * (w - 0.52) / 30
            line(arc(x, 0.077, h - 0.53, 0.068, 0.065, n=12), 0.017, trim, 6)
        for X in [5.74, w - 5.74, 0.22, w - 0.22]:
            bar(X, 0.01, z, 0.32, 0.24, h - z, edge)
            cornice(X - 0.26, X + 0.26, 0, h - 0.8, 0.23, 0.25, edge)
        drain(5.48, 0.154, 0.02, h, 0x989388)
        sign(mid - 1.03, mid + 1.03, 0.267, z - 0.49, 0.264, 0xC1BDB5, "MUZE", ink)
    if k == "K02":
        for X in (0.14, w - 0.14):
            bar(X, 0.042, 0, 0.29, 0.224, h, 0x332926)
        for a in (0.77, 4.84, 8.9):
            box(0.02, w - 0.02, -0.022, 0.122, a, a + 0.215, 0x2B2526)
        for X in (1.59, 4.48, 7.64):
            cornice(X - 0.97, X + 0.97, -0.041, 3.92, 0.24, 0.188, 0x282528)
    if k in ["K01", "K02", "K00"]:
        if k != "K01":
            rail(0.12, w - 1.87, 1.08, 0.033, "post", iron, 1.04)
        for i in range(3):
            pot(0.73 + i * (w - 0.93) / 3, 1.49, 0.014, 0.264)
    if k == "S01":
        box(w * 0.22, w * 0.71, 1.31, 3.5, 0, 1, 0x818489)
        pane(w * 0.22, w * 0.71, 3.5, 1, 2.23, 3, blue, steel)
        box(w * 0.22 - 0.17, w * 0.71 + 0.17, 1.11, 3.7, 2.23, 2.38, steel)
        for i in range(44):
            X = i * w / 44
            for s in [-1, 1]:
                tube((X, 3.95, 0.05), (X + 0.31 * s, 3.95, 1.18), 0.018, ivory, 8)
