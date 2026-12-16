from math import cos, pi, sin

from atolye import (
    ac,
    along,
    arc,
    arch,
    bar,
    box,
    cornice,
    drain,
    full,
    glass,
    ink,
    iron,
    ivory,
    line,
    lip,
    night,
    old,
    pane,
    quad,
    rnd,
    shade,
    sign,
    snow,
    steel,
    stone,
    tube,
)
from sanat import cafe, course, elevation, shadehouse, store, window
from sokak import canvas, flag, staging


def north(b):
    k = b.code
    w = b.width
    z = b.ground
    H = b.height
    if k == "N01":
        # Temporary silo is closer to the camera than the apartment behind it.
        box(0, w, -0.77, -0.02, -0.7, z, 0xA7A6AB)
        for i in range(10):
            lip(0, w, -0.032, 2.12 * i, 0.021, 0.032, 0x797776)
        elevation(
            b,
            ["mvGBn", "mvBBn", "nwGGv", "nwGGn", "nvGGn", "nvGBn", "nvGGn", "nwGGv", "nmGGn"],
            0xDEDCD6,
            ivory,
            [-1.05, -0.36, 0.03, 0, -0.53],
            (0.68, 0.53),
        )
        for i in range(2, len(b.levels)):
            m = z + sum(b.levels[:i])
            box(3.6, w - 1.5, 0.04, 0.64, m + 0.22, m + 0.65, ivory)
            lip(3.6, w - 1.5, 0.22, m + 0.63, 0.49, 0.074, snow)
        X = 11.68
        Y = 17.23
        matte = old(0xC1B2A0)
        tube((X, Y, 3.65), (X, Y, 10.84), 1.03, matte, 72, cap=True)
        tube((X, Y, 1.69), (X, Y, 3.65), 0.19, matte, 64, 1.03)
        for m in [3.61, 3.72, 5.58, 7.32, 9.13, 10.75]:
            tube((X, Y, m), (X, Y, m + 0.049), 1.059, 0x8E7665, 64)
        for a, d in full(4):
            x = X + 0.89 * a
            y = Y + 0.89 * d
            tube((x, y, 0.11), (x, y, 3.71), 0.073, steel, 18)
            tube((x, y, 0.23), (X + 0.89 * d, Y - 0.89 * a, 3.21), 0.036, steel)
            bar(x, y, 0.018, 0.37, 0.37, 0.14, old(0x776D64))
        for a in [-0.211, 0.211]:
            tube((X + a, Y + 1.1, 0.46), (X + a, Y + 1.1, 11.52), 0.019, 0x77432B)
        for i in range(36):
            tube((X - 0.22, Y + 1.1, 0.58 + i * 0.299), (X + 0.22, Y + 1.1, 0.58 + i * 0.299), 0.016, steel, 8)
        for z0 in [4.39, 5.74, 7.03, 8.41, 9.88, 11.15]:
            tube((X, Y, z0), (X, Y, z0 + 0.58), 1.04, shade(matte, 0.9), 56)
        tube((X + 0.82, Y + 0.73, 0.64), (X + 0.82, Y + 0.73, 11.41), 0.039, old(0x885635), 14)
        for i in range(3):
            bar(6.91 + 1.46 * i, 13.84, 0.03, 1.451, 0.19, 1.53, old(0xB29873))
        # Hopper access, control cabinet and oxide stains.
        box(X - 1.82, X - 0.91, Y + 0.16, Y + 0.89, 0.09, 1.92, 0xC5BFAB)
        for j in range(10):
            lip(X - 1.73, X - 1.03, Y + 0.89, 0.39 + 0.088 * j, 0.041, 0.043, 0x67645D)
        sign(X - 1.77, X - 0.96, Y + 0.924, 1.49, 0.208, 0xE0A93C, "YAPI", 0x423A27)
        for j in range(181):
            t = rnd.uniform(0, pi)
            a = rnd.choice([5.58, 7.32, 9.13, 10.75])
            u = X + 1.034 * cos(t)
            v = Y + 1.034 * sin(t)
            tube((u, v, a - rnd.uniform(0.07, 0.69)), (u, v, a), rnd.uniform(0.004, 0.018), old(0x94694B), 6)
        for i in range(62):
            x = rnd.uniform(6.5, 10.8)
            y = rnd.uniform(15.69, 18.56)
            tube(
                (x, y, 0),
                (x + 0.06, y, rnd.uniform(0.035, 0.192)),
                rnd.uniform(0.07, 0.21),
                rnd.choice([0x80694C, 0xAFA48E, stone]),
                6,
                0.041,
                True,
            )
        # Scaffolding behind the cylindrical vessel
        for off in [0, 0.17]:
            bar(9.48 + off, 14, 0.05, 0.08, 0.08, 15.4, 0x9E4524)
        for i in range(18):
            tube((9.48, 14, i * 0.8), (9.65, 14, (i + 1) * 0.8), 0.021, 0x943F20)
    elif k == "N02":
        # Exposed lift joints. Keep the small fastener sockets paired across
        # the joint and the tone nearly continuous across adjacent shutters.
        concrete = old(0x7A7D80)
        box(0, w, -0.34, -0.067, -0.88, H, shade(concrete, 0.79))
        for i in range(8):
            level = H * i / 8
            lift = H / 8
            x = 0
            for span in b.bays:
                face = rnd.uniform(-0.014, 0)
                tone = shade(concrete, rnd.uniform(0.967, 1.018))
                box(x, x + span - 0.009, -0.075, face, level, level + lift - 0.024, tone)
                for bottom, top, light in [
                    (0, 0.197, 1.13),
                    (0.197, 0.26, 1.06),
                    (lift - 0.162, lift - 0.025, 1.08),
                ]:
                    box(
                        x,
                        x + span - 0.009,
                        face - 0.013,
                        face + 0.017,
                        level + bottom,
                        level + top,
                        shade(tone, light),
                    )
                for dx in (0.42, span - 0.42):
                    for dz in (0.58, lift - 0.54):
                        u, v = x + dx, level + dz
                        tube(
                            (u, face - 0.005, v), (u, face + 0.009, v), 0.074, shade(tone, 0.86), 14, 0.063, True
                        )
                        tube((u, face + 0.008, v), (u, face + 0.012, v), 0.024, shade(tone, 0.54), 12, cap=True)
                x += span
        bar(w - 0.14, 0.03, 0, 0.27, 0.18, H, 0x424650)
        box(0, w, -0.27, 0.044, H, H + 0.18, 0x393F45)
        box(0, 1.04, -0.68, 0.04, H - 0.12, H + 0.56, 0x3B4249)
        # The narrow sale board and pipe lying across the site fence.
        sign(5.1, 8.7, 0.16, 3.57, 3.69, 0x394458)
        sign(5.32, 8.47, 0.23, 3.8, 2.87, 0xD3D5D4, "YAPI", 0x354362)
        for j in range(6):
            bar(7.61, 0.269, 4.09 + 0.389 * j, 1.1, 0.052, 0.179, 0x405775)
        tube((-0.71, 1.48, 1.16), (7.64, 0.33, 5.36), 0.235, 0xA1A2A1, 16, cap=True)
        # corrugated site stores beside the blind wall
        for j in range(2):
            L = w * 0.52 + 5.62 * j
            box(L, L + 5.59, 6.1, 8.36, 0.14, 2.55, 0xB6B7B5)
            for i in range(41):
                bar(L + 0.12 + i * 0.134, 8.37, 0.18, 0.063, 0.06, 2.31, 0xC7C7C3)
            bar(L + 3.32, 8.48, 0.65, 1.27, 0.19, 1.14, 0xD9D5CB)
            lip(L - 0.03, L + 5.64, 8.26, 2.53, 0.18, 0.09, 0x686765)
    elif k == "N03":
        store(b, 0, w, 6, 0x484647, iron, 0x3F698A, "SATIS", -0.43)
        for i, height in enumerate(b.levels):
            for j, l in enumerate([0.29, 5.42]):
                r = w - 0.3 if j else 4.74
                pane(
                    l,
                    r,
                    0.016,
                    z + 0.74,
                    z + height - 0.23,
                    4,
                    glass(0x55718E if i > 2 else 0x83949B),
                    iron,
                    0,
                )
                box(l, r, -0.24, 0.046, z, z + 0.74, glass(0x9AA5A8))
                box(l - 0.03, r + 0.03, -0.33, 0.32, z + height - 0.33, z + height, 0x252731)
            z += height
        for X in [0.146, 5.08, w - 0.143]:
            bar(X, 0.12, 0, 0.37, 0.49, H + 0.32, 0x262833)
        cornice(0, w, -0.05, H, 0.32, 0.43, 0x34343A)
    elif k == "N04":
        elevation(b, ["Gmm", "ccm", "GGv", "hhv", "cGw", "ccw", "ggv"], 0xD9DDDC, ivory, [0.24, 0, -0.36])
        store(b, 0, w, 6, ivory, steel, ink, "", -0.69)
        for j in [1, 4, 5]:
            ac(w - 0.82, 0.01, z + 0.2 + 3.09 * j)
        cafe(0.15, w - 0.2, 1.94, 9.38, 2.73, iron, 0x40393A, "glass")
    elif k == "N05":
        elevation(
            b,
            ["ZpG", "iZi", "GiG", "iwi", "GGp", "Zii", "mmm"],
            0xD2D6D6,
            iron,
            [0, 0.18, -0.21],
            (0.46, 0.4),
        )
        store(b, 0, w, 6, 0x454147, iron, ink, "", -0.63)
        cafe(0, w - 0.3, 1.54, 9.16, 2.71, iron, 0x2F3030, "open")
    elif k == "N06":
        # A deep jamb and a single narrow sash stay visible at grazing angles.
        for i, dz in enumerate(b.levels):
            x = 0
            for j, span in enumerate(b.bays):
                recess(x, x + span, z, dz, [1.22, 0.92, 1.06, 0.88, 1.03][j], i, j)
                x += span
            z += dz
        store(b, 0, w, 7, ivory, 0xB3AFA6, 0xD5D1C9, "", -0.24, 1, 0.72)
        for x in [0.09, 3.32, 5.69, 8.75, w - 0.16]:
            bar(x, -0.045, 0.01, 0.36, 0.19, b.ground, 0xEBE9E5)
        for x in [w - 2.37, w - 1.58]:
            bar(x, 0.08, 0.19, 0.79, 0.29, 1.58, 0xC7C8C5)
            for n in range(12):
                bar(x, 0.229, 1.36 + 0.024 * n, 0.53, 0.015, 0.009, steel)
        for Z in [b.ground, b.ground + 6.22]:
            lip(0, w, -0.03, Z, 0.071, 0.23, 0xD1CECA)
        drain(0.11, 0.073, 0.08, H, 0xC3BEBA)
        lip(0, w, -0.17, H, 0.29, 0.12, ivory)
    elif k == "N07":
        store(b, 0, w, 25, 0xB19B84, 0x6A503F, 0x684737, "", -0.27, 3)
        for i, dz in enumerate(b.levels):
            x = 0
            for j, span in enumerate(b.bays):
                if j < 4:
                    recess(x, x + span, z, dz, [0.98, 0.97, 1.13, 0.87][j], i, j + 4)
                else:
                    wall = 0xD8C8A8 if j < 9 else 0xB9AEA0
                    if j in (4, 8):
                        box(x, x + span, -0.29, 0.06, z, z + dz, wall)
                        box(x, x + span, 0.06, 0.13, z + 0.16, z + 1.28, 0x527B71 if j == 4 else 0x978171)
                        lip(x, x + span, 0.03, z + 1.28, 0.19, 0.09, ivory)
                    else:
                        window(x, x + span, z, dz, 0, wall, glass(0x766E62), 2, 0.86, 1.62, 0xC3B8A8)
                    if j in (5, 7, 10, 12) and (i + j) % 3:
                        ac(x + 0.58, 0.01, z + 0.22)
                x += span
            lip(0, sum(b.bays[:4]), -0.012, z, 0.06, 0.13, 0xDAD7D2)
            lip(sum(b.bays[:4]), w, -0.04, z, 0.18, 0.114, 0xCFBDA9)
            z += dz
        lip(0, w, -0.17, H, 0.38, 0.18, ivory)
        for j in (4, 9, 12):
            drain(sum(b.bays[:j]), 0.06, 0.08, H, 0x938373)


