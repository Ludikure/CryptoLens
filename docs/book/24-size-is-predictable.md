# Chapter 24 — Size is predictable

After twenty chapters of nulls, this is the first of five about what the data does contain. It is the
single positive regularity the project found, and it is the one that every indicator in the canon
was accidentally measuring while claiming to measure direction.

## Volatility clusters

Large moves follow large moves. This is the oldest stylized fact in finance (Mandelbrot, 1963) and on
crypto it is strong enough to model. The production system's model predicts whether a move of at least
1.5 ATR in the trade's favour occurs within the next 24 hours — a question about *size*, with the side
chosen separately — from 110 features. Out of sample:

| crypto, 145,045 daily bars, 77 coins | |
|---|---|
| walk-forward AUC | **0.674** (folds 0.672 / 0.670 / 0.678) |
| precision in the top decile | 76.6% against a 50.5% base |
| stocks, 252,215 bars, 159 symbols | AUC 0.686, top decile 78.3% |

| model says | crypto, realized | stocks, realized |
|---|---|---|
| 30–50% | 39.4% | 38.9% |
| 50–60% | 55.9% | 55.0% |
| 60–70% | 64.1% | 66.5% |
| **70–85%** | **75.9%** | **73.8%** |

The calibration is monotone and survives live forward grading. This is a real, exploitable regularity.

## And it says nothing about the side

The first-passage test: when the model is confident, does price reach +1.5 ATR *before* −1 ATR more often?

| model score | P(reaches 1.5 ATR at all) | P(+1.5 before −1) | random-walk value |
|---|---|---|---|
| 0.0–0.5 | 51% | 38% | 40% |
| 0.7–1.0 | **64%** | 39% | 40% |

The probability of a meaningful move climbs 13 points with the score. Which barrier comes first stays
pinned at the random-walk value and does not move with the score — even when a directional filter (the
daily stochastic) picks the side. The move gets more likely. The way stays a coin flip.

The same thing appeared, independently, three times in the autumn of 2026. A model trained to detect
the start of a 15% *rally* within 72 hours (AUC 0.66–0.73, and timely: lagging its inputs by 30 bars
cost 0.15–0.20 of AUC) ranked 15% *crashes* at 0.55–0.63 with the same score — it is a volatility detector
with a longer horizon. The features that precede rallies — ATR, Bollinger width, volume, ADX, time since
the last big move — precede crashes identically; the one clear difference ran the wrong way (crashes
follow larger run-ups and larger open-interest build-ups). And the Bollinger squeeze, the canon's own
"big move coming" signal, predicts a big move in either direction equally.

## What a squeeze actually gives you

The 3-ATR up bar of Chapter 7 is the cleanest example of size without side. Over the 72 hours after one,
on 77 coins:

| after a ≥ 3-ATR up bar, 72h | |
|---|---|
| probability of a move of at least +30% | 5.0% |
| probability of at least −30% | 1.1% |
| mean of the up tail | +29.6% (maximum +161%) |
| mean of the down tail | −17.5% |
| mean of all outcomes | +0.27% |
| probability of down | 57% |

The frequencies of big moves are not symmetric — the right tail is five times as common and nearly twice
as large — and the *average* outcome is a quarter of a percent, because most squeezes are followed by a
small giveback. You can know that a large move is coming. You cannot know its sign, and the sign is where
all the money is.

## How often, on the coins that matter

For a trader who holds Bitcoin, Ether, Solana and XRP, episodes per year of a 7-day move (a run of
qualifying bars counted once), 2020 to mid-2026:

| 7-day move | BTC | ETH | SOL | XRP |
|---|---|---|---|---|
| ≥ +10% | 28 | 40 | 48 | 36 |
| ≥ +20% | 8 | 17 | 28 | 14 |
| ≥ +30% | **1.4** | 6 | 13 | 8 |
| ≥ +50% | **never** | 0.6 | 5 | 3 |
| ≤ −30%, for scale | 1.1 | 2 | 3 | 3 |

A 30% week is a once-or-twice-a-year event on Bitcoin and roughly monthly on Solana and XRP, which carry
two to three times the ATR. A 50% three-day move has happened zero times on Bitcoin and Ether in six and a
half years, four times on Solana, sixteen on XRP. The right tail that pays a convex structure barely
exists on Bitcoin.

## What this chapter is for

Everything in Part VII rests on it. If size is predictable and side is not, then the structures that make
money are the ones that profit from size without betting on side — and Chapter 25 is about those. And
the indicators of Part V turn out to have been doing something after all: an RSI at 90 or a Bollinger
squeeze does tell you the next bars will be large. It was the arrow the books painted on it that was
never there.
