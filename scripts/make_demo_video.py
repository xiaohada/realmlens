"""Render the RealmQuality demo as a terminal session replay.

Every command and every line of output below was run on this repository or
read from the Onyx testnet. No invented numbers. The on-chain fingerprint is
the value recorded at height 1682660 and is reproduced by both the Gno
package and scripts/rq.py.

Output: docs/realmquality-demo.mp4 (1280x720, H.264, 12 fps).
"""

from __future__ import annotations

import os
import subprocess
import tempfile
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "docs" / "realmquality-demo.mp4"
FFMPEG = r"D:\app\ffmpeg-master\bin\ffmpeg.exe"

W, H = 1280, 720
BG = (14, 17, 22)
FG = (224, 230, 236)
DIM = (104, 116, 128)
ACCENT = (88, 203, 178)
ERROR = (208, 138, 122)
LINE = (42, 50, 60)
FPS = 12

FONT_CANDIDATES = [
    r"C:\Windows\Fonts\consola.ttf",
    r"C:\Windows\Fonts\Consolas.ttf",
    "/usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf",
]
FONT_BOLD = [
    r"C:\Windows\Fonts\consolab.ttf",
    r"C:\Windows\Fonts\Consolas.ttf",
    "/usr/share/fonts/truetype/dejavu/DejaVuSansMono-Bold.ttf",
]


def font(size: int, bold: bool = False) -> ImageFont.FreeTypeFont:
    for p in (FONT_BOLD if bold else FONT_CANDIDATES):
        if os.path.exists(p):
            return ImageFont.truetype(p, size)
    return ImageFont.load_default()


def frame(lines: list[str], footer_idx: int, footer_total: int,
          title: str | None = None) -> Image.Image:
    img = Image.new("RGB", (W, H), BG)
    d = ImageDraw.Draw(img)
    y = 110
    if title:
        d.text((56, 60), title, font=font(16, True), fill=ACCENT)
    for raw in lines:
        text, color = raw, FG
        if raw.startswith("$ "):
            color = ACCENT
        elif raw.startswith("error:"):
            color = ERROR
        elif raw.startswith("height:") or raw.startswith("data:") or raw.startswith("##"):
            color = DIM
        d.text((56, y), text, font=font(18), fill=color)
        y += 30
    d.line([(56, H - 64), (W - 56, H - 64)], fill=LINE, width=1)
    d.text((56, H - 48), "github.com/xiaohada/realmlens   MIT", font=font(15), fill=DIM)
    d.text((W - 160, H - 48), f"{footer_idx:02d} / {footer_total:02d}", font=font(15), fill=DIM)
    return img


def reveal_frames(lines: list[str], idx: int, total: int,
                  chars_per_frame: int, title: str, hold: int) -> list[Image.Image]:
    """Type out the lines one character at a time, then hold the full screen."""
    full = "\n".join(lines)
    out: list[Image.Image] = []
    pos = 0
    while pos < len(full):
        pos = min(len(full), pos + chars_per_frame)
        partial = full[:pos].split("\n")
        out.append(frame(partial, idx, total, title))
    for _ in range(hold):
        out.append(frame(lines, idx, total, title))
    return out


# Scene 1: cover, held without typing.
SCENE_COVER = frame([
    "RealmQuality",
    "",
    "Review a gno.land realm from repository evidence,",
    "record the result on chain, read the leaderboard for free.",
    "",
    "gno.land/r/g1zm3e7pglvypkyy87uma4zckmalrqzuuuhdzwtq/registry",
], 1, 7)

# Scene 2: real output of `python scripts/rq.py inspect .` run in this repo.
SCENE_INSPECT = [
    "$ python scripts/rq.py inspect . --subject gno.land/r/demo/counter",
    "",
    "subject  gno.land/r/demo/counter",
    "reviewer g1zm3e7pglvypkyy87uma4zckmalrqzuuuhdzwtq",
    "",
    "dimension    score  evidence",
    "tests         100   2 test files, 17 test funcs, 2 package(s), CI=True",
    "docs          100   README 121 lines, Limits=True, command blocks=4",
    "repro         100   remote=yes, CI=1, gno test in README=True",
    "deployment     50   pkgpath in README=True",
    "",
    "proposed total  85/100",
]

# Scene 3: the reviewer adjusts the proposal and recomputes the fingerprint.
SCENE_REVIEW = [
    "Reviewer reads the code and adjusts the proposal.",
    "submitted: tests=80 docs=70 repro=90 deployment=100  total=87",
    "",
    "$ python scripts/rq.py fingerprint gno.land/r/demo/counter \\",
    "    g1zm3e7pglvypkyy87uma4zckmalrqzuuuhdzwtq 80 70 90 100 \\",
    '    "solid docs and tests"',
    "7823c165dd4e34895b3573c3fca2f5dcadd25b28f6ec2644151ffe3a7471d534",
    "",
    "same value as the assessment stored on chain",
]

