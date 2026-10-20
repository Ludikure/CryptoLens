# Chapter 6 — The golden cross and the death cross

The 50-day average crossing above the 200-day is the most-reported technical event in financial media.
It had never been tested in this project as an *event* — the regime it defines had (Chapter 5), and a
price-versus-EMA count had — so it was run on 77 coins, 2020 through 2025, with the last six to seven months (from 29 December 2025) held
back. 360 golden crosses and 396 death crosses on development, in 119 and 123 independent weeks.

## The first bars lean against the cross

The question most traders ask is the short one: what does price do in the hours and days after the cross?

| after a cross (SMA50 / SMA200, daily close) | golden: P(up) | death: P(down) | base rate |
|---|---|---|---|
| 4 hours | **43.9%** [38.7, 49.7] | 46.0% | ~50% |
| 24 hours | 51.9% | 45.7% | ~50% |
| 72 hours | 48.1% | 50.0% | 49–52% |
| 7 days | **41.7%** [33.2, 49.8] | 53.8% | 51 / 54% |
| 30 days | **40.3%** [30.9, 50.2] | 63.8% | 47 / **60%** |

![Figure 3. Probability that price moves in the cross's direction, by horizon, against the same coin's base rate for the half-year (daily SMA 50/200, 77 coins).](figures/f06_cross_by_horizon.png)

At four hours, the market goes the *other* way more often than not after a golden cross: 44% up. The
difference from the base rate is 5.7 points with a raw p of 0.045 and a Holm-adjusted 0.41 across the ten
cells; nothing to trade, and the wrong sign for the folklore. The week after a golden cross is down 58% of
the time, median −2.6%, mean +1.5% — a few continuations carry the average, the usual fat-tail split.

## At a month, the cross carries the market's drift

The 30-day row is where the folklore lives, and the base rate explains it. Over 2020–2025 this universe of
77 coins was up in only 43% of 30-day windows (33% in 2022, 32% in 2025). A death cross's "64% down over
the next month" sits four points above a 60% base rate. A golden cross's 40% up sits seven points *below*
a 47% base. The cross adds the market's own bleed to one side and subtracts from the other, and neither
is significant.

## A control that measured the wrong thing

The pre-declared second control was "bars in the same regime more than 30 days after the latest cross",
to separate the moment of the cross from the regime it begins. It read +17 points in the cross's favour at
30 days, on both sides, which looked like "the cross beats the regime".

It was regime age. By days since the cross, the probability that the next 30 days go the regime's way:

| days into the regime | bull regime, P(up 30d) | bear regime, P(down 30d) |
|---|---|---|
| day 0 (the cross) | 0.403 | 0.638 |
| days 1–30 | 0.412 | 0.614 |
| days 31–90 | 0.356 | 0.569 |
| days 91–180 | 0.331 | **0.458** (mean 30d return **+9.0%**) |
| days 180+ | 0.420 | 0.596 |

The cross day is indistinguishable from the first month of its own regime. The "+17" came from months two
to six, when a trend regime decays — a three-to-six-month-old bear regime rallies 9% on average over the
following month. This is Chapter 2's rule in action: a control drawn from "the same state, later" measures
the state's lifecycle unless it is matched on age.

Note the inversion the table reveals. At a month, being *above* the 50/200 cross gives a 33–42% chance of
a rise at every age; being below gives 39–54%. In probability the daily 50/200 regime is anti-predictive on
this universe. In means it is not (the bull regime's mean 30-day return is +1 to +4%, the right tail), and
that disagreement between probability and mean is the signature of a fat-tailed market that this book
keeps finding.

## The user's four coins

Thirty days after each cross in the whole sample, descriptive only:

- **Bitcoin**, 11 crosses: golden crosses were followed by a positive month 3 times in 5 (+28%, −12%,
  +10%, +37%, −9%); death crosses by a negative month 4 times in 6.
- **Ether**, 11 crosses: death crosses were followed by an *up* month 4 times in 6 (+47% in August 2021).
- **Solana**, 11 crosses: death crosses were followed by an up month 5 times in 6 (+63%, +56%).
- **XRP**, 18 crosses: **every one of its 9 golden crosses was followed by a down month** (−1% to −31%),
  and 6 of its 9 death crosses by an up one (+87% in July 2021).

One coin, post hoc, eighteen events. Recorded because it is the exact opposite of the signal's reputation,
not because it is a finding.

## Verdicts

Five cells not supported, five inconclusive, none supported. The EMA version of the same test tells the
same story. The golden cross is a lagging description of a trend that has already happened; the bars after
it lean slightly against it; a month after it, you get whatever the market was going to give you anyway.
