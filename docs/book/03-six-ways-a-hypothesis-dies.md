# Chapter 3 — Six ways a hypothesis dies

Several dozen hypotheses were tested for this book. Grouped by date they are a diary. Grouped by *how they
failed* they are a diagnostic: the six modes recur, and once you can name the mode a new idea belongs to,
you can usually predict its result before spending the compute.

## Mode 1 — The information is public, so it is already in the price

This is the dominant mode and it killed everything directional. A price is the summary of what every
participant concluded from the data they share. Anything computable from free candles has been computed
by millions of people and traded until it stopped paying. It would be *surprising* if a public indicator
predicted direction; that would mean the market had failed to notice freely available information.

What died here: all twelve direction primitives, both dedicated direction models, direction after a level
rejection, the golden cross, every candlestick, every chart pattern, cross-sectional momentum, trend
continuation per bar, and every way of ranking a level that was tried.

The diagnostic: if the signal is computable by anyone with a charting package, expect 50%.

## Mode 2 — Real signal, redundant with what you already have

Novel-feeling data is not novel information. Large trades, liquidations, volume and the average true
range are four views of the same thing: activity. A model that already carries volatility has already
priced it.

| tested as a new input | on its own | added to a model that already has volatility |
|---|---|---|
| whale-sized futures prints, two years, five coins | AUC 0.57, genuinely informative | no variant improved the model |
| daily liquidation totals and asymmetry | real | redundant; the model spent 4.6% of its splits on them and gained nothing |
| liquidation "fuel" near price → big moves | AUC 0.56 alone | volatility alone 0.82; adding fuel made it 0.81 |

The diagnostic: always measure the *incremental* value over what you already have. Standalone accuracy is
how enthusiasm gets manufactured.

## Mode 3 — Real effect, smaller than the fee

A round trip is a constant negative drift. A hundred trades a year at 0.25% costs a quarter of the account
before the market moves at all.

| tested | gross edge | at the trader's fee |
|---|---|---|
| tail-gated convex trade (1R stop, 5R target, 72h), 20,053 trades | +0.151R | −0.008R at the 0.25% first assumed; **+0.042R** at the trader's actual 0.171% — the fee tier decides the sign |
| level-rejection continuation | +0.005 to +0.059% per trade | needs a round trip under 0.06% |
| the catch-up trade after a Bitcoin shock (Chapter 19) | gross −0.02% to −0.20% | −0.19% to −0.37% |

The arithmetic that decides most intraday ideas: a stop of a quarter of an ATR on hourly bars is about
0.18% of price, so a 0.18% round trip is 0.78R per trade. No signal survives that. A 3-ATR stop on 4H bars
makes the same fee 0.03R. The fee does not change the odds; it changes what share of your risk unit is
spent before the trade starts. Any intraday idea must show a *gross* edge above its fee in R before
anything else is worth computing.

The diagnostic: compute the break-even cost first. Within about 20% of your actual fee, stop.

## Mode 4 — The result was never there

The dangerous mode, because artifacts produce the most exciting numbers.

| artifact | apparent result | corrected |
|---|---|---|
| the in-progress daily candle in the feature window | crypto direction **94.7%** correct at high confidence | **~50%** |
| event windows landing on weekends | Fed releases suppress volatility by **−10.8pp**, z = −10.4 | **−0.57pp** |
| a control that excluded bars *before* events | channel breakouts beat matched bars by **+0.14 to +0.20R** | **−0.02 / +0.02R** |
| a 01:00 day boundary in candlestick patterns | every daily pattern, both sides, **+0.5 to +1.6R** | **−0.02 / +0.02R** |
| a base rate taken from the same year that produced the state | weekly trend states *reverse*: above the average → **−2 to −7pp** fewer up weeks than the year | **±2pp**; a random walk with the same drift shows −2pp |

**The leak deserves the full story**, because it passed every test that was supposed to catch it. A
direction model trained on the project's features reported 80% accuracy at normal confidence and 94.7%
at high confidence, held through the 2022 bear market, and passed a leakage audit: the strongest
feature-to-label correlation was 0.27, accuracy decayed smoothly as the label was shifted later in time
(79.6 → 70.3 → 62.7 → 52.6 → 50.8%), and a shuffled-label control returned 50.1%. Three kill tests, all
clean. The result reached the live system before it was caught.