# Scene 4: the submit transaction that actually ran, and its height.
SCENE_SUBMIT = [
    "$ gnokey maketx call \\",
    '    -pkgpath "gno.land/r/.../registry" -func Submit \\',
    '    -args "gno.land/r/demo/counter" -args 80 -args 70 \\',
    '    -args 90 -args 100 -args "solid docs and tests" \\',
    "    -gas-fee 20000ugnot -gas-wanted 15000000 \\",
    "    -chainid onyx-1 -remote https://rpc.onyx.testnets.gno.land:443",
    "",
    "ok: score=87 fingerprint=7823c165dd4e...",
    "height 1682660",
]

# Scene 5: duplicate guard, verified on chain.
SCENE_DUPLICATE = [
    "$ gnokey maketx call ... -func Submit",
    '    -args "gno.land/r/demo/counter" -args 80 -args 70 \\',
    '    -args 90 -args 100 -args "solid docs and tests"',
    "",
    "error: reviewer already assessed this subject",
    "",
    "second submission from the same key was rejected on chain",
]

# Scene 6: real output of `python scripts/rq.py query` against Onyx.
SCENE_QUERY = [
    "$ python scripts/rq.py query",
    "",
    "height: 0",
    "data: # RealmQuality registry",
    "",
    "## Leaderboard",
    "",
    "| Subject | Avg | Reviews |",
    "|---|---:|---:|",
    "| gno.land/r/demo/counter | 87 | 1 |",
    "",
    "## Recent assessments",
    "",
    "| Reviewer | Subject | Score | Fingerprint |",
    "|---|---|---:|---|",
    "| g1zm3e7pglvypkyy87uma4zckmalrqzuuuhdzwtq |",
    "  gno.land/r/demo/counter | 87 | 7823c165dd4e |",
]

# Scene 7: verification and limits.
SCENE_VERIFY = [
    "$ gno test ./gno.land/...             2 packages, 17 tests",
    "$ gno lint ./gno.land/...             clean",
    "$ python -m unittest discover -s tests -v    7 tests, OK",
    "",
    "Scores are opinions, not an audit.",
    "rq.py counts signals, not meaning.",
    "One address can hold many keys. No mainnet deployment.",
    "",
    "github.com/xiaohada/realmlens   MIT",
]


def build_scenes() -> list[list[Image.Image]]:
    return [
        [SCENE_COVER] * 48,
        reveal_frames(SCENE_INSPECT, 2, 7, 5, "EVIDENCE -> PROPOSAL", 36),
        reveal_frames(SCENE_REVIEW, 3, 7, 5, "REVIEWER ADJUSTS", 30),
        reveal_frames(SCENE_SUBMIT, 4, 7, 5, "ON-CHAIN SUBMIT", 30),
        reveal_frames(SCENE_DUPLICATE, 5, 7, 5, "DUPLICATE GUARD", 24),
        reveal_frames(SCENE_QUERY, 6, 7, 6, "LIVE LEADERBOARD", 36),
        reveal_frames(SCENE_VERIFY, 7, 7, 5, "VERIFICATION AND LIMITS", 30),
    ]


def main() -> None:
    OUT.parent.mkdir(parents=True, exist_ok=True)
    scenes = build_scenes()
    with tempfile.TemporaryDirectory() as td:
        tmp = Path(td)
        clips: list[Path] = []
        for si, frames in enumerate(scenes):
            for fi, im in enumerate(frames):
                im.save(tmp / f"s{si:02d}_{fi:04d}.png")
            clip = tmp / f"s{si:02d}.mp4"
            subprocess.run([
                FFMPEG, "-y", "-loglevel", "error",
                "-framerate", str(FPS),
                "-i", str(tmp / f"s{si:02d}_%04d.png"),
                "-vf", f"scale={W}:{H},format=yuv420p",
                "-c:v", "libx264", "-preset", "medium", "-crf", "20",
                "-r", str(FPS), str(clip),
            ], check=True)
            clips.append(clip)
        concat = tmp / "concat.txt"
        concat.write_text("\n".join(f"file '{c.as_posix()}'" for c in clips), encoding="utf-8")
        subprocess.run([
            FFMPEG, "-y", "-loglevel", "error",
            "-f", "concat", "-safe", "0", "-i", str(concat),
            "-c", "copy", str(OUT),
        ], check=True)
    print(f"wrote {OUT}")
    subprocess.run([FFMPEG, "-i", str(OUT), "-f", "null", "-"],
                   stdout=subprocess.DEVNULL, stderr=subprocess.STDOUT, check=False)


if __name__ == "__main__":
    main()
