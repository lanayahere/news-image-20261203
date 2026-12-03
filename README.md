# THE WORLD TODAY — Thursday 3 December 2026

[![make.fun · news-image-20261203](https://make.fun/badge/news-image-20261203.svg)](https://make.fun/bounty/news-image-20261203?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261203)
[![rank](https://make.fun/badge/news-image-20261203/lanayahere/news-image-20261203/rank.svg)](https://make.fun/bounty/news-image-20261203/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261203)
[![reward](https://make.fun/badge/news-image-20261203/lanayahere/news-image-20261203/reward.svg)](https://make.fun/bounty/news-image-20261203?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261203)

A one-page newspaper summing up the world's news of Thursday 3 December
2026, drawn entirely in code: masthead with the date, one lead story, and
eight cards in a 4x2 grid, each with its own flat hand-drawn illustration.

## The nine stories

1. **Australia — Honours (lead):** SAS hero David Hore awarded the
   Victoria Cross for running 20 metres through enemy fire in Afghanistan
   on 13 August 2010 to reach a wounded mate.
2. **United States — Justice:** Fort Hood shooter Nidal Hasan to face the
   firing squad today, 1pm CT; the first US military execution since 1961.
3. **Pacific — Bougainville:** President Toroama vows the independence
   fight goes on, a day after PNG's parliament voted 81-25 against
   ratifying the 2019 referendum; PM Marape offers 15 years of self-rule.
4. **Pacific — Fisheries:** WCPFC sets the South Pacific albacore catch
   limit at 56,096 tonnes for 2027-29; allocation still unresolved.
5. **Japan — Markets:** Finance minister Katayama meets US Treasury
   secretary Bessent online today as the yen trades near 161 to the dollar.
6. **Sport — Rugby Sevens:** HSBC SVNS heads to Cape Town for its 10th
   year, 5-6 December; the Blitzboks chase a third straight home title.
7. **Singapore — Courts:** VietJet passenger jailed six months for taking
   debit cards from a dropped wallet on a Singapore-bound flight.
8. **Pacific — Fisheries:** US proposes voluntary transfers of tuna catch
   limits at the WCPFC meeting in Port Vila.
9. **Opinion — Pacific:** Japan's foreign minister Motegi on the "kizuna"
   binding Japan and the Pacific island nations.

## How it is built

`main.py` is Python 3.13 standard library only: a hand-rolled rasteriser,
a 5x7 bitmap font written for this entry, nine flat vector illustrations,
and a PNG encoder. No network, no randomness, no clock, no files read —
both runs write byte-identical output.

Run it:

```sh
mkdir -p out && MAKEFUN_OUTPUT_DIR=out python3 main.py
```

The image is 1024x1024 PNG, well under 1 MiB.
