"""Individual measured elevations for the north-south walk."""

from itertools import pairwise
from math import ceil, cos, pi, sin

from atolye import (
    ac,
    bar,
    blind,
    blue,
    box,
    cable,
    cornice,
    drain,
    glass,
    ink,
    iron,
    ivory,
    letters,
    line,
    lip,
    old,
    pane,
    pot,
    quad,
    rail,
    rnd,
    shade,
    sign,
    snow,
    steel,
    tube,
)
from sanat import bench, cafe, course, elevation, shadehouse, store, window


def street(b):
    k = b.code
    w = b.width
    h = b.height
    z = b.ground
    if k == "K03":
        # Asymmetric band windows and a separate grille in the stairwell.
        for i, H in enumerate(b.levels):
            window(
                0,
                6.69,
                z,
                H,
                0,
                0xDEDDD7,
                glass(0x78848C if i == 0 else 0x3F505B),
                3 if i == 0 else 4,
                0.52 if not i else 1.22,
                1.71 if not i else 0.96,
            )
            window(6.69, w, z, H, -0.018, 0xE2E0DD, blue, 3, 0.56, 1.94, ivory, 0.53)
            rail(6.97, w - 0.25, 0.08, z + 0.58, "cross", steel, 0.73)
            if i in [1, 3, 4]:
                blind(0.26, 6.45, 0.015, z + 1.22, z + 2.17, 0xCCCAC1)
            if i in [1, 2, 4, 6]:
                ac(1.36 if i == 1 else 6.05, 0.03, z + 0.76)
            lip(0.11, 6.69, -0.023, z + H - 0.188, 0.109, 0.127, 0xDCDBD6)
            z += H
        cornice(0, w, -0.11, h - 0.15, 0.24, 0.29, ivory)
        store(b, 0, 6.8, 5, ivory, ink, 0x977131, "", -0.31)
        store(b, 6.8, w, 3, ivory, iron, ivory, "EV", -0.38, 1)
        blind(2.16, 6.43, -0.025, 0.09, 2.56, 0xECAF13, 0.067)
        sign(2.03, 6.76, 0.196, 2.39, 0.39, 0xC28D23, "", ink)
        sign(2.05, 6.84, 0.08, 2.82, 0.97, 0xDFAD46, "SARI", ink)
        box(6.52, 7.31, 0.03, 1.15, 0, 2.13, 0xAE2428)
        box(7.35, 8.12, 0.1, 1.17, 0, 2.18, ink)
        for i in range(5):
            bar(7.73, 1.18, i * 0.431, 0.79, 0.042, 0.046, steel)
        drain(0.124, 0.09, 0.1, 13.9, ivory)
        cable(0.3, 0.24, 10.71, 6.42, 0.2, 10.32, 0.39, iron)
        cable(6.37, 0.25, 10.41, 6.55, 0.25, 7.05, 0.095, 0xC4BFB3)
    elif k == "K04":
        elevation(
            b, ["hhg", "ggg", "gBg", "hpg", "ggg", "ggh", "hgg"], 0xE6E1D6, ivory, [-0.51, 0, 0], (0.48, 0.41)
        )
        store(b, 0, w, 7, ivory, iron, ink, "", -0.83)
        cafe(-1.44, w - 0.3, 1.9, 10.12, 2.78, iron, 0x202736, "glass", "pitched")
        # Projecting hanging steel truss and canvas awning.
        for X in [-1.44, 1.33, 4.75, w - 0.32]:
            for i in range(3):
                tube((X, 2 + i * 2.66, 2.78), (X, 4.66 + i * 2.66, 3.4), 0.026, iron)
        sign(-1.44, w - 0.3, 10.28, 2.55, 0.34, 0x222933, "KIYI", 0xE4DCA8)
        for x in [0.43, 1.76, 3.55]:
            bar(x, 10.76, 0.078, 0.08, 0.08, 0.73, iron)
            bar(x, 10.76, 0.81, 0.97, 0.72, 0.058, 0xB88753)
            bench(x, 11.51, 0.01, 0.84, iron)
    elif k in ("K04Y", "K06Y", "K11Y", "S03Y"):
        # Returns have their own opening order, pipe positions and ground uses.
        rows = {
            "K04Y": ["nw#vn", "nw#vn", "nvvwn", "nw#vn", "nw#vn", "nvvwn", "nw#vn"],
            "K06Y": ["#nnvv", "#vnwv", "vnnvv", "vn#vv", "vvnvv", "vvnvv", "#nnvv"],
            "K11Y": ["phnv#", "phnvn", "pg#vn", "phnvn", "phnvn", "ghnvn", "pg#vn"],
            "S03Y": ["v#nnw", "vwnnw", "v#nnw", "vwnnw", "vwnnw", "vwnnw", "vn#vw"],
        }[k]
        wc = {"K04Y": 0xD4CBBF, "K06Y": old(0xAA9881), "K11Y": old(0xC6BDAC), "S03Y": 0xD4CFC4}[k]
        elevation(b, rows, wc, ivory, [-0.45, -0.45, 0, 0, 0] if k == "K11Y" else None)
        store(b, 0, w, 11, wc, iron, 0x373632 if k != "S03Y" else 0xCD9432, "", -0.46, 5, 0.91)
        p = {"K04Y": 2.66, "K06Y": w - 3.3, "K11Y": w - 5.2, "S03Y": w - 6.54}[k]
        for j in [1, 3, 4]:
            ac(p, 0.034, b.ground + j * 3.06 + 0.38)
        drain(p - 0.67, 0.09, 0.04, h, wc)
        for j in [0, 1]:
            cable(0.5, 0.083, 6.57 + j * 0.09, w - 0.45, 0.097, 6.23 + j * 0.19, 0.75, iron)
        if k == "K11Y":
            for j in range(5):
                sign(w - 1.02 - 1.5 * j, w - 0.25 - 1.5 * j, 0.082, 1.17, 0.89, 0x57525B)
    elif k == "K06":
        elevation(
            b,
            ["pkkk", "tttt", "GGgg", "uuuu", "kkko", "GGcg", "mmmG"],
            0xB6ACA1,
            0xE8E8DF,
            [-0.28, 0, 0, 0],
            (0.3, 0.44),
        )
        store(b, 0, w, 8, 0x3D3A3E, ink, 0x373639, "", -0.61, 6, 1.55)
        for j in range(7):
            bar(w * 0.46, -0.585, 0.1 + j * 0.201, w * 0.87, 0.065, 0.019, steel)
        sign(3.45, w - 0.77, 0.011, 3.12, 0.54, 0x37383D, "ATLAS")
        for X in [1.45, 7.32]:
            bar(X, -0.015, 0.11, 0.043, 0.062, 2.9, steel)
        for j in [1, 3, 5]:
            ac(0.49, 0.092, 4.5 + 3.11 * j)
        drain(w - 0.23, 0.089, 0.06, h, 0x8F8479)
    elif k == "K07":
        elevation(
            b,
            ["vswp", "vn#s", "vs#g", "pg#s", "vswg", "vs#s", "wp#B"],
            0xDDDCD5,
            ivory,
            [-0.44, 0.11, -0.51, 0],
            (0.44, 0.36),
            [2],
        )
        store(b, 0, w, 6, 0x615142, iron, 0x352B25, "KAHVE", -0.36, 3)
        for j in [0, 2, 3, 5]:
            ac(1.27, -0.39, 4.31 + 3.06 * j)
        cafe(1.18, w + 0.56, 2.9, 10.59, 2.68, iron, 0x343439, "screen")
        for i in range(3):
            bench(3.23 + i * 2, 11.16, 0.022, 1.73, 0x966B48)
        pot(0.77, 1.55, 0.05, 0.42)
    elif k == "K08":
        elevation(
            b, ["wpp", "vcc", "vBB", "wgg", "vjj", "vcc", "mww"], 0xD3D1C9, ivory, [-0.15, 0, 0], (0.34, 0.33)
        )
        store(b, 0, w, 7, ivory, iron, 0x403B35, "", -0.49)
        for j in [0, 1, 2, 4, 5]:
            ac(0.72, 0.02, 4.12 + j * 3.09)
        drain(0.11, 0.11, 0.03, h, 0xD5D3C9)
        cafe(0.57, w - 0.1, 3.11, 10.51, 2.82, iron, 0x393331, "glass")
    elif k == "K09a":
        elevation(b, ["vaa", "vaa", "wih", "vaa", "wgg", "vii", "waa"], 0xC7C1B4, ivory, [-0.23, 0, -0.24])
        store(b, 0, w, 6, 0xD2B597, iron, 0x432E32, "", -0.74)
        ac(0.88, 0.02, 9.54)
        shadehouse(0.21, w - 0.27, 0, 3.2, 1.94, 0x76422F)
    elif k == "K09b":
        elevation(
            b, ["gpp", "ujj", "ggp", "jjp", "gGp", "ghp", "mgg"], 0xE1DECE, ivory, [0, 0.5, 0], (0.38, 0.29)
        )
        store(b, 0, w, 6, ivory, iron, 0x674236, "", -0.64)
        ac(1.25, 0.07, 9.98)
        cafe(0.31, w - 0.21, 1.24, 8.9, 2.76, iron, 0x503539)
    elif k == "K10":
        elevation(
            b,
            ["koGZ", "koup", "orup", "rrou", "rohh", "trcc", "uuhh"],
            0xD9D2C9,
            ivory,
            [0, 0.21, -0.1, 0],
            (0.27, 0.27),
        )
        store(b, 0, w, 7, 0xB3B1A8, steel, 0x5A5B5D, "", -0.54, 6)
        for j in [1, 2, 5]:
            ac(7.47, 0.034, z + 3.1 * j + 0.39)
        cafe(0, w - 0.26, 1.76, 10.48, 2.72, iron, 0x9D9B92, "blue", "pitched", 0x47536F)
    elif k == "K11":
        elevation(b, ["wmm", "Zkk", "Gpp", "Zpk", "Gpk", "wGG", "ccc"], 0xD3CFC4, ivory, None, (0.37, 0.27))
        store(b, 0, w, 7, 0xA49B8B, steel, None, "", -0.38, 4, 1.2)
        sign(0, w, 0.121, 2.38, 1.21, 0xEFEFEE, "DENIZ     TASIMA", 0x1D4796)
        for j in (0, 1):
            blind(0.31 + j * 4.24, 3.88 + j * 4.24, 0.01, 0.1, 2.36, 0x928D83)
            for a in range(18):
                x = 0.46 + j * 4.24 + (a % 6) * 0.54
                sign(
                    x,
                    x + 0.46,
                    0.075,
                    0.28 + (a // 6) * 0.64,
                    0.52,
                    rnd.choice([0x423E3A, 0x873830, 0xB4AD96, 0x2F3847]),
                )
        ac(w - 0.58, 0.045, 4.43)
        drain(w - 0.086, 0.09, 0.05, h, 0xCAC8BD)
    elif k == "K12":
        elevation(
            b,
            ["ssv", "sps", "sgs", "Bhs", "sgs", "cBs", "Gcc"],
            old(0xACAE9D),
            ivory,
            [0.42, 0, -0.23],
            (0.41, 0.27),
        )
        store(b, 0, w, 6, 0xB4B2A5, steel, 0x575757, "", -0.45, 1)
        for j in [1, 3, 4]:
            ac(0.77, 0.47, z + 3.04 * j + 0.28)
    elif k == "K13":
        elevation(
            b,
            ["vwmm", "mccm", "wwvv", "cuuc", "rrrr", "ruur", "nnnn"],
            0xD5D0C9,
            ivory,
            [0, 0.17, 0.17, 0],
            (0.29, 0.27),
        )
        store(b, 0, w, 10, 0x868075, iron, 0x262931, "", -0.36)
        for j in [1, 2, 4, 6]:
            ac(1.92, 0.07, z + j * 3.1 + 0.38)
        cafe(0.41, w, 2.66, 10.69, 2.83, iron, 0x262832, "open")
    elif k == "K14":
        elevation(
            b,
            ["wZZn", "hhgv", "phhw", "ZppZ", "ggpp", "hcpG", "ggpp"],
            0xD3D3C9,
            ivory,
            [-0.3, 0, 0.21, 0],
            (0.45, 0.39),
            [1],
        )
        store(b, 0, w, 7, ivory, iron, 0xE4DFD5, "", -0.68, 5)
        cafe(0.55, w - 0.46, 2.44, 10.87, 2.53, ivory, 0xDDD9CE, "open")
        for j in range(7):
            x = 0.55 + j * (w - 1.01) / 7
            lip(x, x + (w - 1.01) / 7, 10.76, 1.03, 0.21, 0.13, ivory)
            bar(x, 10.86, 1.04, 0.058, 0.081, 1.42, steel)
            bar(x + (w - 1.01) / 14, 10.83, 0.1, (w - 1.01) / 7, 0.076, 0.47, 0xB5B8B6)
        sign(w - 3.14, w - 0.069, 0.31, 7.98, 0.573, 0x242734, "DENIZ")
        sign(w - 3.12, w - 0.065, 0.31, 8.73, 0.89, 0x242734, "ADA")
    elif k == "K15a":
        elevation(
            b, ["wvn", "jsj", "BBB", "psp", "csu", "hhh", "Zcs"], 0xE1DBCE, ivory, [0, 0, -0.36], (0.26, 0.28)
        )
        store(b, 0, w, 5, 0x5C554A, iron, 0x272734, "KAHVE", -0.61, 2)
        sign(0.01, 5.8, 0.21, 2.45, 0.76, 0x20232C, "KAHVE", 0xE7E4D9)
        ac(5.91, -0.38, 7.18)
        cafe(1.49, w + 0.06, 2.42, 12.23, 2.76, iron, 0x444349, "black", "pitched", 0x282A32)
        for j in range(5):
            y = 2.67 + j * 1.88
            bar(1.47, y, 0.09, 0.103, 0.143, 2.69, steel)
            bar(1.52, y + 0.34, 0.11, 0.061, 1.6, 0.57, 0x363437)
        sign(0.11, 2.4, 0.26, 3.47, 0.84, 0x272735, "IS HANI")
        drain(w - 0.07, 0.05, 0.03, h, 0xB3B2AC)
    elif k == "K15b":
        elevation(
            b,
            ["#mm", "ppp", "phu", "rrr", "rop", "prr", "Gpp"],
            0xDFCFC4,
            ivory,
            [-0.55, 0.11, 0.11],
            (0.33, 0.25),
        )
        store(b, 0, w, 4, 0xBFB8AF, steel, None, "", -0.59, 3)
        for j in [1, 3, 4]:
            ac(1.14, 0.06, 3.91 + 3.07 * j)
        cafe(0.14, w - 0.12, 1.28, 9.97, 2.71, iron, 0x363336, "screen")
    elif k == "K15c":
        elevation(
            b, ["ppw", "Gpp", "pvG", "chp", "wpp", "pph", "mmm"], 0xE1DFD8, ivory, [0, -0.16, 0], (0.22, 0.33)
        )
        store(b, 0, w, 6, ivory, iron, 0x484647, "", -0.7)
        cafe(0.24, w - 0.14, 1.68, 10.13, 2.88, iron, 0x2A2B2E)
        for i in (0, 3):
            ac(1.26, 0.13, 4.12 + 3.07 * i)
    elif k == "K16a":
        elevation(b, ["viv", "iii", "vgi", "tgi", "iiZ", "ihh", "ggg"], 0xD1CDC2, iron, [0, 0.38, 0])
        store(b, 0, w, 5, 0xB7B3AB, iron, ink, "", -0.3)
        cafe(0.17, w - 0.1, 2.12, 10.17, 2.9, iron, 0x28282C)
    elif k == "K16b":
        elevation(b, ["cc", "wt", "jj", "tw", "pj", "tt", "mm"], 0xDED6C7, ivory, [0.15, 0])
        store(b, 0, w, 5, 0xA78351, iron, 0xAF6031, "", -0.31)
        shadehouse(0.21, w - 0.16, 0.2, 3.28, 1.53, 0x87613C)
    elif k == "K16c":
        elevation(b, ["vvv", "Gpi", "gpi", "viG", "psp", "giG", "pgp"], 0xB7B0A1, ivory, [-0.12, 0, 0.31])
        store(b, 0, w, 6, 0x403D3C, iron, 0x24232A, "", -0.7)
    else:
        south(b)


def flag(x, y, z, w, h):
    # Mesh cloth, analytic crescent and five point star.
    def p(a, b, offset=0):
        return (
            x + a * w,
            y + offset + 0.044 * w * sin(4 * a + b) * sin(pi * a),
            z + b * h + 0.039 * h * sin(2 * pi * a + 0.32 * b),
        )

    for j in range(20):
        for i in range(36):
            a = i / 36
            b = j / 20
            q = [p(a, b), p(a, b + 0.05), p(a + 1 / 36, b + 0.05), p(a + 1 / 36, b)]
            quad(*q, shade(0xBE1424, 1 + 0.19 * sin(a * 19 + b * 3)))
            quad(*reversed(q), 0xAE1320)

    def icon(a, b):
        return p(0.384 + a * h / w, 0.5 + b, 0.034)

    for i in range(56):
        a = 1.04 + (2 * pi - 2.08) * i / 56
        A = 1.04 + (2 * pi - 2.08) * (i + 1) / 56
        b = 0.56 + (2 * pi - 1.12) * i / 56
        B = 0.56 + (2 * pi - 1.12) * (i + 1) / 56
        q = [
            icon(0.24 * cos(a), 0.24 * sin(a)),
            icon(0.24 * cos(A), 0.24 * sin(A)),
            icon(0.074 + 0.20 * cos(B), 0.20 * sin(B)),
            icon(0.074 + 0.20 * cos(b), 0.20 * sin(b)),
        ]
        quad(*q, snow)
        quad(*reversed(q), snow)
    pts = [
        icon(
            0.31 + (0.116 if i % 2 == 0 else 0.051) * cos(i * pi / 5),
            (0.116 if i % 2 == 0 else 0.051) * sin(i * pi / 5),
        )
        for i in range(10)
    ]
    for j in range(10):
        quad(pts[j], pts[j - 1], icon(0.31, 0), icon(0.31, 0), snow)


def staging(w, y, z, h, n, braced=True, left=0):
    for i in range(n + 1):
        x = left + (w - left) * i / n
        tube((x, y, z), (x, y, h), 0.031, steel, 12)
        for j in range(ceil((h - z) / 1.91)):
            a = z + j * 1.91
            tube((x, y, a), (x, y, a + 0.117), 0.047, iron, 12)
            if i < n:
                X = left + (w - left) * (i + 1) / n
                tube((x, y, a), (X, y, a), 0.027, steel)
                if braced:
                    tube((x, y, a), (X, y, min(h, a + 1.9)), 0.019, iron)
                    tube((X, y, a), (x, y, min(h, a + 1.9)), 0.02, steel)


def canvas(b):
    """Outward-facing edge, ridge and end profile measured separately in each view."""
    k = b.code
    golden = k == "S03"
    # The Pasaport canopy straddles P06/P07. Its two meshes share a seam,
    # without a partition or a second end cap at the lot line.
    start, r, back, front, h, rise, count = {
        "S03": (2.11, b.width + 1.89, 1.31, 4.97, 3.07, 0.84, 5),
        "S07": (0.06, b.width - 1.05, 1.19, 9.19, 2.42, 0.83, 4),
        "P06": (0.24, b.width, 1.31, 5.91, 3.97, 1.22, 5),
        "P07": (0, 1.03, 1.31, 5.91, 3.97, 1.22, 1),
    }[k]
    color = 0xFFBE18 if golden else 0xFFE7BB if k == "S07" else 0xFFDEAD
    trim = 0x413E3B if k.startswith("P") else 0x2D2B2B
    bay = (r - start) / count

    def profile(x, offset=0):
        points = []
        for j in range(33):
            t = j / 32
            if golden:
                y = back + (front - back) * t
                z = h + rise * (1 - t) - 0.048 * sin(pi * t)
            else:
                y = (front + back) * 0.5 - (front - back) * 0.5 * cos(t * pi)
                z = h + rise * sin(t * pi)
            points.append((x, y, z + offset))
        return points

    for j in range(count):
        a = start + bay * j
        for u in range(8):
            t = u / 8
            left = profile(a + t * bay, -0.049 * sin(t * pi))
            right = profile(a + (t + 0.125) * bay, -0.049 * sin((t + 0.125) * pi))
            for m in range(32):
                cloth = shade(color, 1 - 0.018 * (j % 2) - 0.009 * (m % 3))
                quad(left[m], right[m], right[m + 1], left[m + 1], cloth)
                quad(left[m], left[m + 1], right[m + 1], right[m], shade(cloth, 0.92))
        for depth in (back, front):
            lip(a, a + bay, depth - 0.049, h - 0.147, 0.115, 0.116, trim)
        # Open seating, low skirt, metal uprights and clear upper openings.
        bar(a + bay / 2, front, 0.115, bay - 0.032, 0.033, 0.703, 0x2B2725 if golden else 0x3C3637)
        lip(a, a + bay, front - 0.041, 0.803, 0.099, 0.053, steel)
        if golden:
            sign(
                a, a + bay, front + 0.099, h - 0.37, 0.397, color, "KAHVE" if j in (0, 2, 4) else "", 0x322316
            )
            letters(
                ["FIRIN", "TAT", "KAHVE", "SICAK", "TAZE"][j],
                a + bay / 2,
                front + 0.042,
                0.242,
                bay * 0.88,
                0.396,
                0xEDB33E,
            )
        elif k == "S07":
            letters(
                "CAFE" if j % 2 else "KAHVE", a + bay / 2, front + 0.04, 0.268, bay * 0.82, 0.38, 0xE0D8CC
            )
        else:
            for m in range(3):
                bar(
                    a + (m + 0.5) * bay / 3,
                    front + 0.019,
                    0.24,
                    bay * 0.254,
                    0.018,
                    0.41,
                    [0x83543A, 0xCAB28F, 0x867969][(j + m) % 3],
                )
        for y in [front - 0.96, back + 1.11] if k == "S07" else [(front + back) * 0.5]:
            bar(a + bay / 2, y, 0.11, 0.089, 0.092, 0.72, trim)
            bar(a + bay / 2, y, 0.826, 1.14, 0.72, 0.041, 0xBCA48C)
            bench(a + bay / 2, y - 0.72, 0.08, 1.16, trim)
    for j in range(count + 1):
        if k == "P07" and j == 0:
            continue
        x = start + j * bay
        line(profile(x, 0.023), 0.028, steel if not golden else 0xBE7C21)
        line(profile(x, -0.064), 0.037, trim)
        for y in [back, front]:
            bar(x, y, 0.01, 0.075, 0.073, h - 0.038 + (rise if golden and y == back else 0), trim)
        if (j == 0 and k != "P07") or (j == count and k != "P06"):
            path = profile(x)
            bottom = (x, back, h)
            if not golden:
                path = path[1:]
            for a, b0 in pairwise(path):
                quad(a, b0, bottom, bottom, shade(color, 0.94))
                quad(b0, a, bottom, bottom, shade(color, 0.94))
            for t in range(5):
                y = back + t * (front - back) / 5
                bar(x, y, 0.09, 0.066, 0.071, h - 0.11, trim)
                if k == "S07":
                    center = y + (front - back) / 10
                    bar(x, center, 0.11, 0.044, (front - back) / 5, 0.79, 0x453736)
                    # Clear sash above a dark printed skirt, with a folded blind at the head.
                    bar(x, center, h - 0.36, 0.064, (front - back) / 5, 0.28, 0x856F56)
                    bar(x, center, 1.18, 0.053, (front - back) / 5, 0.059, steel)
                    if t in (1, 3):
                        for m in range(4):
                            bar(
                                x + 0.027,
                                y + 0.23 + m * 0.38,
                                0.25,
                                0.021,
                                0.27,
                                0.47,
                                [0x96694B, 0xC6A36D, 0x867055, 0xD5B887][m],
                            )
                if golden:
                    bar(x, y + (front - back) / 10, h - 0.27, 0.049, (front - back) / 5, 0.28, color)
            for Z in [0.1, 0.82, h - 0.11]:
                bar(x, (back + front) / 2, Z, 0.089, front - back, 0.093, trim)
    if k.startswith("P"):
        for j in range(count):
            x = start + bay * j
            tube((x, back, h), (x, back, h + 1.71), 0.039, ivory)
            tube((x, back, h + 1.71), (x, front - 0.79, h + 0.86), 0.031, ivory)
    box(start, r, back, front, 0.004, 0.103, 0x524E49)


def south(b):
    k = b.code
    w = b.width
    h = b.height
    z = b.ground
    if k == "S02":
        box(0, w, -0.22, -0.029, -0.45, z, 0x212737)
        for j in range(12):
            x = w * j / 12
            X = w * (j + 1) / 12
            box(x + 0.006, X - 0.006, -0.13, 0.015, -0.12, z, shade(0x252C39, rnd.uniform(0.92, 1.06)))
            for s in (x + 0.032, X - 0.049):
                for a in (0.13, z - 0.15):
                    tube((s, 0, a), (s, 0.039, a), 0.021, steel, 10, cap=True)
        for j in range(55):
            x = w * j / 55
            box(
                x,
                x + w / 55,
                -0.17,
                0.014 + 0.032 * sin(j * 0.56),
                z,
                h,
                shade(0x192528, rnd.uniform(0.79, 1.1)),
            )
        staging(w, -0.08, h - 0.29, h + 1.4, 9, False)
        for a in [0.16, 0.78, 1.23]:
            tube((0, 0, h + a), (w, 0, h + a), 0.03, steel)
        sign(w * 0.386, w * 0.931, 0.231, 6.08, 4.28, 0x10151E)
        box(w * 0.398, w * 0.919, 0.229, 0.246, 6.18, 10.24, glass(0x334159))
        bar(w * 0.482, 0.428, 6.47, 0.059, 0.062, 3.33, steel)
        flag(w * 0.485, 0.62, 6.78, w * 0.323, 2.84)
        for i in [0, 1]:
            bar(0.23 + i * 0.87, 0.053, 0, 0.043, 0.104, 2.49, iron)
    elif k == "S12":
        # Only the exposed top, above the construction screen.
        z = b.ground + sum(b.levels[:-5])
        for H in b.levels[-5:]:
            pane(0.08, w - 0.09, -0.23, z + 0.66, z + H - 0.32, 10, glass(0x536477), 0xC7BDA9, 1.17, False)
            for x in [0, 3.86, 7.11, 10.41, 13.71, w - 0.11]:
                bar(x, 0.03, z, 0.223, 0.49, H, 0xD8C7A6)
            box(0, w, -0.39, 0.21, z, z + 0.68, 0xCDBB9C)
            lip(0, w, 0.15, z + 0.63, 0.28, 0.093, 0xE0D2AE)
            box(0, w, -0.38, 0.05, z + H - 0.33, z + H, 0x917B5D)
            z += H
        course(0, w, 0.12, h, h + 1.16, 1.73, 0.58, 0xB4A181)
        cornice(0, w, -0.35, h + 1.13, 0.68, 0.41, 0xE7DBB9)
        sign(1.86, w - 1.74, 0.24, h + 0.05, 1.04, 0xC4B398, "EGE OFIS", 0x504B44)
    elif k == "S03":
        elevation(
            b, ["ppp", "kkk", "tpg", "puu", "ppp", "ggg", "mhG"], 0xE2DACE, ivory, [-0.28, 0, 0], (0.4, 0.31)
        )
        store(b, 0, w, 6, 0x85633E, iron, 0x282520, "", -0.41, 1)
        sign(1.92, w, 0.04, 5.89, 0.59, 0x766F63, "OFIS")
        canvas(b)
        for j in range(6):
            x = -1.59 + j * 2.42
            bar(x, 5.93, 0.05, 0.11, 0.11, 0.73, iron)
            bar(x, 5.93, 0.73, 1.58, 0.76, 0.048, 0xE8E0D8)
            bench(x, 6.69, 0.012, 1.54, 0x22252A)
            for d in [0.13, 0.47]:
                tube((x + d, 5.85, 0.78), (x + d, 5.85, 0.93), 0.059, ivory, 10, cap=True)
        ac(1.82, 0.05, 5.47)
    elif k == "S04":
        elevation(
            b,
            ["vrr", "ooo", "rpZ", "por", "Zro", "rro", "BGG"],
            0xE0D7C6,
            ivory,
            [-0.41, 0.16, 0],
            (0.24, 0.31),
        )
        store(b, 0, w, 5, 0x474039, iron, iron, "", -0.51)
        for i in [0, 1, 2, 3, 4, 5]:
            ac(0.73, -0.31, 4.33 + i * 3.1)
        for i in [1, 3, 5]:
            bar(4.21, 0.203, 3.51 + i * 3.07, 0.082, 0.202, 3.14, 0x774132)
        drain(0.15, 0.013, 0.1, h, 0xB9B4AD)
        cafe(2.07, w, 2.14, 9.67, 2.78, iron, 0x323230, "glass")
    elif k == "S05":
        elevation(
            b,
            ["www", "ZZZ", "BBZ", "GcG", "ZZw", "ccc", "mmc"],
            0xD8D2C5,
            ivory,
            [-0.16, 0, 0],
            (0.34, 0.31),
            [1, 2],
        )
        store(b, 0, w, 5, 0xC3B49D, iron, 0x3E3A39, "", -0.64)
        for i in [1, 2, 4, 5]:
            ac(1.74, 0.046, 4.41 + i * 3.11)
        shadehouse(0.34, w - 0.16, 0, 3.46, 1.92, 0xB9975F)
    elif k == "S06":
        elevation(
            b,
            ["hnp", "ssv", "pgs", "vss", "gsp", "phs", "hup"],
            0xE0DCCC,
            ivory,
            [0.26, -0.28, 0],
            (0.39, 0.3),
        )
        store(b, 0, w, 5, 0x857259, iron, 0x2A2D35, "", -0.52, 3)
        sign(0.19, 3.04, 0.711, 5.26, 1.09, 0x202337, "HUKUK")
        ac(0.74, 0.32, 6.53)
        cafe(0.12, w - 0.12, 1.71, 9.43, 2.62, iron, 0x484039, "open")
    elif k == "S07":
        elevation(
            b,
            ["vsv", "vsv", "msm", "vsv", "nsv", "nsv", "nsv"],
            0xEDE6D6,
            ivory,
            [-0.59, 0.11, -0.59],
            (0.46, 0.25),
        )
        store(b, 0, w, 7, ivory, iron, 0x926320, "", -0.43)
        canvas(b)
        drain(w - 0.19, -0.35, 0.01, h, 0x9C978B)
    elif k == "S08":
        elevation(
            b, ["ppp", "pto", "pGG", "rrr", "ruu", "prr", "GGv"], 0xE2D9CD, ivory, [-0.38, 0, 0], (0.32, 0.31)
        )
        store(b, 0, w, 5, 0xABACAD, steel, None, "", -0.43, 0, 0.47)
        sign(0.522, 2.32, 0.029, 2.69, 0.71, 0xB32129, "EV")
        box(-0.06, 0.07, -8, -0.38, 0, h + 0.13, old(0xD9B9AE))
        bar(0.12, -0.07, h - 0.17, 0.14, 0.1, 1.54, steel)
        ac(w - 0.47, 0.023, 9.21)
    elif k == "S09":
        elevation(
            b, ["iiZ", "vpp", "rro", "Gii", "vZZ", "tpo", "ggp"], 0xC9BBA9, iron, [0, 0.21, 0], (0.35, 0.38)
        )
        store(b, 0, w, 6, 0x362F32, iron, 0x282532, "BORA", -0.22)
        sign(0.19, w - 0.19, 0.219, 3.64, 1.25, 0x544039, "", ivory)
        for i in [0, 2, 3]:
            ac(0.61, 0.11, 4.27 + i * 3.08)
    elif k == "S10":
        elevation(
            b, ["vGp", "gpi", "tBG", "gpi", "BGG", "pgg", "Ggg"], 0xE0CFAF, ivory, [0, 0.33, 0], (0.28, 0.38)
        )
        store(b, 0, w, 6, 0xC3B7AA, steel, iron, "", -0.52)
        cafe(0.16, w - 0.11, 1.72, 6.96, 2.88, iron, 0x32343B, "screen")
    elif k == "S11":
        elevation(
            b,
            ["vwwv", "vwBm", "vwwG", "mmvc", "mggG", "vwwm", "mcGG"],
            0xD1CDC2,
            ivory,
            [0, 0.03, 0, -0.38],
            (0.43, 0.29),
        )
        store(b, 0, w, 10, 0xB1B0A2, iron, 0x37373F, "", -0.64)
        shadehouse(0.28, w - 0.26, 0.18, 3.09, 1.67, 0x43434B)
        for j in [0, 1, 3, 4, 5]:
            ac(2.55, 0.19, z + 0.54 + j * 3.14)
    else:
        raise ValueError(k)
