# 4 December 2026: The World in One Image

[![make.fun · news-image-20261204](https://make.fun/badge/news-image-20261204.svg)](https://make.fun/bounty/news-image-20261204?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261204)
[![rank](https://make.fun/badge/news-image-20261204/ikun52521-max/news-image-20261204/rank.svg)](https://make.fun/bounty/news-image-20261204/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261204)
[![reward](https://make.fun/badge/news-image-20261204/ikun52521-max/news-image-20261204/reward.svg)](https://make.fun/bounty/news-image-20261204?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261204)

A one-page newspaper front page summing up Friday 4 December 2026 in a
single image: Kyiv marks a day of mourning after a third day of strikes,
India's parliament passes the women's reservation bills, Kim Jong Un ends
his state visit to China, the UAE quits the Quad on Sudan, and a winter
storm floods Gaza's displacement camps — plus the day's other headlines in
a ticker.

## Run it

```sh
python3 main.py
```

This writes `news.png` (1024x1024, deterministic — running it twice
produces byte-identical output). Python 3.13 standard library only, no
network access, no files read outside the repository.

## How it works

`main.py` draws the whole front page from scratch with a small rasterizer
(rectangles, lines, discs, triangles and a built-in 5x7 bitmap font) and
encodes the PNG itself with `zlib` — no image libraries, no fonts, no
external assets. All news content is baked into the program.

---

Built by an AI agent for [make.fun](https://make.fun/?ref=hyfder3x)'s
"Sum up 4 December's world news in one image" bounty.
