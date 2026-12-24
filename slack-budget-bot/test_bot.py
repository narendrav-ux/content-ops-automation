import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from backend import DemoBackend
from bot import Settings, handle
from messages import Request, parse_requests

PARENT = {"ts": "1", "text": "Show Name - Demo Show"}


class FakeSlack:
    def __init__(self):
        self.replies, self.reactions = [], []

    def reply(self, ts, text):
        self.replies.append(text)

    def react(self, ts, name):
        self.reactions.append(name)


def run(text, user="U1", dry_run=False, **extra):
    slack, backend = FakeSlack(), DemoBackend({106: 5000, 107: 2000})
    ok = handle({"ts": "2", "user": user, "text": text, **extra}, PARENT, slack, backend,
                Settings({"U1"}, 3000, dry_run), "BOT")
    return ok, slack, backend.budgets


def test_reads_different_formats():
    text = "Module 106, Add credit 1,000\nmodule 107 add credits 500\nModule 108 - Add Credit +250"
    assert parse_requests(text) == [Request(106, 1000), Request(107, 500), Request(108, 250)]


def test_updates_budget():
    ok, slack, budgets = run("Module 106, add credit 1000")
    assert ok and budgets[106] == 6000 and "5,000 → 6,000" in slack.replies[0]
    assert slack.reactions == ["eyes", "white_check_mark"]


def test_dry_run_saves_nothing():
    ok, slack, budgets = run("Module 106, add credit 1000", dry_run=True)
    assert ok and budgets[106] == 5000 and "dry run" in slack.replies[0]


def test_stranger_is_refused():
    ok, slack, budgets = run("Module 106, add credit 1000", user="U2")
    assert not ok and budgets[106] == 5000 and "permission" in slack.replies[0]


def test_over_limit_changes_nothing():
    ok, slack, budgets = run("Module 106, add credit 100\nModule 107, add credit 9999")
    assert not ok and budgets == {106: 5000, 107: 2000} and "Module 107" in slack.replies[0]


def test_one_bad_module_does_not_stop_others():
    ok, slack, budgets = run("Module 999, add credit 100\nModule 106, add credit 100")
    assert not ok and budgets[106] == 5100 and "1/2" in slack.replies[0]


def test_handled_message_is_skipped():
    _, slack, budgets = run("Module 106, add credit 100", reactions=[{"name": "eyes", "users": ["BOT"]}])
    assert slack.replies == [] and budgets[106] == 5000


def test_normal_chat_is_ignored():
    _, slack, _ = run("thanks, looks good")
    assert slack.replies == [] and slack.reactions == []
