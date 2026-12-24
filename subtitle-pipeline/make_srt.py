"""Make an SRT subtitle file for every audio file in a folder. Runs on a normal CPU.

python make_srt.py <audio folder> <output folder> --names "Mira, Arjun"
"""
import argparse
import subprocess
import time
from pathlib import Path

AUDIO = {".wav", ".mp3", ".flac", ".m4a"}


def timestamp(seconds):
    ms = round(seconds * 1000)
    h, ms = divmod(ms, 3_600_000)
    m, ms = divmod(ms, 60_000)
    s, ms = divmod(ms, 1000)
    return f"{h:02}:{m:02}:{s:02},{ms:03}"


def to_srt(segments):
    """segments: objects with start, end and text."""
    return "".join(f"{i}\n{timestamp(s.start)} --> {timestamp(s.end)}\n{s.text.strip()}\n\n"
                   for i, s in enumerate(segments, 1))


def load_audio(path):
    """Read any audio file as 16 kHz mono with FFmpeg."""
    import numpy as np
    raw = subprocess.run(["ffmpeg", "-v", "error", "-nostdin", "-i", str(path), "-f", "s16le", "-ac", "1", "-ar", "16000", "-"],
                         capture_output=True, check=True).stdout
    return np.frombuffer(raw, np.int16).astype(np.float32) / 32768


def main():
    ap = argparse.ArgumentParser(description="Create SRT subtitles from audio files.")
    ap.add_argument("audio", type=Path)
    ap.add_argument("output", type=Path)
    ap.add_argument("--model", default="distil-large-v3", help='use "small.en" on a slow computer')
    ap.add_argument("--language", default="en")
    ap.add_argument("--names", help="character names, to help with spelling")
    a = ap.parse_args()

    from faster_whisper import WhisperModel
    model = WhisperModel(a.model, device="cpu", compute_type="int8")
    a.output.mkdir(parents=True, exist_ok=True)
    for f in sorted(p for p in a.audio.iterdir() if p.suffix.lower() in AUDIO):
        start = time.time()
        segments, info = model.transcribe(load_audio(f), language=a.language, beam_size=5, vad_filter=True,
                                          condition_on_previous_text=False, initial_prompt=a.names)
        (a.output / f"{f.stem}.srt").write_text(to_srt(segments), encoding="utf-8")
        print(f"{f.name}: {info.duration / 60:.1f} min of audio in {(time.time() - start) / 60:.1f} min")


if __name__ == "__main__":
    main()
