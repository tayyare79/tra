"""Foreground at the recorded street edges. All geometry is non-colliding."""

from itertools import pairwise
from math import cos, pi, sin

import numpy as np
from atolye import (
    ac,
    along,
    arc,
    bar,
    box,
    buf,
    cable,
    drain,
    glass,
    iron,
    ivory,
    letters,
    line,
    lip,
    old,
    pane,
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
from yuzey import layout


def dock():
    # Parked in the opening between the two terraces. Camera-facing
    # headlights alternate with rear lights as on the Pasaport stretch.
    for x, y, facing, paint in [
        (-10.86, 4.89, pi, 0xF7F7F3),
        (-7.54, 4.76, 0.0, 0xD1D5D8),
        (-4.34, 5.19, pi, 0x2A2A2C),
        (0.61, 4.99, 0, 0xE7E7E5),
        (4.06, 4.24, pi, 0x262426),
    ]:
        parked(x, y, facing, paint)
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
    for x in [-35.9, -16.3, 15.24, 27.23, 48.42, 69.48, 90.66]:
        d = 12.89
        tube((x, d, 0.071), (x, d, 6.1), 0.071, iron, 16, 0.043)
        bar(x, d, 0.069, 0.33, 0.33, 0.17, iron)
        for s, H in [(1, 5.29), (-1, 5.94)]:
            tube((x, d, H), (x, d + s * 1.43, H + 0.13), 0.036, iron)
            y = d + s * 1.46
            tube((x, y, H + 0.065), (x, y, H + 0.17), 0.25, 0x34333B, 24, 0.157, True)
            tube((x, y, H + 0.052), (x, y, H + 0.065), 0.226, ivory, 24, cap=True)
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
        # The yellow panels are set into a dark continuous shop fascia.
        sign(0.1, 10.08, 0.22, 2.72, 0.76, 0x52322B)
        sign(0.38, 5.88, 0.257, 2.82, 0.54, 0xF6C344, "FIRIN", 0x57341F)
        for j in range(2):
            path = arc(7.97, 0.264 + 0.018 * j, 3.08, 1.56 - j * 0.11, 0.326 - j * 0.04)
            for a, tip in pairwise(path):
                v = (7.97, a[1], 3.08)
                quad(tip, a, v, v, [0xAC6A23, 0xFFCC47][j])
        letters("CAFE", 7.97, 0.31, 2.985, 1.84, 0.21, 0x69371C)
        for j in range(19):
            x = j * 2.11
            bar(x, 0.064, 0.09, 0.119, 0.14, 2.62, 0x7C5142)
            if j < 5:
                for row in range(3):
                    bar(x + 1, -0.044, 0.38 + row * 0.36, 1.89, 0.13, 0.058, 0x9A6335)
                    for col in range(6):
                        bar(
                            x + 0.26 + col * 0.30,
                            -0.038,
                            0.44 + row * 0.36,
                            0.21,
                            0.112,
                            0.214,
                            rnd.choice([0xC99759, 0xECD098, 0xAC6A3F]),
                        )
        for j, color in enumerate([0x9B5943, 0xE0C79B, 0x6A4F47, 0x87583E, 0xB29266]):
            sign(10.12 + j * 6.15, 16.11 + j * 6.15, 0.21, 2.84, 0.51, color)
        for j in (1, 3):
            ac(8.67, 0.03, 3.69 + 3.04 * j)
        for j in range(2):
            cable(10.1, 0.21, 3.69 + j * 0.18, 31.23, 0.24, 4.27, 0.56)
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
            tube(
                (x, 0.397, h + 0.05),
                (x, -0.68, h + 0.35),
                0.059,
                rnd.choice((0xA65037, 0xBF684B, 0xB95E42)),
                8,
            )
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
        # Pilasters and cornice modillions flanking the projecting bay.
        palm(3.86, 3.22, 10.36, 0.241)
        for X in [0.14, 6.56, w - 0.16]:
            for v in [0, 0.059, 0.112]:
                bar(X + v, 0.093, 1.02, 0.032, 0.119, h - 1.44, 0xE6E0D3)
        for j in range(31):
            bar(0.14 + j * (w - 0.27) / 30, 0.136, h - 0.49, 0.135, 0.216, 0.18, ivory)
        for j in range(3):
            bar(1.03 + j * 2.85, 0.78, 0.018, 0.69, 0.68, 0.39, ivory)
    if k == "K02":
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
        # The pale return and narrow edge of the wing directly behind the two flags.
        box(-11.93, 6.11, -7.18, -6.84, 0.06, 15.97, old(0xDFDDD0))
        for floor in range(5):
            z0 = 3.09 * floor + 0.67
            for x in [-10.63, -7.91, 4.69]:
                bar(x, -6.75, z0, 1.59, 0.19, 1.79, 0x74787D)
                bar(x, -6.62, z0, 0.071, 0.11, 1.79, ivory)
                lip(x - 1.11, x + 1.11, -6.86, z0 - 0.17, 0.48, 0.19, ivory)
        lip(-11.94, 6.23, -7.11, 15.94, 0.68, 0.28, 0xC7BEAC)
        # The small flag in the middle bay and the taller pole above the cornice.
        for X, Y, Z in [(3.43, 1.26, 6.01), (4.12, -0.17, 11.86)]:
            tube((X, 0 if Y > 0 else -0.17, 5.61 if Y > 0 else h - 0.29), (X, Y, Z + 0.62), 0.039, steel)
            tube((X, Y, Z - 1.02), (X, Y, Z + 1.16), 0.038, steel)
            for j in range(9):
                col = 0x3B6094 if j % 2 == 0 else 0xD5D8E1
                box(X, X + 1.18, Y, Y + 0.009, Z + 0.229 + j * 0.094, Z + 0.323 + j * 0.094, col)
            box(X, X + 0.47, Y + 0.012, Y + 0.026, Z + 0.608, Z + 1.076, 0x3B6094)
            box(X + 0.19, X + 0.27, Y + 0.026, Y + 0.031, Z + 0.61, Z + 1.08, ivory)
            box(X, X + 0.47, Y + 0.026, Y + 0.031, Z + 0.81, Z + 0.88, ivory)
        tube((4.43, 0.17, 5.46), (4.73, 1.16, 7.99), 0.032, steel)
        for j in range(16):
            u = j / 16
            bar(4.6 + u, 1.19 + 0.076 * sin(u * 6.7), 6.88 - u * 0.28, 0.074, 0.062, 0.966, 0x283E81)
        for z0 in [z - 0.39, b.height - 0.53, 0.69]:
            box(0.01, w - 0.01, -0.013, 0.119, z0, z0 + 0.16, 0x8C6A56)
        for i in range(14):
            bar(i * 0.156, 0.17, 0.01, 0.094, 0.04, 9.71, 0x645540)
        staging(1.48, 0.26, 0.03, 11.27, 3, left=-0.53)
        # Only the visible stepped strip to the left of the scaffold.
        with along(-22.67, -0.98, -0.24, -0.14) as width:
            for j, top in enumerate((14.08, 17.21, 19.57)):
                a = width * j / 3
                r = width * (j + 1) / 3
                box(a, r, -0.81, -0.35, 0, top, old(0xAAA08D))
                pane(a, r, -0.157, 0.17, 3.16, 6, glass(0x25272B), iron, 0, False)
                sign(a, r, 0.17, 2.89, 0.59, (0x875B4F, 0xFAF4EA, 0x374551)[j])
                for i in range(3 + j):
                    floor = 3.47 + 3.17 * i
                    pane(
                        a + 0.24,
                        r - 0.24,
                        -0.196,
                        floor + 0.34,
                        floor + 2.79,
                        5,
                        glass(0x515459),
                        ivory,
                        0,
                        False,
                    )
                    box(a, r, -0.38, 0.79, floor, floor + 0.472, ivory)
                    for m in range(4):
                        tube((a, 0.72, floor + 0.55 + 0.17 * m), (r, 0.72, floor + 0.55 + 0.17 * m), 0.023, steel)
                    for m in range(6):
                        bar(a + 0.19 + m * (r - a - 0.38) / 5, 0.709, floor, 0.037, 0.044, 1.042, iron)
                    if i % 2 == 0:
                        box(
                            r - 2.87,
                            r - 0.11,
                            0.28,
                            0.36,
                            floor + 1.31,
                            floor + 3.15,
                            0x79554A if i == 2 else 0xC9B696,
                        )
                lip(a, r, -0.26, top, 1.113, 0.276, ivory)
                # The oblique view exposes the ends of the slabs and the
                # taller white party wall beside the scaffold.
                box(r - 0.229, r, -0.529, 0.74, 3.37, top, 0xD7D6CB)
                box(r - 0.56, r - 0.01, -0.7, 0.03, 0, 3.41, 0x847D76)
                if j == 2:
                    box(r - 0.366, r, -6.57, -0.466, 3.37, top, 0xE7E6DE)
                    for floor in range(5):
                        z0 = 4.44 + 3.15 * floor
                        bar(r + 0.007, -1.91, z0, 0.054, 1.04, 1.33, 0x555450)
                        bar(r + 0.056, -1.91, z0, 0.077, 0.064, 1.33, ivory)
                        bar(r + 0.062, -1.91, z0 - 0.123, 0.208, 1.25, 0.123, ivory)
                    bar(r - 0.19, -3.48, top, 0.57, 6.18, 0.273, 0xC8C5B6)
            palm(width - 4.36, 2.14, 8.08, 0.279)
            palm(width - 12.83, 2.66, 9.73, 0.243)
    if k == "S03":
        for i in range(4):
            x = 2.26 + i * 2.81
            for j in range(3):
                bar(x + 0.29 * j, 4.67, 1.28, 0.194, 0.044, 0.548, [0xCD8D24, 0x352C2C, 0x9B764B][j])
        for x in [1.11, 4.24, 8.37]:
            sign(x, x + 2.32, 0.085, 2.54, 0.51, 0xEFB53A, "KAHVE", 0x392C24)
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
            # Satin finish on the tapered upper shaft keeps its outline
            # against sunlit clouds at the replay's output resolution.
            for i in range(8):
                a = 0.05 + (h + 3.84) * i / 8
                b_top = 0.05 + (h + 3.84) * (i + 1) / 8
                tube((X, 1.77, a), (X, 1.77, b_top), 0.096 - 0.004 * i, 0x60646B, 16, 0.092 - 0.004 * i)
                if i in (0, 3, 6):
                    tube((X, 1.77, b_top - 0.062), (X, 1.77, b_top + 0.026), 0.108 - 0.004 * i, steel)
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
        palm(-6.48, 3.52, 8.31, 0.21)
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
    if k == "S11":
        # The little facades along the curve are visible beyond the last full corner.
        for j, (x0, x1, top) in enumerate(
            [(w, w + 8.12, 21.21), (w + 8.12, w + 20.27, 18.51), (w + 20.27, w + 32.67, 15.79)]
        ):
            f = (x1 + x0) * 0.5
            bar(f, 0.29 * j, 0, x1 - x0, 0.58, top, [0xDBCDBA, 0xC0C2B9, 0xBEB4A2][j])
            for u in range(3):
                x = x0 + (u + 0.5) * (x1 - x0) / 3
                bar(x, 0.29 * j + 0.31, 0.04, (x1 - x0) * 0.301, 0.15, 2.83, 0x393531)
                for m in range(3, int(top) - 2, 3):
                    bar(x, 0.29 * j + 0.32, m + 0.87, (x1 - x0) * 0.254, 0.16, 1.76, 0x716D66)
                    bar(x, 0.29 * j + 0.41, m + 0.38, (x1 - x0) * 0.321, 0.26, 0.56, ivory)
    if k == "S07":
        # Rotate only the two end-panel inscriptions towards the museum.
        offset = len(buf)
        for i, word in enumerate(["CAFE", "KAHVE", "CAFE"]):
            letters(word, 0.0, 0.025, 0.27, 1.36, 0.43, 0xE7D4B9)
            points = np.frombuffer(buf, dtype=layout, offset=offset)["p"]
            points[:, :, 0], points[:, :, 1] = w - 1.05 + points[:, :, 1], 1.99 + 3.2 * i - points[:, :, 0]
            del points
            offset = len(buf)
    if k == "P07":
        # Broken edge of masonry clearly visible next to the scaffold.
        for i in range(int(h / 0.46)):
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


def returns(b):
    """Only the wall portions exposed between adjacent streets."""
    w = b.width
    h = b.height
    if b.code in ["S11", "K15a", "K10", "K14", "S03", "K04", "S07", "C08", "C06", "N05"]:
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
            "N05": (w, 9.4),
        }
        x, length = side[b.code]
        s = -1 if x == 0 else 1
        col = old({"K15a": 0xB6A18E, "N05": 0x7A7D80}.get(b.code, 0xAAA199))
        if b.code == "N05":
            for i in range(8):
                bar(x, -length / 2 - 0.16, i * h / 8, 0.054, length, 0.239, old(0x898D91))
        # The side stops at the spring of the sloped penthouse.
        if b.code == "C06":
            h -= b.levels[-1]
        bar(x - s * 0.095, -length * 0.5 - 0.16, 0.03, 0.127, length, h - 0.08, col)
        # Glazed side sections and parapet returns at the visible corners only.
        if b.code in ("K15a", "K10", "K14", "K04", "C06", "S11"):
            z = b.ground
            for i, H in enumerate(b.levels):
                if z + H > h + 0.01:
                    break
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
        # Vent in the access hatch, edge hinges and drainage on the site unit.
        box(14.86, 15.77, 17.81, 17.913, 0.307, 1.402, old(0xB2B3B5))
        for j in range(10):
            lip(15.02, 15.58, 17.906, 0.539 + j * 0.067, 0.074, 0.038, 0x606368, 3)
        for X in [12.41, 13.64, 16.98, 17.42]:
            bar(X, 17.903, 0.186, 0.077, 0.096, 2.37, old(0xA7A59B))
            for H in [0.398, 2.13]:
                bar(X, 17.961, H, 0.114, 0.039, 0.173, steel)
        cable(14.68, 17.93, 2.54, 14.27, 17.938, 0.461, 0.402, iron, 0.022)
        box(15.78, 16.74, 16.96, 17.79, 2.661, 3.184, 0x764737)
        for j in range(8):
            line(arc(16.75 + j * 0.053, 17.634, 2.749, 0.43, 0.33, n=24), 0.029, iron, 7)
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
        palm(11.71, 4.97, 14.16, 0.284)
        # Thin strip of the remote apartment seen between the hopper and wall.
        with along(-15.17, -2.6, 1.02, -2.1) as length:
            for j in range(10):
                H = 7.74 + 2.99 * j
                box(0, length, -0.61, 0.022, H, H + 0.81, ivory)
                pane(0, length, -0.116, H + 0.78, H + 2.99, 8, glass(0x6E7880), ivory, 0, False)
            box(0, length, -0.41, 0.13, 0, 7.79, old(0xABA69F))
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
    for i in range(27 if h > 9 else 19):
        a = i * 2.399
        d = cos(a)
        e = sin(a)
        factor = min(1, h * 0.28)
        length = rnd.uniform(2.02, 3.12) * factor
        rise = rnd.uniform(0.76, 2.39 if h > 9 else 1.73) * factor
        drop = rnd.uniform(0.92, 2.31 if h > 9 else 1.87) * factor
        tone = rnd.choice([0x294728, 0x384F28, 0x47562A, 0x5B6230, 0x546929])

        def pt(t, w, length=length, d=d, e=e, rise=rise, drop=drop):
            m = length * t
            return (
                x + d * m + w * e,
                y + e * m - w * d,
                h + rise * t * 2 - drop * t * t * 1.49 - abs(w) * 0.84,
            )

        for j in range(23):
            p = j / 23
            for s in [-1, 1]:
                v = (0.026 + 0.43 * sin(p * pi)) * s * factor * (0.84 + 0.17 * sin(j * 74 + i * 39))
                q = [pt(p, 0), pt(p + 0.046, 0), pt(p + 0.115, v * 0.88), pt(p + 0.097, v)]
                quad(*q, tone)
                quad(*reversed(q), shade(tone, 0.69))


