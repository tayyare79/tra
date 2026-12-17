"""Encode the t47 layout, offsets and ambience. Keep all reference footage local."""

import csv
import hashlib
import json
import re
import shutil
import subprocess
import sys
from pathlib import Path

import numpy as np
from kapsam import replay, shots, timing
from olcu import R, W, faces
from PIL import Image, ImageDraw, ImageFont

src = Path("work/t47")
raw = W / "tekrar.bgra"
out = R / "kamera-esli-yan-yana.mp4"
frame = 1920 * 1080 * 4
record = W / "tek-cekim.json"
logfile = W / "final.log"


def guard():
    if shutil.disk_usage(".").free < 30 * 1024**3:
        raise SystemExit("Disk < 30 GiB")


def ff(*args):
    guard()
    subprocess.run(
        [
            "ffmpeg",
            "-nostdin",
            "-v",
            "error",
            "-xerror",
            "-filter_complex_threads",
            "2",
            "-filter_threads",
            "2",
            "-y",
            *map(str, args),
        ],
        check=True,
    )


def verify(file, n, width=1920, height=1080):
    streams = json.loads(
        subprocess.check_output(
            ["ffprobe", "-v", "error", "-threads", "2", "-count_frames", "-show_streams", "-of", "json", file]
        )
    )["streams"]
    v = streams[0]
    assert (v["codec_name"], v["width"], v["height"], v["r_frame_rate"], int(v["nb_read_frames"])) == (
        "h264",
        width,
        height,
        "30/1",
        n,
    )
    assert abs(float(v["duration"]) - n / 30) < 0.001
    return streams


def titles():
    im = Image.new("RGBA", (1920, 1080))
    d = ImageDraw.Draw(im)
    font = ImageFont.truetype("/System/Library/Fonts/Supplemental/Futura.ttc", 40, index=2)
    for x, label, c in ((16, "GERÇEK GOOGLE MAPS", "#FFFFFF"), (968, "GPT 6.3 ile GTA HARİTASI", "#FF7048")):
        d.text((x, 284), label, c, font=font, anchor="ls")
    im.save(W / "etiket.png")
    # Compare the title pixels to the t47 design, if available.
    title = Path("work/t44/yy2/etiket.png")
    if title.exists():
        assert im.tobytes() == Image.open(title).convert("RGBA").tobytes()


def encode():
    guard()
    R.mkdir(exist_ok=True, parents=True)
    # The accepted source is one completed, contiguous 1080p take.
    assert raw.stat().st_size == 1836 * frame
    check_log()
    cuts = []
    titles()
    offset = 0
    parts = []
    for i, a in enumerate(shots, 1):
        n = round(a["sure_sn"] * 30)
        assert a["bitis"] <= 39.8 or a["baslangic"] >= 42.4
        lag = timing.get(a["pano_id"], {}).get("oyun_one_kare", 0)
        assert lag in [0, 1]
        left = src / f"sol{i:02}.mp4"
        verify(left, n, 936, 510)
        game = R / f"oyun-aralik-{i:02}.mp4"
        shift = ["-vf", f"trim=end_frame={n - 1},tpad=stop=1:stop_mode=clone"] if lag else []
        ff(
            "-f",
            "rawvideo",
            "-pixel_format",
            "bgra",
            "-video_size",
            "1920x1080",
            "-framerate",
            30,
            "-skip_initial_bytes",
            frame * (offset + lag),
            "-i",
            raw,
            *shift,
            "-frames:v",
            n,
            "-pix_fmt",
            "yuv420p",
            "-c:v",
            "libx264",
            "-preset",
            "veryfast",
            "-crf",
            "15",
            "-threads",
            "3",
            "-movflags",
            "+faststart",
            game,
        )
        verify(game, n)
        cuts.append({"shot": i, "first": offset, "count": n, "lag": lag, "game_sha256": sha(game)})
        part = W / f"yan{i:02}.mp4"
        ff(
            "-f",
            "lavfi",
            "-i",
            f"color=c=#0D0D0D:s=1920x1080:r=30:d={n / 30}",
            "-threads",
            "2",
            "-i",
            left,
            "-threads",
            "2",
            "-i",
            game,
            "-loop",
            "1",
            "-i",
            W / "etiket.png",
            "-filter_complex",
            "[1:v]pad=936:527:0:(oh-ih)/2:#0D0D0D,setsar=1[L];[2:v]scale=936:527:flags=lanczos,setsar=1[R];[0:v][L]overlay=16:306[a];[a][R]overlay=968:306[b];[b][3:v]overlay=0:0,format=yuv420p[v]",
            "-map",
            "[v]",
            "-frames:v",
            n,
            "-c:v",
            "libx264",
            "-preset",
            "fast",
            "-crf",
            "17",
            "-r",
            "30",
            "-threads",
            "4",
            part,
        )
        verify(part, n)
        parts.append(part)
        offset += n
        print(f"{i:02} {offset} kare", flush=True)
    assert offset == 1836 and raw.stat().st_size == offset * frame
    (W / "liste.txt").write_text("".join(f"file '{p.name}'\n" for p in parts))
    ff(
        "-f",
        "concat",
        "-safe",
        "0",
        "-i",
        W / "liste.txt",
        "-stream_loop",
        "-1",
        "-i",
        "Kaynak/Sesler/efekt/kordon_ambiyans.mp3",
        "-filter_complex",
        "[1:a]aresample=48000,aformat=channel_layouts=stereo,atrim=duration=61.2,volume=0.6,afade=t=in:d=0.4,afade=t=out:st=60.2:d=0.9[a]",
        "-map",
        "0:v",
        "-map",
        "[a]",
        "-c:v",
        "copy",
        "-c:a",
        "aac",
        "-b:a",
        "160k",
        "-movflags",
        "+faststart",
        out,
    )
    audio = verify(out, 1836)[1]
    assert audio["codec_name"] == "aac" and abs(float(audio["duration"]) - 61.2) < 0.03
    evidence = {
        "resolution": [1920, 1080],
        "fps": 30,
        "frames": offset,
        "raw_bytes": raw.stat().st_size,
        "raw_sha256": sha(raw),
        "log_sha256": sha(logfile),
        "track_sha256": sha(W / "tekrar.txt"),
        "cuts": cuts,
        "video_sha256": sha(out),
    }
    record.write_text(json.dumps(evidence, indent=2) + "\n")
    raw.unlink()


