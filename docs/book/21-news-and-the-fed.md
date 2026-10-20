# Chapter 21 — News and the Fed

"Interest rate decisions must have a huge impact." They do, and the chapter is about why that is not a
trading signal, and about the trap that produced a spectacular false one on the way.

## Catalysts: a clean null, after the trap

The first question was the general one: does being near a policy release change the chance of a
meaningful move? 986 Federal Reserve press releases from 2020 to 2026 were reconstructed from the Fed's
yearly archives (177 of them monetary), and the probability of a 1.5-ATR Bitcoin move in the 24 hours
after each was compared with the probability on days far from any release. The pre-declared bar was a
three-point lift in at least five of seven years.

The naive comparison said releases *suppressed* volatility: −10.8 points, z = −10.4, the kind of number
that gets written up as a discovery. It was entirely a day-of-week artifact. Releases are dated on
weekdays; a conservative end-of-day timestamp pushed the measurement window onto Friday or Saturday, the
two quietest days in a week whose move probability swings 34 points (Chapter 20); and the "far from any
release" baseline systematically excluded weekends. Event window and baseline sat at opposite ends of a
seasonal gradient. Stratified by weekday, the monetary releases read **−0.57 points** and all releases
−1.68, with +1.20 over the following 48 hours. Nothing near the bar in either direction, and the forward up and down
excursions were symmetric (+2.71% against +2.50%), consistent with direction being a coin flip around
news as everywhere else.

## Surprises: real, large, and over before you can act

The second question was sharper and needed better data. The San Francisco Fed publishes, for every FOMC
meeting, a *surprise* measured from how interest-rate futures moved in the hundred minutes around the
announcement. Fifty-three scheduled meetings, 2020 through September 2026, against Bitcoin's hourly
path.

| Bitcoin in the two hours from the statement | |
|---|---|
| range, relative to a normal day at the same hours | **2.77×** [2.45, 3.15] |
| bigger surprise → bigger range | correlation +0.44, p < 0.001 |
| hawkish surprise → Bitcoin down | **correlation −0.41, p 0.002** (−0.52 at four hours) |
| surprises over 2 basis points, hawkish (n 18) | −1.34% in 2h, −2.43% in 24h |
| dovish (n 12) | +0.70% / +1.29% |
| the S&P 500, as a positive control | −0.73 |
| Ether | −0.52 |

![Figure 14. FOMC policy surprises and Bitcoin's two-hour reaction, 52 scheduled meetings since 2020: hawkish down, dovish up, r −0.39.](figures/f21_fomc.png)

Every prediction the author made about the size of this effect was too timid; direction was expected to
be inconclusive at 53 events and it was not. This is the one place in the book where a macro variable
moves crypto in a measurable direction.

And it is not a signal, for a structural reason: the surprise is known only when the statement lands, and
the move is mostly complete within about four hours. Bitcoin's own first two-hour move predicts nothing
about what follows. What the result does is justify, for the first time with data, a rule the trading
system had kept on principle alone: stand aside through the announcement, because holding through FOMC
is a coin flip at 2.8 times the usual volatility. The week the result was computed, the third-largest
hawkish surprise since 2020 was followed by a rise (+0.4% in two hours, +1.2% in a day).

## The hours after

Were the hours after a Fed decision predictable in direction, once the surprise was known? They were two
of the 46 states in Chapter 7's search: within three points of 50% at a day (53% and 48%), and leaning
up over the first four hours after the statement (62% on an interval of 50–73%, Holm 1.0 — a lead, not a
result), after a unit bug in the
timestamps (microseconds read as nanoseconds, every statement landing in 1970) had put them all in the
wrong year on the first run. Fixed and re-run; the Fed rows filled in and nothing else moved.

## What the chapter settles

News does not change the odds of a move unless you are counting weekdays. A Fed surprise changes both
the size and the direction of the next few hours, by a lot, and tells you so only once it has happened.
The honest use of the macro calendar is the one the system makes of it: a reason to be flat for a few
hours, never a reason to be long or short.
