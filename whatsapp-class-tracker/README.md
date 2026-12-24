# WhatsApp class tracker

A personal project. My data analytics class shares recordings, assignments and notes in busy WhatsApp groups, where they are easy to lose.
This bot reads the groups once a day and keeps everything in one Google Sheet.

| Lecture | Topic | Date | Class link | Assignment | Notes | Done? |
|---|---|---|---|---|---|---|
| Lecture 12 | Functions Part 2 | 16 Oct 2026 | link | Week 4.pdf | functions.ipynb | ☐ |

*(Example row with made-up data)*

## How it works

```
Windows Task Scheduler → bot.js reads new messages → Apps Script web app → Google Sheet + Drive
```

- Reads only the groups and teachers named in the settings. Other messages are ignored.
- Takes the lecture number and topic from the YouTube title.
- Files arrive before the recording. The bot waits and adds each file to the next lecture that is posted.
- Remembers what it has handled, so running it again does not create duplicates.

## Set up

1. Add [apps-script.gs](apps-script.gs) to a Google Sheet and deploy it as a web app.
2. Copy `config.example.json` to `config.json` and fill it in.
3. Run `npm install`, then `node bot.js --once`, and scan the QR code the first time.

`config.json` and the `.wwebjs_auth` folder hold your token and WhatsApp login. Git ignores them. Never share them.
WhatsApp does not officially support this library, so use it with care and only for your own groups.
