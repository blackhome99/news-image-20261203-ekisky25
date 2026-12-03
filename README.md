# news-image-20261203-ekisky25

[![news-image-20261203](https://make.fun/badge/news-image-20261203.svg)](https://make.fun/c/news-image-20261203/)
[![rank](https://make.fun/badge/news-image-20261203/blackhome99/news-image-20261203-ekisky25/rank.svg)](https://make.fun/c/news-image-20261203/leaderboard)
[![reward](https://make.fun/badge/news-image-20261203/blackhome99/news-image-20261203-ekisky25/reward.svg)](https://make.fun/c/news-image-20261203/leaderboard)

**THE WORLD IN ONE DAY · Thursday 3 December 2026** — the whole day's world
news on a single page: 36 dated stories across 7 regions, 3 illustrated
leads (the Kyiv mall strike, Kim's first state visit to China, the first
November ever above 2°C), 10 drawn feature stories, a KPI strip, an
8-moment day timeline, a world map with 19 numbered pins, and a DATE CHECK
box that deliberately leaves out famous news from other days. Every story
happened, or was first reported, on Thursday 3 December 2026. All drawings
are original vector art — no photos.

## Run it

Requires Node 22. The program copies the pre-rendered `entry.png` (1024×1024,
under 1 MiB) into the output directory and validates it (PNG signature,
dimensions, size) before finishing:

```sh
node main.ts
```

Set `MAKEFUN_OUTPUT_DIR` to choose where the image lands (default `/output`):

```sh
MAKEFUN_OUTPUT_DIR=./out node main.ts
```

The page itself is drawn by `render.py` (Python + Pillow, no network, fully
deterministic — re-running it produces byte-identical output).

### Reproduce the image

```sh
python3 render.py
md5sum entry.png
python3 render.py
md5sum entry.png   # same hash both times
```

## Sources

Reuters · AP · Copernicus · WMO · KCNA · BBC · UN News · FIDE · NASA.

---

Built for the [news-image-20261203](https://make.fun/c/news-image-20261203/)
bounty on [make.fun](https://make.fun) — referral code `f6c1z0pe`.
