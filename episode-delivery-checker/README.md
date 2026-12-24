# Episode delivery checker

Before delivery, every episode needs a clean video, a final (upscaled and subtitled) video and an SRT file.
Checking that by hand across many episodes is slow, and it is easy to miss one. This script checks the whole folder and changes nothing.

```
python check_delivery.py "Delivery folder" --episodes 1-3 --csv report.csv
```

Output on a folder of generated test videos:

```
Ep 1         OK
Ep 2         srt is empty; clean and final differ by 2.0s
Ep 3         final missing; srt missing

3 episodes checked, 2 with problems
```

It finds missing files, duplicates, empty SRT files, unreadable videos, files that are not in the list, and clean and final versions of different lengths.
It does not judge picture quality or subtitle text. A person still reviews those.

**File names:** `Ep 12 clean.mp4`, `Ep 12 final.mp4`, `Ep 12.srt`
**Needs:** Python 3.10+ and FFmpeg
