# Content Ops Automation

[![tests](https://github.com/narendrav-ux/content-ops-automation/actions/workflows/tests.yml/badge.svg)](https://github.com/narendrav-ux/content-ops-automation/actions/workflows/tests.yml)

Small tools that take repetitive work out of video production operations.
I work in content operations, where one show can have hundreds of episodes moving through artists, editors, reviewers and delivery.

| Project | Problem | What it does | Built with |
|---|---|---|---|
| [Drive video tools](drive-video-tools/) | Episode videos sit in many folders with mixed names | Collects and renames them in one folder, and lists every duration in a sheet | Python, Google Drive and Sheets APIs |
| [Audio and script matcher](audio-script-matcher/) | Audio files and scripts get swapped in large batches | Transcribes each opening and finds the script it belongs to | Python, Whisper, fuzzy matching |
| [Episode delivery checker](episode-delivery-checker/) | Missing or wrong files are found after delivery | Reports missing files, duplicates and duration gaps before delivery | Python, FFmpeg |
| [Slack budget bot](slack-budget-bot/) | Budget top-ups were requested in chat and entered by hand | Reads the request, checks permission and limits, and updates the budget | Python, Google Apps Script |
| [Subtitle pipeline](subtitle-pipeline/) | Subtitling and upscaling each episode by hand is slow | Makes subtitles from the voice and script, upscales the video and burns them in | Python, faster-whisper, FFmpeg |
| [Bulk stage creator](bulk-stage-creator/) | A review stage had to be created by hand for every episode | Creates all "Episode N" stages in one run | JavaScript |
| [WhatsApp class tracker](whatsapp-class-tracker/) (personal) | Class recordings and files get lost in group chats | Sorts them into a Google Sheet every day | Node.js, Google Apps Script |

These are cleaned-up public versions. Company names, links, IDs and data have been removed, and every example uses made-up data.
I built them with help from Claude (AI). I defined the problem, the rules and the checks.

## Run the tests

```
pip install pytest rapidfuzz
pytest
cd whatsapp-class-tracker && node --test
```
