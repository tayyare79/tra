"""Foreground at the recorded street edges. All geometry is non-colliding."""

from math import cos, pi, sin

from atolye import (
    ac,
    arc,
    bar,
    box,
    cable,
    drain,
    glass,
    iron,
    ivory,
    letters,
    line,
    lip,
    old,
    pot,
    quad,
    rnd,
    shade,
    sign,
    steel,
    stone,
    tube,
)
from olcu import faces, radians
from sokak import flag, staging


def dock():
    # The curved paving on the office side of Pasaport is laid in two colours.
    box(-57, 109, -2, 19.44, -0.14, 0.063, old(0x978D81))
    box(-57, 109, 10.8, 12.91, 0.045, 0.069, old(0x7E9195))
    box(-57, 109, 15.04, 15.32, 0.041, 0.088, 0xC9AC6E)
    for i in range(-103, 200):
        x = i * 0.55
        for j in range(36):
            a = 12.91 + j * 0.176
            h = 0.071
            X = x + 0.216 * sin(a * 4.1)
            B = x + 0.216 * sin((a + 0.176) * 4.1)
            quad(
                (X, a, h),
                (X + 0.55, a, h),
                (B + 0.55, a + 0.176, h),
                (B, a + 0.176, h),
                shade(old(0x444445 if i % 2 else 0xDCD3BF), rnd.uniform(0.92, 1.046)),
            )
    for j in range(-17, 32):
        x = j * 3.42 + 1.45
        tone = 0x9D2327
        d = 10.67
        tube((x, d, 0.07), (x, d, 0.96), 0.045, tone, 14, cap=True)
        tube((x, d, 0.826), (x, d, 0.87), 0.047, ivory)
        line(arc(x, d, 0.55, 0.183, 0.292, n=28), 0.016, tone)
        if j < 31:
            cable(x, d, 0.74, x + 3.42, d, 0.74, 0.37, iron, 0.007)
    for x in [-35.9, -16.3, 4.76, 27.23, 48.42, 69.48, 90.66]:
        d = 12.89
        tube((x, d, 0.071), (x, d, 6.33), 0.092, iron, 16, 0.054)
        bar(x, d, 0.069, 0.33, 0.33, 0.17, iron)
        for s, H in [(1, 5.29), (-1, 5.94)]:
            tube((x, d, H), (x, d + s * 1.43, H + 0.13), 0.036, iron)
            bar(x, d + s * 1.46, H + 0.08, 0.28, 0.55, 0.16, 0x34333B)
            bar(x, d + s * 1.46, H + 0.056, 0.23, 0.49, 0.04, ivory)
    for i in range(56):
        box(i * 3.1 - 57, i * 3.1 - 53.91, 19.25, 19.51, 0.044, 0.133, stone)


