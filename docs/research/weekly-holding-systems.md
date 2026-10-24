# Weekly indicator entries held to an exit: do they beat buy-and-hold and random timing?

**Status:** PRE-DECLARED 2026-10-24, before any return of these rules was computed. Results appended below the line.
**Script:** `ml-training/weekly_holding_systems.py`

## Question

User, 2026-10-24: *"Looking at the historical btc data on weekly, buy below 30 rsi and sell when above 60 or 70 is a
way to go. … analyze weekly timeframe against rsi, sma and other indicators and see if holding afterwards can lead to
profitable trades."*

[[weekly-direction]] scored weekly states on the sign of the next 1 and 4 weeks. This asks the holding question: enter
on a weekly condition, hold until an exit condition, and judge the whole trade. [[trend-systems-holding]] ran the
same question on DAILY trend rules, 2020 onward. This adds weekly bars, BTC from 2011, and mean-reversion rules
(buy oversold, sell recovered), which G3 did not contain.

**Already seen, disclosed:** [[weekly-direction]] reported that weekly RSI < 30 on BTC (23 weeks) was followed by
a higher price four weeks later 91% of the time. That is part of this test's outcome, so the BTC RSI < 30 rules are
not a blind test. The other assets, the exits and the controls have not been looked at.

"Profitable" alone is not the bar. BTC rose about 10,000× over the sample, so almost any long held for months shows a
profit. A rule earns its keep only if it beats (a) holding all the time and (b) the same holding periods placed at
random times.

## Data

- **Long panel:** BTC (Bitstamp daily from 2011-08), ETH (Coinbase 2016), XRP (Bitstamp 2016). The weekly bars and
  indicators are the same as [[weekly-direction]]: Monday 00:00 UTC to Sunday close, complete weeks only, Wilder RSI-14.
- **Replication panel:** the 24-coin hourly panel (2020 onward), daily bars at midnight UTC.
- **Development** ends 2025-12-29. The holdout (2025-12-29 onward) is opened only for a rule judged SUPPORTED.

## Execution

- The signal is read at the weekly close (Sunday 24:00 UTC).
- The position changes at the **next daily close (Monday)**, a one-day lag. This is conservative and leaves no
  look-ahead.
- Daily log returns accrue while long. Cash earns 0.
- Fee: 0.0855% per side, the project's standing 0.171% round trip. A second run at 0.25% per side is reported too;
  it should not matter at a handful of trades a year.
- Long or cash only. Spot, so no funding, no shorting and no leverage.

## Rules (fixed in advance, 30 in all)

**Family M, mean reversion with hysteresis.** Enter when the condition fires and hold until the exit fires.

| Rule | Entry | Exit | Values | Count |
|---|---|---|---|---|
| M1 | weekly RSI < E | RSI > X | E ∈ {25, 30, 35, 40}, X ∈ {50, 60, 70, 80} | 16 |
| M2 | RSI crosses back above E from below | RSI > X | E ∈ {30, 35}, X ∈ {60, 70} | 4 |
| M3 | RSI < 30 | close < weekly SMA20 after RSI first exceeds 50 | — | 1 |

- M1 includes the user's two rules: E 30 with X 60, and E 30 with X 70.
- M3 is "ride the recovery until the trend breaks".

**Family T, trend.**

| Rule | Long while |
|---|---|
| T1 | close > weekly SMA n, for n ∈ {10, 20, 30, 40, 50} |
| T2 | SMA10 > SMA30, and SMA10 > SMA40 |
| T3 | weekly MACD above its signal line |
| T4 | weekly RSI > 50 |

**Total: 30 rules.** No parameter is added or tuned after the run.

## Statistics, per rule and asset (development)

- CAGR, annualised volatility and Sharpe on all calendar days (cash days count as 0), max drawdown, exposure (% of
  days long), completed round trips, and each trade's return.
- **B&H:** the Sharpe difference, and log-return per day held vs B&H's mean daily log-return.
- **Random-timing null (the decisive control):** circularly shift the rule's own position series by a random offset
  of at least 26 weeks. This keeps its exposure, the number of trades and every holding duration exactly, and moves
  only *when*. 2,000 offsets give the percentile of the rule's total log return.
  - Holm is applied to the one-sided p (1 − percentile) across the 30 rules within each asset.
- **White's Reality Check** across the 30 rules on the daily excess return over B&H, using the G3 implementation.
- **Panel:** each rule's random-timing percentile on each of the 24 coins, and the share of coins above the 50th
  percentile.

## Verdict rule

**SUPPORTED** (per rule) needs all of the following:

- (i) BTC Holm-adjusted random-timing p < 0.05;
- (ii) Sharpe ≥ B&H + 0.2;
- (iii) at least **5 completed round trips** on development;
- (iv) the same sign on the replication: above the 50th random percentile on both ETH and XRP, and on at least 60% of
  the 24 coins with at least one trade;
- (v) WRC p < 0.05 for BTC.

Holdout for SUPPORTED rules only.

**NOT SUPPORTED:** the BTC random-timing percentile is below 50, or the Sharpe is below B&H **and** the panel share is
below 50%.

**INCONCLUSIVE:** everything else. A rule with fewer than 5 trades is at most INCONCLUSIVE, whatever its numbers. It
is reported descriptively with every trade listed, because 3 or 4 trades cannot separate skill from three bear-market
bottoms.

## Power, stated before running

- Weekly RSI < 30 on BTC occurs in about 1.3% of weeks, which is a handful of separate episodes since 2011. The user's
  rules will very likely produce **3–5 trades** and cannot meet (iii).
- The panel adds coins, not independent time. Its 24 coins share the same 2020–2025 cycle, so it is one more look at
  one or two bear bottoms, not 24 independent tests.

The honest ceiling for the headline rule is therefore INCONCLUSIVE: a descriptive record.

## Predictions

1. BTC E30/X70 completes ≤ 5 trades, most of them profitable. Its random-timing percentile is high (≥ 80), because
   the entry weeks are known bear bottoms. It is INCONCLUSIVE by trade count.
2. On the 24-coin panel the RSI < 30 entries sit near the random median (share of coins 40–60%). In
   [[weekly-direction]], alt RSI < 30 was a coin flip.
3. The trend rules beat B&H on drawdown on BTC and fail WRC, repeating G3. None is SUPPORTED.
4. X 70 earns more than X 60 per trade on BTC, but X 60 has more trades.
5. Nothing is SUPPORTED; the holdout stays closed.

---

## Results

*(to be appended after the run)*