def crown(x, y, h, R, rounded=False):
    tube((x, y, 0.04), (x, y, h), 0.176, 0x645244)
    # Unequal clusters, with leaf sprays around their silhouette.
    for j in range(23 if rounded else 15):
        a = 2.398 * j
        r = R * rnd.uniform(0.19, 0.89)
        X, Y = x + r * cos(a), y + r * sin(a)
        H = h + R * (rnd.uniform(0.04, 0.68) - 0.57 * (r / R) ** 2)
        if rounded:
            # Keep the canopy high in the centre, with a low skirt of foliage.
            H = h + R * (0.69 - (r / R) ** 2 + rnd.uniform(-0.43, 0.047))
        tube((x, y, h * 0.51), (X, Y, H), 0.066, 0x594736, 7, 0.023)
        for k in range(6):
            t = 2.393 * k
            Z = H + rnd.uniform(-0.27, 0.32) * R
            u, v = X + cos(t) * 0.31 * R, Y + sin(t) * 0.31 * R
            col = rnd.choice([0x263E22, 0x2C391B, 0x1F3217, 0x263A1B, 0x354820])
            if rounded:
                col = rnd.choice([0x182815, 0x1D2916, 0x142010, 0x2B331B, 0x1F301C])
            size = R * rnd.uniform(0.32, 0.48)
            prev = None
            for z0, rad in [(-0.91, 0.07), (-0.46, 0.79), (0.17, 1), (0.69, 0.67), (0.99, 0.09)]:
                ring = []
                for m in range(8):
                    ang = m * pi / 4
                    d = rad * size * rnd.uniform(0.82, 1.18)
                    ring.append((u + cos(ang) * d, v + sin(ang) * d, Z + (z0 + rnd.uniform(-0.13, 0.13)) * size))
                if prev:
                    for m in range(8):
                        quad(prev[m - 1], prev[m], ring[m], ring[m - 1], shade(col, rnd.uniform(0.91, 1.08)))
                prev = ring
            for m in range(14):
                phi = m * 2.4
                dx, dy = cos(phi) * size, sin(phi) * size
                a1 = (u + dx * 0.87, v + dy * 0.87, Z + size * rnd.uniform(-0.48, 0.71))
                a2 = (a1[0] + 0.43 * dx, a1[1] + 0.43 * dy, a1[2] + 0.23 * size)
                b1 = (a1[0] + 0.21 * dx - 0.16 * dy, a1[1] + 0.21 * dy + 0.16 * dx, a1[2] + 0.21 * size)
                b2 = (a1[0] + 0.21 * dx + 0.11 * dy, a1[1] + 0.21 * dy - 0.11 * dx, a1[2] + 0.07 * size)
                quad(a1, b2, a2, b1, shade(col, 1.24))
                quad(a1, b1, a2, b2, col)


