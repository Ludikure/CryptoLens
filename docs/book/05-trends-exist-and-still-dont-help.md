# Chapter 5 — Trends exist and still don't help

"The trend is your friend" is the oldest sentence in the canon and it is not false. Crypto has trends:
A twelve-coin basket rose 561% over the test period (Bitcoin alone 571%), and Bitcoin fell 54% inside it. The claim this chapter tests is the one the
books actually make — that *knowing you are in a trend tells you which way the next bar goes* — and the
distinction it draws is the one that matters most in the whole book.

## Being in a trend is 50/50 per bar

Three different definitions of "in an uptrend", tested three times across the project:

| trend definition | next-bar / 24h / 72h direction |
|---|---|
| daily EMA20 above EMA50 above EMA200 (the stack) | at chance |
| price above / below the 200-day average | at chance |
| the app's own trend regime (bullish / bearish, from the 200-day EMA and its slope) | 49.3% – 50.4% right about its own side, within 2 points of the half-year base rate |

The last line is from a 46-state search on 870,000 bars and 77 coins. Regime continuation at 24 hours
was 0.493 to 0.504 across the four regime states, with an effective sample near 150 weeks. A downtrend
does not make the next bar a down bar. It makes the *sum* of the next thousand bars negative, which is a
different claim, and Chapter 4 showed the two coexist: the 2025–26 bear was 50.6% down bars.

## Longer horizons are less predictable, not more

If the next bar is a coin flip, perhaps the information lives further out. The project's volatility model
predicts whether a 1.5-ATR move happens within 24 hours with a walk-forward AUC of 0.67 in production (0.74 for the close-only variant used in this test). The same model
was retrained to predict the equivalent move at 7 and 30 days, with the threshold scaled by the square
root of time so the base rates stay comparable.

| horizon | threshold | base rate | AUC by fold | mean |
|---|---|---|---|---|
| 24h | 1.50 ATR | 39.7% | 0.734 / 0.743 / 0.749 | **0.742** |
| 7 days | 3.97 ATR | 52.1% | 0.677 / 0.689 / 0.685 | 0.684 |
| 30 days | 8.22 ATR | 59.4% | 0.616 / 0.713 / 0.690 | 0.673 |

Predictability falls with horizon, −0.06 at a week and −0.07 at a month, negative in every fold. The
intuition that "big moves are easier to see coming" is backwards. This is the most important negative
result in the book because of what it implies for the one trend result that *does* work.

## The rule that captured the bear without predicting it

Short below a falling 200-day EMA, long above a rising one, flat otherwise, on a twelve-coin basket, acting
on yesterday's close. The rule
was inherited from the app's existing regime flag, not tuned.

| 2020 → 2026, long and short | total return | CAGR | max drawdown | Sharpe |
|---|---|---|---|---|
| the regime rule, with funding costs | 325% | 27.9% | −81.8% | 0.70 |
| the regime rule, no funding | 497% | 35.4% | −78.0% | 0.78 |
| buy and hold | **561%** | 37.8% | −82.5% | **0.80** |

| bear markets | regime rule | buy and hold |
|---|---|---|
| 2025–26 (Oct → Jun) | **+74.7%** | −67.8% |
| 2022 | −9.7% | −80.3% |

The rule did exactly what trend-following promises in the two bear markets, and gave it all back in the
chop: from July 2022 to July 2024 it lost 37.9% while buy-and-hold made 102.2%. It never beat buy-and-hold
over the full period. Twelve crypto coins correlate 0.7–0.9 with Bitcoin, so this is one bet held twelve
times, which is why the drawdown is 82% and the variance between periods is enormous. Real trend-following
runs dozens of uncorrelated markets to smooth exactly this, and that diversification does not exist inside
crypto.

One prediction the author made in advance and got wrong is worth keeping: that a held short would *earn*
funding, since funding is usually positive and shorts receive it. Measured contribution of funding to the
rule: −34.6 percentage points. Funding is highest in bull runs, when the rule is long and paying it.

The defensive version — long or cash, never short — removed the crash: −2.6% in the 2025–26 bear against
buy-and-hold's −66.5%, with a maximum drawdown of −59.9% against −87.8%. It cost 29% of total return. The
pre-declared bar allowed 25%. It is the nearest miss in the book and the one result that deserves a re-run
with a tolerance someone can justify.

## Trend capture and trend prediction are different mechanisms

Put the three results together. Per-bar direction in a trend: 50%. Predictability at longer horizons:
falling. A 200-day holding rule in a bear: +142 points over buy-and-hold. The rule did not predict the
decline. It *cut losers and held winners*, a payoff structure that needs no forecast and is paid by the
existence of long moves, not by seeing them coming. Chapter 17 runs 33 such rules and shows that even this
is indistinguishable from luck once you correct for picking the best one; Chapter 25 is about the
structures that harvest trends without forecasting them. But the distinction stands and it is the
answer to the oldest sentence in the canon: the trend is your friend if you are *in* it, and tells you
nothing about *tomorrow*.
