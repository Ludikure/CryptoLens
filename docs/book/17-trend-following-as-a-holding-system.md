# Chapter 17 — Trend-following as a holding system

The academic literature on technical analysis has one result that keeps reproducing: moving-average and
breakout rules, judged as *holding systems* over years, beat buy-and-hold on risk-adjusted terms, mostly
by missing the long declines. Brock, Lakonishok and LeBaron found it on the Dow in 1992; Gerritsen and
colleagues found it on Bitcoin to 2019; Detzel and colleagues found that simple price-versus-average
rules predicted Bitcoin's daily returns through 2018. Sullivan, Timmermann and White showed in 1999 what
happens when you correct for picking the best rule. This chapter runs the whole universe on 2020–2025
crypto, with the correction.

## The universe

Thirty-three rules per asset, declared in full before the run: price above a simple moving average of 5,
10, 20, 50, 100 or 200 days (Detzel's hold-or-cash set); eleven moving-average crossovers (the BLL
variable set — 1/50, 1/150, 5/150, 1/200, 2/200, 5/200 — plus 5/20, 4/18, 10/50, 20/100 and the golden
cross 50/200); two crossovers with a 1% band; six trading-range breakouts (long above the N-day high, flat
below the N-day low, N = 20, 50, 55, 100, 150, 200 — the BLL and Turtle rules); four percentage filters;
Kaufman's adaptive moving average; two rules gated by Kaufman's efficiency ratio (his measure of noise);
and the project's own 200-day-EMA-plus-slope regime rule as a benchmark. Long or cash on spot, a signal
on today's close acted on at tomorrow's close, 0.0855% per switch. Bitcoin, Ether, Solana, XRP and an
equal-weight basket of 24 coins. White's Reality Check across the 33: a stationary bootstrap of the daily
excess returns, statistic the best rule's mean excess over buy-and-hold.

## The result the literature predicts

| | buy-and-hold Sharpe / max drawdown | rules beating B&H on Sharpe | with a smaller drawdown | best rule | best Sharpe / drawdown |
|---|---|---|---|---|---|
| BTC | 0.66 / −77% | **28 of 33** | **33 of 33** | 50-day with 1% band | 1.17 / −59% |
| ETH | 0.62 / −79% | 19 | 33 | 20-day breakout | 0.95 / −59% |
| SOL | 0.60 / −96% | 25 | 33 | 50-day gated by noise | 1.48 / −42% |
| XRP | 0.35 / −83% | 10 | 21 | 50-day gated by noise | 0.89 / −49% |
| basket of 24 | 0.26 / −87% | 27 | 29 | 50-day gated by noise | 1.27 / −44% |

Every paper's claim is in that table. Most rules beat buy-and-hold on Sharpe. Every rule has a smaller
drawdown on three of the four coins, because a 50-day rule was flat for 2022. On Bitcoin the best rule
turned a −77% drawdown into −59% at a *higher* return (63.9% a year against 51.8%). A trend-following
book would print this and stop.

## The result the correction gives

| | Reality Check p across the 33 rules |
|---|---|
| BTC | **0.72** |
| ETH | 0.82 |
| SOL | 0.66 |
| XRP | 0.78 |
| basket | 0.43 |

On one six-year price path, the best of 33 correlated rules is what the best of 33 looks like by luck.
Nothing survives. Hudson and Urquhart's 2021 finding — "no predictability for Bitcoin out of sample" —
is this statement in a different vocabulary. The pre-declared verdict is *not supported* on all four
coins and inconclusive on the basket, and the holdout was not opened.

Two honest caveats cut in opposite directions. The drawdown reduction is nearly mechanical: a rule that
is flat part of the time can hardly have a larger drawdown than one that is never flat, so "all 33 have a
smaller drawdown" is weaker evidence than it sounds. And the Reality Check with 33 highly correlated rules
on six years is conservative; a real but modest edge would fail it. Both are reasons the verdict is a
statement about what six years can establish, not about what is true in the limit.

## The named rules