def parked(x, y, angle, tone):
    start = len(buf)
    sedan(0, 2.21, tone)
    v = np.frombuffer(buf, dtype=layout, offset=start)["p"]
    cs, sn = cos(angle), sin(angle)
    X, Y = v[:, :, 0].copy(), v[:, :, 1].copy()
    v[:, :, 0] = x + X * cs - Y * sn
    v[:, :, 1] = y + X * sn + Y * cs


def pier_light(x, y, height):
    # Slender metal mast with the ribs opening into a crown above the quay.
    # The visible foot belongs to the quay even if the base map ends early.
    tube((x, y, -1.33), (x, y, 0.17), 2.13, 0x746E64, 16, cap=True)
    tube((x, y, 0.17), (x, y, 0.314), 2.19, 0xB9B1A2, 16, cap=True)
    tube((x, y, 0.287), (x, y, 0.64), 0.796, 0x6D5944, 20, 0.67, True)
    tube((x, y, 0.31), (x, y, height - 2.17), 0.431, 0x504230, 18, 0.394)
    for j in range(12):
        a = pi * j / 6
        profile = [
            (0.528, 0.285),
            (0.509, height - 2.99),
            (0.631, height - 2.11),
            (0.98, height - 1.13),
            (1.67, height - 0.347),
            (1.89, height - 0.127),
        ]
        line([(x + r * cos(a), y + r * sin(a), h) for r, h in profile], 0.059, 0x98764D)
        tube(
            (x + 1.37 * cos(a), y + 1.37 * sin(a), height - 0.89),
            (x + 1.37 * cos(a), y + 1.37 * sin(a), height - 0.64),
            0.181,
            0x483D39,
            12,
            0.127,
            True,
        )
    for z, r in ((height - 2.77, 0.69), (height - 1.61, 0.909), (height - 0.94, 1.308)):
        tube((x, y, z), (x, y, z + 0.208), r, 0x5B4A3B, 20, cap=True)


