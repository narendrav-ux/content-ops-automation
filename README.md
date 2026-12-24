# Content Ops Automation

Small tools I use to take repetitive work out of video production operations.
I work in content operations, where one show can have hundreds of episodes moving through artists, editors, reviewers and delivery.

| Project | Problem | What it does | Built with |
|---|---|---|---|
| [Slack budget bot](slack-budget-bot/) | Budget top-ups were requested in chat and entered by hand | Reads a request in a Slack thread, checks permission and limits, updates the budget and replies in the thread | Python, Google Apps Script, GitHub Actions |
| [Episode delivery checker](episode-delivery-checker/) | Missing or wrong files were found after delivery | Compares a delivery folder with the episode list and reports missing files, duplicates and duration gaps | Python, ffprobe |
| [Bulk stage creator](bulk-stage-creator/) | A review stage had to be created by hand for every episode | Creates "Episode N" stages in one run from the browser console | JavaScript |

These are cleaned-up public versions. Company names, links, IDs and data have been removed, and every example uses made-up data.
I built them with help from Claude (AI). I defined the problem, the rules and the checks.

## Run the tests

```
pip install pytest
pytest
```
