# Chapter 4 — Direction is a coin flip

The central promise of technical analysis is that the chart tells you which way price goes next. This
chapter is the record of that promise being tested six different ways on the same six years of crypto
data and returning the same answer each time.

## Twelve primitives

The first sweep tested twelve indicator-derived direction signals the way a trading system would use them:
at each 4-hour bar, the signal says long, short or nothing, and the question is how often the next 24
hours agree. Daily and 4-hour trend alignment ("bias"), daily and 4-hour stochastic crossovers, daily and 4-hour
MACD crossovers, daily and 4-hour EMA crossovers, the daily EMA stack (20 over 50 over 200), RSI
divergence, a momentum union, and the union of bias and stochastic.

Measured cleanly once the leak of Chapter 3 was fixed, per-bar directional accuracy sat at chance for
every one of them. The union of two signals "won" the
sweep on total return captured — but by firing more often at the same per-trade expectancy, not by being
more often right. You can increase exposure. You cannot increase the hit rate.

## Two models

The second approach was to stop hand-picking and let a gradient-boosted model find direction in 111
features. The crypto version reported 94.7% accuracy at high confidence; Chapter 3 told that story and it
was a leak. Cleaned, the same model returned about 50% even at its most confident, and a first-passage
test — does price reach +1.5 ATR before −1 ATR more often when the model is confident? — stayed pinned at
the random-walk value (40% for that asymmetric barrier, by gambler's ruin) regardless of the score.

The stock version, same recipe on 159 equities, was 62.4% accurate on the data it was tuned on and 53.0%
on the holdout, flat across every regime and actively wrong at its highest confidence. It never shipped,
and in hindsight it was the control that should have exposed the crypto result months earlier.

A third model, built late in the project with the leak fixed and the explicit job of predicting direction
by confidence decile, scored an AUC of 0.50 to 0.55 across three walk-forward folds. Its top-confidence
decile was right 42% to 60% of the time depending on the fold. No decile cleared 55% in all three.

## Reactions at levels

Perhaps direction is unpredictable in general but predictable at a *location*: price pokes through a
major level and closes back, and the rejection is a visible event rather than a forecast. 740,000 such
events on crypto and 207,000 on stocks, with a strict-wick subset of 300,000 and 80,000.

| continuation after a confirmed rejection | hit rate |
|---|---|
| crypto, 3–4 bars ahead | 50.1% to 50.4% |
| stocks | 50.2% |
| crypto support → long | +1.8 points over the base rate, which is the market's upward drift |
| crypto resistance → short | −1.0 to −1.7 points, worse than the base rate |

Gross expectancy was +0.005% to +0.059% per trade, which breaks even at a 0.06% round trip. Walk-forward,
0 to 2 of 6 years were positive. "It's an observed event, not a prediction" did not rescue it.

## Analogs

The user's framing was that history must repeat: find the fifty most similar past moments across 77
coins and 30 features and see which way they went. At the highest agreement (at least 70% of the fifty
neighbours going the same way) the analogs were right 52.4% of the time at 24 hours and 53.4% at 72,
against 48% for shuffled labels. Never 55% in any block. And the agreement band covered 16–27% of all
rows, because the features are shared across coins on the same day: when the analogs agree, it is mostly
because every coin is in the same state that day.

## Why a 54% decline is invisible to all of this

Over 261 days from October 2025 Bitcoin fell from 125,986 to 58,248, a 53.8% decline.
Anyone who shorted and held made a fortune. Every direction test above would have called it a coin flip,
and been right to.

| the 2025–26 decline, measured per 4-hour bar | |
|---|---|
| average drift per bar | −0.0098% |
| typical noise per bar (standard deviation) | 0.701% |
| drift ÷ noise | 0.014 |
| share of bars that closed down | **50.6%** |

The move existed as a tiny bias compounded over 6,284 bars, not as a tendency of any bar to go down. A
direction test asks about the bar. The bear market lived in the sum.

This reconciles two facts that look contradictory and are both true: direction is a coin flip, *and* the
bear market was capturable. It was captured, in this project, by a rule that went short below a falling
200-day average (its cash-instead-of-short variant lost 2.6% while the market lost two thirds) — a
rule that made no per-bar prediction and was right about none of them. Chapter 5 is
about that distinction, because it is the only thing in the whole "direction" literature that survives.

## What the chapter establishes

Six methods, from a stochastic crossover to a 111-feature model to a nearest-neighbour search, on data
that spans a bull market, two bears and years of chop. The hit rate on the next bar's direction, at 4
hours, 24 hours or 72, from any public indicator: 50%, to within the width of a confidence interval that
counts weeks. The one exception the entire search produced — a state where direction is 57% predictable —
is Chapter 7, and it loses money.
