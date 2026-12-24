# Google Drive video tools

Episode videos arrive in many subfolders, with a different naming style from every editor.
These two scripts replace opening, copying, renaming and timing them one by one.

| Script | What it does |
|---|---|
| [collect_videos.py](collect_videos.py) | Scans all subfolders, finds each episode number and copies the videos to one folder with clean names |
| [video_durations.py](video_durations.py) | Writes the length of every video in a folder to a Google Sheet |

```
python collect_videos.py "SOURCE_FOLDER_LINK" "DESTINATION_FOLDER_LINK" --name "Episode {num}"
```

```
Batch 1/Ep 2/final_v3.mp4  ->  Episode 2.mp4
Batch 1/EP-10/cut.mp4  ->  Episode 10.mp4
teaser.mp4  ->  REVIEW - teaser.mp4

Preview only: 3 videos would be copied
```

- **Preview first:** nothing is copied until you add `--copy`. Source files are never changed or deleted.
- **Safe to run again:** each copy remembers its source, so a second run copies only new videos.
- **No guessing:** a video without a clear episode number is marked `REVIEW`.
- **Fast:** Drive copies the files on its side, so nothing is downloaded.

**Needs:** Python 3.10+, `pip install google-api-python-client google-auth`, and your own Google login.
I run these in Google Colab, where `from google.colab import auth; auth.authenticate_user()` does the login.