def small_details(b):
    h = b.height
    k = b.code
    w = b.width
    z = b.ground
    if k == "K11":
        for i in range(19):
            x = 0.38 + i * 0.39
            bar(x, 0.087, 0.31 + i % 3 * 0.51, 0.243, 0.049, 0.099, 0xE3DBCE)
            bar(x, 0.082, 1.83 + (i % 5) * 0.044, 0.233, 0.046, 0.065, 0xC3A68C)
        for x in [1.43, 7.81]:
            for j in range(5):
                tube((x + j * 0.09, 0.161, 2.62), (x + j * 0.122 + 0.38, 0.17, 3.32), 0.027, 0x2868AF)
    if k == "N07":
        # Small independent yellow and maroon shop boards at the first junction.
        sign(0.33, 4.73, 0.42, 2.74, 0.573, 0x622C1A, "CAFE", 0xF3C351)
        sign(4.74, 7.58, 0.437, 2.74, 0.61, 0x956329, "", ivory)
        for i in range(3):
            y = 0.468 + i * 0.013
            p = [
                (6.12 + cos(t * pi / 24) * (1.03 - 0.09 * i), y, 3.05 + sin(t * pi / 24) * (0.245 - i * 0.035))
                for t in range(49)
            ]
            line(p, 0.021, 0xFFD34B, 6)
        for i in range(9):
            x = 0.039 + i * 1.866
            bar(x, 0.027, 0.13, 0.114, 0.19, 2.57, 0x6B3224)
            for j in range(3):
                bar(x + 0.878, -0.341, 0.25 + j * 0.398, 1.62, 0.671, 0.089, 0x7F4C31)
                for m in range(4):
                    bar(
                        x + 0.28 + m * 0.389,
                        -0.112,
                        0.31 + j * 0.398,
                        0.196,
                        0.087,
                        0.221,
                        rnd.choice((0xF8D899, 0x823623, 0x926D57)),
                    )
        for j in (1, 2, 3):
            ac(w - 2.32, 0.32, 4.26 + 3.04 * j)
            lip(9.76, w - 1.5, 0.35, 3.4 + 3.04 * j, 0.33, 0.22, 0xC78256)
        for j in (0, 1, 2):
            tube((1.16, 0.014, 3.39 + j * 0.139), (w - 0.71, 0.245, 3.49 + j * 0.139), 0.017, iron, 9)
        # Only the narrow strip seen past the yellow shop, in the same shot.
        for start, end, face, height in [(w, 36.61, 0xA39484, 17.62), (36.61, 56.9, 0xCDAB92, 18.83)]:
            box(start, end, -0.39, 0.03, 0.08, height, old(face))
            for j in range(5):
                Z = 3.41 + j * (height - 3.39) / 5
                lip(start, end, 0.014, Z, 0.86, 0.221, 0xE1D8C7)
                for t in range(6):
                    x = start + 0.71 + t * (end - start) / 6
                    bar(x + 0.68, 0.09, Z + 0.49, 1.4, 0.137, 1.81, glass(0x5F5651))
                    bar(x + 0.68, 0.176, Z + 0.49, 0.061, 0.063, 1.81, 0xB8ADA1)
                    if t in (1, 3, 4):
                        bar(x + 0.74, 0.69, Z + 0.18, 2.28, 0.13, 0.81, 0x826454 if j != 2 else 0x667773)
            bar((start + end) / 2, 0.241, 0.09, end - start, 0.25, 2.72, glass(0x44302B))
            for j in range(4):
                a = start + j * (end - start) / 4
                sign(a, a + (end - start) / 4 - 0.13, 0.58, 2.85, 0.49, (0x7F291C, 0xE6CC90, 0x623D2F, 0x504338)[j])
            for j in range(9):
                bar(start + j * (end - start) / 9, 0.42, 0.11, 0.198, 0.24, 2.73, 0x675248)
        box(56.82, 57.17, -1.41, 12.8, 0, 12.55, old(0x948E86))
        for j in range(4):
            for t in range(5):
                bar(56.79, t * 2.73, 0.64 + j * 3.08, 0.128, 1.42, 1.76, glass(0x536270))
    if k == "K04Y":
        # Narrow return, with its own projecting blade sign, curtain and backlit display.
        box(-0.33, w + 0.227, 0.011, 0.181, 2.54, 3.31, 0x362E27)
        box(-0.38, 10.23, 0.04, 1.76, 2.83, 2.98, 0x20222B)
        for j in range(8):
            bar(0.21 + 1.36 * j, 0.23, 0.14, 0.094, 0.077, 2.43, 0x4A3226)
            bar(0.773 + 1.36 * j, 0.101, 0.43, 1.04, 0.09, 1.81, glass(0x202326))
        sign(-0.26, 8.41, 1.774, 2.72, 0.501, 0x22272B, "KAHVE", 0xDAB876)
        for j in range(3):
            x = 4.81 + j * 4.8
            bar(x, 0.92, 2.55, 0.151, 1.82, 0.763, (0x3C3130, 0x793722, 0xBB803B)[j])
            for t in range(3):
                bar(x - 0.087, 0.98, 2.72 + t * 0.161, 0.037, 1.29 - t * 0.239, 0.107, 0xF5DAA2)
            pot(x + 0.79, 1.484, 0.161, 0.276)
        for j in range(6):
            x = 0.45 + 1.94 * j
            for side in (-1, 1):
                X = x + side * 0.47
                bar(X, 0.59, 0.53, 0.41, 0.389, 0.073, 0x553521)
                for v in (-0.17, 0.17):
                    bar(X + side * 0.17, 0.59 + v, 0.134, 0.045, 0.045, 0.941, iron)
                    bar(X - side * 0.17, 0.59 + v, 0.134, 0.045, 0.045, 0.44, iron)
                bar(X + side * 0.17, 0.59, 0.88, 0.045, 0.36, 0.178, 0x42352D)
        for j in (0, 2, 5):
            ac(7.53, 0.147, 4.33 + 3.06 * j)
        cable(0.27, 0.47, 8.61, w - 0.76, 0.42, 7.61, 0.831, 0x37302C)
    if k == "K00":
        # Recessed garden on the approach to the two projecting bays.
        box(0.06, w - 0.12, 0.71, 4.19, 0.04, 0.62, old(0xCBC7BC))
        box(0.08, w - 0.12, 0.77, 4.05, 0.64, 0.703, ivory)
        for x in [1.36, 4.26, 6.32, 8.34]:
            pot(x, 4.41, 0.07, 0.481)
        palm(2.87, 1.92, 4.62, 0.207)
        palm(6.61, 2.19, 2.13, 0.11)
        for x in [w - 3.56, w - 0.26]:
            bar(x, 3.49, 0.1, 0.139, 0.19, 3.93, iron)
        box(w - 3.83, w - 0.11, 0.08, 3.73, 3.81, 4.16, 0x322B28)
        for i in range(11):
            bar(w - 3.31 + 0.285 * i, 3.52, 0.19, 0.029, 0.042, 3.61, iron)
        # White edging, thin terracotta roof, dark ties across the lower terrace.
        lip(-0.18, w + 0.21, -0.071, h, 0.483, 0.141, 0xB36A53)
        bar(w * 0.5, -0.43, h + 0.117, w + 0.17, 0.97, 0.186, 0xBE775D)
        for j in range(69):
            x = 0.167 * j
            tube((x, 0.397, h + 0.05), (x, -0.68, h + 0.35), 0.059, rnd.choice((0xA65037, 0xBF684B, 0xB95E42)), 8)
        # The visible white side of the return and its short cap.
        box(-0.05, w * 0.71, -2.06, -1.73, h - 0.1, h + 1.24, 0xEEEFE9)
        lip(0.0, w * 0.72, -1.92, h + 1.23, 0.54, 0.167, 0x95543D)
        box(4.83, 5.98, -1.89, -1.57, h + 0.15, h + 1.14, 0x342D2C)
        # Freestanding black circular garden sign, with no brand.
        tube((7.26, 4.98, 0.11), (7.26, 4.98, 3.7), 0.062, iron, 10)
        tube((7.26, 4.89, 3.48), (7.26, 5.11, 3.48), 0.617, 0x22252A, 40, cap=True)
        line(arc(7.26, 5.136, 3.48, 0.543, 0.543, 0, 2 * pi, 48), 0.018, 0xC5B28E, 8)
        for j in range(6):
            x = 1.23 + j * 1.55
            pot(x, 4.96 + 0.19 * (j % 2), 0.071, 0.388 if j in (2, 5) else 0.286)
            bar(x, 3.713, 0.78, 0.082, 0.082, 3.12, 0x2B2823)
            for t in range(3):
                bar(x + 0.81, 3.75, 1.12 + t * 1.21, 1.64, 0.064, 0.057, 0x2A2822)
        for j in (1, 2, 4, 5):
            palm(1.05 + j * 1.57, 3.96, 1.64 + (j % 2) * 0.72, 0.093)
        palm(2.34, 4.91, 9.047, 0.208)
        palm(w - 1.77, 4.45, 7.23, 0.234)
        for j in (1, 2, 4, 7):
            x = 1.69 + 1.09 * j
            for t in range(13):
                a = 2.399 * t
                A = (x, 4.27, 0.74)
                B = (x + cos(a) * 0.21, 4.32 + sin(a) * 0.25, 1.34)
                C = (x + cos(a) * 0.64, 4.43 + sin(a) * 0.71, rnd.uniform(1.36, 1.98))
                D = (x + cos(a) * 0.26, 4.46 + sin(a) * 0.35, 1.49)
                quad(A, B, C, D, 0x334D2B)
                quad(D, C, B, A, 0x466436)
    if k == "K01":
        # Pilasters, fluted apron, lower window grilles and cornice modillions.
        for X in [0.14, 6.56, w - 0.16]:
            for v in [0, 0.059, 0.112]:
                bar(X + v, 0.093, 1.02, 0.032, 0.119, h - 1.44, 0xE6E0D3)
        for j in range(31):
            bar(0.14 + j * (w - 0.27) / 30, 0.136, h - 0.49, 0.135, 0.216, 0.18, ivory)
        for X in [1.37, 3.23, 5.12, 7.99]:
            for v in [-0.52, 0, 0.52]:
                bar(X + v, -0.05, 1.04, 0.042, 0.055, 3.31, 0xC2BDB2)
            bar(X, -0.05, 3.899, 1.13, 0.077, 0.061, 0xE4DED6)
        for j in range(3):
            x = 2.54 + j * 1.323
            box(x + 0.04, x + 1.279, 0.91, 0.984, 5.58, 6.12, 0xDAD7D0)
            lip(x, x + 1.32, 0.87, 6.07, 0.161, 0.085, ivory)
            for a in [0.12, 0.44, 0.76, 1.09]:
                bar(x + a, 0.991, 5.63, 0.041, 0.032, 0.39, 0xB9B4AB)
        for j in range(3):
            bar(1.03 + j * 2.85, 0.78, 0.018, 0.69, 0.68, 0.39, ivory)
    if k == "K02":
        for x in [6.96, 7.64, 8.31]:
            bar(x, -0.19, 0.21, 0.079, 0.071, 3.93, 0x252228)
        for j in range(12):
            bar(6.977 + 0.119 * j, -0.198, 0.42, 0.022, 0.077, 1.64, iron)
        for y in [1.05, 1.27]:
            bar(7.64, y, 0.129, 1.69, 0.24, 0.076, 0xB7AA9B)
        for X in [1.44, 4.36, 8.9]:
            bar(X, 1.65, 0.02, 0.64, 0.61, 0.51, ivory)
            bar(X, 1.65, 0.49, 0.71, 0.66, 0.061, 0xBEBBB1)
            pot(X, 1.65, 0.45, 0.297)
    if k == "K04":
        # Truss, menu cases and dark roll-down side screens.
        for x in [4.87, 6.6, 8.35]:
            box(x - 1.57, x, 10.13, 10.18, 0.94, 1.97, glass(0x484449))
            for j in range(4):
                p = x - 1.37 + j * 0.35
                tube((p, 10.18, 1.46), (p, 10.22, 1.46), 0.138, 0xB4A68C, 18, cap=True)
                tube(
                    (p, 10.22, 1.46),
                    (p, 10.23, 1.46),
                    0.093,
                    [0x664032, 0x76562C, 0x8E481C, 0x5D743D][j],
                    18,
                    cap=True,
                )
        sign(0.25, 2.56, 10.24, 1.08, 0.83, 0x443F3D, "CAFE", 0xC6BB8E)
    if k == "S01":
        # The small flag in the middle bay and the taller pole above the cornice.
        for X, Y, Z in [(3.63, 0.81, 6.86), (4.12, -0.17, 10.32)]:
            tube((X, Y, Z - 0.5), (X, Y, Z + 1.16), 0.021, steel)
            for j in range(9):
                col = 0x3B6094 if j % 2 == 0 else 0xD5D8E1
                box(X, X + 1.18, Y, Y + 0.009, Z + 0.229 + j * 0.094, Z + 0.323 + j * 0.094, col)
            box(X, X + 0.47, Y + 0.012, Y + 0.026, Z + 0.608, Z + 1.076, 0x3B6094)
            box(X + 0.19, X + 0.27, Y + 0.026, Y + 0.031, Z + 0.61, Z + 1.08, ivory)
            box(X, X + 0.47, Y + 0.026, Y + 0.031, Z + 0.81, Z + 0.88, ivory)
        for z0 in [z - 0.39, b.height - 0.53, 0.69]:
            box(0.01, w - 0.01, -0.013, 0.119, z0, z0 + 0.16, 0x8C6A56)
        for i in range(14):
            bar(i * 0.156, 0.17, 0.01, 0.094, 0.04, 9.71, 0x645540)
        staging(2.24, 0.26, 0.03, 11.27, 3)
    if k == "S03":
        for i in range(5):
            X = 3.27 + i * 1.94
            bar(X, 9.81, 0.17, 1.13, 0.052, 0.52, 0x212028)
            bar(X, 9.84, 0.402, 0.87, 0.021, 0.063, 0xD29C2B)
            for j in range(3):
                bar(X - 0.39 + j * 0.39, 9.79, 1.28, 0.187, 0.068, 0.73, [0xCC8B28, 0x3F2827, 0x97744D][j])
    if k == "K15a":
        # Twin dark fabric blinds, stainless grab rails and printed lower strip.
        for j in range(2):
            x = 1.01 + 2.42 * j
            box(x, x + 2.32, 12.26, 12.29, 0.236, 0.971, 0x565457)
            for z in [0.26, 0.95]:
                lip(x, x + 2.32, 12.296, z, 0.063, 0.039, iron)
            for a in [0.05, 2.26]:
                bar(x + a, 12.31, 0.224, 0.052, 0.039, 0.814, iron)
        letters("KAHVE", 2.17, 12.35, 0.47, 1.39, 0.221, 0x282729)
        for x in [1.0, 5.42, 8.98]:
            tube((x, 12.15, 2.74), (x, 8.68, 3.71), 0.029, steel)
            tube((x, 8.69, 2.82), (x, 8.68, 3.71), 0.037, iron)
    if k == "K06":
        # Close the angled splice inside the corner.
        box(0.02, 0.23, -3.1, -0.18, 0, b.height, old(0xB4A493))
    if k == "MU":
        # Match the foreground flagstaff pair, anchored to the museum pavement.
        for X in [w * 0.325, w * 0.462]:
            tube((X, 1.77, 0.06), (X, 1.77, h + 3.89), 0.093, steel, 18, 0.047)
            tube((X, 1.77, 0.06), (X, 1.77, 0.29), 0.177, 0x58585B, 18, 0.121, True)
            tube((X, 1.77, h + 3.81), (X, 1.77, h + 3.94), 0.084, 0xBE9358, 12, cap=True)
        flag(w * 0.325, 1.81, h + 1.39, 1.74, 2.41)
        for j in range(12):
            x = w * 0.462 + j * 0.091
            y = 1.765 + 0.061 * sin(j * 0.59)
            bar(x, y, h + 1.52 - 0.067 * j, 0.103, 0.058, 2.14, 0xD7D4CA if j != 10 else 0x934744)
        for j in range(4):
            bar(9.255, 0.375 - j * 0.093, 0.049 + j * 0.061, 1.91, 0.46, 0.076, 0xA09B93)
        bar(7.91, 0.036, 1.85, 0.46, 0.061, 0.344, 0x68442D)
        bar(15.48, 0.042, 2.13, 0.94, 0.044, 0.63, 0xD4D6CC)
        for j in range(29):
            for v in range(12):
                x = j * 0.64
                y = v * 0.695
                box(
                    x,
                    x + 0.635,
                    y,
                    y + 0.688,
                    0.006,
                    0.059,
                    shade(0x817F7B if j % 6 else 0x675F59, rnd.uniform(0.92, 1.02)),
                )
        palm(17.76, 2.08, 9.43, 0.324)
        palm(-3.61, 3.52, 8.81, 0.28)
        for j in range(2):
            bar(w * 0.31 + 0.72 + j * 0.68, 0.21, 0.71, 0.63, 0.058, 0.44, 0x392D27)
        # Stone blocks below the sills have harder, darker base courses.
        lip(0, 8.13, 0.002, 0.84, 0.072, 0.11, 0xA39F9B)
        lip(10.36, w, 0.002, 0.84, 0.072, 0.11, 0xA39F9B)
    if k in ("K11", "K15a", "S03"):
        # Exposed returns, behind the visible fenestration.
        for j in range(3):
            p = 0.06 - j * 0.22
            tube((p, -0.91, 3.44), (p, -0.91, 5.32), 0.032, steel, 10)
    if k == "P07":
        # Broken edge of masonry clearly visible next to the scaffold.
        for i in range(32):
            for j in range(7):
                x = -0.01 - 0.039 * rnd.random()
                box(
                    x,
                    0.16,
                    -4.09 + j * 0.53,
                    -3.574 + j * 0.53,
                    0.46 * i,
                    0.46 * i + 0.451,
                    shade(old(0x896C55), rnd.uniform(0.85, 1.19)),
                )
        for i in range(46):
            x = rnd.uniform(0.2, w * 0.61)
            z = rnd.uniform(3.03, b.height - 0.59)
            bar(x, 0.079, z, rnd.uniform(0.17, 0.67), 0.059, 0.22, rnd.choice([0x684E3F, 0x9C8470, 0x735C54]))
    if k == "P06":
        for x in [1.0, 2.66, 4.3, 5.86, 7.53, 9.07, 10.62]:
            box(x, x + 1.38, 7.76, 7.82, 0.28, 0.81, 0x745343)
            for i in range(3):
                bar(x + 0.22 + i * 0.42, 7.85, 0.34, 0.25, 0.069, 0.32, [0xB7A898, 0x717055, 0xE2CD89][i])


