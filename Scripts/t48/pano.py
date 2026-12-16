"""Local comparison boards. The only outputs containing footage are in renders/t48."""

import csv
import json
import subprocess
import sys

import cv2 as cv
import numpy as np
from kapsam import shots
from montaj import guard, src
from olcu import R, W, faces

cv.setNumThreads(1)
# Alternative angles avoid the Street View card and transient blurred tiles.
preferred = {
    "KIS": (5, 0),
    "N01": (1, 106),
    "N02": (1, 106),
    "N03": (1, 77),
    "N04": (1, 133),
    "N05": (1, 141),
    "N06": (1, 112),
    "N07": (1, 0),
    "K00": (2, 131),
    "K01": (2, 131),
    "K02": (2, 131),
    "K03": (2, 42),
    "K04": (2, 42),
    "K04Y": (3, 15),
    "K06Y": (3, 44),
    "K06": (3, 38),
    "K07": (3, 37),
    "K08": (3, 33),
    "K09a": (3, 43),
    "K09b": (3, 45),
    "K10": (4, 28),
    "K11": (4, 28),
    "K11Y": (4, 28),
    "K12": (4, 14),
    "K13": (4, 15),
    "K14": (5, 87),
    "K15a": (5, 85),
    "K15b": (5, 80),
    "K15c": (5, 52),
    "K16a": (5, 52),
    "K16b": (5, 52),
    "K16c": (5, 52),
    "S12": (6, 24),
    "S01": (6, 49),
    "S02": (6, 23),
    "S03Y": (6, 24),
    "S03": (6, 24),
    "S04": (7, 41),
    "S05": (7, 41),
    "S06": (7, 41),
    "S07": (7, 41),
    "MU": (7, 20),
    "S08": (7, 62),
    "S09": (7, 62),
    "S10": (7, 62),
    "S11": (7, 62),
    "C01": (8, 51),
    "C02": (9, 0),
    "C03": (9, 0),
    "C04": (8, 171),
    "C05": (8, 130),
    "C06": (8, 181),
    "C07": (8, 222),
    "C07Y": (8, 222),
    "C08": (9, 150),
    "C09": (8, 224),
    "C10": (8, 224),
    "P01": (10, 38),
    "P02": (10, 38),
    "P03": (10, 38),
    "P04": (10, 38),
    "P05": (10, 28),
    "P06": (10, 76),
    "P07": (10, 210),
    "P08": (10, 68),
    "P09": (10, 210),
}


# Shared padding on both halves keeps adjacent returns and shop fronts visible
# when an edge of the projected plane falls just outside the measured box.
side_room = {
    "N02": 58,
    "N03": 46,
    "N04": 46,
    "N05": 48,
    "N06": 82,
    "N07": 72,
    "K00": 90,
    "K01": 65,
    "K02": 75,
    "K04Y": 43,
    "K06": 58,
    "K08": 54,
    "K09a": 50,
    "K09b": 54,
    "K11Y": 56,
    "K13": 60,
    "K15c": 48,
    "K16a": 50,
    "K16b": 54,
    "K16c": 54,
    "S03": 74,
    "S03Y": 54,
    "S07": 118,
    "S04": 48,
    "S05": 47,
    "S06": 46,
    "S09": 42,
    "S10": 44,
    "S11": 55,
    "C01": 90,
    "C04": 88,
    "C05": 99,
    "C06": 42,
    "C07": 45,
    "C07Y": 48,
    "C09": 46,
    "P01": 69,
    "P07": 107,
    "P08": 119,
    "P09": 44,
}


def select():
    choice = {}
    for k in faces:
        for name in ("net.csv", "gorunen.csv"):
            with (W / "binalar" / k / name).open() as file:
                items = list(csv.reader(file))[1:]
            if items:
                break
        default = preferred.get(k)
        best = max(items, key=lambda r: float(r[3]) * min(1, float(r[8]) / 630) * min(1, int(r[6]) / 85))
        row = next((r for r in items if (int(r[0]), int(r[1])) == default and int(r[6]) > 12), best)
        choice[k] = tuple(map(int, [*row[:2], *row[4:8]]))
    (W / "panolar.json").write_text(json.dumps(choice, indent=2))
    return choice