def square_ground(i):
    # The two panoramas see different sides of the tree belt around the square.
    n = 180 if i == 8 else 164
    edge = 18.6 if i == 8 else 3.65
    for bearing, distance, height in (
        [(307.8, 63.8, 17.58), (36.3, 74.7, 15.51)] if i == 8 else [(85.1, 63, 16.8), (252.1, 62.5, 16.38)]
    ):
        az = radians(bearing - n)
        x, y = distance * sin(az), -distance * cos(az)
        pier_light(x, y, height)
        # Narrow visible stretch of the quay below the mast.
        with along(x, y, x - 28 * sin(az), y + 28 * cos(az)) as span:
            box(-1.15, span, -1.48, 1.48, -1.26, 0.093, old(0x837969))
            box(-1.16, span, -1.54, 1.54, 0.09, 0.134, 0xBBAD9C)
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
        for k in range(121):
            x = -18.2 + k * 0.19
            y = -22.24 + (x + 7.5) ** 2 * 0.027
            bar(x, y, 0.174, 0.21, 0.76, 0.177, 0x3A5B21)
            for j in range(9):
                u = x + rnd.uniform(-0.09, 0.09)
                v = y + rnd.uniform(-0.37, 0.37)
                tube(
                    (u, v, 0.309),
                    (u, v, rnd.uniform(0.38, 0.54)),
                    0.035,
                    rnd.choice([0x9E1833, 0xDA2253, 0x982444]),
                    5,
                    0.081,
                    True,
                )

    for key, b in faces.items():
        if not key.startswith("C") or i not in b.views:
            continue
        yaw, d, l, r, _ = b.views[i]
        angle = radians(yaw - n)

        def at(t, a, d=d, angle=angle):
            return ((d - a) * sin(angle) + t * cos(angle), -(d - a) * cos(angle) + t * sin(angle))

        if key in ("C02", "C03", "C06", "C07", "C08", "C01", "C04"):
            count = int((r - l) / 9) + 1
            for j in range(count):
                x, y = at(l + (r - l) * (j + 0.46) / count, rnd.uniform(5, 9))
                if key == "C04":
                    crown(x, y, 7.52 + 0.62 * (j % 2), 3.81 + 0.29 * (j % 3), True)
                elif key in ("C01", "C07", "C06"):
                    crown(x, y, 3.86 if key == "C01" else 4.63, 2.19 if key == "C01" else 2.61)
                elif key in ("C02", "C03", "C08") or j % 2:
                    palm(x, y, rnd.uniform(12.5, 16.2) if i == 8 else rnd.uniform(7.1, 10.2), 0.31)
            if key in ("C01", "C02", "C03", "C04", "C06", "C07", "C08"):
                tones = [0xA32C27, 0xDCD9CD, 0xA9B0BA, 0xDDDACC, 0x4D494B, 0xD3D2CF, 0xB33231]
                for j in range(int((r - l) / 5.69)):
                    x, y = at(l + 2.67 + j * 5.69, 13.2)
                    parked(x, y, angle + pi * 0.5, tones[(j + len(key) + i) % len(tones)])
            if key == "C06":
                x, y = at(l + (r - l) * 0.71, 16.1)
                palm(x, y, 15.61 if i == 8 else 10.22, 0.258)
            if key in ("C02", "C03") and i == 9:
                for j in range(3):
                    x, y = at(l + (r - l) * (0.32 + j * 0.294), 14.41)
                    palm(x, y, 10.74 + j * 0.57, 0.283)
            if key == "C01":
                for j in range(25):
                    x, y = at(l + (r - l) * (0.35 + j) / 25, 18.47)
                    bar(x, y, 0.05, 2.26, 3.27, 0.231, 0x577133)
            if key == "C01" and i == 8:
                for t in (0.47, 1.099):
                    x, y = at(l + (r - l) * t, 19.12)
                    palm(x, y, 16.27, 0.335)
            if key == "C07" and i == 8:
                for t in (0.51, 0.73, 0.91):
                    x, y = at(l + (r - l) * t, 10.71)
                    crown(x, y, 7.87, 3.21)
            if key in ("C04", "C07"):
                for j in range(2):
                    x, y = at(l + (r - l) * (0.3 + 0.53 * j), 11.63)
                    palm(x, y, (14.5 if key == "C04" else 10.9) + j, 0.32)
    # The overlapping plane trees seen below the shadow side of the hotel.
    if i == 8:
        for a in [238.1, 239.6, 240.9]:
            phi = radians(a - n)
            crown(55.1 * sin(phi), -55.1 * cos(phi), 8.85, 3.88)
    # Low hedges beneath the hotel, between the tower and the square.
    d = 52 if i == 8 else 68
    for j in range(19):
        a = radians(162 + j * 3.98 - n)
        x = d * sin(a)
        y = -d * cos(a)
        bar(x, y, 0.02, 4.94, 3.93, 0.58, 0x3C4925)
        if j % 2 == 0 or 8 <= j <= 14:
            if 2 <= j <= 9:
                crown(x, y, 5.96 + 1.04 * sin(j * 1.4), 3.38, True)
            else:
                crown(x, y, 3.59 if i == 9 else 3.67, 2.36 if i == 9 else 2.49)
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


