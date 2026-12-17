"""Check every wall, including edges missed by the drive sweeps.

Run after Scripts/t42_test.py from the Mac workspace. Pass its output
directories (editor, Mac, WebGPU) as positional arguments.
"""
import csv
import math
from pathlib import Path
import re
import struct
import sys


def walls():
    src = Path(__file__).resolve().parents[1] / 'Source/Kordon/Private'
    data = (src / 'Kiyi.inl').read_text().split('Duvar[][4] = {')[1]
    edges = [tuple(map(int, re.findall(r'-?\d+', s))) for s in data.splitlines() if ',' in s]
    assert len(edges) == 81
    for i, (x, y, u, v) in enumerate(edges):
        # Traverse each edge southward on the front and northward on the rear.
        a, b = (u, v), (x, y)
        if i in (78, 80):
            t = .53 if i == 80 else .47
            cut = tuple(p + t * (q - p) for p, q in zip(a, b))
            yield a, cut, 900 if i == 80 else 750
            yield cut, b, 750 if i == 80 else 900
        else:
            yield a, b, 2530 if i < 77 else 900 if i == 77 else 750


def key(*points):
    return tuple(sorted(tuple(round(x, 1) for x in p) for p in points))


def check_mesh(expected, path):
    # Match both actual triangles, never a nearby cafe or another facade.
    missing = set()
    for a, b, z in expected:
        p, q, u, v = (*a, 0), (*b, 0), (*a, z), (*b, z)
        missing.update([key(q, u, p), key(q, v, u)])
    assert len(missing) == 2 * len(expected)
    with path.open('rb') as f:
        while missing and (buf := f.read(36 * 4096)):
            for t in struct.iter_unpack('<9f', buf):
                if min(t[2::3]) == 0 and max(t[2::3]) in (750, 900, 2530):
                    missing.discard(key(t[:3], t[3:6], t[6:]))
    assert not missing, list(missing)[:2]


def check_boxes(expected, path):
    with path.open() as csvfile:
        rows = [r for r in csv.DictReader(csvfile) if r['etiket'] == 'Bina']
    for a, b, h in expected:
        x, y = ((p + q) / 2 for p, q in zip(a, b))
        angle = math.degrees(math.atan2(b[1]-a[1], b[0]-a[0]))
        target = (x, y, h/2, math.dist(a, b)/2+1, 10, h/2)
        found = [r for r in rows if all(abs(float(r[k])-v) < .02 for k, v in
                 zip(('cx', 'cy', 'cz', 'rx', 'ry', 'rz'), target))
                 and abs(math.remainder(float(r['aci'])-angle, 360)) < .01]
        assert len(found) == 1, (path, a, b, found)
        rows.remove(found[0])
    print(path, len(expected), 'walls match, 10 cm half-depth')


if __name__ == '__main__':
    expected = list(walls())
    assert len(expected) == 83 and len(sys.argv) > 1
    check_mesh(expected, Path('Saved/T42/Procedural.bin'))
    for folder in sys.argv[1:]:
        check_boxes(expected, Path(folder) / 'kutular.csv')
