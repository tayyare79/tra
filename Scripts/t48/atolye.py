"""Measured in metres. X runs left to right, +Y faces the promenade, Z points up."""

import struct
from contextlib import contextmanager
from functools import lru_cache
from itertools import pairwise
from math import ceil, cos, hypot, pi, sin
from random import Random

import numpy as np
from yuzey import layout


# High byte is the surface, stored separately from sRGB by the writer.
def glass(c):
    return 0x1000000 | c


def metal(c):
    return 0x2000000 | c


def old(c):
    return 0x3000000 | c


def shade(c, k):
    return (c & 0xFF000000) + sum(min(255, max(0, int(((c >> i) & 255) * k))) << i for i in [0, 8, 16])


ivory = 0xE4E3DE
snow = 0xF1F2EF
steel = metal(0xA1A8AD)
ink = 0x242634
iron = metal(0x303440)
blue = glass(0x617A93)
night = glass(0x182638)
stone = old(0xC6BBB0)
rnd = Random()
buf = bytearray()
pack = struct.Struct("<12f4B").pack


def start(code):
    buf.clear()
    rnd.seed("t48/" + code)


@contextmanager
def along(x, y, end_x, end_y):
    """Build in metres along a straight reveal or chamfer, preserving winding."""
    begin = len(buf)
    length = hypot(end_x - x, end_y - y)
    assert length > 0
    yield length
    u, v = (end_x - x) / length, (end_y - y) / length
    p = np.frombuffer(buf, dtype=layout, offset=begin)["p"]
    a, b = p[:, :, 0], p[:, :, 1]
    a[:], b[:] = x + a * u - b * v, y + a * v + b * u


def quad(a, b, c, d, r):
    buf.extend(pack(*a, *b, *c, *d, (r >> 16) & 255, (r >> 8) & 255, r & 255, r >> 24))


def box(l, r, b, f, z, t, c):
    if r - l < 0.0001 or f - b < 0.0001 or t - z < 0.0001:
        return
    A = (l, b, z)
    B = (r, b, z)
    C = (r, f, z)
    D = (l, f, z)
    E = (l, b, t)
    F = (r, b, t)
    G = (r, f, t)
    H = (l, f, t)
    quad(C, D, H, G, c)
    quad(A, B, F, E, c)
    quad(D, A, E, H, c)
    quad(B, C, G, F, c)
    quad(E, F, G, H, c)
    quad(A, D, C, B, c)


def bar(x, y, z, w, d, h, c):
    box(x - w * 0.5, x + w * 0.5, y - d * 0.5, y + d * 0.5, z, z + h, c)


@lru_cache(None)
def full(n):
    return [(cos(2 * pi * i / n), sin(2 * pi * i / n)) for i in range(n)]


def tube(a, b, r, c, n=12, end=None, cap=False):
    x, y, z = a
    dx, dy, dz = b[0] - x, b[1] - y, b[2] - z
    L = hypot(dx, dy, dz)
    if L < 0.0001:
        return
    dx /= L
    dy /= L
    dz /= L
    d = hypot(dx, dy)
    u, v = (-dy / d, dx / d) if d > 1.0e-6 else (1.0, 0.0)
    w, j, k = -dz * v, dz * u, dx * v - dy * u
    R = r if end is None else end

    def ring(p, rad):
        return [
            (p[0] + rad * (h * u + g * w), p[1] + rad * (h * v + g * j), p[2] + rad * g * k) for h, g in full(n)
        ]

    p = ring(a, r)
    q = ring(b, R)
    for i in range(n):
        quad(p[i - 1], p[i], q[i], q[i - 1], c)
        if cap:
            quad(p[i], p[i - 1], a, a, c)
            quad(q[i - 1], q[i], b, b, c)


def line(path, r, c, n=8):
    for a, b in pairwise(path):
        tube(a, b, r, c, n)


def arc(x, y, z, rx, rz, a=0, b=2 * pi, n=36):
    return [(x + rx * cos(a + (b - a) * i / n), y, z + rz * sin(a + (b - a) * i / n)) for i in range(n + 1)]