def recess(l, r, z, h, width, floor, bay):
    center = (l + r) / 2 + (0.085 if bay % 3 == 1 else -0.05)
    a, b = center - width * 0.5, center + width * 0.5
    base, top = z + 0.84, z + 2.43
    c = shade(0xEFEDEB, rnd.uniform(0.986, 1.0))
    box(l, a, -0.46, 0, z, z + h, c)
    box(b, r, -0.46, 0, z, z + h, c)
    box(a, b, -0.46, 0, z, base, c)
    box(a, b, -0.46, 0, top, z + h, c)
    tint = [0x857D72, 0x68645F, 0x4D4947, 0x968D82][(floor + bay * 3) % 4]
    pane(a, b, -0.32, base, top, 1, tint, 0xB7B1A9, 0)
    lip(a - 0.032, b + 0.032, -0.372, base - 0.051, 0.411, 0.052, 0xDEDBD5)


def arcade(b, pale, reveal):
    # Four voussoir arches in front of the recessed ground-floor glazing.
    x = 0
    for j, span in enumerate(b.bays):
        mid = x + span / 2
        radius = span / 2 - 0.354
        spring = b.ground - radius - 0.494
        pane(x + 0.13, x + span - 0.13, -1.19, 0.21, b.ground - 0.34, 3, glass(0x382F29), 0x574239, 0.76)
        for u in [x, x + span] if not j else [x + span]:
            box(u - 0.25, u + 0.25, -1.34, 0.08, 0.03, b.ground, reveal)
            for bottom, top, width in [
                (0.02, 0.37, 0.347),
                (0.37, 0.51, 0.289),
                (0.51, spring - 0.17, 0.221),
                (spring - 0.17, spring - 0.03, 0.284),
                (spring - 0.03, spring + 0.108, 0.351),
            ]:
                tube((u, 0.246, bottom), (u, 0.246, top), width, pale, 20, cap=True)
        for i in range(17):
            a, aa = pi * (i + 0.011) / 17, pi * (i + 0.989) / 17
            key = i == 8
            outer = radius + (0.379 if key else 0.269)
            col = shade(pale, 1.082 if key else rnd.uniform(0.95, 1.035))

            def wedge(angle, r, y=0.409, mid=mid, spring=spring):
                return (mid + r * cos(angle), y, spring + r * sin(angle))

            pts = [wedge(a, radius), wedge(aa, radius), wedge(aa, outer), wedge(a, outer)]
            quad(*pts, old(col))
            quad(pts[1], pts[0], wedge(a, radius, -1.01), wedge(aa, radius, -1.01), old(reveal))
            A, B = pts[2], pts[3]
            quad(B, A, (A[0], 0.39, b.ground), (B[0], 0.39, b.ground), old(pale))
        x += span
    cornice(-0.12, b.width + 0.12, -0.213, b.ground - 0.15, 1.14, 0.306, reveal)


