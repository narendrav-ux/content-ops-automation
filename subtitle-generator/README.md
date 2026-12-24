# Subtitle generator

Makes an SRT file for every audio file in a folder, using faster-whisper on a normal CPU.

```
python make_srt.py audio subtitles --names "Mira, Arjun"
```

- `--names` gives the model a hint about character names. It helps, but names still need a check.
- Skips silent parts, which reduces made-up lines.
- Prints the time taken per file, so a bigger or smaller model is easy to choose.

This gives a first draft. A person still checks the text before delivery.

**Needs:** Python 3.10+, FFmpeg, `pip install faster-whisper`
