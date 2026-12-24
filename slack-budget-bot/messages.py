"""Read budget requests from Slack message text."""
import re
from dataclasses import dataclass

# "Module 106, add credit 1000" / "module 106 add credits 1,000" / "Module 106 - add credit +500"
_REQUEST = re.compile(
    r"module\s*#?\s*(\d+)\s*[,\-–:]?\s*add\s*credits?\s*[:\-]?\s*\+?\s*([\d,]+)", re.I)
_SHOW = re.compile(r"show\s*name\s*[-:–]\s*(.+)", re.I)


@dataclass(frozen=True)
class Request:
    module: int
    add: int


def parse_show(text: str) -> str | None:
    m = _SHOW.search(text or "")
    return m.group(1).strip() if m else None


def parse_requests(text: str) -> list[Request]:
    return [Request(int(m), int(a.replace(",", ""))) for m, a in _REQUEST.findall(text or "")]