def sedan(x, y, paint):
    # Parked facing the viewer. Cross sections follow bonnet, glass and roof.
    dark = 0x292833
    chrome = 0xD0D1D3
    shell = [
        (-4.41, 0.78, 0.72, 0.66),
        (-4.31, 0.89, 0.87, 0.81),
        (-3.71, 0.94, 0.91, 0.87),
        (-2.98, 0.93, 1.42, 0.89),
        (-2.65, 0.92, 1.47, 0.91),
        (-1.99, 0.92, 1.44, 0.89),
        (-1.83, 0.92, 1.39, 0.87),
        (-1.11, 0.926, 0.91, 0.85),
        (-0.39, 0.912, 0.82, 0.76),
        (-0.094, 0.88, 0.76, 0.68),
        (0.0, 0.79, 0.69, 0.63),
    ]

    def section(d, w, roof, hood):
        return [
            (x + a * w, y + d, z)
            for a, z in [
                (-0.92, 0.28),
                (-1, 0.54),
                (-0.973, hood),
                (-0.91, hood + 0.024),
                (-0.77, roof - 0.042),
                (-0.66, roof),
                (0, roof + 0.017),
                (0.66, roof),
                (0.77, roof - 0.042),
                (0.91, hood + 0.024),
                (0.973, hood),
                (1, 0.54),
                (0.92, 0.28),
            ]
        ]

    for j, (a, b) in enumerate(pairwise(shell)):
        u, v = section(*a), section(*b)
        for k in range(len(u) - 1):
            color = shade(paint, 0.71 if k in (0, 11) else 1.0)
            if 2 <= j <= 6 and k in (3, 8) or j in (2, 6) and 4 <= k <= 7:
                color = glass(0x3C414A)
            quad(u[k], u[k + 1], v[k + 1], v[k], color)
        if 2 <= j <= 6:
            for k in [3, 4, 8, 9]:
                tube(u[k], v[k], 0.013, chrome, 8)
    bar(x, y - 0.18, 0.289, 1.59, 0.36, 0.39, paint)
    bar(x, y - 4.31, 0.31, 1.59, 0.19, 0.42, paint)
    bar(x, y - 4.412, 0.28, 1.59, 0.092, 0.099, shade(dark, 0.73))
    bar(x, y - 4.421, 0.409, 1.55, 0.092, 0.039, chrome)
    bar(x, y - 4.418, 0.462, 0.662, 0.038, 0.17, dark)
    bar(x, y - 4.44, 0.487, 0.486, 0.026, 0.126, 0xCECCB8)
    for side in (-1, 1):
        bar(x + side * 0.605, y - 4.411, 0.55, 0.376, 0.061, 0.181, 0x962223)
        bar(x + side * 0.585, y - 4.446, 0.641, 0.29, 0.015, 0.049, 0xEB7A5C)
        bar(x + side * 0.545, y - 4.449, 0.561, 0.214, 0.017, 0.053, 0xC6C9CB)
        bar(x + side * 0.83, y - 4.275, 0.572, 0.075, 0.197, 0.146, 0x8B2523)
        tube((x + side * 0.941, y - 3.14, 0.31), (x + side * 0.941, y - 1.28, 0.31), 0.034, chrome, 8)
        for d in (-3.14, -2.21, -1.32):
            tube((x + side * 0.932, y + d, 0.36), (x + side * 0.891, y + d, 0.87), 0.012, dark, 6)
    box(x - 0.84, x + 0.84, y - 4.04, y - 0.14, 0.105, 0.173, 0x292627)
    bar(x, y + 0.01, 0.425, 0.76, 0.05, 0.243, dark)
    for k in range(5):
        bar(x, y + 0.039, 0.438 + 0.05 * k, 0.74, 0.016, 0.014, chrome)
    bar(x, y + 0.015, 0.31, 1.64, 0.103, 0.035, chrome)
    bar(x, y + 0.044, 0.285, 0.48, 0.047, 0.121, 0xB4AB96)
    for sign0 in [-1, 1]:
        for off, r in [(0.489, 0.092), (0.714, 0.123)]:
            a = x + sign0 * off
            tube((a, y - 0.096, 0.569), (a, y + 0.043, 0.577), r + 0.022, dark, 20, cap=True)
            tube((a, y + 0.043, 0.577), (a, y + 0.048, 0.58), r, glass(0xC3CCD0), 20, cap=True)
        for d in [-0.86, -3.57]:
            a = x + sign0 * 0.949
            for j, (r, color) in enumerate(
                [(0.312, 0x16161B), (0.212, 0xA9A9A9), (0.167, 0x515051), (0.078, chrome)]
            ):
                tube(
                    (a - sign0 * 0.17, y + d, 0.398),
                    (a + sign0 * 0.009 * j, y + d, 0.398),
                    r,
                    color,
                    22,
                    cap=True,
                )
            for cs, sn in [(cos(j * pi / 4), sin(j * pi / 4)) for j in range(8)]:
                tube(
                    (a + sign0 * 0.022, y + d, 0.398),
                    (a + sign0 * 0.022, y + d + 0.166 * cs, 0.398 + 0.166 * sn),
                    0.017,
                    chrome,
                    7,
                )
        for d in [-1.11, -2.46, -3.56]:
            a = x + sign0 * 0.861
            tube(
                (a, y + d, 0.92),
                (x + sign0 * 0.695, y + d + (0.63 if d < -3 else -0.72 if d > -1.5 else 0), 1.39),
                0.037,
                paint,
            )
        bar(x + sign0 * 0.958, y - 1.45, 0.914, 0.211, 0.137, 0.098, paint)
        for d in [-2.23, -3.25]:
            bar(x + sign0 * 0.91, y + d, 0.741, 0.039, 0.174, 0.04, chrome)


