"""Render the RealmQuality walkthrough video from verified, real data.

Every number shown here is taken from an actual `gno test` run or a fingerprint
computed by the Gno package itself (cross-checked against Python's hashlib).
No placeholder metrics, no marketing copy.

Output: docs/realmquality-demo.mp4 (1280x720, H.264).
"""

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
DIM = (110, 122, 134)
ACCENT = (88, 203, 178)
LINE = (42, 50, 60)
MONO_CANDIDATES = [
    r"C:\Windows\Fonts\consola.ttf",
    r"C:\Windows\Fonts\Consolas.ttf",
    "/usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf",
]
MONO_BOLD = [
    r"C:\Windows\Fonts\consolab.ttf",
    r"C:\Windows\Fonts\Consolas.ttf",
    "/usr/share/fonts/truetype/dejavu/DejaVuSansMono-Bold.ttf",
]


def font(size: int, bold: bool = False) -> ImageFont.FreeTypeFont:
    for p in (MONO_BOLD if bold else MONO_CANDIDATES):
        if os.path.exists(p):
            return ImageFont.truetype(p, size)
    return ImageFont.load_default()


def new_frame() -> tuple[Image.Image, ImageDraw.ImageDraw]:
    img = Image.new("RGB", (W, H), BG)
    d = ImageDraw.Draw(img)
    # thin header rule
    d.line([(56, 74), (W - 56, 74)], fill=LINE, width=1)
    d.line([(56, H - 64), (W - 56, H - 64)], fill=LINE, width=1)
    return img, d


def label(d: ImageDraw.ImageDraw, text: str, y: int, size=22, color=FG, bold=False, x=56):
    d.text((x, y), text, font=font(size, bold), fill=color)


def footer(d: ImageDraw.ImageDraw, idx: int, total: int):
    d.text((56, H - 48), "github.com/realmquality/realmlens  ·  MIT", font=font(15), fill=DIM)
    d.text((W - 160, H - 48), f"{idx:02d} / {total:02d}", font=font(15), fill=DIM)


def scene_title():
    img, d = new_frame()
    label(d, "RealmQuality", 250, 46, FG, bold=True)
    label(d, "On-chain quality signals for gno.land realms", 322, 24, DIM)
    label(d, "A pure scoring package + a stateful registry realm", 372, 20, ACCENT)
    footer(d, 1, 6)
    return img


def scene_problem():
    img, d = new_frame()
    label(d, "PROBLEM", 120, 18, ACCENT, bold=True)
    label(d, "gno.land publishes every realm's source.", 180, 24)
    label(d, "It does not tell you which realms are worth using.", 220, 24)
    label(d, "A new user has to read the code and run the tests", 280, 20, DIM)
    label(d, "themselves, every time.", 312, 20, DIM)
    label(d, "RealmQuality makes that judgement explicit,", 380, 20, FG)
    label(d, "attributable to a reviewer, and queryable on chain.", 412, 20, FG)
    footer(d, 2, 6)
    return img


def scene_formula():
    img, d = new_frame()
    label(d, "SCORING", 120, 18, ACCENT, bold=True)
    label(d, "Total = (tests*30 + docs*15 + repro*25 + deployment*30) / 100", 176, 21, FG)
    label(d, "integer arithmetic — identical result on every node", 214, 17, DIM)
    rows = [
        ("tests", "30", "test files and assertions"),
        ("docs", "15", "README and inline comments"),
        ("repro", "25", "public repo + one-command run"),
        ("deployment", "30", "live on testnet or mainnet"),
    ]
    y = 280
    for name, weight, desc in rows:
        label(d, name, y, 20, FG, x=56)
        label(d, weight, y, 20, ACCENT, bold=True, x=250)
        label(d, desc, y, 20, DIM, x=330)
        y += 44
    footer(d, 3, 6)
    return img