def returns(b):
    """Only the wall portions exposed between adjacent streets."""
    w = b.width
    h = b.height
    if b.code in ["S11", "K15a", "K10", "K14", "S03", "K04", "S07", "C08", "C06", "P09", "N05"]:
        side = {
            "S11": (0, 10.24),
            "K15a": (0, 13.6),
            "K10": (w, 12.1),
            "K14": (w, 12.7),
            "S03": (0, 4.6),
            "K04": (w, 11.44),
            "S07": (w, 5.64),
            "C08": (w, 11.6),
            "C06": (w, 9.73),
            "P09": (0, 7.1),
            "N05": (w, 9.4),
        }
        x, length = side[b.code]
        s = -1 if x == 0 else 1
        col = old(0xAAA199 if b.code != "K15a" else 0xB6A18E)
        bar(x - s * 0.095, -length * 0.5 - 0.16, 0.03, 0.127, length, h - 0.08, col)
        # Glazed side sections and parapet returns at the visible corners only.
        if b.code in ("K15a", "K10", "K14", "K04", "C06", "S11"):
            z = b.ground
            for i, H in enumerate(b.levels):
                for j in range(int(length / 3.17)):
                    y = -1.93 - j * 3.17
                    bar(x, y, z + 0.86, 0.085, 1.21, 1.46, glass(0x6C7880))
                    for X in [-0.61, 0, 0.61]:
                        bar(x + 0.034 * s, y + X, z + 0.85, 0.074, 0.056, 1.49, ivory)
                    bar(x + 0.043 * s, y, z + 0.79, 0.13, 1.36, 0.071, ivory)
                if b.code in ("K15a", "K10", "K14", "S11") and i in [0, 3, 5]:
                    bar(x + 0.163 * s, -2.87, z + 0.36, 0.38, 0.85, 0.59, 0xBAB5A7)
                    for j in range(9):
                        bar(x + 0.36 * s, -2.87, z + 0.41 + j * 0.053, 0.04, 0.66, 0.026, 0x787772)
                z += H
    if b.code == "N01":
        # The steel hopper and its wheeled site store on the curb.
        x = 16.95
        y = 21.56
        box(x - 1.64, x + 1.64, y - 1.12, y + 1.14, 0.31, 1.86, old(0x90897E))
        for X in [x - 1.62, x - 1.26, x + 1.26, x + 1.62]:
            bar(X, y + 1.14, 0.09, 0.092, 0.11, 1.88, steel)
        for Z in [0.31, 1.85]:
            bar(x, y + 1.14, Z, 3.37, 0.126, 0.087, steel)
        for X in [x - 1.38, x + 1.38]:
            tube((X, y + 0.78, 0.2), (X, y + 1.09, 0.2), 0.19, iron, 20, cap=True)
        for i in range(37):
            X = 12.26 + 0.141 * i
            bar(X, 17.81, 0.13, 0.139, 0.044, 2.51, shade(0xB4B6B8, 1 if i % 2 else 0.91))
        for X in (12.24, 17.51):
            bar(X, 17.83, 0.12, 0.119, 0.125, 2.61, steel)
        lip(12.21, 17.54, 17.78, 2.59, 0.174, 0.086, 0x767776)
        for X in [13.16, 13.89]:
            bar(X, 17.89, 0.89, 0.596, 0.055, 0.81, glass(0x808886))
        sign(13.91, 15.81, 17.95, 0.744, 0.91, 0xDFDED7)
        # Slats around the near left edge of the construction pit.
        for i in range(23):
            x = 5.02 + 0.221 * i
            bar(
                x,
                15.22,
                0.08,
                0.218,
                0.14,
                1.59 + rnd.uniform(-0.035, 0.048),
                shade(old(0xC59964), rnd.uniform(0.85, 1.08)),
            )
    if b.code == "N02":
        drain(w - 0.22, 0.089, 0.01, h, 0x4C4944)
    if b.code == "P06":
        # Paired service columns visible on each balcony.
        for i in range(7):
            for x in [3.58, 5.46]:
                ac(x, 0.454, b.ground + i * 3.22 + 0.22)
        for x in [4.32, 4.65]:
            drain(x, 0.319, 5.71, h, 0x4D4943)


