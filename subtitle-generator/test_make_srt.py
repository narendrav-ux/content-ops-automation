import sys
from pathlib import Path
from types import SimpleNamespace as Segment

sys.path.insert(0, str(Path(__file__).parent))
from make_srt import timestamp, to_srt


def test_timestamp_rounds_up_to_the_next_second():
    assert timestamp(3661.5) == "01:01:01,500"
    assert timestamp(1.9996) == "00:00:02,000"


def test_srt_format():
    segments = [Segment(start=0, end=1.25, text=" Hello. "), Segment(start=2, end=3, text="Bye.")]
    assert to_srt(segments) == ("1\n00:00:00,000 --> 00:00:01,250\nHello.\n\n"
                                "2\n00:00:02,000 --> 00:00:03,000\nBye.\n\n")
