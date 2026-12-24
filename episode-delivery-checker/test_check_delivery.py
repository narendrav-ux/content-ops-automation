import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from check_delivery import check, parse_episodes


def folder(tmp_path, *names):
    for n in names:
        (tmp_path / n).write_text("x")
    return tmp_path


def full(ep):
    return [f"Ep {ep} clean.mp4", f"Ep {ep} final.mp4", f"Ep {ep}.srt"]


def same_length(path):
    return 60.0


def test_episode_list():
    assert parse_episodes("1,3, 5-7") == {1, 3, 5, 6, 7}


def test_complete_delivery(tmp_path):
    assert check(folder(tmp_path, *full(1), *full(2)), {1, 2}, probe=same_length) == {1: [], 2: []}


def test_missing_and_duplicate(tmp_path):
    root = folder(tmp_path, *full(1), "Ep 1 final v2.mp4", "Ep 2 clean.mp4")
    assert check(root, {1, 2}, probe=same_length) == {1: ["2 final files"], 2: ["final missing", "srt missing"]}


def test_length_gap(tmp_path):
    result = check(folder(tmp_path, *full(1)), {1}, probe=lambda p: 60.0 if "clean" in p.name else 57.0)
    assert result == {1: ["clean and final differ by 3.0s"]}


def test_empty_srt_and_unreadable_video(tmp_path):
    root = folder(tmp_path, *full(1))
    (root / "Ep 1.srt").write_text("")
    result = check(root, {1}, probe=lambda p: None if "final" in p.name else 60.0)
    assert result == {1: ["final cannot be read", "srt is empty"]}


def test_files_outside_the_list(tmp_path):
    root = folder(tmp_path, *full(1), "Ep 9 clean.mp4", "notes final.mp4")
    assert check(root, {1}, probe=same_length)[0] == ["not in the list: Ep 9 clean.mp4", "cannot identify notes final.mp4"]