def palm(x, y, h, r):
    tube((x, y, 0.06), (x, y, h), r, old(0x786453), 14, r * 0.66)
    for j in range(int(h / 0.33)):
        a = j * 0.33
        tube((x, y, a), (x, y, a + 0.055), r * (1.05 - a / h * 0.34), 0x5E503D, 12)
    for i in range(19):
        a = i * 2.399
        d = cos(a)
        e = sin(a)
        factor = min(1, h * 0.28)
        length = rnd.uniform(2.02, 3.12) * factor
        rise = rnd.uniform(0.76, 1.73) * factor
        drop = rnd.uniform(0.92, 1.87) * factor
        tone = rnd.choice([0x294728, 0x384F28, 0x47562A, 0x5B6230, 0x546929])

        def pt(t, w):
            m = length * t
            return x + d * m + w * e, y + e * m - w * d, h + rise * t * 2 - drop * t * t * 1.49 - abs(w) * 0.84

        for j in range(23):
            p = j / 23
            for s in [-1, 1]:
                v = (0.026 + 0.43 * sin(p * pi)) * s * factor * (0.84 + 0.17 * sin(j * 74 + i * 39))
                q = [pt(p, 0), pt(p + 0.046, 0), pt(p + 0.115, v * 0.88), pt(p + 0.097, v)]
                quad(*q, tone)
                quad(*reversed(q), shade(tone, 0.69))


