import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from match_scripts import match, read_script

SCRIPTS = {
    "Ep 1": "the rain had not stopped for three days when mira finally opened the old wooden gate",
    "Ep 2": "nobody in the village believed the clock tower could ring again after forty silent years",
}


def test_right_script_even_with_transcription_mistakes():
    assert match("Ep 1", "The rain had not stop for three days when Meera finally opened the old wooden gate", SCRIPTS)[0] == "Yes"


def test_swapped_audio_names_the_right_episode():
    result, detail = match("Ep 1", "Nobody in the village believed the clock tower could ring again", SCRIPTS)
    assert result == "No" and "Ep 2" in detail


def test_unknown_audio_and_silence():
    assert match("Ep 1", "Quarterly numbers will be shared on Friday by finance", SCRIPTS) == ("No", "no clear match")
    assert match("Ep 1", "  ", SCRIPTS) == ("Check", "no speech found")


def test_reads_text_script(tmp_path):
    (tmp_path / "a.txt").write_text("Hello\n  WORLD", encoding="utf-8")
    assert read_script(tmp_path / "a.txt") == "hello world"
