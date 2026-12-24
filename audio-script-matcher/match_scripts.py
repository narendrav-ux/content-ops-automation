"""Check that each episode's audio matches its script, and find the right script when it does not.

python match_scripts.py episodes.csv --out result.csv
episodes.csv needs the columns: episode, audio, script (a .docx or .txt file)
"""
import argparse
import csv
import subprocess
import tempfile
from pathlib import Path

from rapidfuzz import fuzz

SAME, SIMILAR = 75, 70   # score out of 100


def read_script(path):
    path = Path(path)
    if path.suffix.lower() == ".docx":
        from docx import Document
        text = " ".join(p.text for p in Document(str(path)).paragraphs)
    else:
        text = path.read_text(encoding="utf-8")
    return " ".join(text.split())[:1500].lower()


def transcriber(model_name="base", seconds=25):
    """The opening lines are enough to tell episodes apart, so only the first seconds are transcribed."""
    import whisper
    model = whisper.load_model(model_name)

    def transcribe(audio):
        with tempfile.TemporaryDirectory() as tmp:
            clip = str(Path(tmp) / "clip.wav")
            subprocess.run(["ffmpeg", "-v", "error", "-y", "-t", str(seconds), "-i", str(audio),
                            "-ar", "16000", "-ac", "1", clip], check=True)
            return model.transcribe(clip)["text"]
    return transcribe


def match(episode, spoken, scripts):
    """(result, detail) for one episode. `scripts` is {episode: script text}."""
    spoken = " ".join(spoken.lower().split())[:300]
    if not spoken:
        return "Check", "no speech found"
    score = {ep: fuzz.partial_ratio(spoken, text) for ep, text in scripts.items() if text}
    if score.get(episode, 0) >= SAME:
        return "Yes", f"score {score[episode]:.0f}"
    best = max(score, key=score.get, default=None)
    if best is not None and best != episode and score[best] >= SIMILAR:
        return "No", f"sounds like {best}, score {score[best]:.0f}"
    return "No", "no clear match"


def main():
    ap = argparse.ArgumentParser(description="Match episode audio with scripts.")
    ap.add_argument("episodes", type=Path)
    ap.add_argument("--out", type=Path, default=Path("result.csv"))
    ap.add_argument("--model", default="base", help="Whisper model name")
    a = ap.parse_args()
    with a.episodes.open(encoding="utf-8-sig", newline="") as f:
        rows = list(csv.DictReader(f))
    base = a.episodes.parent
    scripts = {r["episode"]: read_script(base / r["script"]) for r in rows}
    transcribe = transcriber(a.model)

    results = []
    for r in rows:
        try:
            result = match(r["episode"], transcribe(base / r["audio"]), scripts)
        except subprocess.CalledProcessError:
            result = "Check", "audio cannot be read"
        results.append((r["episode"], *result))
        print(*results[-1], sep=" | ")
    with a.out.open("w", encoding="utf-8", newline="") as f:
        csv.writer(f).writerows([("Episode", "Match", "Detail"), *results])


if __name__ == "__main__":
    main()