| Sharpe (Δ vs buy-and-hold), max drawdown | BTC | ETH | SOL | XRP | basket |
|---|---|---|---|---|---|
| price above the 50-day | 1.09 (+0.43) −60% | 0.76 (+0.15) −57% | 1.08 (+0.49) −71% | 0.31 (−0.04) −72% | 0.80 (+0.55) −69% |
| **the 50-day, only when the noise ratio is high** | 0.99 (+0.33) −44% | 0.57 (−0.05) −49% | **1.48 (+0.88) −42%** | **0.89 (+0.54) −49%** | **1.27 (+1.01) −44%** |
| the golden cross, 50/200 | 0.66 (0.00) −56% | 0.56 (−0.05) −65% | 0.45 (−0.15) −77% | 0.05 (−0.30) −92% | 0.14 (−0.12) −88% |
| price above the 200-day | 0.77 (+0.11) −55% | 0.81 (+0.19) −60% | 0.64 (+0.04) −71% | **−0.02 (−0.37) −94%** | 0.47 (+0.21) −66% |
| 55-day breakout (Turtle) | 0.88 (+0.22) −48% | 0.68 (+0.07) −68% | 0.78 (+0.18) −80% | 0.35 (0.00) −79% | 0.29 (+0.03) −84% |
| the 200-day EMA + slope regime rule | 0.62 (−0.04) −56% | 0.57 (−0.05) −63% | 1.08 (+0.48) −60% | 0.04 (−0.31) −89% | 0.35 (+0.10) −67% |

The golden cross is among the worst named rules on every asset, at or below buy-and-hold. The 200-day rule on XRP
has a *negative* return over six years with a 94% drawdown: on a coin that spends years below its 200-day
average and rallies through it in weeks, the slow rules buy every top. A long/short version of the best
rule, gross of funding, is below the long/cash version on every coin before funding is even charged.

![Figure 11. Sharpe ratio of 33 trend-following holding rules on each asset against buy-and-hold, with the Reality Check p-value across the 33. Most rules beat the line on Bitcoin; the best of 33 is not distinguishable from luck.](figures/f17_trend_rules.png)

## Kaufman's noise gate

The one consistent thing in the table: Perry Kaufman's efficiency ratio — the net move over ten days
divided by the sum of the ten daily moves, a measure of how much of the path was noise — used to switch
the 50-day rule off when the ratio is below its trailing-year median. It is the top rule on Solana, XRP
and the basket, at half the volatility (39–57% against 85–119%) and the smallest drawdowns in the table,
by being in the market about 40% of the time. It is one rule of 33 under a correction that says the best
of 33 proves nothing, and the three assets it tops are not independent paths. It is the only lead this
test produced and it is on the list in Chapter 28.

## The weekly timeframe

The holding rules above are daily. Run as weekly *states* — price above or below its 10-, 20-, 30- and
40-week averages, the 10/40 cross (the weekly cousin of the 50/200), the MACD sign, twelve-week momentum,
Donchian's four-week rule — and scored on the next week's and the next month's direction against a null
that keeps each state's persistence, every state sits within two points of chance at one week, on BTC/ETH/XRP
since 2011 and on 24 coins since 2020 alike. At four weeks the alt panel's uptrend states lean the other
way: with the 10-week average above the 40-week, the next month was up 41% of the time against a null of
47%. A weekly uptrend on an altcoin has been, if anything, a reason to expect a worse month — Chapter 5's
chase-extended-trend result at a longer scale. The one cell in the whole weekly battery whose interval
cleared the five-point bar was Murphy's four-week rule on the long panel: a close above the prior four
weeks' high was followed by an up week 66% of the time against 54% (209 weeks). It fails the correction
(Holm 0.08) and reads exactly chance on the 24 alts (51% against 51%). It is on the list in Chapter 28 for
that reason and no other.

## What the chapter settles

Trend-following holding rules reduce drawdowns on crypto and the papers were right to say so. Whether any
rule's return advantage is real cannot be established on six years of one market, and the universe-wide
test says no. The golden cross is the worst of the family. And none of it bears on the user's actual
question, because these rules are long when the trailing return is positive — a statement about variance
and persistence, not a forecast of direction, and Chapter 5 already said that the two are different
things.