def crane():
    # Lattice jib and two stays visible above the receding brown block.
    mast = 0x927658
    x, y = 35.5, -21.2
    top = 20.02
    for u in (x - 0.63, x + 0.63):
        tube((u, y, 11.61), (u, y, top), 0.124, mast, 8)
        tube((u, y, top), (x, y, top + 2.78), 0.089, mast, 8)
    for j in range(9):
        z = top - j * 0.91
        a = 0.63 if j % 2 else -0.63
        tube((x - a, y, z), (x + a, y, z - 0.91), 0.073, mast, 6)
    for z in (top, top - 0.517):
        tube((x - 11.71, y, z), (x + 31.14, y, z), 0.087, mast, 8)
    for j in range(42):
        u = x - 11.7 + j * 1.019
        tube((u, y, top), (u + 1.019, y, top - 0.517), 0.054, mast, 6)
    for d in [-10, 11, 27]:
        tube((x, y, top + 2.78), (x + d, y, top), 0.039, iron, 8)
    bar(x - 10.21, y, top - 1.27, 2.97, 0.64, 0.747, 0x6B635B)
    bar(x + 1.63, y + 0.23, top - 1.52, 1.652, 0.93, 1.18, mast)
    box(7.4, 29.3, -19.1, -17.61, 0, 17.81, old(0x967C6B))
    box(29.3, 36.31, -19.2, -18.11, 0, 16.31, old(0xA28D7A))
    for j in range(6):
        lip(29.3, 36.31, -18.36, 1.39 + 2.62 * j, 0.94, 0.214, 0xBAA590)
        pane(29.71, 35.8, -18.01, 1.66 + 2.62 * j, 3.55 + 2.62 * j, 4, night, 0x93867A, 0, False)