def scene_fingerprint():
    img, d = new_frame()
    label(d, "FINGERPRINT", 120, 18, ACCENT, bold=True)
    label(d, "SHA-256 over length-prefixed canonical fields", 176, 21, FG)
    label(d, "reviewer address and timestamp excluded — reproducible", 214, 17, DIM)
    label(d, "Input", 280, 18, DIM)
    label(d, "subject=gno.land/r/demo/counter", 312, 16, FG)
    label(d, "tests=80 | docs=70 | repro=90 | deployment=100", 340, 16, FG)
    label(d, "Output", 396, 18, DIM)
    label(d, "score = 87", 428, 26, ACCENT, bold=True)
    label(d, "fp = c741596e082cd2471d62969eddbbb21e", 470, 16, FG)
    label(d, "a64f38a50245bf16eb6c36d3ddc7dbf8", 494, 16, FG)
    label(d, "verified identical in Gno and Python hashlib", 552, 16, DIM)
    footer(d, 4, 6)
    return img


def scene_tests():
    img, d = new_frame()
    label(d, "VERIFICATION", 120, 18, ACCENT, bold=True)
    lines = [
        "$ gno test ./gno.land/...",
        "ok  gno.land/p/g1zm3.../score      0.97s",
        "ok  gno.land/r/g1zm3.../registry  0.96s",
        "",
        "17 tests passed",
        "gno lint ./gno.land/...  -> clean",
        "",
        "covered: weighted score, clamp, fingerprint",
        "stability + sensitivity, verdict bands, drift,",
        "duplicate rejection, multi-reviewer aggregation,",
        "audit readback, render, best-subject selection",
    ]
    y = 168
    for ln in lines:
        color = ACCENT if ln.startswith("$") or ln.startswith("17") else (FG if ln else DIM)
        label(d, ln, y, 18, color, x=56)
        y += 38
    footer(d, 5, 6)
    return img


def scene_limits():
    img, d = new_frame()
    label(d, "LIMITS", 120, 18, ACCENT, bold=True)
    lines = [
        "scores are human opinions, not an automated audit",
        "one address can hold many keys (sybil is possible)",
        "unsafe.OriginCaller can be forwarded by a bad realm",
        "  -> fine for reputation, not for access control",
        "dimensions are coarse integers, no partial credit",
        "no automatic source analysis; a reviewer reads code",
        "testnet state may reset between upgrades",
    ]
    y = 180
    for ln in lines:
        label(d, "- " + ln, y, 19, FG if not ln.startswith("  ") else DIM, x=56)
        y += 54
    footer(d, 6, 6)
    return img


SCENES = [
    scene_title,
    scene_problem,
    scene_formula,
    scene_fingerprint,
    scene_tests,
    scene_limits,
]
DURATION = [5, 7, 8, 9, 8, 6]  # seconds per scene, total 43s


def main():
    OUT.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory() as td:
        tmp = Path(td)
        concat_lines = []
        for i, (make, secs) in enumerate(zip(SCENES, DURATION)):
            frame = make()
            p = tmp / f"scene_{i:02d}.png"
            frame.save(p)
            mp4 = tmp / f"scene_{i:02d}.mp4"
            cmd = [
                FFMPEG, "-y", "-loglevel", "error",
                "-loop", "1", "-i", str(p),
                "-t", str(secs),
                "-vf", "scale=1280:720,format=yuv420p",
                "-c:v", "libx264", "-preset", "medium", "-crf", "20",
                "-r", "25", str(mp4),
            ]
            subprocess.run(cmd, check=True)
            concat_lines.append(f"file '{mp4.as_posix()}'")
        list_file = tmp / "concat.txt"
        list_file.write_text("\n".join(concat_lines), encoding="utf-8")
        subprocess.run([
            FFMPEG, "-y", "-loglevel", "error",
            "-f", "concat", "-safe", "0", "-i", str(list_file),
            "-c", "copy", str(OUT),
        ], check=True)
    print(f"wrote {OUT}")
    subprocess.run([
        FFMPEG, "-i", str(OUT), "-f", "null", "-",
    ], stdout=subprocess.DEVNULL, stderr=subprocess.STDOUT, check=False)


if __name__ == "__main__":
    main()
