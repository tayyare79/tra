"""Square. Both cameras share the actual elevation mesh, including its upper tiers."""

from math import cos, pi, sin

from atolye import (
    ac,
    arch,
    bar,
    blind,
    blue,
    box,
    cornice,
    glass,
    iron,
    ivory,
    letters,
    lip,
    night,
    old,
    pane,
    quad,
    rnd,
    shade,
    sign,
    steel,
    tube,
)
from sanat import course, opening, store, window
from sokak import flag


def roof(l, r, y, z, c):
    x = (l + r) / 2
    for a, b in [(l, x), (x, r)]:
        corners = [(a, y, z), (b, y, z), (x, y - 3, z + 1.74)]
        quad(*corners, corners[2], c)
        quad(*reversed(corners), corners[0], c)
    for i in range(64):
        X = l + (r - l) * i / 64
        tube((X, y, z), (x + (X - x) * 0.7, y - 2.5, z + 1.39), 0.044, c, 8)
    lip(l, r, y - 0.17, z - 0.19, 0.31, 0.191, 0xB4946B)


def square(b):
    k = b.code
    w = b.width
    z = b.ground
    h = b.height
    if k == "C01":
        store(b, 0, w, 19, 0x807975, iron, 0xAC2528, "", -0.71)
        for i, H in enumerate(b.levels):
            box(0, w, -0.36, 0.19, z, z + 1.32, 0xFFCA9D)
            pane(
                0.18,
                w - 0.18,
                -0.044,
                z + 1.32,
                z + H - 0.085,
                32,
                [0x606265, 0x7D7974, 0xB7AE99, 0x787774, 0x8E8C80, 0xB8B5A1, 0x7A7672, 0x969388, 0x685F59][i],
                0xBAA994,
                0,
                False,
            )
            for j in range(11):
                X = j * w / 11
                lip(X, X + w / 11, -0.01, z + 1.298, 0.229, 0.088, 0xEAC19F, 3)
                if (2 * j + i) % 7 in (1, 4):
                    blind(X + 0.24, X + 2.1, 0.011, z + 1.49, z + H - 0.13, 0xC4A78B, 0.14)
            if i in [1, 2, 4, 7]:
                if i == 1:
                    sign(0, w, 0.314, z + 0.091, 0.996, 0x43385B, "LOJISTIK          DENIZ")
                else:
                    sign(
                        [0, 0, 29, 0, 4, 0, 0, 19][i],
                        [0, 0, 39, 0, 15, 0, 0, 28][i],
                        0.253,
                        z + 0.17,
                        0.94,
                        ivory,
                        "OFIS",
                        0x96372D,
                    )
            z += H
        cornice(0, w, -0.29, h, 0.65, 0.64, 0xF6D3AE)
        for l, r, Z, tone, word in [
            (6.8, 17.2, 29.18, 0xEEE4CC, "DENIZ YOLU"),
            (28.2, 39.3, 15.01, 0xFAECD6, "GUNEY"),
            (21.3, 28.7, 27.33, 0xAD3328, "EGE"),
        ]:
            sign(l, r, 0.37, Z, 1.12, tone, word, 0x61332D if tone != 0xAD3328 else ivory)
        for x in (0.12, w - 0.12):
            bar(x, 0.016, 4.03, 0.28, 0.42, h - 4.02, 0xF7CEAC)
        for j in range(8):
            bar(1.26 + j * 5.38, -0.21, h, 0.54, 0.67, 1.05, 0xCCC1B2)
    elif k == "C02":
        store(b, 0, w, 12, 0xACA18E, iron, ivory, "", -0.73)
        for i, H in enumerate(b.levels):
            for j in range(7):
                X = w * j / 7
                Y = -abs(2 - j) * 1.53 if j < 3 else 0
                opening(
                    X,
                    X + w / 7,
                    z,
                    H,
                    0.74,
                    ["vvmwmmm", "vvjujut", "vvtuttj", "vvjjtut", "vvujuuu", "vvujttt", "vvmujuu", "vvmwmuu"][
                        i
                    ][j],
                    0xE5D8C5,
                    ivory,
                    Y,
                )
                bar(X, Y + 0.1, z, 0.13, 0.33, H, ivory)
                if j in (1, 2):
                    box(X - 0.06, X + 0.055, Y - 1.58, Y + 0.11, z, z + H, 0xE8CEAF)
            z += H
        for j in range(3):
            cornice(
                j * w / 7, (j + 1) * w / 7 if j < 2 else w, -0.33 - (2 - j) * 1.53, h, 0.64, 0.42, 0xEDD2AF
            )
    elif k == "C03":
        store(b, 0, w, 16, 0xDFC9AE, steel, None, "", -0.39)
        # Shallow ochre roller panels sit well behind the cream piers.
        rows = (
            "pvmvpgpgv",
            "psrprupvv",
            "rrpGhhrpp",
            "ppurrrrpp",
            "vprppprrp",
            "hrrpurprr",
            "vurrpuurp",
            "ppvpmrpup",
        )
        for i, (row, H) in enumerate(zip(rows, b.levels)):
            Z = z + sum(b.levels[:i])
            x = 0
            for j, (span, code) in enumerate(zip(b.bays, row)):
                d = [0.29, 0, 0, 0, -0.23, 0, 0, 0.039, 0][j] - (0.44 if i == 7 else 0)
                if code in ("r", "u"):
                    window(x, x + span, Z, H, d - 0.12, 0xF2E3CA, 0x746259, 2, 0.76, 1.85, 0xC8AB90)
                    tone = (
                        [0xB37451, 0xB56846, 0xAC6648, 0xBB845F][(i * 2 + j) % 4] if code == "r" else 0xDBBFA1
                    )
                    blind(x + 0.18, x + span - 0.18, d - 0.07, Z + 0.86, Z + H - 0.42, tone, 0.103)
                else:
                    opening(x, x + span, Z, H, b.over, code, 0xEEDBC2, ivory, d)
                bar(x + 0.082, d + 0.011, Z, 0.206, 0.38, H, 0xF2DFC3)
                box(x, x + span, d - 0.21, d + 0.091, Z, Z + 0.72, 0xF1D5B8)
                lip(x, x + span, d - 0.01, Z + 0.641, 0.166, 0.094, 0xE6D8C6)
                x += span
        cornice(0, w, -0.58, h - 0.04, 0.34, 0.44, 0xEFDFCA)
        for i in (1, 4, 6):
            ac(4.48, 0.18, z + i * 3.28 + 0.48)
        for X in (1.6, 12.8, 24.66):
            box(X, X + 2.24, -0.69, -0.18, h, h + 0.54, 0xDBC6AC)
            tube((X + 0.17, -0.37, h), (X + 0.17, -0.37, h + 1.66), 0.047, iron)
    elif k == "C04":
        store(b, 0, w, 13, 0x626659, steel, None, "", -1.21)
        # Recess the narrow mullions behind continuous, pale horizontal bands.
        for i, H in enumerate(b.levels):
            x = 0
            for j, span in enumerate(b.bays):
                tint = shade(
                    [0x7E9D9A, 0x90A9A6, 0x819E97, 0x9BB5B2, 0x93ADA7, 0x93A799, 0x819B98][i],
                    rnd.uniform(0.951, 1.026),
                )
                pane(x + 0.016, x + span - 0.016, -0.12, z + 0.49, z + H - 0.12, 2, tint, 0x8C9C94, 0, False)
                box(x, x + span, -0.23, -0.092, z + 0.025, z + 0.51, 0x90AFA3)
                bar(x, -0.018, z, 0.085, 0.21, H, 0x949E96)
                x += span
            box(0, w, -0.34, 0.21, z, z + 0.231, 0xDFDFCC)
            lip(0, w, 0.12, z + 0.202, 0.126, 0.111, 0xDAD8C8)
            bar(w * 0.5, 0.019, z + H - 0.19, w, 0.193, 0.211, 0x67766F)
            bar(w * 0.5, 0.036, z + H - 0.036, w, 0.26, 0.061, 0xB8C4AE)
            z += H
        for x in (0.085, w - 0.085):
            bar(x, 0.04, b.ground, 0.23, 0.54, h - b.ground + 0.99, 0xDCDACE)
        box(0, w, -0.64, 0.19, h - 0.05, h + 0.91, 0xDBD3BD)
        cornice(0, w, -0.41, h + 0.85, 0.89, 0.37, 0xE5D5C3)
        # Thin open support frame and two fictional sets of raised enamel letters.
        a, r = w * 0.214, w * 0.789
        for j in range(8):
            x = a + (r - a) * j / 7
            bar(x, -0.04, h + 1.16, 0.089, 0.104, 1.84, 0x76695B)
            tube((x, -1.43, h + 0.93), (x, -0.06, h + 2.69), 0.041, steel)
            if j < 7:
                tube((x, -0.13, h + 1.36), (x + (r - a) / 7, -0.13, h + 2.78), 0.029, steel)
        for Z in (h + 1.34, h + 2.93):
            bar((a + r) / 2, 0.055, Z, r - a + 0.14, 0.18, 0.087, 0x9F8F79)
        letters("MAVI", w * 0.323, 0.13, h + 1.47, w * 0.218, 1.41, 0x433C37)
        letters("KORDON OTEL", w * 0.597, 0.13, h + 1.47, w * 0.371, 1.31, 0x5E3627)
    elif k == "C05":
        box(0, w, -0.46, -0.34, -0.28, z, 0x6E6961)
        for i, H in enumerate(b.levels):
            a = max(0, i - 25) * 0.91
            if i < 26:
                pane(a + 0.07, w - a - 0.07, -0.09, z + 0.77, z + H, 11, glass(0x6C655C), 0xC2B3A2, 0, False)
                for j in range(12):
                    bar(0.11 + j * (w - 0.22) / 11, 0.06, z, 0.29, 0.33, H, 0xD2C3AC)
            else:
                course(a, w - a, 0.03, z, z + H, 3.54, 1.55, 0xD6C9B3)
                for j in range(4):
                    bar(w * 0.29 + j * 3.65, 0.07, z + 0.48, 1.13, 0.13, 1.16, 0x443C32)
            box(a, w - a, -0.56, 0.32, z, z + 0.84, 0xE4D4BF)
            lip(a, w - a, 0.11, z + 0.77, 0.26, 0.099, 0xBEB69E)
            z += H
    elif k == "C06":
        store(b, 0, w, 6, 0x706862, iron, 0x293247, "", -0.72)
        for i, H in enumerate(b.levels):
            P = 0.79 if i in [1, 3, 4, 6, 8] else 0.54
            upper = i == 9
            for s in [-1, 1]:
                x = w / 2 + s * (w / 2 - 1.19)
                window(x - 1.19, x + 1.19, z, H, -1.72, 0xDAD8D2, blue, 2, 0.91, 1.89, ivory)
            a = 3.42 if upper else 2.16
            pane(
                a,
                w - a,
                -0.38,
                z + 0.77,
                z + H - 0.23,
                6,
                glass(0x343941 if upper else 0x606367),
                ivory,
                0.77,
                False,
            )
            box(a - 0.13, w - a + 0.13, -0.64, P, z, z + 0.81, 0xEDE6DF)
            lip(a - 0.15, w - a + 0.15, P - 0.03, z + 0.75, 0.083, 0.1, 0xDFD7D2)
            if not upper:
                for x, X in [(0, a), (w, w - a)]:
                    for B, T in [(z, z + 0.81), (z + H - 0.18, z + H)]:
                        q = [(x, -1.72, B), (X, P, B), (X, P, T), (x, -1.72, T)]
                        quad(*q, ivory)
                        quad(*reversed(q), ivory)
                    tube((X, P, z + 0.67), (X, P, z + H), 0.078, ivory)
            z += H
        box(2.97, w - 2.97, -0.47, 0.41, h, h + 0.38, iron)
        bar(w - 0.11, -1.79, 1, 0.26, 0.65, h - 2.22, 0xC8C6BD)
    elif k in ("C07", "C07Y"):
        store(b, 0, w, 9 if k == "C07" else 14, 0x3C515C, iron, 0x738884, "", -0.79)
        n = 10 if k == "C07" else 18
        for i, H in enumerate(b.levels):
            tone = [
                0x294241,
                0x374E4B,
                0x49635A,
                0x4F746B,
                0x63998E,
                0x6D9E95,
                0x79B0AA,
                0x6EA5A0,
                0x78A6A3,
                0x6D9297,
            ][i]
            if k == "C07":
                tone = shade(tone, 1.39)
            for j in range(n):
                X = w * j / n
                Y = w * (j + 1) / n
                dark = (j + 2 * i) % 7 == 1 and i not in (0, 1, 8, 9)
                box(
                    X + 0.011,
                    Y - 0.011,
                    -0.18,
                    0.012,
                    z + 0.017,
                    z + 1.5,
                    shade(tone, rnd.uniform(0.94, 1.02)),
                )
                box(X + 0.011, Y - 0.011, -0.18, 0.012, z + 1.52, z + H, shade(tone, 0.74 if dark else 1.06))
                bar(X, 0.027, z, 0.038, 0.062, H, 0x49656D)
                if dark:
                    for x in [X, Y - 0.09]:
                        bar(x, 0.058, z + 1.49, 0.092, 0.087, H - 1.49, 0x203C46)
                if i in [1, 6, 7]:
                    for v in [0.371, 0.722]:
                        bar((X + Y) / 2, 0.037, z + v, Y - X, 0.044, 0.052, steel)
            for v in [0, 1.49]:
                lip(0, w, -0.01, z + v, 0.087, 0.063, 0x283F48)
            if i == 8:
                box(0, w, -0.18, 0.18, z, z + 1.04, 0xDBCEBD)
            z += H
        sign(0, w, 0.28, h - 1.28, 2.13, 0xD6CDBF, "KORFEZ" if k == "C07" else "", 0x2F3137)
        cornice(0, w, -0.31, h + 0.84, 0.83, 0.52, 0xE4D9CE)
        if k == "C07":
            tube((w * 0.71, -0.36, h), (w * 0.71, -0.36, h + 4.68), 0.046, steel)
            flag(w * 0.71, -0.35, h + 2.72, 1.21, 1.85)
    elif k == "C08":
        store(b, 0, w, 18, 0x7C766C, iron, 0x76695A, "", -0.69)
        for i, H in enumerate(b.levels):
            for j in range(12):
                l = 2.95 + j * (w - 5.9) / 12
                r = 2.95 + (j + 1) * (w - 5.9) / 12
                pane(
                    l + 0.12,
                    r - 0.12,
                    -0.36,
                    z + 0.092,
                    z + H - 0.081,
                    3,
                    glass(0x313846 if i < 8 else 0x688896),
                    0x96958C,
                    0,
                    False,
                )
                bar((l + r) / 2, -0.12, z - 0.106, r - l, 0.53, 0.26, 0xA39584)
                for x in [l, r]:
                    bar(x, 0.059, z, 0.206, 0.79, H, 0xDAD4CB)
                    bar(x, 0.46, z, 0.096, 0.043, H, 0xE4E2D5)
            z += H
        for l, r in [(0, 2.96), (w - 2.96, w)]:
            course(l, r, 0.47, b.ground, h, 0.94, 1.23, 0xD0C9BB, False)
            bar((l + r) / 2, -0.12, 0, r - l, 0.97, h, 0xC8C0AD)
        sign(0, w, 0.43, h - 1.11, 2.35, 0xD7D2C7, "BAGLANTI", 0x283C54)
        box(1.35, w - 1.35, -0.82, -0.35, h + 1.12, h + 2.18, 0xAAA597)
        for i in range(18):
            bar(2.65 + i * 1.99, -0.24, h + 1.36, 1.61, 0.34, 0.51, 0x46474A)
        for X in (3.12, w - 3.2):
            ac(X, -0.32, h + 2.4)
            for j in range(3):
                tube(
                    (X + j * 0.41, -0.42, h + 2.06), (X + j * 0.41, -0.42, h + 3.45 + 0.32 * j), 0.045, steel
                )
                tube(
                    (X + j * 0.41, -0.43, h + 2.86),
                    (X + j * 0.41, 0.01, h + 2.86),
                    0.147,
                    0x595959,
                    12,
                    cap=True,
                )
        cornice(-0.15, w + 0.15, -0.42, h + 1.06, 1.21, 0.32, 0xE7DFD1)
    elif k == "C09":
        # Long yellow masonry block. The end bays stand proud of the wall.
        # The lower storey has taller, near-ground arches on the left.
        ochre, pale = 0xDFB36D, 0xF2D8A4
        for j in range(8):
            x = (j + 0.5) * w / 8
            a, b1 = j * w / 8, (j + 1) * w / 8
            y = 0.35 if j in (0, 1) else 0
            for ground, base, span in [(True, 0, z), (False, z, h - z)]:
                sill = 0.15 if ground and j in (0, 1, 3) else (0.74 if ground else 0.88)
                half = 0.63 if ground else 0.52
                l, r = x - half, x + half
                top = base + span - 0.81
                for L, R in [(a, l), (r, b1)]:
                    box(L, R, y - 0.65, y, base, base + span, old(ochre))
                box(l, r, y - 0.65, y, base, base + sill, ochre)
                box(l, r, y - 0.65, y, top, base + span, ochre)
                pane(l, r, y - 0.31, base + sill, top, 2, night, 0x674432, 0.76)
                arch(l - 0.012, r + 0.012, y + 0.047, base + sill, top - half, 0.129, pale)
                # The archivolt cuts into the plaster. Trim both upper corners.
                for a0 in range(24):
                    v0, v1 = a0 * pi / 24, (a0 + 1) * pi / 24
                    A, B = x + half * cos(v0), x + half * cos(v1)
                    T, U = top - half + half * sin(v0), top - half + half * sin(v1)
                    quad((A, y, T), (B, y, U), (B, y, top + 0.008), (A, y, top + 0.008), ochre)
                if ground:
                    for u in range(6):
                        X = l + 0.11 + u * (2 * half - 0.22) / 5
                        bar(X, y - 0.086, base + sill, 0.023, 0.027, top - base - sill - 0.38, 0x49392D)
                lip(l - 0.18, r + 0.18, y - 0.11, base + sill - 0.12, 0.32, 0.121, pale)
            if j in (0, 2, 7):
                for v in range(18):
                    bar(a if j < 7 else b1 - 0.18, y + 0.065, v * 0.465, 0.46, 0.178, 0.444, old(pale))
            for v in (z, h):
                cornice(a, b1, y - 0.205, v - 0.31, 0.43, 0.32, pale)
        roof(-0.32, w + 0.38, 0.63, h + 0.14, 0xA65C3B)
        for i, X in enumerate([1.42, 4.33, 7.72, 14.21, 18.61]):
            bar(X, -1.6, h + 0.6, 0.52, 0.45, 1.19 + i % 2 * 0.47, 0x89583B)
            bar(X, -1.6, h + 1.73 + i % 2 * 0.47, 0.67, 0.58, 0.144, 0x684B37)
        # The visible return runs behind the stepped left corner.
        for j in range(3):
            Y = -0.3 - j * 2.64
            box(-0.084, 0.066, Y - 2.64, Y, 0, h, ochre)
            for Z in [0.89, z + 0.86]:
                box(-0.155, -0.074, Y - 1.8, Y - 0.78, Z, Z + 2.28, 0x503822)
                box(-0.182, -0.081, Y - 1.88, Y - 0.69, Z - 0.091, Z, pale)
    elif k == "C10":
        # Closed lower apron on piles, a row of slim windows and a roof lantern.
        base, plaster, wood = 0xA58A6C, 0xE2C389, 0x735337
        box(0, w, -2.43, 0.025, 0, z, base)
        for j in range(27):
            bar((j + 0.5) * w / 27, 0.079, 0.12, w / 27 - 0.019, 0.147, z - 0.23, old(base))
        for j in range(7):
            a, r = j * w / 7, (j + 1) * w / 7
            x = (a + r) / 2
            half = 0.49 if j not in (0, 6) else 0.69
            L, R = x - half, x + half
            for X, Y in [(a, L), (R, r)]:
                box(X, Y, -0.48, 0, z, h, plaster)
            box(L, R, -0.48, 0, z, z + 0.75, plaster)
            box(L, R, -0.48, 0, h - 0.71, h, plaster)
            pane(L, R, -0.21, z + 0.75, h - 0.71, 2, 0x574536, wood, 0.73)
            lip(L - 0.13, R + 0.13, -0.031, z + 0.65, 0.24, 0.116, 0xE7D6AF)
            for u in (L, R):
                bar(u, 0.011, z + 0.71, 0.091, 0.153, h - z - 1.39, 0xE5CC9E)
            bar(x, 0.118, z - 0.63, 1.26, 0.1, 0.54, 0x624D3F)
            for u in range(5):
                bar(x, 0.184, z - 0.62 + u * 0.106, 1.31, 0.064, 0.034, wood)
        cornice(-0.15, w + 0.16, -0.21, h - 0.135, 0.46, 0.27, 0xF2E0BA)
        cornice(0, w, -0.12, z - 0.23, 0.4, 0.25, 0xD0AC7A)
        roof(-0.26, w + 0.26, 0.42, h + 0.13, 0xA8593C)
        x = w * 0.59
        bar(x, -0.95, h, 3.16, 2.08, 1.51, plaster)
        for u in (-0.84, 0, 0.84):
            bar(x + u, 0.108, h + 0.46, 0.56, 0.096, 0.83, 0x553B2C)
        roof(x - 1.75, x + 1.75, -0.39, h + 1.47, 0x8A452D)
        tube((x, -0.96, h + 2.2), (x, -0.96, h + 3.56), 0.061, iron)
