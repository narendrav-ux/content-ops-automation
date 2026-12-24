"""Make an SRT that uses the exact words of the script and the timing of the voice.

python script_srt.py episode.wav script.txt episode.srt

Speech recognition gets the timing right but misspells names. The script has the right words but no timing.
"""
import argparse
import re
from difflib import SequenceMatcher
from pathlib import Path
from types import SimpleNamespace

from make_srt import load_audio, to_srt

MAX_CHARS, MAX_SECONDS, PAUSE = 64, 5, 0.9


def norm(word):
    return re.sub(r"[^\w]", "", word.lower())


def align(script, spoken):
    """Give every script word a time. spoken: [(start, end, word)]. Returns [(start, end, script word)]."""
    words, out = script.split(), []
    if not spoken:
        return out
    ops = SequenceMatcher(None, [norm(w) for w in words], [norm(w[2]) for w in spoken], autojunk=False).get_opcodes()
    for kind, a, b, c, d in ops:
        if kind == "equal":
            out += [(spoken[c + i][0], spoken[c + i][1], words[a + i]) for i in range(b - a)]
        elif b > a:   # heard differently: share the time between the script words by length
            start, end = (spoken[c][0], spoken[d - 1][1]) if d > c else (spoken[min(c, len(spoken) - 1)][0],) * 2
            total = sum(len(w) for w in words[a:b])
            for w in words[a:b]:
                stop = start + (end - start) * len(w) / total
                out.append((start, stop, w))
                start, total = stop, total - len(w)
    return out


def cues(words):
    """Group timed words into subtitles that end at sentences, pauses, or a comfortable length."""
    groups, current = [], []
    for w in words:
        if current and (w[0] - current[-1][1] > PAUSE or w[1] - current[0][0] > MAX_SECONDS
                        or len(" ".join(x[2] for x in [*current, w])) > MAX_CHARS):
            groups.append(current)
            current = []
        current.append(w)
        if re.search(r"[.!?…][\"”'’]*$", w[2]):
            groups.append(current)
            current = []
    if current:
        groups.append(current)
    out = []
    for i, g in enumerate(groups):
        limit = groups[i + 1][0][0] if i + 1 < len(groups) else float("inf")
        end = min(max(g[-1][1] + 0.25, g[0][0] + 1), limit)   # stay long enough to read, never overlap
        out.append(SimpleNamespace(start=g[0][0], end=end, text=" ".join(x[2] for x in g)))
    return out


def main():
    ap = argparse.ArgumentParser(description="Create an SRT from a script and its recording.")
    ap.add_argument("audio", type=Path)
    ap.add_argument("script", type=Path, help="plain text file with only the spoken words")
    ap.add_argument("srt", type=Path)
    ap.add_argument("--model", default="distil-large-v3")
    ap.add_argument("--language", default="en")
    a = ap.parse_args()

    from faster_whisper import WhisperModel
    segments, _ = WhisperModel(a.model, device="cpu", compute_type="int8").transcribe(
        load_audio(a.audio), language=a.language, vad_filter=True, word_timestamps=True)
    spoken = [(w.start, w.end, w.word.strip()) for s in segments for w in s.words]
    script = a.script.read_text(encoding="utf-8")
    result = cues(align(script, spoken))
    a.srt.write_text(to_srt(result), encoding="utf-8")
    same = SequenceMatcher(None, [norm(w) for w in script.split()], [norm(w[2]) for w in spoken], autojunk=False).ratio()
    print(f"{len(result)} subtitles, script and voice match {same:.0%}")
    if same < 0.8:
        print("Low match: check that this is the right script.")


if __name__ == "__main__":
    main()
