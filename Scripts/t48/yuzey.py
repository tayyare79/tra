"""Small real offsets in exposed screed, stone, enamel edges and bowed glazing.
Replace the rectangular front, never stack a second face on top of it.
"""

import numpy as np

layout = np.dtype([("p", "<f4", (4, 3)), ("c", "u1", 4)])


def finish(code, data):
    src = np.frombuffer(data, dtype=layout)
    p = src["p"]
    width = p[:, 0, 0] - p[:, 1, 0]
    height = p[:, 2, 2] - p[:, 1, 2]
    flat = (
        (p[:, :, 1] == p[:, 0:1, 1]).all(axis=1)
        & (p[:, 1, 0] == p[:, 2, 0])
        & (p[:, 0, 0] == p[:, 3, 0])
        & (p[:, 0, 2] == p[:, 1, 2])
        & (p[:, 2, 2] == p[:, 3, 2])
    )
    # Only broad front panels, including the exposed edges of flat fasciae.
    sel = flat & (width > 0.14) & (height > 0.085)
    index = np.where(sel)[0]
    if not len(index):
        return data
    area = width[index] * height[index]
    stone = src["c"][index, 3] == 3
    # The range keeps panel tessellation near a palm's width on larger elevations.
    target = max(16000, 94800 - len(src) + len(index))
    weight = np.where(stone, 1.38, 1.0)
    spacing = np.sqrt((area * weight).sum() / target)
    n = np.maximum(2, np.ceil(width[index] * np.sqrt(weight) / spacing)).astype(int)
    m = np.maximum(2, np.ceil(height[index] * np.sqrt(weight) / spacing)).astype(int)
    count = n * m
    rows = np.repeat(np.arange(len(index)), count)
    rel = np.arange(len(rows)) - np.repeat(np.cumsum(count) - count, count)
    i, j = rel % n[rows], rel // n[rows]
    idx = index[rows]
    w = width[idx]
    h = height[idx]
    kind = src["c"][idx, 3]
    offset = p[idx, 1, :]
    seed = sum(map(ord, code)) * 0.738

    def point(i, j):
        a = i / n[rows]
        b = j / m[rows]
        x = offset[:, 0] + a * w
        z = offset[:, 2] + b * h
        # Millimetres of chipped plaster and aggregate. Keep every outside seam closed.
        k = np.sin(x * 18 + seed + np.cos(z * 7)) * np.sin(z * 31 + np.cos(x * 6))
        g = np.sin(51 * x + 18 * z) * np.sin(29 * z - 43 * x + seed)
        v = np.sin(3 * x + np.sin(z * 5)) * np.cos(8 * z)
        edge = np.minimum(np.minimum(i, n[rows] - i), np.minimum(j, m[rows] - j))
        rough = np.where(kind == 3, 0.0047, 0.00185) * (0.48 * k + 0.32 * g + 0.64 * v)
        glass = 0.0051 * np.sin(np.pi * a) * np.sin(np.pi * b) * np.cos(2.4 * a + seed)
        dy = np.where(kind == 1, glass, np.where(kind == 2, 0.0004 * v, rough))
        dy = np.where(edge > 0, dy + np.where(kind == 1, 0, np.where(kind == 3, 0.0036, 0.0013)), 0)
        return np.column_stack((x, offset[:, 1] + dy, z))

    q = np.zeros(len(rows), dtype=layout)
    q["c"] = src["c"][idx]
    for k, (a, b) in enumerate([(1, 0), (0, 0), (0, 1), (1, 1)]):
        q["p"][:, k, :] = point(i + a, j + b)
    return src[~sel].tobytes() + q.tobytes()