def crown(x, y, h, R):
    tube((x, y, 0.04), (x, y, h), 0.176, 0x645244)
    for j in range(17):
        a = 2.398 * j
        r = R * rnd.uniform(0.28, 0.92)
        X = x + r * cos(a)
        Y = y + r * sin(a)
        H = h + R * rnd.uniform(-0.46, 0.92)
        tube((x, y, h * 0.54), (X, Y, H), 0.078, 0x594736, 6, 0.031)
        for k in range(9):
            t = 2.393 * k
            Z = H + rnd.uniform(-0.37, 0.5) * R
            A = (X + cos(t) * 0.31 * R, Y + sin(t) * 0.31 * R, Z - 0.46 * R)
            B = (A[0], A[1], Z)
            C = (A[0], A[1], Z + 0.34 * R)
            col = rnd.choice([0x324D27, 0x344828, 0x293D1D, 0x3D5225, 0x50632C])
            tube(A, B, 0.04, shade(col, 0.8), 6, 0.37 * R)
            tube(B, C, 0.37 * R, col, 6, 0.04)


def square_ground(i):
    # The two panoramas see different sides of the tree belt around the square.
    n = 180 if i == 8 else 164
    edge = 18.6 if i == 8 else 3.65
    for j in range(-45, 52):
        for k in range(-19, 1):
            x = j * 1.65
            y = edge + k * 1.65
            box(x, x + 1.643, y - 1.65, y - 0.006, 0.032, 0.081, shade(0x8F8E8D, rnd.uniform(0.925, 1.018)))
    if i == 9:
        for j in range(-112, 158):
            x = j * 0.46
            for k in range(7):
                y = edge + k * 0.312
                box(x, x + 0.455, y, y + 0.311, 0.03, 0.079, 0x524C46 if (j + k) % 2 else 0xA29789)
    if i == 8:
        box(-26, 9.1, -37, -13.2, 0.083, 0.174, 0x45652C)
        box(16.7, 34, -35, -18.9, 0.083, 0.174, 0x43602D)
        box(8.99, 16.74, -29, -16, 0.087, 0.141, 0x98918C)
        for j in range(7):
            pot(8.76, -16.2 - j * 1.05, 0.178, 0.29)
            pot(17.1, -19.54 - j * 1.05, 0.178, 0.32)
        for x in [4.36, 6.27]:
            tube((x, -16.56, 0.13), (x, -16.56, 10.5), 0.045, steel)
            tube((x, -16.56, 0.13), (x, -16.56, 0.33), 0.126, steel)
        for k in range(59):
            x = -26 + k * 0.39
            bar(x, -13.23, 0.174, 0.39, 0.53, 0.19, rnd.choice([0x902039, 0xAB2141, 0x922636]))

    for key, b in faces.items():
        if not key.startswith("C") or i not in b.views:
            continue
        yaw, d, l, r, s = b.views[i]
        angle = radians(yaw - n)

        def at(t, a):
            return ((d - a) * sin(angle) + t * cos(angle), -(d - a) * cos(angle) + t * sin(angle))

        if key in ("C02", "C03", "C06", "C07", "C08", "C01", "C04"):
            count = int((r - l) / 9) + 1
            for j in range(count):
                x, y = at(l + (r - l) * (j + 0.46) / count, rnd.uniform(5, 9))
                if key in ("C04", "C01", "C07", "C06"):
                    crown(x, y, 4.63 if i == 9 else 5.46, 2.46 if i == 9 else 3.21)
                elif key in ("C02", "C03", "C08") or j % 2:
                    palm(x, y, rnd.uniform(8.6, 12.3), 0.31)
            if key in ("C04", "C07"):
                for j in range(2):
                    x, y = at(l + (r - l) * (0.3 + 0.53 * j), 11.63)
                    palm(x, y, 10.9 + j, 0.32)
    # Low hedges beneath the hotel, between the tower and the square.
    d = 52 if i == 8 else 68
    for j in range(19):
        a = radians(162 + j * 3.98 - n)
        x = d * sin(a)
        y = -d * cos(a)
        bar(x, y, 0.02, 4.94, 3.93, 1.33, 0x3C4925)
        if j % 2 == 0 or 8 <= j <= 14:
            crown(x, y, 3.16 if i == 9 else 3.53, 2.19 if i == 9 else 2.86)
        if j % 5 == 2:
            palm(x + 1.18, y + 0.57, 10.09, 0.32)
    return n


