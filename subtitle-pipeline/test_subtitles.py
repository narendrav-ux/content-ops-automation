import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from embed_subtitles import output_size, srt_to_ass
from script_srt import align, cues


def timed(text, step=0.4):
    return [(i * step, i * step + 0.3, w) for i, w in enumerate(text.split())]


def test_script_spelling_with_voice_timing():
    result = align("Then Mira opened the gate.", timed("then Myra opened the gate"))
    assert [w for *_, w in result] == ["Then", "Mira", "opened", "the", "gate."]
    assert result[1][:2] == (0.4, 0.7)


def test_words_missed_by_the_recogniser_are_kept_in_order():
    result = align("one two three four five", timed("one two five"))
    assert [w for *_, w in result] == ["one", "two", "three", "four", "five"]
    assert all(x[0] <= y[0] for x, y in zip(result, result[1:]))
    assert align("anything", []) == []


def test_cues_end_at_sentences_and_never_overlap():
    c = cues(timed("The gate opened. Nobody was there, and " + "the long road went on " * 6 + "forever."))
    assert c[0].text == "The gate opened."
    assert all(len(x.text) <= 64 for x in c)
    assert all(x.end <= y.start for x, y in zip(c, c[1:]))


def test_ass_scales_and_cleans_text():
    ass = srt_to_ass("1\r\n00:00:01,500 --> 00:00:03,000\r\nHello {there}\r\nMira\r\n\r\n", 1080, 1080)
    assert r"Dialogue: 0,0:00:01.50,0:00:03.00,Main,,0,0,0,,Hello (there)\NMira" in ass
    assert "Arial,56,&H0000FFFF" in ass


def test_output_size_is_even_and_keeps_the_shape():
    assert output_size(720, 720, 1080) == (1080, 1080)
    assert output_size(478, 850, 1080) == (1080, 1920)
