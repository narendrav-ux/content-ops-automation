"""Compare a delivery folder with the list of episodes that should be in it. Read-only.

python check_delivery.py <folder> --episodes 1,2,5-10 [--csv report.csv]
Exit code: 0 = all good, 1 = problems found, 2 = bad input.
"""
import argparse
import csv
import json
import re
import shutil
import subprocess
import sys
from collections import defaultdict
from pathlib import Path

VIDEO = {".mp4", ".mov", ".mkv"}
EPISODE = re.compile(r"(?:episode|ep)[\s._-]*0*(\d+)", re.I)


def parse_episodes(text: str) -> set[int]:
    out = set()
    for part in filter(None, (p.strip() for p in text.split(","))):
        first, _, last = part.partition("-")
        out.update(range(int(first), int(last or first) + 1))
    return out


def file_kind(name: str) -> str | None:
    n = name.lower()
    if n.endswith(".srt"):
        return "srt"
    if "clean" in n:
        return "clean"
    if "final" in n or "upscaled" in n:
        return "final"
    return None


def probe(path: Path) -> float | None:
    """Video length in seconds, or None if the file cannot be read."""
    r = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries",
                        "stream=codec_type:format=duration", "-of", "json", str(path)],
                       capture_output=True, text=True, timeout=120)
    try:
        d = json.loads(r.stdout)
        return float(d["format"]["duration"]) if d["streams"] else None
    except (ValueError, KeyError):
        return None


def check(root: Path, wanted: set[int], tolerance: float = 0.5, probe=probe) -> dict[int, list[str]]:
    """Problems per episode. Episode 0 holds files that could not be matched."""
    found = defaultdict(lambda: defaultdict(list))
    problems = {ep: [] for ep in sorted(wanted)}
    other = []
    for f in sorted(p for p in root.rglob("*") if p.is_file() and p.suffix.lower() in VIDEO | {".srt"}):
        number, kind = EPISODE.search(f.stem), file_kind(f.name)
        if not number or not kind:
            other.append(f"cannot identify {f.name}")
        elif int(number[1]) not in wanted:
            other.append(f"not in the list: {f.name}")
        else:
            found[int(number[1])][kind].append(f)

    for ep, issues in problems.items():
        length = {}
        for kind in ("clean", "final", "srt"):
            files = found[ep][kind]
            if not files:
                issues.append(f"{kind} missing")
            elif len(files) > 1:
                issues.append(f"{len(files)} {kind} files")
            elif kind == "srt":
                if files[0].stat().st_size == 0:
                    issues.append("srt is empty")
            else:
                length[kind] = probe(files[0])
                if length[kind] is None:
                    issues.append(f"{kind} cannot be read")
        if length.get("clean") and length.get("final"):
            gap = abs(length["clean"] - length["final"])
            if gap > tolerance:
                issues.append(f"clean and final differ by {gap:.1f}s")
    if other:
        problems[0] = other
    return problems


def main() -> int:
    ap = argparse.ArgumentParser(description="Check a delivery folder against an episode list.")
    ap.add_argument("folder", type=Path)
    ap.add_argument("--episodes", required=True, help="for example 1,2,5-10")
    ap.add_argument("--tolerance", type=float, default=0.5, help="allowed length gap in seconds")
    ap.add_argument("--csv", type=Path, help="also save the report as CSV")
    a = ap.parse_args()
    try:
        wanted = parse_episodes(a.episodes)
    except ValueError:
        ap.error("write episodes like 1,2,5-10")
    if not a.folder.is_dir():
        ap.error(f"folder not found: {a.folder}")
    if not shutil.which("ffprobe"):
        ap.error("ffprobe not found, install FFmpeg first")

    problems = check(a.folder, wanted, a.tolerance)
    rows = [(f"Ep {ep}" if ep else "Other files", "; ".join(p) or "OK") for ep, p in problems.items()]
    for name, result in rows:
        print(f"{name:<12} {result}")
    bad = sum(bool(problems[ep]) for ep in wanted)
    print(f"\n{len(wanted)} episodes checked, {bad} with problems")
    if a.csv:
        with a.csv.open("w", newline="", encoding="utf-8") as f:
            csv.writer(f).writerows([("Episode", "Result"), *rows])
    return 1 if any(problems.values()) else 0


if __name__ == "__main__":
    sys.exit(main())
