# Tail frequency by coin — descriptive tables for the book (2026-10-20)

Not a hypothesis test; nothing is judged. Written because two tables in the book draft (chapters 24 and 27) had been
typed from an earlier ad-hoc computation with no note behind them, which the verification pass caught. Script:
`ml-training/tail_frequency_by_coin.py`; output `ml-training/flow_data/tail_frequency_by_coin.txt`. Development period
only (through 2025-12-28). Related: [[conditional-direction-search]] (the 3-ATR up bar), [[strategy-variance-harvest]].

## A. How often big weeks happen — calendar weeks (Mon–Sun UTC) per year, daily closes from hourly Binance klines, 2020–2025

| per year | BTC | ETH | SOL | XRP |
|---|---:|---:|---:|---:|
| weeks ≥ +10% | 6.5 | 10.4 | 13.4 | 8.2 |
| weeks ≥ +20% | 1.0 | 2.8 | 7.2 | 2.9 |
| weeks ≥ +30% | 0 | 0.7 | 3.4 | 2.3 |
| weeks ≥ +50% | 0 | 0 | 1.1 | 1.3 |
| weeks ≤ −30% | 0.2 | 0.3 | 0.6 | 0.3 |
| 3-day moves ≥ +30% (episodes) | 0 | 0.5 | 3.6 | 2.5 |
| 3-day moves ≤ −30% (episodes) | 0.3 | 0.3 | 1.0 | 0.8 |
| best / worst week | +27% / −33% | +43% / −41% | +67% / −60% | +113% / −49% |
| mean ATR(14) on 4H bars, % of price | 1.83 | 2.44 | 3.62 | 2.92 |
| weeks in sample | 312 | 312 | 275 | 311 |

The first draft's table counted overlapping 7-day windows on hourly bars and read BTC "≥ +30%: 1.4 a year"; on calendar
weeks BTC has had none in six years. The ATR figure in the draft (1.55%) was also replaced by this window's 1.83%.

## B. What follows a 4H close ≥ +3 ATR — the S3 state of [[conditional-direction-search]], reproduced on the same 77-symbol universe

Reproduced from `csv_exports_v14` price and `atrPercent` (the search used the export's own ATR-unit column; the two
definitions agree to within a point on every statistic):

| forward | n | P(down) | mean | median | P(≥ +10%) | P(≥ +30%) | tail mean | max | P(≤ −30%) | tail mean |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 24h | 1,789 | 0.583 | +0.40% | −1.22% | 10.7% | 2.8% | +58% | +371% | 0.3% | −43% |
| 72h | 1,789 | 0.588 | +0.43% | −1.96% | 14.9% | 4.1% | +60% | +260% | 0.7% | −40% |

The search's own figures (used in the book for the first four columns): 72h P(down) 0.579, mean +0.76%, median −2.06%,
P(r > +10%) 17.5%. The first draft's tail rows (5.0% / 1.1%, tail means +29.6% / −17.5%, mean +0.27%) came from nowhere
traceable and were replaced.

## C. The same event on the 24 hourly symbols, 72h (descriptive)

24 symbols n 537, P(down) 0.525, mean +3.3%, median −0.5%; BTC n 40 P(down) 0.33 mean +2.5%; ETH n 28 0.32 / +4.5%;
SOL n 15 0.20 / +5.8%; XRP n 36 0.64 / +0.8%. Small counts; the squeeze-then-giveback reading of the search is a
77-coin statement and does not hold on the four majors, where a 3-ATR up bar has been followed by more upside.
