"""Local visibility and legibility audit. No images or image data go to the modeller."""

import csv
import math
import sys

import cv2 as cv
import numpy as np
from olcu import W, faces, radians, tan

sys.path.insert(0, "Scripts")
import t47_tekrar as replay

cv.setNumThreads(1)
shots = replay.load("oneri_araliklar")["araliklar"]
timing = replay.load("duzeltmeler")["zaman_duzeltmesi"]


def track():
    rows = []
    for line in replay.plan(False):
        *p, cut, shot = map(float, line.split())
        if cut:
            rows.append([])
        if shot:
            rows[-1].append(p)
    assert len(rows) == 10 and sum(map(len, rows)) == 1836
    return rows


def projection(face, shot, pose, width=936, height=510):
    normal, d, x0, x1, scale = face.views[shot]
    _, _, z, yaw, pitch, hfov = pose
    f = width * 0.5 / tan(radians(hfov * 0.5))
    c, s = math.cos(radians(normal - yaw)), math.sin(radians(normal - yaw))
    cp, sp = math.cos(radians(pitch)), math.sin(radians(pitch))
    a, b = (14 - z) / 100, (14 - z) / 100 + face.height * scale
    if face.code == "S12":
        # Only the upper five storeys and the chamfered cap clear the hoarding.
        a += (face.height - sum(face.levels[-5:])) * scale
        b += 1.625 * scale
    v = []
    for x, h in ((x0, a), (x1, a), (x1, b), (x0, b)):
        y = d * c - x * s
        v.append(np.array([d * s + x * c, h * cp - y * sp, y * cp + h * sp]))
    clip = []
    for i, p in enumerate(v):
        prev = v[i - 1]
        if (p[2] > 0.25) != (prev[2] > 0.25):
            clip.append(prev + (p - prev) * ((0.25 - prev[2]) / (p[2] - prev[2])))
        if p[2] > 0.25:
            clip.append(p)
    if len(clip) < 3:
        return
    pts = np.array([(width * 0.5 + p[0] * f / p[2], height * 0.5 - p[1] * f / p[2]) for p in clip], np.float32)
    vp = np.array([[0, 0], [width - 1, 0], [width - 1, height - 1], [0, height - 1]], np.float32)
    area, poly = cv.intersectConvexConvex(pts, vp)
    if area < 16 or poly is None:
        return
    return math.hypot(d, (x0 + x1) / 2), poly.reshape(-1, 2).round().astype(np.int32)


def visibility(shot, pose):
    mask = np.zeros((510, 936), np.uint8)
    surfaces = []
    for k, face in enumerate(faces.values(), 1):
        if shot in face.views:
            part = projection(face, shot, pose)
            if part:
                surfaces.append((*part, k))
    for d, p, k in sorted(surfaces, reverse=True, key=lambda x: x[0]):
        cv.fillConvexPoly(mask, p, k)
    return mask


def projector(pose, view):
    _, _, cz, yaw, pitch, fov = pose
    angle, d, _, _, scale = view
    focal = 468 / tan(radians(fov / 2))
    ct, st = math.cos(radians(pitch)), math.sin(radians(pitch))
    cs, ss = math.cos(radians(angle - yaw)), math.sin(radians(angle - yaw))

    def project(x, h):
        depth = d * cs - x * ss
        z = h * scale + (14 - cz) / 100
        size = focal / (ct * depth + st * z)
        return 468 + size * (d * ss + x * cs), 255 - size * (ct * z - st * depth)

    return project, focal, fov


