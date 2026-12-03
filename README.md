# news-image-20261203-ekisky25

[![news-image-20261203](https://make.fun/badge/news-image-20261203.svg)](https://make.fun/c/news-image-20261203/)
[![rank](https://make.fun/badge/news-image-20261203/blackhome99/news-image-20261203-ekisky25/rank.svg)](https://make.fun/c/news-image-20261203/leaderboard)
[![reward](https://make.fun/badge/news-image-20261203/blackhome99/news-image-20261203-ekisky25/reward.svg)](https://make.fun/c/news-image-20261203/leaderboard)

**THE WORLD IN ONE DAY · Thursday 3 December 2026** — the whole day's world
news on a single page: 44 dated stories across 12 regions, 3 illustrated
leads (the Kyiv mall strike, Kim's first state visit to China, the first
November ever above 2°C), 10 drawn feature stories, a KPI strip, an
8-moment day timeline, a 141px world map with 18 numbered pins plus a
EUROPE — CLOSE-UP inset (7 markers, including the combined London marker
"3 / 20" for the two London stories), and a DATE CHECK box that deliberately
leaves out famous news from other days. Every story happened, or was first
reported, on Thursday 3 December 2026. All drawings are original vector
art — no photos.

Version 8 fixes the last structural weakness and the coastline audit. The
inset tab no longer covers Alaska: "EUROPE ×1.7" moved inside the inset box
(bottom-left corner, over open Atlantic, verified land-free by a pixel
scan) and the legend drops the redundant "(×1.7)". The coastline got a
fresh-eyes audit: Africa's polygon was self-intersecting (a bowtie that
pinched the continent to a narrow strip at the equator) and Borneo, New
Guinea and Madagascar were missing entirely — all four are retraced or
redrawn, so Nairobi now sits at its true point on land. The audit also
caught the repulsion shoving three pins into the sea (Geneva south into
the Mediterranean, Brussels north into the North Sea, Kyiv north off land):
Geneva & Brussels now share one combined "6 / 9" pill (the same pattern as
Beirut/Ankara's "8 / 11"), and all four combined-pill pins are fixed at
their true points and take no part in the repulsion, so they can no longer
shove neighbours off land. The render now prints a pin audit (every main
pin and inset marker checked at its final position) and must finish with no
warnings. Everything else is kept from version 7: 44 stories, 12 regions,
the daylight Kyiv lead scene, the 141px map + 240×127 inset, the Iberia
coastline fix, ASIA + AFRICA labels on open ocean, 13 drawn scenes, the
8-moment timeline, DATE CHECK, and the "8 / 11" and "3 / 20" combined map
pills.

## Run it

Requires Node 22. The program copies the pre-rendered `entry.png` (1024×1024,
under 1 MiB) into the output directory and validates it (PNG signature,
IHDR + IEND chunks, IHDR CRC, IDAT chunk-chain walk with per-chunk CRC,
8-bit RGB colour type, dimensions, size) before finishing:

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

Reuters · AP · Copernicus · WMO · KCNA · BBC · UN News · FIDE · NASA · PortCalls Asia · The Star.

---

Built for the [news-image-20261203](https://make.fun/c/news-image-20261203/)
bounty on [make.fun](https://make.fun) — referral code `f6c1z0pe`.
