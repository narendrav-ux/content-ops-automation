"""Handle one Slack thread reply: check it, update the budgets, reply."""
from dataclasses import dataclass, field

from messages import parse_requests, parse_show


@dataclass
class Settings:
    allowed_users: set[str] = field(default_factory=set)
    max_add: int = 3000
    dry_run: bool = True


def already_handled(message: dict, bot_id: str) -> bool:
    return any(bot_id in r.get("users", []) for r in message.get("reactions", []))


def handle(message: dict, parent: dict, slack, backend, settings: Settings, bot_id: str) -> bool:
    """`slack` needs reply(ts, text) and react(ts, name). Returns True if every module was updated."""
    ts = message["ts"]
    if message.get("bot_id") or already_handled(message, bot_id):
        return False
    requests = parse_requests(message.get("text", ""))
    if not requests:
        return False  # normal chat, stay quiet

    def refuse(text: str) -> bool:
        slack.reply(ts, text)
        slack.react(ts, "x")
        return False

    if message.get("user") not in settings.allowed_users:
        return refuse("⛔ You do not have permission to change budgets.")
    show = parse_show(parent.get("text", ""))
    if not show:
        return refuse("❌ The first message of this thread has no `Show Name - ...` line.")
    bad = [r for r in requests if not 0 < r.add <= settings.max_add]
    if bad:
        names = ", ".join(f"Module {r.module} (+{r.add:,})" for r in bad)
        return refuse(f"⛔ The limit is 1 to {settings.max_add:,} per module. Nothing was changed. Check: {names}")

    slack.react(ts, "eyes")  # claim the message before any budget changes
    lines, done = [f"*{show}*" + (" (dry run, nothing saved)" if settings.dry_run else "")], 0
    for r in requests:
        try:
            old, new = backend.refill(r.module, r.add, settings.dry_run)
        except Exception as e:  # one bad module must not stop the others
            lines.append(f"❌ Module {r.module}: {e.args[0] if e.args else type(e).__name__}")
        else:
            done += 1
            lines.append(f"✅ Module {r.module}: {old:,} → {new:,} (+{r.add:,})")
    lines.append(f"{done}/{len(requests)} modules done")
    slack.reply(ts, "\n".join(lines))
    ok = done == len(requests)
    slack.react(ts, "white_check_mark" if ok else "x")
    return ok