def cable(x, y, z, r, Y, t, sag, c=iron, thick=0.011):
    line(
        [
            (x + (r - x) * i / 24, y + (Y - y) * i / 24, z + (t - z) * i / 24 - sag * sin(pi * i / 24))
            for i in range(25)
        ],
        thick,
        c,
    )


def sweep(l, r, profile, c):
    # closed section in (depth,height) order around X
    p = [(l, y, z) for y, z in profile]
    q = [(r, y, z) for y, z in profile]
    for i in range(len(p)):
        quad(p[i - 1], p[i], q[i], q[i - 1], c)
        if i > 1:
            quad(p[i], p[i - 1], p[0], p[0], c)
            quad(q[i - 1], q[i], q[0], q[0], c)


def lip(l, r, y, z, d, h, c, steps=5):
    # Roll-formed edges with a flat back and two fillets.
    rad = min(d * 0.65, h * 0.46)
    profile = [(y, z)]
    for top in (0, 1):
        for i in range(steps + 1):
            a = (top - 1 + i / steps) * pi / 2
            profile.append((y + d - rad + rad * cos(a), z + rad + (h - 2 * rad) * top + rad * sin(a)))
    profile.append((y, z + h))
    sweep(l, r, profile, c)


def cornice(l, r, y, z, depth, height, c):
    for start, h, d, factor in [
        (0, 0.21, 0.38, 0.89),
        (0.21, 0.32, 0.66, 0.97),
        (0.53, 0.13, 0.59, 0.78),
        (0.66, 0.27, 1, 1.0),
        (0.93, 0.07, 0.97, 0.82),
    ]:
        lip(l, r, y, z + start * height, d * depth, h * height, shade(c, factor))


def drain(x, y, z, t, c):
    tube((x, y, z), (x, y, t), 0.051, c, 24)
    for i in range(ceil((t - z) / 2.12)):
        a = z + 0.25 + 2.12 * i
        tube((x, y, a), (x, y, a + 0.094), 0.062, c, 24)
        for h in [a + 0.018, a + 0.076]:
            tube((x, y, h), (x, y, h + 0.007), 0.067, steel, 24)
        bar(x, y - 0.07, a, 0.05, 0.12, 0.066, iron)


def pane(l, r, y, z, t, n, c, frame=ivory, transom=0.76, hardware=True):
    # Window plane behind the rebate with a three-step frame, gasket and cap.
    if r - l < 0.18 or t - z < 0.18:
        return
    step = (r - l) / n
    for i in range(n):
        a = l + step * i
        b = a + step
        tint = shade(c, rnd.uniform(0.78, 1.13))
        box(a + 0.004, b - 0.004, y - 0.076, y - 0.049, z + 0.02, t - 0.02, tint)
        for o, d, w, color in [
            (0.003, -0.045, 0.045, frame),
            (0.048, -0.037, 0.014, iron),
            (0.017, 0.002, 0.013, shade(frame, 1.08)),
        ]:
            for x in (a + o, b - o - w):
                box(x, x + w, y + d - 0.04, y + d, z, t, color)
            for h in (z + o, t - o - w):
                box(a + o, b - o, y + d - 0.04, y + d, h, h + w, color)
        if transom:
            h = z + (t - z) * transom
            lip(a + 0.03, b - 0.03, y - 0.05, h - 0.025, 0.058, 0.05, frame, 3)
        if hardware and step > 0.44:
            x = b - 0.097
            h = z + min(0.93, (t - z) * 0.44)
            bar(x, y + 0.008, h - 0.052, 0.028, 0.02, 0.104, steel)
            tube((x, y + 0.02, h), (x, y + 0.059, h), 0.009, steel, 10)
            tube((x, y + 0.059, h), (x, y + 0.059, h - 0.096), 0.009, steel, 10)
            for H in [z + 0.23, t - 0.23]:
                tube((a + 0.024, y, H - 0.048), (a + 0.024, y, H + 0.048), 0.012, shade(frame, 0.84), 10)
    lip(l - 0.04, r + 0.04, y - 0.076, z - 0.062, 0.166, 0.062, shade(frame, 0.94))