def quay(b):
    k = b.code
    w = b.width
    z = b.ground
    h = b.height
    if k == "P01":
        elevation(b, ["BBv", "Gcv", "mmv", "ccv", "GGn", "mmv", "Gcn"], 0xDBD8D0, ivory, [0, 0.03, -0.28])
        bar(w - 1.19, 0.196, z, 1.16, 0.34, h - z, 0xAC4736)
        store(b, 0, w, 5, 0x585963, iron, ivory, "", -0.61)
        cafe(0.09, w - 0.12, 1.8, 6.81, 3.13, iron, 0xD6D6D3, "glass", "round")
    elif k == "P02":
        elevation(
            b,
            ["ZcGm", "phhG", "ghhG", "phhg", "hhpc", "GphB", "pBpc"],
            0x939599,
            steel,
            [0.13, 0.18, 0.18, 0],
            (0.27, 0.41),
        )
        store(b, 0, w, 8, 0x544E44, iron, 0x424448, "", -0.49)
        for q, col in [(5.07, 0x963733), (8.79, 0x303D4B)]:
            sign(0.44, w * 0.75, 0.38, q, 0.77, col, "IS HANI")
        for j in range(7):
            z0 = b.ground + j * 3.3
            lip(0, w, 0.26, z0, 0.14, 0.32, 0x7D8486)
            for x in (0.24, 3.35, 7.37, 10.55, w - 0.25):
                bar(x, 0.25, z0 + 0.27, 0.132, 0.19, 3.069, 0x949DA0)
        for q in [1, 3, 5]:
            ac(w - 1.97, 0.054, 5.34 + q * 3.3)
        cafe(0, w - 0.04, 1.66, 6.84, 3.18, iron, 0xC2C0B7, "glass", "round")
    elif k == "P03":
        store(b, 0, w, 6, 0x2B2729, iron, 0x482A2A, "", -0.45)
        for j, t in enumerate(b.levels):
            pane(0.87, w - 0.82, -0.25, z + 0.86, z + t - 0.21, 8, glass(0x242633), iron, 0)
            box(0.44, w - 0.4, -0.36, 0.38, z, z + 0.87, 0x361D20 if j != 2 else 0x743831)
            lip(0.44, w - 0.4, 0.25, z, 0.21, 0.12, iron)
            box(0.36, w - 0.36, -0.52, 0.061, z + t - 0.38, z + t, 0x16191E)
            for i in range(3):
                bar(1.96 + i * 3.13, 0.39, z + 0.061, 3.09, 0.061, 0.644, shade(0x673737, 0.84 + i * 0.08))
            z += t
        for x in [0.43, w - 0.4]:
            bar(x, -0.09, 0, 0.87, 1.26, h + 0.44, 0x24232A)
        shadehouse(0.36, w - 0.41, 0.41, 5.25, 1.61, 0x872E29)
        cafe(0.08, w * 0.8, 1.68, 6.88, 3.11, iron, 0xD2D1CB, "glass", "round")
    elif k == "P04":
        store(b, 0, w, 5, 0x4F535E, iron, 0x27242A, "OFIS", -0.19, 2)
        for i in range(7):
            for l, r in [(0, 1.56), (w - 1.34, w)]:
                course(l, r, 0.06, z, z + 3.36, 0.68, 0.92, 0xBAC3C8, False)
            pane(1.56, w - 1.34, -0.34, z, z + 3.36, 3, glass(0x173653), iron, 0)
            for q in [0, 0.32, 0.56]:
                bar(w * 0.517, -0.232, z + q, 3.71, 0.15, 0.095, 0x625446)
            z += 3.36
        cornice(0, w, -0.11, h, 0.32, 0.35, ivory)
        for X in [1.0, w - 0.7]:
            bar(X, 0.1, b.ground, 0.083, 0.11, h - b.ground, 0x2F303A)
        for X in [0.6, w - 0.74]:
            tube((X, 1.35, 0), (X, 1.35, 5.22), 0.041, steel)
            flag(X, 1.37, 3.53, 0.74, 1.27)
    elif k == "P05":
        # Splayed double-height lobby and six projecting limestone spandrels.
        for l, r in [(0, 1.59), (w - 1.52, w)]:
            course(l, r, 0.05, 0.01, h, 1.29, 1.146, 0xE5DFD5, False)
            box(l, r, -1.5, -0.061, -0.37, h, ivory)
        pane(1.59, w - 1.52, -1.23, 0.18, 3.34, 9, glass(0x39454B), iron, 0.78)
        for X in [6.37, 8.42]:
            bar(X, -1.073, 0.08, 0.096, 0.17, 2.62, iron)
            bar(X + 0.13, -0.981, 0.76, 0.039, 0.042, 0.74, steel)
        for X in [1.26, w - 1.31]:
            bar(X, 0.11, 2.19, 0.38, 0.14, 0.56, 0x766454)
            tube((X, 0.12, 3.61), (X, 0.46, 3.51), 0.061, iron)
            tube((X, 0.39, 3.55), (X, 0.54, 3.29), 0.13, iron, 16, 0.088, True)
        bar(w - 2.26, -1.09, 1.72, 0.63, 0.061, 0.77, 0xE1D4B8)
        for i in range(10):
            x = 1.59 + i * (w - 3.11) / 9
            tube((x, -1.23, 3.34), (x, 0.18, z), 0.064, iron, 8)
            if i < 9:
                X = x + (w - 3.11) / 9
                quad((X, -1.26, 3.31), (x, -1.26, 3.31), (x, 0.17, z), (X, 0.17, z), 0x313038)
        sign(4.4, 10.73, -0.96, 2.82, 0.47, 0x383235, "TICARET")
        # Dark, sloping entrance reveal with a narrow lintel shadow.
        lip(1.54, w - 1.37, -1.24, 3.28, 0.36, 0.147, 0x28262A)
        for x in [1.73, 4.28, 6.42, 8.45, 10.97, 13.67]:
            bar(x, -0.965, 0.119, 0.121, 0.17, 3.24, 0x23232A)
            bar(x, -0.878, 1.11, 0.116, 0.036, 0.31, 0xAE8F52)
        for i, H in enumerate(b.levels):
            pane(1.49, w - 1.38, -0.14, z + 0.91, z + H, 10, glass(0x303847 if i else 0x45505A), iron, 0.63)
            box(1.2, w - 1.18, -0.26, 0.86, z - 0.27, z + 0.91, 0xE1DED7)
            lip(1.21, w - 1.19, 0.8, z - 0.271, 0.071, 0.052, 0xBEBBB0)
            for x in [1.54, w - 1.55]:
                box(x - 0.03, x + 0.03, -0.09, 0.86, z - 0.278, z + 0.91, 0xD6D2CA)
            z += H
        cornice(0, w, -0.19, h, 0.53, 0.34, ivory)
        # A simple clock face occupies the round recess on the upper fascia.
        cx = w * 0.5
        center = h - 1.31
        box(1.49, w - 1.49, -0.081, 0.43, h - 2.36, h, 0xDFE1E1)
        tube((cx, 0.41, center), (cx, 0.49, center), 0.858, 0x8B939C, 48, cap=True)
        line(arc(cx, 0.52, center, 0.95, 0.95), 0.063, steel)
        for cs, sn in full(12):
            tube(
                (cx + 0.65 * cs, 0.53, center + 0.65 * sn),
                (cx + 0.8 * cs, 0.53, center + 0.8 * sn),
                0.027,
                ivory,
                6,
            )
        for dx, dz in [(0.29, 0.27), (-0.61, 0.22)]:
            tube((cx, 0.54, center), (cx + dx, 0.54, center + dz), 0.055, iron, 8)
        for i in range(3):
            x = 1.69 + i * 0.67
            tube((x, 0.61, 0), (x, 0.61, 4.94), 0.033, steel)
            if not i:
                flag(x, 0.66, 3.06, 0.57, 1.63)
            else:
                box(x, x + 0.39, 0.61, 0.63, 3.16, 4.79, 0xD8D8CD)
    elif k == "P06":
        store(b, 0, w, 6, 0x55362B, iron, 0x492A21, "", -0.66, 3)
        for i, t in enumerate(b.levels):
            for j, (l, r) in enumerate([(0.21, 3.85), (5.17, w - 0.22)]):
                pane(l, r, -0.42, z + 0.37, z + t - 0.16, 3, glass(0x38404A), iron, 0.76)
                box(l + 0.21, r - 0.32, -0.74, 0.79, z, z + 0.81, old(0xC1BDB4))
                box(l, r, -0.66, 0.24, z + t - 0.18, z + t, old(0x726B64))
                lip(l + 0.18, r - 0.28, 0.66, z + 0.81, 0.16, 0.077, ivory)
                ac(r - 0.18 if not j else l + 0.19, 0.29, z + 1.01, 1 if j else -1)
                bar((l + r) / 2, 0.43, z + 0.81, r - l - 0.22, 0.062, 0.076, steel)
            z += t
        for x in [0.11, 4.53, w - 0.11]:
            bar(x, -0.24, b.ground, 0.24 if x != 4.53 else 1.33, 0.77, h - b.ground + 0.24, old(0x746C66))
        drain(4.48, 0.22, b.ground, h, 0x4C4443)
        cornice(0, w, -0.23, h, 0.51, 0.56, 0x827A71)
        canvas(b)
        for x in [0.32, 4.51, w - 0.19]:
            bar(x, 0.09, 0.04, 0.25, 0.33, 5.73, 0x6A4739)
        for rad in [0.34, 0.39]:
            line(arc(4.52, 0.33, 4.86, rad, rad), 0.021, 0xB2A484)
        bar(w * 0.5, 0.34, 5.49, w, 0.21, 0.21, 0x5B392D)
    elif k == "P07":
        canvas(b)
        box(0, w, -0.58, -0.121, 0, h, old(0x90775C))
        box(0.09, w, -4.58, -4.24, h - 1.0, h + 8.8, old(0xD3B9A8))
        zz = 0.0
        while zz < h - 0.4:
            dz = rnd.uniform(0.18, 0.41)
            x = 0
            while x < w:
                X = min(w, x + rnd.uniform(0.28, 0.83))
                col = rnd.choice([0xB49370, 0x988473, 0xB99D7A, 0xC5AB91, 0x92755B, 0xB0907A, 0xAA9374])
                box(x + 0.009, X - 0.01, -0.15, rnd.uniform(-0.047, 0.064), zz, zz + dz - 0.011, old(col))
                x = X
            zz += dz
        for i in range(14):
            bar(i * w / 14 + 0.44, -0.06, h - 0.66, w / 14, 0.38, rnd.uniform(0.59, 1.16), old(0x8F5742))
        for x in [2.11, 7.26]:
            bar(x, 0.124, h - 0.96, 0.46, 0.17, 0.58, 0x362E2B)
        for i in range(15):
            sign(
                i * w / 15,
                (i + 1) * w / 15,
                0.53,
                0,
                2.37,
                rnd.choice([0x605746, 0x66533A, 0x9A8B69, 0x4E5B5A, 0x94917E]),
            )
        staging(w, 0.27, 0.02, h + 1.54, 5, True, w * 0.53)
        for j in range(86):
            bar(w * 0.612 + j * w * 0.00445, 0.32, 2.42, 0.029, 0.016, h - 1.88, iron)
    elif k == "P08":
        store(b, 0, w, 8, 0x726D61, iron, 0x67332A, "", -0.41)
        for i, H in enumerate(b.levels):
            pane(0.2, 2.67, 0.11, z, z + H, 2, glass(0x495963), steel, 0.57)
            box(0.11, 2.69, 0.113, 0.18, z + 0.06, z + 0.41, 0x353742)
            if i in (0, 1, 3, 5):
                ac(3.51, 0.15, z + 0.49)
            for j in range(6):
                a = 3.76 + 1.42 * j
                if (i + j) % 4 == 1:
                    box(a, a + 1.33, -0.438, -0.361, z + 0.86, z + H - 0.24, 0x847A6F)
            if i in (1, 4):
                sign(
                    5.31,
                    9.31,
                    0.215,
                    z,
                    0.712,
                    0x37607A if i == 1 else 0xD5D3CD,
                    "OFIS",
                    ivory if i == 1 else iron,
                )
            pane(2.7, w - 0.21, -0.61, z + 0.76, z + H, 11, glass(0x474B4E if i != 4 else 0x72838B), steel, 0.8)
            box(2.68, w, -0.91, 0.077, z, z + 0.77, old(0xA29789))
            lip(2.68, w, -0.11, z + 0.76, 0.33, 0.143, 0xBCB7AD)
            z += H
        box(-0.17, 0.23, -16.67, 0.172, 0, h + 0.31, old(0xBAB1A6))
        for j in range(18):
            bar(-0.17, -8.1, j * 1.42, 0.024, 16.12, 0.028, old(0x938579))
        bar(2.36, 0.13, 4.1, 0.39, 0.33, h - 4.12, steel)
        cornice(0, w, -0.51, h, 0.88, 0.51, 0xB7AEA2)
        shadehouse(1.39, w - 0.19, 0.11, 3.56, 2.84, 0x743A2D)
        cafe(2.09, w - 0.51, 1.08, 6.19, 2.86, 0x4E3029, 0x5B4036, "glass", "pitched")
        for k in range(6):
            bar(2.51 + k * 2.41, 6.21, 0.12, 0.096, 0.153, 2.92, 0x542D27)
        box(w - 1.22, w, -1.15, 0.162, 0, h + 0.91, old(0xB6A595))
        for i, H in enumerate(b.levels):
            pane(w - 1.16, w - 0.16, 0.188, 5.2 + i * H, 6.53 + i * H, 2, night, 0x978675, 0, False)
    elif k == "P09":
        # Two narrow street-facing lights and two smaller lights on the return.
        pale, reveal, yellow = 0xF1D5A4, 0xC69F71, 0xC78D4D
        arcade(b, pale, reveal)
        for a in (0.41, 3.81, 7.64, w - 0.25):
            for j in range(19):
                bar(a, 0.21, b.ground + 0.424 * j, 0.561, 0.231, 0.411, old(0xF1D8AF))
        for i, t in enumerate(b.levels):
            a = 0
            for j, span in enumerate(b.bays):
                x = a + span / 2
                y = 0.18 if j == 1 else (0 if j == 0 else -0.24 - (j - 2) * 0.52)
                half = 0.811 if j < 2 else 0.547
                for l, r in ((a, x - half), (x + half, a + span)):
                    box(l, r, y - 0.72, y, z, z + t, old(pale if j < 2 else reveal))
                box(x - half, x + half, y - 0.73, y, z, z + 0.74, reveal)
                box(x - half, x + half, y - 0.73, y, z + 3.15, z + t, pale)
                pane(x - half, x + half, y - 0.23, z + 0.74, z + 3.15, 2, night, 0x695342, 0.72)
                if i == 1:
                    arch(x - half, x + half, y + 0.044, z + 0.71, z + 3.15 - half, 0.142, 0xEED9B9)
                else:
                    for v in (-half, half):
                        bar(x + v, y + 0.022, z + 0.69, 0.117, 0.149, 2.49, 0xEBD7B4)
                lip(x - half - 0.125, x + half + 0.125, y - 0.09, z + 0.63, 0.31, 0.13, reveal)
                cornice(a, a + span, y - 0.21, z - 0.085, 0.38, 0.215, 0xD9CEBE)
                if i == 1:
                    cornice(a - 0.035, a + span + 0.047, y - 0.2, h - 0.07, 0.65, 0.43, yellow)
                a += span
            z += t
        # Rounded attic pediment and the two thin poles against the sky.
        x = 5.73
        for i in range(41):
            u = (i - 20) / 20
            bar(x + u * 1.82, 0.074, h + 0.17, 0.094, 0.32, 0.21 + 1.27 * (1 - u * u) ** 0.5, old(yellow))
        line(arc(x, 0.29, h + 0.38, 1.84, 1.3, 0, pi, 44), 0.085, 0xAC8C64, 10)
        tube((x, 0.24, h + 0.87), (x, 0.38, h + 0.87), 0.329, 0x594A39, 32, cap=True)
        for X in (1.9, 6.4):
            tube((X, -0.41, h), (X, -0.41, h + 2.8), 0.044, iron)
        flag(1.9, -0.4, h + 2.01, 0.711, 0.716)
        # At this angle the eastern return shows a pitched tile edge.
        with along(w, -0.68, w + 3.86, -3.06) as length:
            box(0, length, -0.51, 0.042, 0.12, h, old(0xD7B484))
            for x in [1.09, 3.21]:
                for floor in (4.87, 9.04):
                    pane(x - 0.551, x + 0.551, 0.129, floor, floor + 2.33, 2, night, 0xE2C39D, 0.77)
                    lip(x - 0.636, x + 0.636, 0.041, floor - 0.109, 0.215, 0.126, pale)
                arch(x - 0.84, x + 0.84, 0.16, 0.09, 2.69, 0.287, pale)
            cornice(0, length, -0.417, h, 0.816, 0.441, yellow)
        for j in range(76):
            u = w * j / 76
            tube((u, 0.039, h + 0.39), (u, -1.56, h + 1.07), 0.105, 0x995B39, 8)
        crane()
        box(-0.03, w, -1.49, -0.61, h - 0.16, h + 0.31, 0x9A7B5C)