def alley():
    # Matching the paving angle to both walls leaves a continuous sightline.
    box(-5.1, 4.4, -128, -44, 0, 0.056, old(0xB7AB96))
    sedan(-3.28, -16.61, 0xABB3BE)
    sedan(-3.24, -21.17, 0x8C94A1)
    sedan(1.02, -40.32, 0x373432)
    sedan(-0.04, -63.12, 0xEFB446)
    # The apartment at the distant bend ends to the left of the vanishing point.
    box(-17.9, -0.71, -119, -118, 0, 11.44, 0xDED8CC)
    for j in range(6):
        for k in range(4):
            bar(-16.6 + j * 2.79, -117.89, 0.73 + 2.63 * k, 1.42, 0.24, 1.54, 0x8A8E93)
    for side, begin, end, height, color in [
        (1, 31.7, 42.7, 22.2, 0xEAE6DE),
        (1, 42.7, 60.1, 16.35, 0xA28A75),
        (1, 60.1, 96.1, 17.16, 0xBAAB97),
        (-1, 68.57, 99.92, 13.14, 0xCEA98E),
    ]:
        x = 3.77 if side > 0 else -4.65
        bar(x + side * 0.23, -(begin + end) * 0.5, 0, 0.46, end - begin, height, color)
        n = round((end - begin) / 2.64)
        for j in range(n):
            y = -begin - (j + 0.5) * (end - begin) / n
            bar(x - side * 0.042, y, 0.16, 0.087, 2.37, 2.52, 0x392F2F)
            bar(x - side * 0.087, y, 2.69, 0.21, 2.48, 0.43, 0x8A5432 if j % 2 else 0x734B35)
            for k in range(int((height - 3.1) / 3.03)):
                bar(x - side * 0.021, y, 3.86 + k * 3.03, 0.059, 1.43, 1.39, 0x817770)
                bar(x - side * 0.049, y, 3.86 + k * 3.03, 0.066, 0.09, 1.39, ivory)
        for k in range(int((height - 2.6) / 3.03)):
            bar(x, -(begin + end) * 0.5, 3.17 + k * 3.03, 0.166, end - begin, 0.123, ivory)
    # Colour blocks on the far return, visible through the narrow gap.
    bar(3.0, -41.14, 3.24, 0.06, 5.81, 14.61, 0x704236)
    for j, col in enumerate([0xBA4A29, 0x448460, 0xC89428, 0xD9B549]):
        bar(2.95, -41.25 - 0.66 * cos(j * 2.67), 4.72 + 3.14 * j, 0.061, 3.87, 2.74, col)


