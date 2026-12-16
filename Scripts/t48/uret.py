"""Generate editor-only binary geometry and the cut manifests. No reference input."""

import shutil
import sys

from atolye import buf, start
from esik import dock, jetty, returns, small_details, square_ground, threshold
from meydan import square
from olcu import W, faces
from rihtim import north, quay, terminal, walkway
from sanat import heritage
from sokak import street
from yuzey import finish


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
    for code in keys:
        if shutil.disk_usage(".").free < 31 * 1024**3:
            raise SystemExit("Disk yetersiz")
        b = faces[code]
        start(code)
        draw(b)
        small_details(b)
        returns(b)
        jetty(b)
        data = finish(code, buf)
        count = 2 * (len(data) // 52)
        assert count > 0, code
        (out / (code + ".mesh")).write_bytes(data)
        print(code, count, flush=True)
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