def blind(l, r, y, z, t, c, pitch=0.058):
    if t - z < 0.03:
        return
    n = ceil((t - z) / pitch)
    for i in range(n):
        h = z + i * (t - z) / n
        lip(l, r, y, h, 0.022, (t - z) / n - 0.002, shade(c, rnd.uniform(0.96, 1.025)), 3)
    lip(l - 0.015, r + 0.015, y - 0.012, z - 0.036, 0.055, 0.043, shade(c, 0.75))
    for x in [l, r]:
        bar(x, y + 0.014, z, 0.027, 0.05, t - z, steel)


def rail(l, r, y, z, kind="post", c=ivory, h=0.98):
    if kind == "solid":
        box(l, r, y - 0.14, y, z, z + h * 0.87, c)
        lip(l, r, y - 0.166, z + h * 0.87, 0.184, 0.04, shade(c, 0.93))
        c = steel
    for t in (z + 0.085, z + h):
        tube((l, y, t), (r, y, t), 0.023 if t > z + 0.1 else 0.016, c, 16)
    n = max(1, ceil((r - l) / 1.29))
    for i in range(n + 1):
        a = l + i * (r - l) / n
        bar(a, y, z, 0.035, 0.047, h, c)
        bar(a, y, z, 0.076, 0.077, 0.034, steel)
        if i == n:
            break
        b = l + (i + 1) * (r - l) / n
        if kind == "glass":
            box(a + 0.021, b - 0.021, y - 0.026, y - 0.014, z + 0.078, z + h - 0.027, glass(0x839BA8))
            for x in [a + 0.032, b - 0.032]:
                for H in [z + 0.16, z + h - 0.16]:
                    tube((x, y - 0.03, H), (x, y + 0.011, H), 0.018, steel, 8, cap=True)
        if kind == "post" or kind == "scroll":
            count = ceil((b - a) / (0.14 if kind == "post" else 0.245))
            for j in range(1, count):
                x = a + j * (b - a) / count
                tube((x, y, z + 0.084), (x, y, z + h), 0.009, c, 10)
                if kind == "scroll":
                    for s in [-1, 1]:
                        line(
                            [
                                (x + s * (0.055 + 0.047 * cos(p)), y + 0.014, z + 0.52 + 0.274 * sin(p))
                                for p in [pi * j / 12 for j in range(25)]
                            ],
                            0.008,
                            c,
                            6,
                        )
        if kind == "cross":
            for A, B in [(a, b), (b, a)]:
                tube((A, y, z + 0.09), (B, y, z + h), 0.012, c, 10)
        if kind == "horiz":
            for k in range(1, 6):
                tube((a, y, z + k * h / 6), (b, y, z + k * h / 6), 0.013, c, 12)


def ac(x, y, z, side=1):
    # Fan cage, concentric wires, motor cover, punched grille and condensate pipe.
    c = shade(0xD3D1C7, rnd.uniform(0.86, 1.03))
    box(x - 0.42, x + 0.42, y, y + 0.38, z, z + 0.57, c)
    x0 = x - 0.115 * side
    Y = y + 0.394
    h = z + 0.285
    tube((x0, Y - 0.015, h), (x0, Y, h), 0.239, 0x353942, 40, cap=True)
    for j in range(1, 9):
        line(arc(x0, Y + 0.014, h, 0.028 * j, 0.028 * j, n=28), 0.0045, steel, 6)
    for p, q in full(14):
        tube((x0, Y + 0.021, h), (x0 + 0.225 * p, Y + 0.021, h + 0.225 * q), 0.005, steel, 6)
    tube((x0, Y + 0.01, h), (x0, Y + 0.03, h), 0.051, steel, 18, cap=True)
    for j in range(13):
        bar(x + 0.274 * side, Y - 0.012, z + 0.09 + j * 0.023, 0.16, 0.014, 0.011, 0x827F79)
    for s in [-1, 1]:
        bar(x + s * 0.31, y + 0.19, z - 0.051, 0.045, 0.43, 0.051, iron)
    cable(x + 0.39 * side, y + 0.1, z + 0.32, x + 0.62 * side, y, z + 0.53, 0.41, ivory, 0.015)


