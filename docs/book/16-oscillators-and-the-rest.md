# Chapter 16 — Oscillators and the rest

Wilder's RSI (1978), Lane's stochastics, Appel's MACD, Lambert's CCI, Williams' %R, the money-flow index,
on-balance volume, the directional movement system, the parabolic SAR, Ichimoku, Bollinger Bands. Murphy's
and Kaufman's indicator chapters catalogue them; every charting package ships them. They are all
transforms of the same price and volume windows, and this chapter is the record of the batteries that
tested them as *entries* — a crossover, a threshold, a flip — against the momentum-matched control.

## The shipped signals

The trading system this book comes from used two direction signals in production: multi-timeframe trend
alignment ("bias") and the daily stochastic crossover, in union. They were chosen from a twelve-signal
sweep on *total return captured*, which the union won by firing more often — not by being more accurate.
Per-bar directional accuracy was at chance for every one of them once measured cleanly (Chapter 4). In the 46-state search both
shipped signals were included as controls and landed where expected: within three points of 50%. The
system kept them as a way of choosing *when to look*, not as a forecast.

## The RSI family

The CryptoCred battery took the RSI rules as a practitioner states them, on 24 coins, against an equally
strong bar with a 3R target:

| rule | result |
|---|---|
| RSI crossing back from 30 / 70 (the textbook reversal) | at chance; the 70-short NOT SUPPORTED |
| RSI 50 held for three bars (trend confirmation), long | **+0.057R**, positive in 13 of 13 half-years, p 0.070 — the one lead |
| RSI failure swings | at chance |
| trendlines drawn on the RSI itself | at chance |
| RSI divergence (from the earlier primitive sweep, not this battery) | rejected as a direction primitive (−0.006R on stocks); the system removed divergence from its kill conditions |

The battery's Holm minimum was 1.000; RSI-50-held and the Ichimoku TK cross (+0.108R, p 0.055) were the
only two of 24 entry signals to lean at all.

## The leftovers battery

Everything else in Murphy's and Kaufman's indicator chapters that had not been run, in one battery:
243,373 events on 4H bars.

| entry | n | right at 72h | excess R vs matched bar |
|---|---|---|---|
| +DI/−DI cross with ADX > 20, long / short | 4,591 / 4,502 | 49.5% / 48.3% | +0.01 / −0.05 |
| Parabolic SAR flip, up / down | 11,331 / 11,326 | 49.9% / 49.8% | +0.03 / −0.01 |
| SuperTrend (10, 3) flip, up / down | 2,985 / 2,986 | 48.4% / 50.8% | +0.01 / +0.07 |
| Donchian 20 break, up / down | 14,044 / 10,863 | 50.9% / 47.7% | 0.00 / +0.01 |
| Donchian 55 break, up / down | 7,906 / 5,362 | 51.8% / 46.5% | −0.01 / −0.03 |
| CCI crossing +100 / −100 (momentum) | 12,701 / 12,544 | 48.8% / 49.8% | +0.02 / +0.05 |
| CCI back inside ±100 (fade) | 12,549 / 12,704 | 50.6% / 51.1% | +0.01 / −0.02 |
| Williams %R back through −80 / −20 | 17,717 / 18,918 | 50.3% / 50.7% | −0.01 / −0.03 |
| MFI back through 20 / 80 | 3,339 / 3,391 | 51.9% / 49.4% | 0.00 / **−0.08** (not supported) |
| OBV crossing its 20-bar average, up / down | 18,920 / 18,918 | 48.9% / 51.0% | +0.01 / +0.02 |
| inside-bar breakout, up / down | 13,395 / 12,219 | 48.7% / 48.9% | −0.01 / −0.02 |

Every hit rate between 46.5% and 52.7%; Reality Check across the 26 cells p = 0.59; the one "not supported"
is a cell that loses. The Donchian-55 downside break leaning to *reversal* (46.5%) is the only
direction lean worth a line, and it is Holm 0.62.

