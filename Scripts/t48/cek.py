"""One short 540p shot, or the single full-resolution take. No writes in work/t47."""

import json
import os
import shutil
import subprocess
import sys
from pathlib import Path

from kapsam import replay
from olcu import R, W


def capture(mode, ids):
    final = mode == "final"
    if not final:
        assert 1 <= int(mode) <= 10
    w, h = (1920, 1080) if final else (960, 540)
    rows = []
    i = 0
    n = 0
    for line in replay.plan(False):
        *_, cut, save = line.split()
        if int(cut):
            i += 1
            j = 0
        if not final and i != int(mode):
            continue
        if int(save):
            j += 1
            if not final and j - 1 not in ids:
                continue
            n += 1
        rows.append(line + f" {i}")
    assert n == (1836 if final else len(ids))
    path = W / "tekrar.bgra"
    if path.exists():
        raise FileExistsError(path)
    if final:
        assert not (R / "kamera-esli-yan-yana.mp4").exists()
    if shutil.disk_usage(".").free < 31 * 1024**3 + n * w * h * 4:
        raise SystemExit("Disk yetersiz")
    (W / "tekrar.txt").write_text("\n".join(rows) + "\n")
    name = "final" if final else "prova" + mode
    env = os.environ.copy()
    env.pop("GORUNUR", None)
    launcher = ["zsh", "Scripts/run.sh"]
    if not Path("Scripts/run.sh").exists():
        editor = Path(os.getenv("UE", "/Users/Shared/Epic Games/UE_5.9/Engine")) / "Binaries/Mac/UnrealEditor-Cmd"
        launcher = [
            str(editor),
            str(Path("Kordon.uproject").resolve()),
            "-notraceserver",
            "-noautoupload",
            "-NoP4",
            "-NoLiveCoding",
            "-NoCrashDialog",
            "-NoSendAnalytics",
            "-stdout",
            "-FullStdOutLogOutput",
        ]
    with open(W / (name + ".log"), "w") as fp:
        subprocess.run(
            [
                "nice",
                "-n",
                "10",
                *launcher,
                "/Game/Maps/Kordon",
                "-game",
                "-metal",
                "-windowed",
                f"-ResX={w}",
                f"-ResY={h}",
                "-ForceRes",
                "-KuryeCekim",
                "-T47Tekrar",
                "-T48Detay",
                "-UseFixedTimeStep",
                "-FPS=30",
                "-NoVSync",
                "-ExecCmds=r.ExposureOffset 0.48,r.Nanite.MaxPixelsPerEdge 0.45",
                "-nosound",
                "-RenderOffscreen",
                "-unattended",
                "-nosplash",
            ],
            env=env,
            stdout=fp,
            stderr=subprocess.STDOUT,
            check=True,
        )
    assert path.stat().st_size == n * w * h * 4
    if not final:
        dest = W / (name + ".mp4")
        sample = max(1, (n + 5) // 6)
        height = (n + sample - 1) // sample
        subprocess.run(
            [
                "ffmpeg",
                "-nostdin",
                "-y",
                "-v",
                "error",
                "-f",
                "rawvideo",
                "-s",
                "960x540",
                "-r",
                "30",
                "-pix_fmt",
                "bgra",
                "-i",
                path,
                "-pix_fmt",
                "yuv420p",
                "-threads",
                "3",
                "-crf",
                "12",
                "-preset",
                "veryfast",
                dest,
            ],
            check=True,
        )
        count = int(
            subprocess.check_output(
                [
                    "ffprobe",
                    "-v",
                    "error",
                    "-select_streams",
                    "v",
                    "-count_frames",
                    "-show_entries",
                    "stream=nb_read_frames",
                    "-of",
                    "csv=p=0",
                    dest,
                ]
            )
        )
        assert count == n
        path.unlink()
        (W / (name + ".json")).write_text(json.dumps(sorted(ids)))
        subprocess.run(
            [
                "ffmpeg",
                "-nostdin",
                "-y",
                "-v",
                "error",
                "-threads",
                "2",
                "-i",
                dest,
                "-filter_threads",
                "1",
                "-vf",
                f"select=not(mod(n\\,{sample})),tile=1x{height}",
                "-frames:v",
                "1",
                "-q:v",
                "2",
                W / (name + ".jpg"),
            ],
            check=True,
        )


if __name__ == "__main__":
    plan = W / "tekrar.txt"
    # Short reviews after the final take must not replace the full camera list.
    previous = plan.read_bytes() if sys.argv[1] != "final" and plan.exists() else None
    try:
        capture(sys.argv[1], set(map(int, sys.argv[2:])))
    finally:
        if previous is not None:
            plan.write_bytes(previous)