def pot(x, y, z, r):
    tube((x, y, z), (x, y, z + 1.32 * r), 0.69 * r, 0xE4DDD2, 18, r, True)
    tube((x, y, z + 1.21 * r), (x, y, z + 1.38 * r), r * 1.07, ivory, 18)
    for _ in range(42):
        a = rnd.random() * pi * 2
        d = rnd.uniform(0.45, 1.28) * r
        p = x + d * cos(a)
        q = y + d * sin(a)
        h = z + r * rnd.uniform(1.5, 2.95)
        tone = rnd.choice([0x42582B, 0x3C5626, 0x596B31, 0x526937])
        tube((x, y, z + 1.27 * r), (p, q, h), 0.023, tone, 5, 0.01)
        tube((p, q, h - 0.09), (p, q, h + 0.08), 0.067, tone, 5, 0.006)


# Very small original geometric lettering for physical signs only.
# Individual strokes in a 5 by 7 grid. Runs are solid, slightly raised brass or enamel.
alphabet = {
    "A": [14, 17, 17, 31, 17, 17, 17],
    "B": [30, 17, 17, 30, 17, 17, 30],
    "C": [15, 16, 16, 16, 16, 16, 15],
    "D": [30, 17, 17, 17, 17, 17, 30],
    "E": [31, 16, 16, 30, 16, 16, 31],
    "F": [31, 16, 16, 30, 16, 16, 16],
    "G": [15, 16, 16, 23, 17, 17, 15],
    "H": [17, 17, 17, 31, 17, 17, 17],
    "I": [14, 4, 4, 4, 4, 4, 14],
    "J": [7, 2, 2, 2, 2, 18, 12],
    "K": [17, 18, 20, 24, 20, 18, 17],
    "L": [16, 16, 16, 16, 16, 16, 31],
    "M": [17, 27, 21, 21, 17, 17, 17],
    "N": [17, 25, 21, 21, 19, 17, 17],
    "O": [14, 17, 17, 17, 17, 17, 14],
    "P": [30, 17, 17, 30, 16, 16, 16],
    "R": [30, 17, 17, 30, 20, 18, 17],
    "S": [15, 16, 16, 14, 1, 1, 30],
    "T": [31, 4, 4, 4, 4, 4, 4],
    "U": [17, 17, 17, 17, 17, 17, 14],
    "V": [17, 17, 17, 17, 17, 10, 4],
    "Y": [17, 17, 10, 4, 4, 4, 4],
    "Z": [31, 1, 2, 4, 8, 16, 31],
}


def letters(s, x, y, z, w, h, c):
    dx = min(w / (6 * len(s)), h / 7)
    a = x - dx * (6 * len(s) - 1) / 2
    for j, char in enumerate(s):
        for i, row in enumerate(alphabet.get(char, [])):
            for p in range(5):
                if row & (16 >> p):
                    X = a + dx * (6 * j + p)
                    Z = z + h * (6 - i) / 7
                    box(X, X + dx, y, y + 0.023, Z, Z + h / 7, c)


def sign(l, r, y, z, h, c, text="", color=snow):
    box(l, r, y - 0.14, y, z, z + h, c)
    lip(l, r, y - 0.01, z, 0.036, 0.036, shade(c, 0.7))
    lip(l, r, y - 0.01, z + h - 0.023, 0.036, 0.03, shade(c, 1.07))
    if text:
        letters(text, (l + r) / 2, y, z + h * 0.24, (r - l) * 0.84, h * 0.52, color)


def arch(l, r, y, z, t, w, c):
    x = (l + r) / 2
    rad = (r - l) / 2
    for a in [l, r]:
        bar(a, y, z, w, w, t - z, c)
    line(arc(x, y, t, rad, rad, 0, pi, 48), w * 0.55, c, 12)
