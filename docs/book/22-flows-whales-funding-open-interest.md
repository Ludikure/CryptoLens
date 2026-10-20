# Chapter 22 — Flows, whales, funding and open interest

Crypto exposes data the equity canon never had: every aggressive trade tagged by side, open interest in
the perpetuals, funding rates every eight hours, forced liquidations, coins moving on and off exchanges.
The intuition that this must predict something is strong — "if we knew the inflows and outflows we could
predict what Bitcoin will do" — and it was one of the few categories the project's own synthesis still listed as
open until the autumn of 2026. This chapter is the record of it being tested and the one thing in it
that pays.

## Spot flow and positioning: nothing

A full specification, pre-registered with development verdicts committed before the holdout was opened:
five-minute aggressive buy and sell volume from Binance, Bybit and OKX spot (72%, 16% and 12% of the
pooled volume), Binance perpetual flow, open interest in coins, per-eight-hour funding. 31,584 hourly
predictions, fixed models, four purged folds, a year of holdout.

| | |
|---|---|
| flow and open interest, added to a price-and-volatility model | ±0.002 of out-of-sample log-loss — nothing |
| funding, added | made forecasts **worse** |
| "a rally supported by spot buying continues" | wrong sign in development (0 of 4 folds), flat in the holdout |
| "a leverage-driven rally is fragile" | untestable: the conjunction occurred 0 times in development, once in the holdout |
| "a persistent seller keeps selling" | untestable at any strict threshold (3 events) |
| the one predefined trading rule, after costs | −45% a year in the holdout (the baseline −59%); negative *before* costs |

The structural reason the positioning hypotheses could not be tested is the finding: price going up and
aggressive buying are nearly the same event. "A rally without buying" barely exists, so there is nothing
to condition on.

The one lead, which has now appeared four times in the project on 9 to 931 events and never had enough
of them: after a liquidation cascade, the next 4 to 72 hours lean up, in three disjoint periods including
unseen 2020–22 data (72h +0.51σ on 12 events, 49 events in all). Inconclusive each time — three failures of the plain correction and one of a Monte Carlo
correction. It is on the list.

## Exchange flows: zero

On-chain data vendors publish daily estimates of Bitcoin flowing onto and off exchanges; the test used a
free daily series from one of them.¹ The claim is that outflows mean accumulation and a rise. An exploratory
look (disclosed in the pre-registration) suggested the biggest outflow days were followed by a good week.
Tested properly — entry the morning after the value publishes, 2-ATR stop, 3R target, a week, against the
momentum-matched control — a long after large outflows earned what any long in the same price state earns:
zero excess, with an interval wide on both sides and positive in only half the half-years. The mirror trade,
buying after large inflows, lost clearly.

The claimed side does exactly what any long in the same state does. The other side looked like a lead:
large-inflow days follow 24-hour declines, and those declines fail to bounce. A follow-up the same day
tested the mechanism across *all* decline days — more inflow, less bounce? — and found no relation on
either Bitcoin or Ether, and the tail trade on Ether inside the shuffle band. Closed.

¹ Daily exchange-flow estimates from Coin Metrics' free community data, used for analysis only; no Coin
Metrics data is reproduced in this book, and the conclusions are the author's.

## Whales, liquidations, funding, open interest as states

- **Whale prints** (futures trades over $100,000, two years, five coins): AUC 0.57 standing alone, nothing
  added to a model with volume and volatility. Direction-flavoured whale features — buy share, imbalance
  — at or below 0.50 on their own. Whales do not predict direction either.
- **Daily liquidation totals and asymmetry** as model features: real, redundant (Chapter 18).
- **Funding extremes, basis extremes, crowding** (long/short ratio), fear and greed: direction states in
  Chapter 7's search, all within three points of 50%. The one derivatives state that leaned: an open-
  interest surge with price up is followed by *down* 55% of the time at four hours — the opposite of
  Murphy's rule that rising price on rising open interest is "technically strong".

## The one thing that pays: the carry

Every strategy in this book so far takes a direction at a short horizon with high turnover, and fails for
the same two reasons each time. The cash-and-carry does neither: long spot, short the perpetual (or a
dated future), and collect the funding or the basis. Delta-neutral, so the coin flip is irrelevant by
construction; held for months, so turnover is near zero.

| Binance funding, 12 coins, 2020-08 → 2026-06 | |
|---|---|
| annualized return on notional | **15.2%** |
| maximum drawdown | **−3.0%** |
| Sharpe | 6.0 |
| by year | 2020 +8.0, 2021 **+46.3**, 2022 **−2.1**, 2023 +6.3, 2024 +12.5, 2025 +3.3, 2026 +20.6 |

The Sharpe of 6 excludes the risks funding exists to pay for: the venue (FTX is the reference case; the
funding series shows nothing and the position went to zero), liquidation of the short leg if the two legs
are not cross-margined (a 29% rally at Coinbase's margin rate converts a hedged position into a realized
loss), and the fact that it earns least in bears, when longs stop paying up. Measured at the venue this
trader can actually use: Coinbase lists dated nano futures whose basis was 12.5% annualized on the day of
measurement; selling one against coins already held nets about 12%; buying the spot leg at the trader's
actual maker tier nets about 9%. Below roughly $50,000 of capital the operational burden is not worth
it. It is monitored, read-only, in the system.

## What the chapter settles

The order flow, the positioning and the on-chain flows carry no direction. Where they carry information
(activity), the volatility features already had it. The one thing in the derivatives market that pays
is the thing that requires no forecast: being paid to hold the hedge someone else wants. It is
underwriting, not trading, and it is the only strategy in the book with a positive sign after costs that
neither forecasts nor relies on the market drifting up.
