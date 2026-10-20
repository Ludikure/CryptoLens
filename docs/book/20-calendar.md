# Chapter 20 — Calendar

Options expire on the last Friday of the month. Futures expire. Months end. New York closes for holidays.
Each has a folklore: price "pins" to the strike with most open interest into expiry, the day after is
volatile, the first of the month brings inflows. Six years of data give 72 months, which is enough to
measure a size effect of 20% and a direction effect of five points, and not enough for a monthly
seasonality (six observations of "October").

## Expiry and the pin

| event, Bitcoin, vs the same weekday on other weeks | |return| ratio [interval] | P(up) [interval] / base |
|---|---|---|
| expiry Friday (Deribit 08:00 and CME, 72 of them) | 0.88 [0.68, 1.12] | 0.43 [0.32, 0.54] / 0.53 |
| quarterly expiry (24) | 0.86 [0.50, 1.30] | 0.42 / 0.53 |
| **the Thursday before expiry (the "pin")** | **0.73 [0.56, 0.92]** | 0.58 [0.47, 0.69] / 0.42 |
| the 24 hours from the Deribit expiry hour | 0.93 [0.68, 1.20]; the 24h before 0.83 [0.59, 1.16] | 0.56 [0.44, 0.67] |
| the 24 hours from the CME expiry hour | 1.00 [0.76, 1.29]; the 24h before 1.00 | 0.57 [0.46, 0.68] |

![Figure 13. Daily range on calendar days relative to ordinary days, BTC and ETH, with 95% intervals. Quieter before expiry and on US holidays, inside the size bar.](figures/f20_calendar.png)

Ether is the same shape (expiry day 0.81, the day before 0.74 [0.56, 0.94]). Expiry day itself and the
hours after it are ordinary. The day before is about a quarter quieter than other Thursdays on both coins
with intervals clear of 1 — a pin-like calm — and under the pre-declared bar of a 20% shift with the
interval clear of it. Nothing directional: every P(up) interval includes 50%.

## Holidays and the turn of the month

| | |return| ratio | direction |
|---|---|---|
| NYSE holiday falling on a weekday (58), BTC / ETH | **0.74 [0.56, 0.94] / 0.77 [0.58, 0.98]** | 0.52 / 0.55, at chance |
| turn of month (last day + first two), 24 coins pooled, 4,565 coin-days | 0.93 [0.84, 1.02] | 0.50 [0.45, 0.55]; mean +0.46% vs +0.17% (difference +0.30 [−0.26, +0.86]) |
| the last calendar day | | P(up) 0.43 |
| **the first day of the month** | | **P(up) 0.57, mean +0.93%** |
| the second | | 0.50 |

Crypto is a quarter quieter when New York is closed, which is a fact about where the volume comes from.
The turn of the month is not significant pooled, but hides a flip: the last day of the month is up 43% of
the time and the first day 57% across 24 coins, a month-boundary reversal with a mean of nearly a percent
on day one. Seventy-two clusters; under the bar; on the forward-look list.

## The weekday effect that manufactures findings

The sessions, the weekend and the Monday open were tested as direction states in Chapter 7 and sat within
three points of 50%. But as a
*size* state it is enormous, and it is the trap behind most crypto event studies. The probability of a
1.5-ATR move in 24 hours on Bitcoin runs 57.9% on Monday, 34.8% on Friday, 24.6% on Saturday and 59.1% on
Sunday — a 34-point swing across the week. Fed releases, earnings, regulatory news and every other
calendar cluster on weekdays, and a conservative end-of-day timestamp pushes the measurement window onto
Friday or Saturday. The project's first look at Fed catalysts said they *suppressed* volatility by 10.8
points with a z-score of ten; stratified by weekday the effect was −0.6 points. Chapter 21 has the rest.
Any event study on a 24-hour market must stratify by day of week before believing anything.

## What the chapter settles

The calendar moves the *size* of the day's range — quieter before expiry, quieter on US holidays, wildly
different by weekday — and nothing about its direction. The folklore's pin exists as a calm the day before,
not as a magnet on the day; expiry's aftermath is unremarkable; and the first of the month is the one
calendar cell with a directional lean worth a forward look.