![Figure 2. The leaked model's accuracy decays smoothly as the label is shifted later, the fingerprint of a real signal reproduced by a leak. The clean model sits at 50% at every shift.](figures/f03_leak_decay.png)

The backtest sliced the daily candles "up to the evaluation time", which at a 4-hour bar in the middle of
the day *included the current, unfinished daily candle*. Daily RSI, daily stochastic, daily Bollinger
position — all computed on a close that was still hours in the future and overlapped the 24-hour label
they were predicting. The live system never had this data, because it dropped the in-progress bar. The
audit had examined the features' relationship to the label without asking how the feature slice itself was
constructed.

Three things gave it away. The live forward test of the "94.7%" model resolved 3 of 7 correct. The
identical recipe applied to stocks returned chance (62.4% in selection, 53.0% on the holdout), which had
been explained away as a structural market difference — "crypto is momentum-driven, stocks are not" — when
it was the signature of the bug: a 24-hour market's leaked daily close *is* the forward price, while an
overnight gap decorrelates the two for equities. And the edge appeared in every non-overlapping window
at 94–97% with almost no variation, which real edges never do. One line fixed it (slice to the *previous* day's
close) and the top feature-to-label correlation fell from 0.33 to zero.

**The last row is the subtle one**, and it was caught by a second control rather than by inspection. The
weekly battery of Chapters 16 and 17 compared each state's hit rate with the coin's own hit rate for the
same calendar year, to take the drift out. For a state that persists — price above a 40-week average is on
for months — that base is contaminated: the state switches on *after* the run of up weeks that lifted the
year's average, so its forward weeks are compared with a number those weeks helped produce. Simulating a
random walk with each year's real drift and volatility reproduces the "reversal" (−2.0pp for above the
average, +1.8pp for below) with no predictability in the data at all. The circular-shift control — the same
state, shifted a year or more along the series, so that its persistence survives and only its alignment
with the price path is broken — reads the trend states at chance and the "effect" vanishes. The rule that
came out of it: a base must be computed outside the window that produced the state, or the null must be
the state itself, displaced.

The diagnostic: a too-good number is a bug until proven otherwise. Then audit the data slice, not the
features.

## Mode 5 — A clean null

Sometimes the effect is simply not there, and a well-designed test says so with no artifact to blame.

| tested | pre-declared bar | result |
|---|---|---|
| being within 24h of one of 986 Fed releases raises the chance of a 1.5-ATR move | +3.0pp in 5 of 7 years | −0.8pp, 4 of 7 |
| longer horizons are more predictable than 24h | AUC +0.02 at 7d and 30d | −0.057 and −0.067, worse in every fold |
| position size proportional to model confidence beats a binary gate | better return per unit of capital and Sharpe | beat the gate in 0 of 3 folds |

The horizon result is the most important negative in the book and gets its own chapter (5). Everything
else in this mode is cheap: the test said no, and nothing about the test was wrong.

## Mode 6 — Right edge, wrong venue

An edge priced at a venue you cannot reach is not an edge.

| tested | works | but |
|---|---|---|
| cash-and-carry funding harvest, 12 coins, 2020–26 | 15.2% a year, −3% max drawdown | measured on Binance funding, which the trader is geoblocked from |
| the same at Coinbase, textbook form | 12.5% basis | retail spot fees of 0.4–0.6% per side consumed it; at the trader's actual 0.125% maker tier, ~9% net |
| the same, covered (sell a dated future against coins already held) | **~10–12% net** | caps the upside above the future's price |
| selling 30-day volatility with defined risk | +1.37% per trade on BTC, 4 of 6 years positive | no retail options access at the time |

This mode struck twice in one summer, and both times the fix was to check the venue and the fee tier
before measuring anything.

## Using the taxonomy

Given a new idea, the first question is which mode it belongs to. A new indicator built from price and
volume is Mode 1 with near certainty, and if it somehow is not, Mode 2 is waiting. A short-horizon pattern
is Mode 3 before it is anything else. A result that is too good is Mode 4. A result that is exactly as
good as the fee is Mode 3 again. The categories closed by Modes 1 through 3 account for essentially the
whole technical-analysis canon, which is why the remaining chapters of this book are mostly the
measurement of things that were, by the time they were run, expected to fail — and the few places they
did not.
