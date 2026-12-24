import sys
from pathlib import Path
from types import SimpleNamespace

import pytest

sys.path.insert(0, str(Path(__file__).parent))
from collect_videos import MARK, episode_number, plan
from drive_tools import FOLDER, find_videos, folder_id, run
from video_durations import fmt, report


class FakeDrive:
    """Answers files().list() from a dict, one file per page, to test paging too."""

    def __init__(self, tree):
        self.tree = tree

    def files(self):
        return self

    def list(self, q, pageToken, **_):
        items, i = self.tree.get(q.split("'")[1], []), int(pageToken or 0)
        page = {"files": items[i:i + 1]}
        if i + 1 < len(items):
            page["nextPageToken"] = str(i + 1)
        return SimpleNamespace(execute=lambda: page)


def video(id, name, path=(), **extra):
    return {"id": id, "name": name, "mimeType": "video/mp4", "path": list(path), **extra}


def folder(id, name):
    return {"id": id, "name": name, "mimeType": FOLDER}


def test_finds_videos_in_all_subfolders_in_natural_order():
    drive = FakeDrive({
        "root": [folder("b", "Episode 10"), folder("a", "Episode 2"), {"id": "d", "name": "notes.txt", "mimeType": "text/plain"}],
        "a": [video("v2", "cut.mp4")],
        "b": [video("v10", "cut.mp4"), folder("root", "loop")],
    })
    assert [(v["id"], v["path"]) for v in find_videos(drive, "root")] == [("v2", ["Episode 2"]), ("v10", ["Episode 10"])]


@pytest.mark.parametrize("name, path, expected", [
    ("final.mp4", ["Show", "Ep 12"], 12),
    ("Ep 250.mp4", ["EP 245-260"], 250),
    ("Show 2 Episode_07 v3.mp4", [], 7),
    ("031 final.mp4", [], 31),
    ("trailer.mp4", [], None),
])
def test_episode_number(name, path, expected):
    assert episode_number(name, path) == expected


def test_plan_skips_copied_files_and_never_repeats_a_name():
    videos = [video("1", "ep 1.mp4"), video("2", "ep 1 new.mov"), video("3", "ep 1 alt.mp4"), video("4", "trailer.mp4")]
    existing = [{"name": "Episode 1.mp4", "description": MARK + "1"}]
    assert [(v["id"], name) for v, name in plan(videos, existing)] == [
        ("3", "Episode 1 (2).mp4"), ("2", "Episode 1.mov"), ("4", "REVIEW - trailer.mp4")]


def test_folder_id():
    assert folder_id("https://drive.google.com/drive/folders/abc-1_2?usp=sharing") == folder_id("abc-1_2") == "abc-1_2"


def test_retries_only_temporary_errors():
    def request(status, fails):
        left = [fails]

        def execute():
            if left[0]:
                left[0] -= 1
                error = RuntimeError(str(status))
                error.resp = SimpleNamespace(status=status)
                raise error
            return "ok"
        return SimpleNamespace(execute=execute)

    assert run(request(503, 2), sleep=lambda s: None) == "ok"
    with pytest.raises(RuntimeError):
        run(request(404, 1), sleep=lambda s: None)


def test_duration_report():
    assert (fmt(65), fmt(3661)) == ("01:05", "01:01:01")
    rows = report([video("1", "a.mp4", ["Ep 1"], videoMediaMetadata={"durationMillis": "90000"}), video("2", "b.mp4")])
    assert [r[3] for r in rows[1:]] == ["01:30", "not ready in Drive"]
