# Chapter 19 — "Alts follow BTC"

Dow's first principle for the averages was confirmation: the industrials and the rails must agree. The
crypto version is said weekly: Bitcoin moves first and the alts follow with a lag, so a Bitcoin move is a
signal to buy the alts that haven't moved yet. It is a directly tradeable claim and it had never been
measured here.

## The correlation table

Hourly log returns, Bitcoin and 23 alts, 2020 through 2025, standardized within each coin-month so that
volatility regimes do not drive the pooled number. The forward correlation is between the alt's return
at hour *t + k* and Bitcoin's at hour *t*; the shuffled control permutes Bitcoin's returns within each
week, which keeps weekly volatility and destroys timing.

| lag k (hours) | corr(alt at t+k, BTC at t) | 95% interval | liquid half | illiquid half | reverse: corr(BTC at t+k, alt at t) | shuffled |
|---|---|---|---|---|---|---|
| 0 | **+0.679** | [0.642, 0.719] | 0.699 | 0.657 | 0.679 | 0.003 |
| 1 | **−0.019** | [−0.029, −0.009] | −0.022 | −0.016 | −0.001 | 0.004 |
| 2 | −0.013 | [−0.022, −0.004] | −0.013 | −0.013 | −0.006 | 0.000 |
| 3 | −0.010 | [−0.018, −0.003] | | | | |
| 6 / 12 | +0.003 / −0.003 | | | | | |
| 24 | −0.031 | [−0.040, −0.022] | −0.030 | −0.032 | −0.018 | 0.003 |

![Figure 12. Correlation between Bitcoin's hourly return and an alt's return at each lag (symmetric log scale); the band is the within-week shuffle. Contemporaneous co-movement, then a slight reversal.](figures/f19_xcorr.png)

Just under half of an alt's hourly variance is Bitcoin's hour (a correlation of 0.68). The next hour is very slightly *anti*-correlated:
−0.019, interval clear of zero, and no single alt is positive at lag one (the highest is UNI at −0.004). The
illiquid half, where a lag would most plausibly hide, is no different. The lag-24 value is a daily-cycle
anti-correlation with an R² of a tenth of a percent.

## The catch-up trade

The folklore's trade: after a big Bitcoin hour, buy (or sell) the alt in Bitcoin's direction. Event:
Bitcoin's hourly return at least two standard deviations (2,784 development hours). Two versions — all
such hours, and the "laggard" version where the alt's own same-hour move was under half its own sigma,
i.e. it "hasn't moved yet". Compared with the base rate and with a matched control: hours with a *small*
Bitcoin move (a quarter to one sigma) and the same alt own-move.

| after a BTC 2σ hour, alt goes BTC's way | n | 1h | 4h | 24h |
|---|---|---|---|---|
| all shocks | 57,679 | **45.3%** [44.0, 46.6] | 46.8% | 47.4% |
| vs base rate | | −4.2pp (Holm 0.000) | −2.9pp | −2.5pp |
| vs matched small-move hours | | +0.6pp [−0.7, +1.9] | +0.2pp | −1.3pp |
| laggard only ("hasn't moved yet") | 6,123 | 47.0% | 48.1% | 45.7% |
| net return in BTC's direction, after fees | | −0.19% | −0.26% | −0.37% |

The alt goes *against* Bitcoin's shock 53–55% of the time over the next day — and so does an alt after a
*small* Bitcoin move once its own move is matched (+0.6 points, interval across zero). The reversal is the
alt's own hourly mean reversion, not a Bitcoin effect. The laggard filter, the version a trader would
actually use, is no better. The reverse — an alt-index shock predicting Bitcoin — is 45–47% at every
horizon. Net of fees, everything is negative. Not supported, and in the opposite direction from the
folklore.

## Breadth, dominance and the venue premia

The cross-sectional cousins of the same claim, 118 state-by-horizon cells, none past 55%:

| state | → | probability of up | vs base |
|---|---|---|---|
| fewest alts above their 50-day average (bottom quintile, 490 days) | BTC next day / 3 days / week | 55.5% [51.8, 59.3] / 57.3% / 56.9% | +4 to +5pp |
| same | alt index next day / 3d / week | 58.2% / 59.8% [53.9, 65.6] / 58.8% | +4 to +7pp |
| most alts fell today (bottom quintile) / most rose | BTC next day | 57.3% / **44.8%** | +6.3 / −6.3pp |
| ETH/BTC falling over 20 days / rising | alt index next week | 56.9% / 48.8% | +4.7 / −6.0pp |
| Coinbase premium, top decile of its 30-day z-score / bottom | BTC next 24h | 55.0% / 50.0% | +2.4 / −2.5pp |
| Kimchi premium, top / bottom decile (2024-06 → 2025-12 only) | BTC next 4h | 54.0% / 48.1% | +3.0 / −3.1pp |
| breadth thrust (under 30% to over 50% above the 50-day within 10 days), 34 events | alt index next week | 53%; mean −0.9%, median +0.9% | reported only |

Breadth at a day to a week is a mean-reversion descriptor: when few alts are above their average, or
most fell today, tomorrow leans up by four to seven points — the same own-move reversal, seen
cross-sectionally — and nothing reaches 55% or clears the fee as a mean. The venue premia (Coinbase over
Binance averaged +2.9 basis points over 52,000 hours; the Korean premium +0.04% in the nineteen months
a Korean USDT market has existed) carry two to three points at their extremes, monotone across deciles on Coinbase,
under the fee.

## What the chapter establishes

Alts and Bitcoin move together in the same hour. They do not move in sequence. The thing that looks like
a lag on a chart — the alt "catching up" over the following day — is the alt reverting its own excess
move, and it happens after small Bitcoin moves as much as after large ones. Dow's confirmation principle
is a statement about contemporaneous co-movement, and that part is true at a correlation of 0.68.