def boards(i, choice):
    guard()
    a = shots[i - 1]
    n = round(a["sure_sn"] * 30)
    anchors = {0: "bas", n // 2: "orta", n - 1: "son"}
    # Additional full-width comparisons, using the encoded footage at
    # the exact timestamps from the review. Keep the 30 anchors separate.
    review = {
        1: [0, 106, 112],
        2: [131],
        3: [33],
        4: [28, 98],
        5: [5, 52, 87],
        6: [12, 24, 49],
        7: [41, 62],
        8: [51, 171, 181, 224],
        9: [0, 50, 200],
        10: [37, 68, 210],
    }[i]
    refs = {k: r for k, r in choice.items() if r[0] == i}
    ids = sorted({r[1] for r in refs.values()} | set(anchors) | set(review))
    right = cv.VideoCapture(str(R / f"oyun-aralik-{i:02}.mp4"))
    left = cv.VideoCapture(str(src / f"sol{i:02}.mp4"))
    # Decode only the chosen time stamps for local comparison.
    assert a["bitis"] <= 39.8 or a["baslangic"] >= 42.4
    expr = "+".join(f"eq(n\\,{j})" for j in ids)
    cmd = [
        "ffmpeg",
        "-v",
        "error",
        "-nostdin",
        "-threads",
        "2",
        "-ss",
        str(a["baslangic"]),
        "-i",
        "../kordon-streetview/kordon-streetview-2026-12-16.mov",
        "-an",
        "-filter_threads",
        "1",
        "-vf",
        "fps=30:round=up,select=" + expr,
        "-frames:v",
        str(len(ids)),
        "-fps_mode",
        "passthrough",
        "-pix_fmt",
        "bgr24",
        "-threads",
        "1",
        "-f",
        "rawvideo",
        "-",
    ]
    proc = subprocess.Popen(cmd, stdout=subprocess.PIPE)
    for j in ids:
        right.set(1, j)
        left.set(1, j)
        ok, model = right.read()
        assert ok
        ref = left.read()[1]
        if j in anchors or j in review:
            pair = np.full((540, 1920, 3), 13, np.uint8)
            pair[8:530, :960] = cv.resize(ref, (960, 522), interpolation=cv.INTER_LANCZOS4)
            pair[:, 960:] = cv.resize(model, (960, 540), interpolation=cv.INTER_LANCZOS4)
            if j in anchors:
                assert cv.imwrite(str(R / f"hizalama-{i:02}-{anchors[j]}.jpg"), pair, [1, 95])
            if j in review:
                (R / "kanit").mkdir(exist_ok=True)
                assert cv.imwrite(str(R / "kanit" / f"{i:02}-{j:03}.jpg"), pair, [1, 95])
        full = np.frombuffer(proc.stdout.read(3436 * 1870 * 3), np.uint8).reshape(1870, 3436, 3)
        for k, (_, f, x, y, w, h) in refs.items():
            if f != j:
                continue
            # One common camera crop, extra room for reveals and projected awnings.
            margin = max(side_room.get(k, 25), int(w * 0.19))
            l = max(0, x - margin)
            r = min(936, x + w + margin)
            top = max(113 if k in ("N06", "N07") else 0, y - (74 if k in ("C05", "P08", "P09") else 34))
            bottom = min(510, y + h + (76 if k in ("C02", "C03", "S03") else 44))
            H = min(900, round(920 * (bottom - top) / (r - l)))
            B = round(H * (r - l) / (bottom - top))
            panels = []
            for source in (full, model):
                ht, wd = source.shape[:2]
                sc = wd / 936
                dy = (ht - 510 * sc) * 0.5
                crop = source[
                    max(0, round(top * sc + dy)) : round(bottom * sc + dy), round(l * sc) : round(r * sc)
                ]
                panels.append(cv.resize(crop, (B, H), interpolation=cv.INTER_LANCZOS4))
            gap = np.full((H, 12, 3), 13, np.uint8)
            assert cv.imwrite(str(R / f"bina-{k}.jpg"), np.hstack((panels[0], gap, panels[1])), [1, 96])
    assert proc.wait() == 0
    left.release()
    right.release()
    print(i, "pano", len(refs), flush=True)


if __name__ == "__main__":
    choice = select()
    for i in [int(j) for j in sys.argv[1:]] or range(1, 11):
        boards(i, choice)