![Figure 9. The leftover indicator entries at 72 hours, with intervals; the shaded band is five points either side of chance.](figures/f16_leftovers.png)

## Bollinger Bands

The one indicator result with a clear sign, from earlier in the project: fading a touch of the outer band
(buying at the lower band, selling at the upper) **loses −0.052R** per trade. Band extremes are
continuation, not reversal, which is why the production prompt tells the model not to short an upper-band
touch. The squeeze (narrow bands) predicts a large move — and Chapter 24 shows it predicts a large move
in *either* direction equally, which is what a volatility measure does.

## Ichimoku

The TK cross (Tenkan over Kijun with price above the cloud) is the strongest lead in the indicator family
at +0.108R on the long side, p 0.055 before correction and 1.0 after. The Kumo breakout is at zero.

## Exhaustion

An early user request: gate entries on momentum exhaustion. On crypto, exhaustion was uncorrelated or
*positively* correlated with the subsequent move's size — fading exhaustion loses. No gate shipped.

## The weekly timeframe

The objection to everything above is that oscillators were meant to be read on weekly charts, where the
noise is smaller. So the same family was run on weekly bars — BTC, ETH and XRP back to 2011 and 2016 (748
development weeks) and the 24 coins since 2020 (311 weeks) — with every state scored on the direction of the
next week and the next four weeks against a null that keeps the state's own persistence and breaks only its
alignment with the price path (the circular shift of Chapter 3).

| weekly RSI(14) zone | next week up, BTC/ETH/XRP (vs null) | next week up, 24 coins (vs null) |
|---|---|---|
| 30–40 | 56% (53%) | 51% (47%) |
| 40–50 | 50% (52%) | 45% (48%) |
| 50–60 | 52% (53%) | 48% (49%) |
| 60–70 | 51% (55%) | 51% (49%) |
| above 70, "overbought" | **60% (54%)** | 50% (48%) |

![Figure 10. Weekly RSI zones: probability that the next week is up, against the shifted-state null, on both panels. Overbought continues rather than reverses.](figures/f16b_weekly_rsi.png)

Overbought continues; it does not reverse, on either panel or at either horizon. The MACD sign, the
stochastic RSI cross, Bollinger %B, one- and twelve-week momentum and every pairwise combination sit within
two points of their nulls at one week; a walk-forward model over sixteen weekly indicator values scores AUC
0.40–0.55 across folds. Of 168 cells, none passed.

Weekly RSI below 30 deserves its own paragraph, because it is the folklore's "generational bottom" and on
Bitcoin the folklore is so far right: eleven weeks in fourteen years, in four episodes (December 2011,
January 2015, December 2018, June–July 2022), every one of them up a month later, mean +29%. Four episodes
is the entire record — Chapter 2's problem in its purest form. On the 24 alts the same state was followed
by an up month 52% of the time with a median of +2%, and by a 64% loss over three months in the worst case,
in a panel that holds only coins which survived to 2026. Deep drawdowns have been good times to buy
Bitcoin. That is a statement about Bitcoin, not about the RSI.

One lead came out of the weekly battery, on the list in Chapter 28: a weekly RSI crossing down through 50
was followed by a down month 63–64% of the time on *both* panels (p 0.005 and 0.006 taken separately), and
fails the correction across the battery in each.

## What an oscillator is

A bounded function of the last N bars of price. On a market where the next bar is a coin flip, a function
of the last N bars is a function of noise with respect to the next one, and that is what 26 cells of the leftovers battery say.
The two leads — RSI holding above 50, and the Ichimoku TK cross — are both *trend-confirmation* rules
rather than reversal rules, both under 0.11R, both short of 0.05 even before correction (p 0.07 and 0.055). They are consistent
with the one thing about trends that this book did find (Chapter 5): being in one is weakly good and
calling the next bar from it is not possible.