def jetty(b):
    if b.code in ("C09", "C10"):
        w = b.width
        box(-2.16, w + 1.7, -8.5, 3.27, -2.33, 0.072, old(0x696863))
        box(-2.27, w + 1.83, -8.6, 3.34, -0.16, 0.09, 0xC7BA9D)
        for i in range(11):
            x = -1.73 + (w + 2.94) * i / 10
            tube((x, 3.37, -1.54), (x, 3.37, 0.19), 0.162, iron, 12)
        if b.code == "C10":
            box(-54, 1.1, -2.7, 0.82, -0.88, 0.116, 0x6B6655)
            box(-53.7, 0.79, -2.21, 0.78, 2.8, 3.06, 0x97735B)
            for j in range(18):
                bar(-53 + j * 3, 0.56, 0, 0.23, 0.23, 2.81, 0x716146)


def threshold(shot):
    # Local paving extends from the shop thresholds to the turning point in
    # the film. It has no navigation data, physical material or colliders.
    yaw, left, right, a, b = {
        1: (-175, -6.1, -1.85, -7.9, -0.3),
        3: (-177, -0.94, 2.98, -2.1, 4.55),
        4: (-179, -1.25, 3.12, -4.48, 6.72),
        5: (-179, -5.28, -0.23, -6.32, 0.58),
        6: (-177, 0.91, 4.38, -0.24, 5.8),
    }[shot]
    # No curb cuts in the large-format walking street.
    walk = shot == 5
    start = -5.5 if shot in (3, 4) else -2.61
    box(a - 1.14, b + 0.91, -45, start, 0.005, 0.054, old(0x524E48))
    n = 9 if walk else 17
    step = (right - left) / n
    length = 0.65 if walk else 0.198
    for j in range(int((45 + start) / length)):
        y = start - length * j
        for k in range(n):
            x = left + step * k
            z = rnd.uniform(0.061, 0.078)
            col = shade(old(0x847D76 if walk else 0x78716B), rnd.uniform(0.77, 1.18))
            box(x + 0.003, x + step - 0.004, y - length + 0.007, y - 0.001, 0.04, z, col)
    for m, (x, X) in enumerate([(a - 0.83, left), (right, b + 0.91)]):
        for j in range(69):
            y = start - 0.56 * j
            for k in range(4):
                v = x + (X - x) * k / 4
                box(
                    v + 0.003,
                    v + (X - x) / 4 - 0.005,
                    y - 0.554,
                    y - 0.001,
                    0.01,
                    0.084 if walk else 0.142,
                    shade(0x978F85, rnd.uniform(0.94, 1.07)),
                )
        if not walk:
            x = right + 0.21 if m else left - 0.21
            for k in range(18):
                y = start - 0.58 - k * 1.97
                col = 0x1A3F8A if shot != 6 else 0x972F23
                tube((x, y, 0.146), (x, y, 0.89), 0.061, col, 12, cap=True)
                tube((x, y, 0.146), (x, y, 0.204), 0.106, col, 12)
                tube((x, y, 0.755), (x, y, 0.799), 0.063, 0xD7D7D7, 12)
                tube((x, y, 0.827), (x, y, 0.855), 0.064, 0xBD6251, 12)
    if shot == 1:
        box(-1.51, 12.45, -23, -3.73, 0.037, 0.121, old(0x877765))
        for j in range(51):
            x = rnd.uniform(-1.21, 4.81)
            y = rnd.uniform(-13.42, -8.58)
            tube(
                (x, y, 0.114),
                (x + 0.06, y, rnd.uniform(0.159, 0.51)),
                rnd.uniform(0.09, 0.32),
                shade(old(0x857460), rnd.uniform(0.71, 1.26)),
                6,
                0.05,
                True,
            )
        for j in range(5):
            x = 7.71 + j * 0.59
            for k in range(5):
                bar(x, -8.35, 0.127 + k * 0.135, 0.093, 0.09, 0.135, 0xDBC850 if k % 2 == 0 else 0x806962)
        for x in [-1.13, 13.74]:
            bar(x, -16.9, 0.12, 0.54, 0.54, 0.78, 0x67564A)
    if shot == 3:
        for x, y in [(16.37, -10.67), (22.28, -10.29), (31.87, -10.14), (39.73, -10.42)]:
            palm(x, y, 9.86, 0.26)
        for x, y in [(15.9, -9.4), (18.2, -9.4)]:
            palm(x, y, 1.31, 0.184)
        for k in range(7):
            x = -1.72
            y = -9.21 - k * 2.43
            bar(x, y, 0.14, 0.09, 0.09, 0.674, iron)
            bar(x, y, 0.812, 0.687, 1.1, 0.049, 0x81593D)
        # Two blue street blades, with no transcribed storefront marks.
        tube((4.61, -8.69, 0.04), (4.61, -8.69, 3.36), 0.042, steel)
        for i in range(3):
            bar(4.56, -8.63, 2.48 + i * 0.213, 0.69, 0.074, 0.192, 0x1F4394)
    elif shot == 4:
        for x, y in [(9.6, -11), (12.7, -10.92), (17.42, -11.09)]:
            palm(x, y, 1.61, 0.194)
    elif shot == 5:
        for X in [-5.55, -3.29, -1.06]:
            for j in range(13):
                bar(X, -3.71 - j * 0.53, 0.081, 0.55, 0.481, 0.004, 0x867566)
    elif shot == 6:
        palm(9.73, -10.72, 9.44, 0.31)
        palm(18.96, -10.33, 9.82, 0.31)
        palm(-21.26, -10.82, 11.21, 0.28)
        for j in range(3):
            x = -5.0 - j * 1.54
            for X in [x, x + 0.88]:
                tube((X, -14.16, 0.27), (X, -13.98, 0.27), 0.251, 0x1F2028, 21, cap=True)
                tube((X, -13.98, 0.27), (X, -13.95, 0.27), 0.143, steel, 17, cap=True)
            bar(x + 0.48, -14.06, 0.31, 1.21, 0.46, 0.34, 0x23283A)
            tube((x + 0.94, -14, 0.39), (x + 0.78, -14, 1.14), 0.075, iron, 10)
            bar(x + 0.79, -14, 1.1, 0.12, 0.62, 0.044, iron)
    return yaw