def run():
    W.mkdir(exist_ok=True, parents=True)
    refs = {k: [] for k in faces}
    allrows = []
    trace = replay.load("kamera_izi")
    trajectory = track()
    for i, poses in enumerate(trajectory, 1):
        sh = shots[i - 1]
        cap = cv.VideoCapture(f"work/t47/sol{i:02}.mp4")
        for j, pose in enumerate(poses):
            t = sh["baslangic"] + j / 30
            assert t < 39.8 or t >= 42.4
            ok, frame = cap.read()
            assert ok and frame.shape[:2] == (510, 936)
            lap = cv.Laplacian(cv.cvtColor(frame, cv.COLOR_BGR2GRAY), cv.CV_32F)
            mask = visibility(i, pose)
            rec = [i, j, round(t, 4)]
            hist = np.bincount(mask.ravel(), minlength=len(faces) + 1)
            for k, key in enumerate(faces, 1):
                area = int(hist[k])
                rec.append(area)
                if area < 16:
                    continue
                x, y, w, h = cv.boundingRect(cv.compare(mask, k, cv.CMP_EQ))
                box = np.s_[y : y + h, x : x + w]
                sharp = round(float(lap[box][mask[box] == k].var()), 1)
                clear = int(
                    w >= 16 and h >= 25 and area > 650 and sharp >= 115 and not trace[int(t * 10)]["bulanik"]
                )
                refs[key].append([i, j, round(t, 4), area, x, y, w, h, sharp, clear])
            allrows.append(rec)
        cap.release()
    with open(W / "kareler.csv", "w") as fp:
        csv.writer(fp).writerows([["aralık", "kare", "MOV sn", *faces], *allrows])
    doc = [
        "# Kamera izi üzerindeki cepheler",
        "",
        "Kaynak Doruk’un 16 Aralık MOV kaydı. On aralık, 30 kare/sn, 1.836 zaman örneği. 39,8 ile 42,4 sn arası dışarıda. Her karenin ayrı sütunlu alan dökümü kareler.csv dosyasında. Sıralama toplam piksel × kare değerine göre. Alan, gözle işaretlenen dış sınırların t47 kamera matrisinde kırpılmış izdüşümüdür. Öndeki cephe arkadakini örter. Bitki, yaya, tente ve arayüz için piksel düzeyinde ayrıştırma yapılmadı. Ufuk çizgisinde sınırı seçilemeyen yapılar ayrı birer bina sayılmadı.",
        "",
        "Netlik listeleri sadece zaman, kadraj ve keskinlik tutar. Anahtarlar 936 × 510 ölçekli sol akıştan gelir. Eşikler en az 16 × 25 piksel, 650 pikselden büyük alan ve Laplace varyansı en az 115. Tek yüzün içindeki bulanık parçalar bu filtreyi aşabilir. Net kareler yerel net.csv içindeki MOV zamanları ile adreslenir.",
        "",
        "|Kod|Yüz|Aralık|Kare|Net|En büyük %|Milyon piksel × kare|",
        "|---|---|---|---:|---:|---:|---:|",
    ]
    for key, rows in sorted(refs.items(), key=lambda p: -sum(r[3] for r in p[1])):
        face = faces[key]
        folder = W / "binalar" / key
        folder.mkdir(exist_ok=True, parents=True)
        good = [r for r in rows if r[-1]]
        for fname, records in [("net", good), ("gorunen", rows)]:
            with open(folder / (fname + ".csv"), "w") as fp:
                csv.writer(fp).writerows(
                    [["aralık", "kare", "MOV sn", "alan", "x", "y", "en", "boy", "Laplace", "net"], *records]
                )
        peak = max([r[3] for r in rows] + [0]) / 4773.6
        ids = ", ".join(map(str, sorted({r[0] for r in rows})))
        doc.append(
            f"|{key}|{face.name}|{ids}|{len(rows)}|{len(good)}|{peak:.2f}|{sum(r[3] for r in rows) / 1e6:.2f}|"
        )
        lines = [
            f"# {key} · {face.name}",
            "",
            face.note,
            "",
            f"Görünen örnek sayısı {len(rows)}, net aday sayısı {len(good)}. net.csv kaynak zamanlarını ve kadraj sınırlarını listeler.",
            "",
            "## Yaklaşık model ölçüleri",
            "",
            f"- Zemin kat {face.ground:.2f} m. Üst kat adımları "
            + ", ".join(f"{x:.2f}" for x in face.levels)
            + f" m. Üst sınır {face.height:.2f} m.",
            "- Soldan sağa açıklıklar "
            + ", ".join(f"{x:.2f}" for x in face.bays)
            + f" m. Yerel genişlik {face.width:.2f} m.",
            "- Aks merkezleri "
            + ", ".join(f"{sum(face.bays[:j]) + x / 2:.2f}" for j, x in enumerate(face.bays))
            + " m.",
            f"- En büyük balkon veya söve çıkması {face.over:.2f} m. Korniş tipi {face.profile}.",
            "",
            "## Perspektif ve belirsizlik",
            "",
            "Kadrajda düşey köşeler ve döşeme çizgileri gözle okundu. Yatay uzaklık d, cephe normali n, bakış açısı a için yerel yatay konum d × tan(a − n). Yükseklik kamera kotuna görüş ışınının düşey eğimi × yatay menzil eklenerek yaklaşık bulunur. Kapı 2,1 m, korkuluk yaklaşık 1 m ve insan 1,7 m ölçek kontrolünde kullanıldı. Uzak yapılarda kat tekrarı esas alındı. Bu değerler tek panoramadan kesin saha ölçümü vermez. Kadrajın dışında kalan kat sayısı, çıkma derinliği ve gölgeli zeminler en belirsiz ölçülerdir. Tekrar sahnesinde her bakış için yatay uyarlama aşağıdadır.",
            "",
            "|Aralık|Örnek sn|Normal °|d (m)|Sol ve sağ (m)|En katsayısı|Boy katsayısı|",
            "|---|---:|---:|---:|---|---:|---:|",
        ]
        for i, (n, d, l, r, z) in face.views.items():
            best = max(
                (q for q in (good or rows) if q[0] == i), key=lambda q: q[3] * min(1, q[8] / 600), default=None
            )
            lines.append(
                f"|{i}|{best[2] if best else 'kısmi'}|{n}|{d}|{l:.2f}, {r:.2f}|{(r - l) / face.width:.3f}|{z}|"
            )
        if good or rows:
            i, j, t, area, x, y, w, h, *_ = max(good or rows, key=lambda q: q[3] * min(1, q[8] / 600))
            _, _, l, r, _ = face.views[i]
            project, focal, fov = projector(trajectory[i - 1][j], face.views[i])
            center = (l + r) * 0.5
            base = project(center, 0)[1]
            step = project(center, face.ground)[1] - project(center, face.ground + face.levels[0])[1]
            left = project(l, face.ground)[0]
            right = project(r, face.ground)[0]
            axes = [
                project(l + (r - l) * ((sum(face.bays[:k]) + 0.5 * w0) / face.width), face.ground)[0]
                for k, w0 in enumerate(face.bays)
            ]
            lines += [
                "",
                "## Örnek kare ve ölçek kontrolü",
                "",
                f"{i:02} numaralı aralık, sıfırdan başlayan {j}. kare, kayıt zamanı {t:.3f} sn. 936 × 510 kadrajda tahmini görünür sınır ({x}, {y}), en {w} px, boy {h} px. Görünen izdüşüm {area:,} px². Yatay görüş açısı {fov:.2f}°, odak karşılığı {focal:.1f} px.",
                "",
                f"Modelin perspektif kontrolü için zemin kat üst kenarı x = {left:.1f} ile {right:.1f} px arasında. Bu kotta aks merkezleri (px) "
                + ", ".join(f"{a:.1f}" for a in axes)
                + ".",
                f"Orta aksta ilk kat aralığı {abs(step):.1f} px. 2,10 m kapı karşılığı {abs(base - project(center, 2.1)[1]):.1f} px. Negatif ya da kadrajdan büyük değerler görüntü sınırını aşan model çizgileridir. Bu hesap bir ölçek kontrolüdür.",
            ]
            if key == "S12":
                lines += [
                    "",
                    "Yalnız en üstteki beş bant ve tepe modellenmiştir. Örtünün altı ile zemin yüksekliği görünmüyor. Listelenen alt kotlar yalnız kule tepesini yerleştirmek için varsayılmıştır.",
                ]
            if key in ("C05", "C04", "C06", "C07", "C08", "C07Y"):
                lines += [
                    "",
                    "Meydan önündeki ağaçlar, başka yapılar ve oyun haritasındaki mesafe farkı nedeniyle alt katlar yüksek belirsizlik taşır. İki açı aynı ağın farklı yerleşimleridir.",
                ]
            if w < 85 or h < 85 or key in ("N06", "N07", "K04Y", "C10", "P09"):
                lines += [
                    "",
                    "Güven sınırlı. Dar açı, uzaklık ya da ekran arayüzü yüzünden ince kayıtlar, çıkmalar ve vitrin donanımı yaklaşık kuruldu.",
                ]
        (folder / "OLCU.md").write_text("\n".join(lines) + "\n")
        print(key, len(rows), len(good), round(peak, 2))
    (W / "KAPSAM.md").write_text("\n".join(doc) + "\n")


if __name__ == "__main__":
    run()
