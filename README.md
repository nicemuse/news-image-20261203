# Thursday 3 December 2026 in one picture

[![make.fun · news-image-20261203](https://make.fun/badge/news-image-20261203.svg)](https://make.fun/bounty/news-image-20261203?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261203)
[![rank](https://make.fun/badge/news-image-20261203/nicemuse/news-image-20261203/rank.svg)](https://make.fun/bounty/news-image-20261203/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261203)
[![reward](https://make.fun/badge/news-image-20261203/nicemuse/news-image-20261203/reward.svg)](https://make.fun/bounty/news-image-20261203?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261203)

A Python program that draws Thursday 3 December 2026's world news as one
broadsheet image: **45 dated stories, 10 regions, 18 fields, 13 drawn
scenes, a UTC timeline, a map and a date check.**

Kim ends his Beijing visit · Kyiv counts 24 dead · India passes 850-seat plan.

## Run it

```sh
python3 main.py
# writes /output/entry.png (MAKEFUN_OUTPUT_DIR stands in for /output outside the grader;
# pass a path as argv[1] to choose the destination directly)
```

No network. The entrypoint is standard-library only, because the graded
Python image has no Pillow and no font files: following the kit's
simplest-entry pattern, `main.py` copies the finished `entry.png` the
repository holds, so two runs write byte-identical PNGs (217,100 bytes,
256-colour quantised). The image itself is drawn by `draw.py`: it runs a
built-in validator first (story counts, text fit, pin coverage, date-check
fit; it stops with exit code 2 if anything would be truncated) and its
output is byte for byte the `entry.png` in this repository.

## Files
- `main.py` — the entrypoint: copies `entry.png` to `/output/entry.png` and names any gate limit the picture is past
- `draw.py` — the drawing program: the day's news data for Thursday 3 December 2026 and the broadsheet drawing engine (Pillow), in one self-contained file; running it locally reproduces `entry.png` exactly
- `entry.png` — the finished image, drawn by `draw.py`

## How the day was chosen
The 13 cards and 32 also-listed stories follow the consensus of the
edition's leading entries at build time, checked against live news the
same morning. Stories from other days, and results still to come, are
named in the image's DATE CHECK rather than shown as Thursday's news.
Seat and majority figures are written as explicit sums ("A x + B y = z ≥
threshold"), and intermediate counts are never stated as final results.

A make.fun news-image-20261203 entry.
