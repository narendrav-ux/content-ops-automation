"""Shows the bot on made-up messages. No Slack account needed."""
import sys

from backend import DemoBackend
from bot import Settings, handle


class Console:
    def reply(self, ts, text):
        print("  bot: " + text.replace("\n", "\n       "))

    def react(self, ts, name):
        print(f"  bot reacts :{name}:")


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    backend = DemoBackend({106: 5000, 107: 2000})
    settings = Settings(allowed_users={"U_PRODUCER"}, dry_run=False)
    parent = {"ts": "1", "text": "Show Name - Demo Show"}
    chat = [("U_PRODUCER", "Module 106, add credit 1000\nModule 107, add credit 500"),
            ("U_PRODUCER", "Module 106, add credit 50,000"),
            ("U_GUEST", "Module 106, add credit 100"),
            ("U_PRODUCER", "Module 999, add credit 100")]
    for i, (user, text) in enumerate(chat, 2):
        print(f"{user}: " + text.replace("\n", " / "))
        handle({"ts": str(i), "user": user, "text": text}, parent, Console(), backend, settings, "U_BOT")
        print()
