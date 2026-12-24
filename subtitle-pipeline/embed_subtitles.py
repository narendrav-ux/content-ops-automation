"""Upscale a video and burn subtitles into it. The sound is copied without any change.

python embed_subtitles.py "Ep 1.mp4" "Ep 1.srt" "Ep 1 final.mp4" --size 1080
"""
import argparse
import re
import subprocess
import tempfile
from pathlib import Path

COLOURS = {"yellow": "&H0000FFFF", "white": "&H00FFFFFF"}   # ASS order is blue, green, red
TIME = re.compile(r"(\d+):(\d+):(\d+)[,.](\d+)\s*-->\s*(\d+):(\d+):(\d+)[,.](\d+)")


def ff(*args):
    return subprocess.run([str(a) for a in args], capture_output=True, text=True, check=True).stdout.strip()


def output_size(width, height, short_side):
    """Scale the shorter side to short_side. Both sides must be even numbers."""
    scale = short_side / min(width, height)
    return round(width * scale / 2) * 2, round(height * scale / 2) * 2


def srt_to_ass(srt, width, height, colour="yellow", font="Arial"):
    """Text size, outline and margin follow the video size, so every video looks the same."""
    unit = min(width, height)
    ass = f"""[Script Info]
ScriptType: v4.00+
PlayResX: {width}
PlayResY: {height}
ScaledBorderAndShadow: yes
YCbCr Matrix: TV.709

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: Main,{font},{unit * 0.052:.0f},{COLOURS[colour]},{COLOURS[colour]},&H00000000,&H80000000,-1,0,0,0,100,100,0,0,1,{unit * 0.0037:.1f},{unit * 0.0014:.1f},2,{unit * 0.05:.0f},{unit * 0.05:.0f},{unit * 0.08:.0f},1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
"""
    for block in re.split(r"\n\s*\n", srt.replace("\r\n", "\n").strip()):
        lines = block.split("\n")
        at = next((i for i, line in enumerate(lines) if TIME.search(line)), None)
        if at is None:
            continue
        t = TIME.search(lines[at]).groups()
        start, end = (f"{int(h)}:{m}:{s}.{ms.ljust(3, '0')[:2]}" for h, m, s, ms in (t[:4], t[4:]))
        text = r"\N".join(lines[at + 1:]).replace("{", "(").replace("}", ")")
        ass += f"Dialogue: 0,{start},{end},Main,,0,0,0,,{text}\n"
    return ass


def audio_hash(path):
    return ff("ffmpeg", "-v", "error", "-i", path, "-map", "0:a:0", "-c", "copy", "-f", "md5", "-")


def duration(path):
    return float(ff("ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", path))


def main():
    ap = argparse.ArgumentParser(description="Upscale a video and burn subtitles into it.")
    ap.add_argument("video", type=Path)
    ap.add_argument("srt", type=Path)
    ap.add_argument("output", type=Path)
    ap.add_argument("--size", type=int, default=1080, help="length of the shorter side in pixels")
    ap.add_argument("--sharpen", type=float, default=0.4, help="0 to 1")
    ap.add_argument("--colour", choices=COLOURS, default="yellow")
    ap.add_argument("--encoder", default="libx264", help="for example h264_qsv or h264_nvenc for a faster GPU encode")
    a = ap.parse_args()
    if a.output.exists():
        ap.error(f"{a.output} already exists")

    w, h = map(int, ff("ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries", "stream=width,height",
                       "-of", "csv=p=0:s=x", a.video).split("x")[:2])
    w, h = output_size(w, h, a.size)
    with tempfile.TemporaryDirectory() as tmp:
        (Path(tmp) / "subs.ass").write_text(srt_to_ass(a.srt.read_text(encoding="utf-8-sig"), w, h, a.colour), encoding="utf-8")
        # Running inside tmp avoids escaping Windows paths in the filter
        subprocess.run(["ffmpeg", "-v", "error", "-n", "-i", a.video.resolve(), "-map", "0:v:0", "-map", "0:a:0",
                        "-vf", f"scale={w}:{h}:flags=lanczos,cas={a.sharpen},ass=subs.ass,format=yuv420p",
                        "-c:v", a.encoder, "-b:v", f"{w * h * 8.5 / 1e6:.1f}M", "-c:a", "copy",
                        "-movflags", "+faststart", a.output.resolve()], cwd=tmp, check=True)

    problems = []
    if audio_hash(a.video) != audio_hash(a.output):
        problems.append("sound changed")
    if abs(duration(a.video) - duration(a.output)) > 0.2:
        problems.append("length changed")
    print(f"{a.output.name}: {w}x{h}, " + (", ".join(problems) if problems else "sound and length checked"))
    return 1 if problems else 0


if __name__ == "__main__":
    raise SystemExit(main())
