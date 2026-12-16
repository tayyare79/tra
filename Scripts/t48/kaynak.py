"""Address every native MOV frame in the ten cuts without saving image samples."""

import csv
import shutil
import subprocess

import cv2 as cv
import numpy as np
from kapsam import replay, shots, track, visibility
from olcu import W, faces

source = "../kordon-streetview/kordon-streetview-2026-12-16.mov"


def samples(i, cut, poses, trace):
    t0 = cut["baslangic"]
    t1 = cut["bitis"]
    assert t1 <= 39.8 or t0 >= 42.4
    # Packet times include reordered B frames. Read only the video stream's index.
    times = subprocess.check_output(
        [
            "ffprobe",
            "-v",
            "error",
            "-read_intervals",
            f"{t0}%{t1 + 0.25}",
            "-select_streams",
            "v:0",
            "-show_entries",
            "packet=pts_time",
            "-of",
            "csv=p=0",
            source,
        ],
        text=True,
    )
    pts = sorted(float(t) for t in times.split() if t0 <= float(t) < t1)
    cmd = [
        "ffmpeg",
        "-nostdin",
        "-v",
        "error",
        "-xerror",
        "-threads",
        "2",
        "-ss",
        str(t0),
        "-t",
        str(cut["sure_sn"]),
        "-i",
        source,
        "-an",
        "-filter_threads",
        "1",
        "-vf",
        "scale=936:510:flags=lanczos,format=gray",
        "-fps_mode",
        "passthrough",
        "-threads",
        "1",
        "-f",
        "rawvideo",
        "-",
    ]
    with subprocess.Popen(cmd, stdout=subprocess.PIPE) as proc:
        for j, t in enumerate(pts):
            pixels = proc.stdout.read(936 * 510)
            assert len(pixels) == 936 * 510, (i, j, t, len(pts))
            pos = (t - t0) * 30
            low = min(int(pos), len(poses) - 1)
            frac = pos - low
            a = poses[low]
            b = poses[min(low + 1, len(poses) - 1)]
            pose = [x + frac * ((y - x + 180) % 360 - 180 if k == 3 else y - x) for k, (x, y) in enumerate(zip(a, b))]
            mask = visibility(i, pose)
            hist = np.bincount(mask.ravel(), minlength=len(faces) + 1)
            lap = cv.Laplacian(np.frombuffer(pixels, np.uint8).reshape(510, 936), cv.CV_32F)
            rows = {}
            for m, key in enumerate(faces, 1):
                area = int(hist[m])
                if area < 16:
                    continue
                x, y, w, h = cv.boundingRect(cv.compare(mask, m, cv.CMP_EQ))
                s = np.s_[y : y + h, x : x + w]
                score = round(float(lap[s][mask[s] == m].var()), 1)
                clear = int(w >= 16 and h >= 25 and area > 650 and score >= 115 and not trace[int(t * 10)]["bulanik"])
                rows[key] = [i, j, t, area, x, y, w, h, score, clear]
            yield [i, j, t, *hist[1:]], rows
        extra = proc.stdout.read()
        assert not extra, (i, len(pts), len(extra) // (936 * 510))
        assert proc.wait() == 0
    print(i, len(pts), flush=True)


def main():
    times = []
    refs = {k: [] for k in faces}
    trace = replay.load("kamera_izi")
    for i, (cut, poses) in enumerate(zip(shots, track()), 1):
        if shutil.disk_usage(".").free < 30 * 1024**3:
            raise SystemExit("Disk yetersiz")
        for row, seen in samples(i, cut, poses, trace):
            times.append(row)
            for key, r in seen.items():
                refs[key].append(r)
    with (W / "kareler-mov.csv").open("w") as fp:
        csv.writer(fp).writerows([["aralık", "yerel kare", "MOV PTS sn", *faces], *times])
    sep = "\n## Özgün MOV zamanları\n"

    def append(path, doc):
        path.write_text(path.read_text().split(sep)[0] + sep + "\n" + "\n".join(doc) + "\n")

    rows = [
        f"On kesitteki {len(times):,} özgün zaman damgası kareler-mov.csv içinde. Kamera konumu iki t47 örneği arasında ara değer alınarak hesaplandı. Zamanlar MOV akışındaki gerçek gösterim zamanlarıdır. Liste her yüz için toplam görünür alana göre sıralandı.",
        "",
        "|Yüz|Görünür|Net|",
        "|---|---:|---:|",
    ]
    for k, items in sorted(refs.items(), key=lambda item: -sum(r[3] for r in item[1])):
        folder = W / "binalar" / k
        good = [r for r in items if r[-1]]
        for name, values in [("net-mov", good), ("gorunen-mov", items)]:
            with (folder / (name + ".csv")).open("w") as fp:
                csv.writer(fp).writerows(
                    [["aralık", "yerel kare", "MOV PTS sn", "alan", "x", "y", "en", "boy", "Laplace", "net"], *values]
                )
        rows.append(f"|{k}|{len(items)}|{len(good)}|")
        append(
            folder / "OLCU.md",
            [
                f"Görünür {len(items)} kare ve netlik eşiğini geçen {len(good)} kare. Tüm kaynak zamanları gorunen-mov.csv, net adaylar net-mov.csv dosyasındadır."
            ],
        )
    append(W / "KAPSAM.md", rows)
    print("MOV", len(times), sum(sum(r[-1] for r in rows) for rows in refs.values()))


if __name__ == "__main__":
    main()
