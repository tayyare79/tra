"""Generate editor-only binary geometry and the cut manifests. No reference input."""

import json
import shutil
import sys

import numpy as np
from atolye import buf, start
from esik import dock, jetty, returns, small_details, square_ground, threshold
from meydan import square
from olcu import W, faces
from rihtim import north, quay, terminal, walkway
from sanat import heritage
from sokak import street
from yuzey import finish, layout


def triangles(data):
    """Count nonzero faces in the same winding and float format as Build48."""
    p = np.frombuffer(data, dtype=layout)["p"]
    edge = p[:, 2] - p[:, 0]
    first = np.cross(p[:, 1] - p[:, 0], edge)
    valid = (first * first).sum(axis=1) >= 1e-19
    # Caps, fans and gables encode a triangle by repeating the last point.
    second = np.cross(p[:, 3] - p[:, 0], edge)
    return int(valid.sum() + (valid & ((second * second).sum(axis=1) >= 1e-19)).sum())


def glazing(code):
    # Reduce the saturation of the dyed glass seen against blue sky.
    # The neutral grey tint in the material is a separate reflected layer.
    amount = {"K03": 0.46, "K11": 0.58, "K14": 0.39, "S10": 0.53, "P01": 0.51}.get(code)
    if amount:
        colors = np.frombuffer(buf, dtype=layout)["c"]
        windows = colors[:, 3] == 1
        rgb = colors[windows, :3].astype(np.float32)
        grey = rgb @ np.array([0.213, 0.715, 0.072], dtype=np.float32)
        colors[windows, :3] = np.rint(rgb + (grey[:, None] - rgb) * amount)


def draw(b):
    if b.code in ["K00", "K01", "K02", "MU", "S01"]:
        heritage(b)
    elif b.code.startswith("C"):
        square(b)
    elif b.code.startswith("P"):
        quay(b)
    elif b.code.startswith("N"):
        north(b)
    elif b.code == "KIS":
        terminal(b)
    else:
        street(b)


def build(keys, only=False):
    out = W / "mesh"
    out.mkdir(parents=True, exist_ok=True)
    stats = W / "ucgenler.json"
    counts = json.loads(stats.read_text()) if stats.exists() and set(keys) != set(faces) else {}
    for code in keys:
        if shutil.disk_usage(".").free < 31 * 1024**3:
            raise SystemExit("Disk yetersiz")
        b = faces[code]
        start(code)
        draw(b)
        small_details(b)
        returns(b)
        jetty(b)
        glazing(code)
        model = triangles(buf)
        data = finish(code, buf)
        count = triangles(data)
        assert count >= model > 0, code
        counts[code] = {"model": model, "yuzey": count}
        (out / (code + ".mesh")).write_bytes(data)
        print(code, model, count, flush=True)
    stats.write_text(json.dumps(counts, indent=2) + "\n")
    for i in range(1, 11):
        lines = []
        for k, b in faces.items():
            if i not in b.views or (only and k not in keys):
                continue
            n, d, a, z, s = b.views[i]
            lines.append(f"{k} {n} {d} {a} {(z - a) / b.width} {s}")
        if i in (1, 3, 4, 5, 6) and not only:
            start(f"Esik{i}")
            n = threshold(i)
            (out / f"Esik{i}.mesh").write_bytes(buf)
            lines.append(f"Esik{i} {n} 0 0 1 1")
        if i in (8, 9) and not only:
            start(f"Meydan{i}")
            n = square_ground(i)
            (out / f"Meydan{i}.mesh").write_bytes(buf)
            lines.append(f"Meydan{i} {n} 0 0 1 1")
        if i == 5 and not only:
            start("IskeleYolu")
            walkway()
            (out / "IskeleYolu.mesh").write_bytes(buf)
            lines.append("IskeleYolu 0 0 0 1 1")
        if i == 10 and not only:
            start("Rihtim")
            dock()
            (out / "Rihtim.mesh").write_bytes(buf)
            lines.append("Rihtim 164 14.3 0 1 1")
        if lines:
            (out / f"{i:02}.txt").write_text("\n".join(lines) + "\n")


if __name__ == "__main__":
    args = sys.argv[1:]
    if "--only" in args:
        build([k for k in args if k != "--only"], True)
    else:
        build(args or list(faces))