def passage(shot, west, east):
    # Only the strips visible between the two near returns. Continue the
    # paving beyond the old block, leaving the sightline down the lane open.
    near, far, west_h, east_h = {
        3: (35.65, 35.61, 15.24, 19.17),
        4: (28.66, 36.61, 20.1, 17.97),
        5: (29.01, 30.12, 19.64, 21.31),
        6: (16.93, 31.26, 12.41, 16.89),
    }[shot]
    box(west - 1.1, east + 1.1, -125, -44.97, 0, 0.097, old(0x807672))
    for side, edge, first, h0 in [(-1, west, near, west_h), (1, east, far, east_h)]:
        for m, (begin, end, h) in enumerate([(first, 48.6, h0), (48.6, 67.28, h0 - 4.8), (67.28, 99.71, 14.41)]):
            if shot == 6 and side == 1:
                # S03Y now carries the five connected façades up to 80.7 m.
                if m < 2:
                    continue
                begin = 80.54
            x = edge + side * (0.11 if m == 0 else -0.69 if m == 1 else -0.15)
            tint = [0xD6CDBD, 0xC2A384, 0xC0BAA7, 0xAAA6A0, 0xBEAE9E][(shot + side + m) % 5]
            bar(x + side * 0.48, -(begin + end) * 0.5, 0, 0.96, end - begin, h, old(tint))
            n = round((end - begin) / 2.9)
            step = (end - begin) / n
            for j in range(n):
                y = -begin - (j + 0.5) * step
                bar(x - side * 0.081, y, 0.11, 0.21, step - 0.16, 2.61, 0x453C39)
                bar(
                    x - side * 0.19,
                    y,
                    2.71,
                    0.47,
                    step - 0.013,
                    0.61,
                    [0x403731, 0x714E47, 0xB58F64][(j // 3 + m) % 3],
                )
                for i in range(round((h - 3.4) / 3.05)):
                    z = 4.07 + i * 3.05
                    bar(x - side * 0.029, y, z, 0.064, 1.56, 1.69, 0x73757C if j % 3 else 0x685849)
                    bar(x - side * 0.071, y, z, 0.089, 0.08, 1.7, ivory)
                    bar(x - side * 0.093, y, z - 0.122, 0.244, 1.74, 0.128, ivory)
                    if (i + j) % 4 == 1:
                        bar(x - side * 0.183, y - 1.03, z - 0.257, 0.42, 0.66, 0.55, 0xB8B1A5)
            for i in range(round((h - 3.4) / 3.05)):
                bar(x, -(begin + end) * 0.5, 3.39 + i * 3.05, 0.258, end - begin, 0.217, ivory)
            if m == 0:
                for j in range(4):
                    y = -begin - 2.03 - 3.31 * j
                    bar(
                        x - side * 0.51,
                        y,
                        2.27,
                        0.89,
                        0.103,
                        0.69,
                        [0x462F24, 0xF1E7D4, 0xBBA064, 0x743525][j],
                    )
    if shot == 6:
        sedan(1.67, -22.35, 0xD6D7D6)
        # Ribbon and lantern on the seaward side at the beginning of cut 06.
        X, Y = 13.39, 8.19
        tube((X, Y, 0.01), (X, Y, 7.21), 0.084, 0x3E4042, 16, 0.052, True)
        tube((X, Y, 0.02), (X, Y, 0.51), 0.173, iron, 16, 0.116, True)
        tube((X, Y, 6.61), (X, Y + 1.67, 6.61), 0.054, iron)
        tube((X, Y + 1.69, 6.54), (X, Y + 1.69, 6.69), 0.279, iron, 18, 0.181, True)
        ribbon = 0x914D35

        def ribbon_point(q, t):
            return (X - 0.41 * q, Y + 0.911 * q, t)

        for s in (-1, 1):
            line(
                [
                    ribbon_point(0.722 + s * (0.225 + 0.222 * cos(m * pi / 13)), 6.21 + 0.211 * sin(m * pi / 13))
                    for m in range(27)
                ],
                0.035,
                ribbon,
            )
        line([ribbon_point(0.72 + 0.345 * sin(m * 0.219), 6.15 - m * 0.091) for m in range(34)], 0.048, ribbon)
        for p in [0.34, 1.116]:
            tube(ribbon_point(p, 6.61), ribbon_point(p, 6.24), 0.012, steel)
        with along(X + 0.16, Y - 0.49, X - 0.26, Y + 0.47) as width:
            sign(0, width, 0.101, 2.35, 0.692, 0xC68325, "PARK", iron)
    if shot == 3:
        sedan(0.58, -52.8, 0xB1B0AC)
    # The pale building at the far bend occupies only a few pixels.
    bar((west + east) * 0.5, -122, 0, 13.32, 0.75, 11.39, 0xDBD6C7)
    for i in range(4):
        for j in range(4):
            bar(west - 1.75 + 3.01 * i, -121.58, 0.71 + j * 2.85, 1.83, 0.144, 1.46, 0x939798)


def threshold(shot):
    # Local paving extends from the shop thresholds to the turning point in
    # the film. It has no navigation data, physical material or colliders.
    yaw, left, right, a, b = {
        1: (-184.7, -3.29, 2.04, -4.1, 3.18),
        3: (-177, -0.94, 2.98, -2.1, 4.55),
        4: (-179, -1.25, 3.12, -4.48, 6.72),
        5: (-179, -5.28, -0.23, -6.32, 0.58),
        6: (-177, 0.91, 4.38, -0.24, 5.8),
    }[shot]
    # No curb cuts in the large-format walking street.
    walk = shot == 5
    start = -5.5 if shot in (3, 4) else (-4.65 if shot == 1 else -2.61)
    box(a - 1.14, b + 0.91, -45, start, 0.005, 0.054, old(0x524E48))
    n = 9 if walk else 22 if shot == 1 else 17
    step = (right - left) / n
    length = 0.65 if walk else 0.198
    for j in range(int((45 + start) / length)):
        y = start - length * j
        for k in range(n):
            x = left + step * k
            z = rnd.uniform(0.061, 0.078)
            col = shade(old(0x847D76 if walk else 0xA49785 if shot == 1 else 0x78716B), rnd.uniform(0.77, 1.18))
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
                if shot == 6 and (k < 5 or m) or shot == 1 and (m or k < 3 or 5 < k < 11):
                    continue
                y = start - 0.58 - k * 1.97
                col = 0x1A3F8A if shot != 6 else 0x972F23
                tube((x, y, 0.146), (x, y, 0.89), 0.061, col, 12, cap=True)
                tube((x, y, 0.146), (x, y, 0.204), 0.106, col, 12)
                tube((x, y, 0.755), (x, y, 0.799), 0.063, 0xD7D7D7, 12)
                tube((x, y, 0.827), (x, y, 0.855), 0.064, 0xBD6251, 12)
    if shot != 1:
        passage(shot, a, b)
    if shot == 1:
        alley()
        box(2.99, 15.9, -23, -3.73, 0.037, 0.121, old(0x947F69))
        for x, y in [(-2.89, -11.83), (-2.49, -12.61), (-2.22, -13.82)]:
            tube((x, y, 0.11), (x - 0.074, y, 0.936), 0.065, 0x293A89, 14, cap=True)
            tube((x - 0.065, y, 0.82), (x - 0.069, y, 0.867), 0.067, ivory, 14)
            tube((x - 0.071, y, 0.89), (x - 0.074, y, 0.917), 0.068, 0xB74838, 14)
        for x, y in [(5.32, -2.64), (7.18, -2.22)]:
            tube((x, y, 0.045), (x + 0.093, y, 0.83), 0.023, 0xAC6C1C, 12)
            for j in range(3):
                tube(
                    (x + 0.03 * j, y, 0.21 + j * 0.23),
                    (x + 0.03 * j + 0.01, y, 0.27 + j * 0.23),
                    0.024,
                    ivory,
                    10,
                )
        tube((5.41, -2.64, 0.82), (7.27, -2.22, 0.82), 0.037, 0xD09947)
        for j in range(405):
            x = rnd.uniform(2.21, 5.11)
            y = rnd.uniform(-11.42, -5.74)
            tube(
                (x, y, 0.114),
                (x + 0.06, y, rnd.uniform(0.171, 0.382)),
                rnd.uniform(0.04, 0.197),
                shade(old(0xAA9276), rnd.uniform(0.71, 1.26)),
                6,
                0.05,
                True,
            )
        for j in range(17):
            y = -11.11 - j * 0.459
            bar(2.91, y, 0.13, 0.144, 0.456, rnd.uniform(1.29, 1.54), old(0xB6916C))
            bar(2.82, y, 1.24, 0.046, 0.051, 0.44, steel)
        for j in range(5):
            x = 9.93 + j * 0.59
            for k in range(5):
                bar(x, -8.35, 0.127 + k * 0.135, 0.093, 0.09, 0.135, 0xDBC850 if k % 2 == 0 else 0x806962)
        for x in [3.7, 15.86]:
            bar(x, -16.9, 0.12, 0.54, 0.54, 0.78, 0x67564A)
    if shot == 3:
        for x, y in [(16.92, -10.67), (27.07, -10.29), (41.1, -10.14), (54.1, -10.42)]:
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
        palm(16.26, -10.6, 10.88, 0.253)
        for x, y in [(9.6, -11), (12.7, -10.92), (17.42, -11.09)]:
            palm(x, y, 1.61, 0.194)
    elif shot == 5:
        for x, y in [
            (25.47, -11.32),
            (37.7, -11.31),
            (49.12, -11.25),
            (55.9, -10.36),
            (64.8, -9.28),
            (72.1, -8.54),
        ]:
            palm(x, y, 9.94, 0.234)
        for X in [-5.55, -3.29, -1.06]:
            for j in range(13):
                bar(X, -3.71 - j * 0.53, 0.081, 0.55, 0.481, 0.004, 0x867566)
    elif shot == 6:
        palm(9.0, -13.7, 9.91, 0.246)
        palm(18.96, -10.33, 9.82, 0.31)
        palm(-17.41, -13.49, 10.03, 0.246)
        for j in range(3):
            x = -5.0 - j * 1.54
            for X in [x, x + 0.88]:
                tube((X, -14.16, 0.27), (X, -13.98, 0.27), 0.251, 0x1F2028, 21, cap=True)
                tube((X, -13.98, 0.27), (X, -13.95, 0.27), 0.143, steel, 17, cap=True)
            bar(x + 0.48, -14.06, 0.31, 1.21, 0.46, 0.34, 0x23283A)
            tube((x + 0.94, -14, 0.39), (x + 0.78, -14, 1.14), 0.075, iron, 10)
            bar(x + 0.79, -14, 1.1, 0.12, 0.62, 0.044, iron)
    return yaw
