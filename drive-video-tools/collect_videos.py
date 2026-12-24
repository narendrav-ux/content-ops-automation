"""Copy videos from many subfolders into one folder, with clean episode names.

python collect_videos.py <source folder> <destination folder> --name "Episode {num}"          preview only
python collect_videos.py <source folder> <destination folder> --name "Episode {num}" --copy   copy for real
"""
import argparse
import re
from pathlib import PurePath

from drive_tools import children, connect, find_videos, folder_id, run

MARK = "Copied from file ID: "


def episode_number(name, path=()):
    """The nearest numbered folder decides. Ranges such as "EP 245-260" are ignored. Then the file name."""
    for folder in reversed(path):
        if not re.search(r"\d+\s*[-–]\s*\d+", folder) and (m := re.search(r"\d+", folder)):
            return int(m[0])
    stem = PurePath(name).stem
    m = re.search(r"(?:episode|ep)[\s._-]*(\d+)", stem, re.I) or re.match(r"\s*(\d+)(?:\D|$)", stem)
    return int(m[1]) if m else None


def plan(videos, existing, name_format="Episode {num}"):
    """[(video, new name)] for videos that were not copied before. Never reuses a name."""
    copied = {f["description"].split(MARK)[1].split()[0] for f in existing if MARK in f.get("description", "")}
    used = {f["name"].lower() for f in existing}
    todo = [(episode_number(v["name"], v["path"]), v) for v in videos if v["id"] not in copied]
    out = []
    for num, v in sorted(todo, key=lambda x: (x[0] is None, x[0] or 0, x[1]["name"].lower())):
        file = PurePath(v["name"])
        base = f"REVIEW - {file.stem}" if num is None else name_format.format(num=num)
        name, n = base + (file.suffix or ".mp4"), 2
        while name.lower() in used:
            name, n = f"{base} ({n}){file.suffix or '.mp4'}", n + 1
        used.add(name.lower())
        out.append((v, name))
    return out


def main():
    ap = argparse.ArgumentParser(description="Collect and rename episode videos in Google Drive.")
    ap.add_argument("source")
    ap.add_argument("destination")
    ap.add_argument("--name", default="Episode {num}", help='for example "EP_{num:03d}"')
    ap.add_argument("--copy", action="store_true", help="copy for real; without it, only a preview is shown")
    a = ap.parse_args()
    source, dest = folder_id(a.source), folder_id(a.destination)
    if source == dest:
        ap.error("source and destination are the same folder")

    drive, = connect(("drive", "v3"))
    todo = plan(find_videos(drive, source), children(drive, dest), a.name)
    failed = 0
    for video, name in todo:
        print(f"{'/'.join([*video['path'], video['name']])}  ->  {name}")
        if a.copy:
            try:
                run(drive.files().copy(fileId=video["id"], supportsAllDrives=True, fields="id",
                                       body={"name": name, "parents": [dest], "description": MARK + video["id"]}))
            except Exception as e:
                failed += 1
                print(f"   FAILED: {e}")
    print(f"\n{len(todo)} new videos, {failed} failed" if a.copy else f"\nPreview only: {len(todo)} videos would be copied")
    return 1 if failed else 0


if __name__ == "__main__":
    raise SystemExit(main())
