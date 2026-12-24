# Slack budget bot

A producer writes this in a show's Slack thread:

```
Module 106, add credit 1000
Module 107, add credit 500
```

The bot replies in the same thread:

```
*Demo Show*
✅ Module 106: 5,000 → 6,000 (+1,000)
✅ Module 107: 2,000 → 2,500 (+500)
2/2 modules done
```

## How it works

```
Slack message → Google Apps Script (trigger) → GitHub Actions job → bot.py → budget system
                                                                       └──→ reply in the Slack thread
```

- **Permission:** only listed users can change a budget.
- **Limit:** a request over the per-module limit is refused as a whole, so nothing is half done.
- **No double spending:** a message that already has the bot's reaction is skipped.
- **Dry run:** shows the result without saving. It is on by default.
- **One failure does not stop the rest:** each module is handled on its own.

## Try it without Slack

```
python demo.py
```

This public version holds the request rules (`bot.py`, `messages.py`) and the Slack trigger (`trigger.gs`). `backend.py` is a demo budget store.
The parts that connect to a real Slack workspace and a real budget system are private, so they are not included.
