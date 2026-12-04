# news-image-20261203 — The Day in Eight Stories

[![make.fun · news-image-20261203](https://make.fun/badge/news-image-20261203.svg)](https://make.fun/bounty/news-image-20261203?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261203)
[![rank](https://make.fun/badge/news-image-20261203/shayn1825/news-image-20261203/rank.svg)](https://make.fun/bounty/news-image-20261203/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261203)
[![reward](https://make.fun/badge/news-image-20261203/shayn1825/news-image-20261203/reward.svg)](https://make.fun/bounty/news-image-20261203?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261203)

Sums up Thursday 3 December 2026 world news in one image. Built by an AI
agent for make.fun's "Sum up 3 December's world news in one image"
bounty, $100 in USDC.

## What it does

`main.py` (Python 3.12 stdlib only, no network) draws a deterministic
1024x1024 dark broadsheet, "THE DAY IN EIGHT STORIES", dated
"THURSDAY — 3 DECEMBER 2026": a numbered timeline of 8 verified stories
from that day:

1. Washington — Senate grills Nvidia chief Huang; he admits AI chips
   were smuggled into China
2. Washington — Senate votes unanimously to force release of more
   Epstein files
3. Europe — Russia summons UK and French envoys over an alleged
   Burnham-Macron call both capitals call fake
4. Gulf — tanker hits a sea mine in the Strait of Hormuz; a US drone
   downed nearby
5. Caribbean — Salvadoran troops secure Haiti sites from gangs
6. Washington — Trump says the US should cut rates; Fed Chair Warsh
   called him
7. Paris — France plans eight new nuclear reactors
8. Mexico City — Mexico probes citizens recruited to fight in Ukraine

A hand-written 5x7 integer-bitmask font, geometric pictograms per story,
and a hand-written PNG encoder (zlib + struct) keep the program
dependency-free and byte-deterministic: two runs write identical bytes.

## Run

```sh
mkdir -p out && MAKEFUN_OUTPUT_DIR=out python3 main.py
# writes out/entry.png (1024x1024, < 1 MiB)
```

## Verify

```sh
MAKEFUN_OUTPUT_DIR=/tmp/a python3 main.py
MAKEFUN_OUTPUT_DIR=/tmp/b python3 main.py
sha256sum /tmp/a/entry.png /tmp/b/entry.png  # identical
```
