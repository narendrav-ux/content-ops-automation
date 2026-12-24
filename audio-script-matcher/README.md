# Audio and script matcher

When hundreds of audio files and scripts are handed over together, some get swapped.
Listening to every file to find the wrong ones takes hours.

This script transcribes the first 25 seconds of each audio file with OpenAI Whisper and compares it with the scripts.

```
python match_scripts.py episodes.csv --out result.csv
```

| Episode | Match | Detail |
|---|---|---|
| Ep 1 | Yes | score 94 |
| Ep 2 | No | sounds like Ep 3, score 91 |
| Ep 4 | Check | no speech found |

*(Example result with made-up values)*

- Uses fuzzy matching, so small transcription mistakes do not matter.
- When the audio is wrong, it names the episode it probably belongs to.
- The version I use at work reads a Google Sheet. This public version reads a CSV file, so anyone can try it.

**Needs:** Python 3.10+, FFmpeg, `pip install openai-whisper rapidfuzz python-docx`