def terminal(b):
    w = b.width
    # Lower tiled eaves have a shallow hip. The lit upper strip sits well
    # behind them. Only planes showing from the promenade are included.
    box(-5, w + 6, -18.1, 6.61, -1.72, 0.03, old(0x827F77))
    box(0.32, w - 0.33, -5.22, -2.12, 0.02, 4.21, 0x37333A)
    for x in [0, w - 3.04]:
        course(x, x + 3.04, 0.04, 0.01, 4.39, 0.89, 0.374, 0x87584A)
        for j in range(5):
            bar(x + 0.15 + 0.68 * j, 0.103, 0.17, 0.046, 0.18, 4.05, 0x59352A)
    for x in [3.05, w - 3.4]:
        box(x, x + 0.33, -1.18, 0.143, 0, 4.59, 0xC3BFAA)
    for j in range(7):
        x = 3.44 + (w - 6.87) * j / 7
        pane(x, x + (w - 6.87) / 7, -1.74, 0.05, 3.29, 2, glass(0x343B3C), steel, 0.84)
    sign(3.07, w - 3.17, -1.49, 3.37, 0.73, 0x393840, "VAPUR    ISKELESI", ivory)
    tube((3.31, 0.27, 0.01), (3.31, 0.27, 3.11), 0.041, steel)
    for height in (0.48, 2.88):
        bar(3.31, 0.194, height, 0.079, 0.201, 0.06, iron)
    flag(3.31, 0.29, 0.42, 1.91, 2.52)
    pane(3.19, w - 3.12, -1.66, 4.79, 6.31, 15, glass(0x30424A), 0x3B2E27, 0)
    for j, (l, r, y, z, t) in enumerate(
        [(-2.03, w + 2.03, 2.08, b.ground, 1.06), (1.38, w - 1.38, -0.4, 6.37, 0.74)]
    ):
        box(l, r, y - 8.14, y - 0.08, z - 0.224, z, 0x5F4C46)
        lip(l, r, y - 0.23, z - 0.08, 0.33, 0.18, ivory)
        mid = (l + r) / 2
        for a, X in [(l, mid), (mid, r)]:
            x1 = mid + (a - mid) * 0.41
            x2 = mid + (X - mid) * 0.41
            corners = [(a, y, z), (X, y, z), (x2, y - 4.33, z + t), (x1, y - 4.33, z + t)]
            quad(*corners, 0x913C2D)
            quad(*reversed(corners), 0x784135)
        for i in range(96):
            a = (r - l) * (i + 0.5) / 96 + l
            tube(
                (a, y - 0.11, z + 0.043),
                (mid + (a - mid) * 0.41, y - 4.33, z + t + 0.029),
                0.064,
                shade(0x9F4831, rnd.uniform(0.77, 1.15)),
                10,
            )
        bar(mid, y - 4.33, z + t - 0.011, (r - l) * 0.41, 0.15, 0.12, 0x6F342B)
    for x in [-0.28, w + 0.29]:
        bar(x, 0.38, 0.023, 0.34, 0.67, 4.61, 0xB3AFA6)
        bar(x + 0.07, -1.18, 0.026, 0.21, 0.33, 4.71, 0x6F5140)
    for x in [5.23, 7.12, 8.97, 10.91, 12.64]:
        tube((x, 0.51, 0.02), (x, 0.51, 1.37), 0.096, steel, 14)
        bar(x, 0.51, 1.34, 0.34, 0.45, 0.155, 0x46444A)


