"""Encode the t47 layout, offsets and ambience. Keep all reference footage local."""

import hashlib
import json
import re
import shutil
import subprocess
import sys
import time
from pathlib import Path

import numpy as np
from kapsam import replay, shots, timing
from olcu import R, W, faces
from PIL import Image, ImageDraw, ImageFont

src = Path("work/t47")
raw = W / "tekrar.bgra"
out = R / "kamera-esli-yan-yana.mp4"
frame = 1920 * 1080 * 4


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
    titles()
    offset = 0
    parts = []
    for i, a in enumerate(shots, 1):
        n = round(a["sure_sn"] * 30)
        assert a["bitis"] <= 39.8 or a["baslangic"] >= 42.4
        lag = timing.get(a["pano_id"], {}).get("oyun_one_kare", 0)
        assert lag in [0, 1]
        target = (offset + n) * frame
        deadline = time.monotonic() + 1200
        while not raw.exists() or raw.stat().st_size < target:
            guard()
            log = W / "final.log"
            if log.exists() and (
                "LogExit: Exiting." in log.read_text(errors="ignore")
                or "T48 incomplete" in log.read_text(errors="ignore")
            ):
                raise RuntimeError("Unreal stopped before shot " + str(i))
            if time.monotonic() > deadline:
                raise TimeoutError(i)
            time.sleep(2)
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


def nanite_records(log):
    """Count the mesh used in the delivered frame, even after a local shot correction."""
    pattern = r"T48 shot=(\d+) face=(\w+) triangles=(\d+) nanite=(\d+)"
    records = {(int(i), k): (int(n), int(on)) for i, k, n, on in re.findall(pattern, log)}
    folder = W / "onarim"
    if (folder / "uygulanan.json").exists():
        edits = json.loads((folder / "uygulanan.json").read_text())
        if edits["mp4"] == sha(out):
            for cut, item in edits["cuts"].items():
                i = int(cut)
                path = folder / f"ek{i}.log"
                assert sha(path) == item["log"] and sha(R / f"oyun-aralik-{i:02}.mp4") == item["game"]
                extra = path.read_text(errors="ignore")
                assert "T47 done steps=" in extra and "T48 incomplete" not in extra
                counts = {(int(s), k): (int(n), int(on)) for s, k, n, on in re.findall(pattern, extra)}
                for k in item["faces"]:
                    assert (i, k) in records and k in faces
                    records[i, k] = counts[i, k]
    return records


def check():
    guard()
    both = small(out, "crop=1888:526:16:306,scale=236:66:flags=area", 236, 66)
    assert len(both) == 1836
    result = []
    total = 0
    for i, a in enumerate(shots, 1):
        n = round(a["sure_sn"] * 30)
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
    log = (W / "final.log").read_text(errors="ignore")
    assert "T47 done steps=2156" in log and "T48 incomplete" not in log
    records = nanite_records(log)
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
    assert len(log.split("T47 step ")) == 11
    assert [line.rsplit(" ", 1)[0] for line in (W / "tekrar.txt").read_text().splitlines()] == replay.plan(False)
    (W / "nanite.json").write_text(json.dumps(counts, indent=2))
    print(len(counts), sum(counts.values()), min(counts.values()))


if __name__ == "__main__":
    if "check" not in sys.argv:
        encode()
    check()
