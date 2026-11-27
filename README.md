# THE WORLD IN ONE DAY — Thursday 26 November 2026

[![news-image-20261126](https://make.fun/badge/news-image-20261126.svg)](https://make.fun/bounty/news-image-20261126)
[![rank](https://make.fun/badge/news-image-20261126/akbare12/news-26-b215-numbers/rank.svg)](https://make.fun/bounty/news-image-20261126)
[![reward](https://make.fun/badge/news-image-20261126/akbare12/news-26-b215-numbers/reward.svg)](https://make.fun/bounty/news-image-20261126)

A one-page newspaper front page summing up world news on Thursday
26 November 2026: 37 stories across 7 regions, with a giant serif date
title, a strip of 6 big numbers, a UTC timeline, three equal hero columns,
10 illustrated cards, a dotted world map with numbered pins, an ALSO
column, a red-bordered DATE CHECK box and a HOW SURE legend.

## Hero trio (Trio B)

1. **Macy's 100th Thanksgiving Parade postponed by storm** — the first
   weather postponement in the parade's history; the march moves to
   Saturday 28 November.
2. **Mumbai marks 18 years since 26/11** — 166 people were killed in
   2008; the city honours the dead at the Gateway of India.
3. **Gukesh draws Game 3 in 60 moves** — the Rio Variation leaves the
   match level at 1.5-1.5.

## Numbers strip

100 parade centenary · 166 Mumbai 2008 dead · 18 years since 26/11 ·
60 moves in Game 3 · $3,572 gold per ounce · 430 CV90 vehicles bought
by five European nations.

## DATE CHECK — deliberately left out (not 26 Nov)

Huawei convicted (24 Nov) · Nvidia shares -3.91% — Wed close, 25 Nov · Belgium
general strike (23 Nov) · Trump-Putin-Xi Shenzhen summit (19 Nov) ·
UNRWA funding row (not 26 Nov) · COP31 fails with no deal (22 Nov) ·
Australia-Solomon pact (25 Nov).

## How to build

```sh
python3 gen.py   # renders entry.png (1024x1024, deterministic)
python3 main.py  # copies entry.png into $MAKEFUN_OUTPUT_DIR
```

`gen.py` uses Pillow at build time only. `main.py` is standard-library
only, so it also runs in the grader's stdlib-only environment.