def walkway():
    # Perspective at shot 5, in camera coordinates facing the pier.
    box(-9.62, 14.31, -64, -9, -1.13, 0.039, old(0xA99D89))
    for j in range(40):
        y = -11.88 - 0.67 * j
        for i in range(30):
            x = -1.18 + 0.157 * i
            a = y + 0.24 * sin(5.83 * x)
            b = y + 0.24 * sin(5.83 * (x + 0.157))
            quad(
                (x, a, 0.061),
                (x, a - 0.67, 0.061),
                (x + 0.157, b - 0.67, 0.061),
                (x + 0.157, b, 0.061),
                0xBFBAB1 if j % 2 else 0x434244,
            )
    red = old(0x864533)
    for j in range(9):
        y = -15.62 - 1.46 * j
        for x in [-6.41, -2.71]:
            bar(x, y, 0.06, 0.31, 0.46, 2.913, red)
            bar(x, y, 0.04, 0.52, 0.65, 0.097, iron)
            tube((x, y, 2.07), (x + (0.73 if x < -5 else -0.73), y, 2.86), 0.041, iron, 10)
        bar(-4.56, y, 2.73, 4.01, 0.47, 0.32, red)
    for j in [-1, 1]:
        for k in range(4):
            x = (-8.74 if j < 0 else 8.16) + j * k * 0.36
            y = -25.04 - 1.64 * k
            tube((x, y, 0.041), (x, y, 11.14), 0.072, steel, 16, 0.044)
            flag(x, y + 0.08, 9.52, 1.74, 1.49)
    for i in range(7):
        y = -15.7 - i * 1.26
        for x in [-2.35, -1.32]:
            line(arc(x, y, 0.421, 0.381, 0.381), 0.028, iron)
            for j in range(11):
                a = pi * 2 * j / 11
                tube((x, y, 0.421), (x + 0.35 * cos(a), y, 0.421 + 0.35 * sin(a)), 0.0044, steel, 5)
            tube((x, y, 0.421), (-1.87, y, 1.09), 0.027, 0x702623)
        tube((-1.89, y, 1.11), (-1.45, y, 1.064), 0.029, 0x8E2D25)