def small(path, filter_expr, w, h):
    data = subprocess.check_output(
        [
            "ffmpeg",
            "-nostdin",
            "-v",
            "error",
            "-xerror",
            "-threads",
            "2",
            "-i",
            path,
            "-filter_threads",
            "1",
            "-vf",
            filter_expr,
            "-fps_mode",
            "passthrough",
            "-pix_fmt",
            "rgb24",
            "-threads",
            "1",
            "-f",
            "rawvideo",
            "-",
        ]
    )
    return np.frombuffer(data, np.uint8).reshape(-1, h, w, 3).astype(np.int16)


def sha(path):
    with path.open("rb") as fp:
        return hashlib.file_digest(fp, "sha256").hexdigest()


def check_log():
    log = logfile.read_text(errors="ignore")
    assert log.count("T47 done steps=2156") == 1 and "T48 incomplete" not in log
    assert "-ResX=1920 -ResY=1080" in log and "-T47Tekrar -T48Detay" in log
    assert log.count("T47 step ") == 10
    pattern = r"T48 shot=(\d+) face=(\w+) triangles=(\d+) nanite=(\d+)"
    rows = re.findall(pattern, log)
    records = {(int(i), k): (int(n), int(on)) for i, k, n, on in rows}
    assert len(records) == len(rows)
    return records


def check():
    guard()
    info = json.loads(record.read_text())
    assert info["resolution"] == [1920, 1080] and info["fps"] == 30
    assert info["frames"] == 1836 and info["raw_bytes"] == 1836 * frame
    assert info["video_sha256"] == sha(out) and info["log_sha256"] == sha(logfile)
    assert info["track_sha256"] == sha(W / "tekrar.txt") and len(info["cuts"]) == len(shots)
    both = small(out, "crop=1888:526:16:306,scale=236:66:flags=area", 236, 66)
    assert len(both) == 1836
    result = []
    total = 0
    for i, a in enumerate(shots, 1):
        n = round(a["sure_sn"] * 30)
        cut = info["cuts"][i - 1]
        assert (cut["shot"], cut["first"], cut["count"]) == (i, total, n)
        assert cut["lag"] == timing.get(a["pano_id"], {}).get("oyun_one_kare", 0)
        assert cut["game_sha256"] == sha(R / f"oyun-aralik-{i:02}.mp4")
        left = small(src / f"sol{i:02}.mp4", "pad=936:526:0:8:#0D0D0D,scale=117:66:flags=area", 117, 66)
        game = small(R / f"oyun-aralik-{i:02}.mp4", "scale=117:66:flags=area", 117, 66)
        panels = both[total : total + n]
        err = [
            round(float(np.abs(p - r).mean((1, 2, 3)).max()), 2)
            for p, r in [(panels[:, :, :117], left), (panels[:, :, 119:], game)]
        ]
        assert max(err) < 6, (i, err)
        result.append([i, n, *err])
        total += n
    (W / "panel-kontrol.json").write_text(json.dumps(result))
    print("panel", result)
    records = check_log()
    counts = {}
    seen = set()
    for (shot, k), (n, on) in records.items():
        assert int(on) == 1 and int(n) > 0
        if k not in faces:
            continue
        seen.add((k, int(shot)))
        assert int(n) == counts.setdefault(k, int(n))
    assert seen == {(k, s) for k, b in faces.items() for s in b.views}
    assert min(counts.values()) >= 150000
    assert [line.rsplit(" ", 1)[0] for line in (W / "tekrar.txt").read_text().splitlines()] == replay.plan(False)
    (W / "nanite.json").write_text(json.dumps(counts, indent=2))
    stages = json.loads((W / "ucgenler.json").read_text())
    assert counts.keys() == stages.keys()
    with (R / "UCGENLER.csv").open("w", newline="", encoding="utf-8-sig") as file:
        writer = csv.writer(file)
        writer.writerow(["Yüz", "Model", "Yüzey sonrası", "Yüzey farkı", "Nanite"])
        for k in faces:
            before, after = stages[k]["model"], stages[k]["yuzey"]
            assert 0 < before <= after and counts[k] <= after, k
            writer.writerow([k, before, after, after - before, counts[k]])
    print(len(counts), sum(counts.values()), min(counts.values()))


if __name__ == "__main__":
    if "check" not in sys.argv:
        encode()
    check()
