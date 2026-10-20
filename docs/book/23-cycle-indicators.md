# Chapter 23 — Cycle indicators

MVRV, SOPR, NUPL, the Puell multiple, hash ribbons, the Pi-cycle top, stock-to-flow, the rainbow chart.
Crypto's on-chain data produced a generation of "cycle indicators" that call market tops and bottoms on a
multi-year scale. This chapter is short and descriptive by design, because the honest statement about
all of them is in the sample size.

## Hash ribbons

Charles Edwards's indicator: when the 30-day average of Bitcoin's hash rate falls below the 60-day
average, miners are capitulating; when it recrosses above after at least five days below, the capitulation is over and it is time to
buy. The hash rate is arithmetic on the block headers (difficulty and blocks per day), and the daily
series derived from them gives 25 such "buy" signals since 2017.

| Bitcoin after a hash-ribbon buy | +30d | +90d | +180d | +365d |
|---|---|---|---|---|
| mean after a signal (n 25, fewer at long horizons) | +1.4% | +13.8% | +40.3% | +87.3% |
| mean on *all* days since 2017 | +6.3% | +21.9% | +50.7% | +107.9% |
| probability of a positive 180 days | 0.60 | | | all days: 0.58 |

The signal days are ordinary days. All five 2025 signals were followed by declines of 13–46% over the
following year; the two 2024 signals by gains of 61% and 81%; the 2026 signals have no year behind them yet.

## MVRV

Market value divided by realized value — the price relative to the average price at which coins last
moved. Below 1, the average holder is underwater; above 3, euphoric. Realized value was computed for this
chapter from the chain itself: every output ever created, valued at the exchange close of the day it was
created and removed on the day it was spent, through Google's public copy of the Bitcoin ledger (the
query is in the appendix's code). It agrees with the commercial vendors' figure to a correlation of 0.9999
and to the day on when MVRV sat below 1 — which is also the chapter's point: these indicators are a few
lines of arithmetic on public data, not proprietary insight.

| since 2017 | days | episodes | +90d | +180d | P(+180d > 0) | +365d |
|---|---|---|---|---|---|---|
| **MVRV < 1** | 319 | **3 bear markets** (5 runs) | +36.3% | **+91.7%** | **0.89** | +111% |
| MVRV > 3 | 203 | 8 runs | +18.6% | +54.4% | 0.46 | +16.4% |

![Figure 15. Bitcoin's price and MVRV from our own computation on the public ledger, shaded where MVRV is below 1.](figures/f23_mvrv.png)

MVRV below 1 has marked the bottom of every cycle in the sample. Three bear markets (the 319 days fall
into five runs separated by more than a month, but the independent events are three) is a description,
not a test. It is a holding-scale signal that fires for weeks every three or four years, and
nobody can run a test on three observations of anything. The same is true of every top indicator. The
Pi-cycle top and stock-to-flow are not tested here: a handful of cycles is not a sample.

## Why this chapter is one page

Everything else in this book was testable because the events were numerous: tens of thousands of
candles, hundreds of crosses, dozens of expiries. The cycle indicators have between three and twenty-five
events each in the entire history of the asset. The methods of Chapter 2 cannot be applied; a confidence
interval around three episodes is the width of the market. The indicators may well be right — MVRV below
1 *should* mark capitulation, for a mechanism everyone understands — and the book can say only that the
record so far is consistent with that and cannot distinguish it from three lucky bottoms. A reader who
acts on them is acting on a mechanism and a story, not a measurement, and should know which.
