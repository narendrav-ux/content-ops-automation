# Subtitle pipeline

Turns an episode without subtitles into a delivery-ready video: subtitles made from the voice and script, upscaled, and burned into the picture.

| Step | Script | What it does |
|---|---|---|
| 1a | [script_srt.py](script_srt.py) | Uses the script for the words and the voice for the timing, so names are spelled correctly |
| 1b | [make_srt.py](make_srt.py) | Makes a first draft for a whole folder when there is no script |
| 2 | [embed_subtitles.py](embed_subtitles.py) | Upscales, sharpens and burns in the subtitles |

```
python script_srt.py "Ep 1.wav" "Ep 1.txt" "Ep 1.srt"
python embed_subtitles.py "Ep 1.mp4" "Ep 1.srt" "Ep 1 final.mp4" --size 1080
```

- **Correct names:** the recogniser may hear "Myra", but the subtitle says "Mira" because the script does.
- **Readable:** lines end at sentences and pauses, stay on screen long enough, and never overlap.
- **Same look on every video:** text size, outline and margin follow the video size.
- **Original sound:** the audio is copied, then compared with the source to prove that nothing changed.

"Upscale" here means a sharp resize with FFmpeg, not AI upscaling. A person still watches the result before delivery.

**Needs:** Python 3.10+, FFmpeg with libass, `pip install faster-whisper`
