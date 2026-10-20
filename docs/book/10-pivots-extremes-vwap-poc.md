# Chapter 10 — Pivots, prior-day extremes, VWAP and the point of control

After swings, trendlines and Fibonacci, the canon has a second tier of levels that are computed rather
than drawn: the floor trader's pivot points, the prior day's high and low, the weekly open, round
numbers, the session VWAP, and the volume profile's point of control and value area. These are the
levels of the day-trading books and the ICT school. They share one property that makes them easy to test:
they are defined without judgment, so the control — a price the same distance away on an arbitrary bar —
is exact.

## The ones that measure *below* random

| level class | hold or touch rate vs a same-distance random price | periods |
|---|---|---|
| prior-day high and low, weekly open | **−0.5pp** [−1.0, −0.1] | 1 of 14 half-years positive |
| monthly low (vs a matched non-calendar 30-day low) | **−2.2pp** [−3.7, −0.6] | 3 of 9 |
| floor pivot R1 (touched within 24h, 198,000 bar-level pairs) | **−3.1pp** [−4.4, −1.8] | |
| floor pivot S1 | **−2.9pp** [−4.3, −1.5] | |
| central pivot range, bottom (BC) | −2.0pp [−3.1, −0.9] | |
| pivot point (PP), top of the CPR (TC) | −1.0 / −0.4pp | |
| swing highs and lows (Chapter 8) | −0.8pp | 2 of 14 |
| fitted trendline vs horizontal (Chapter 9) | −1.1pp | 0 of 10 |

Five level classes now measure *worse* than a random price at the same distance, with intervals clear of
zero. They have one thing in common: they are the most visible levels on a retail chart. The pivot test
above was run with 198,000 to 228,000 bar-level pairs per level, so the width of those intervals is not
the limitation. Price is pulled *away* from these levels slightly more often than it is pulled to them,
which is what you would expect if the orders resting there are stops rather than bids.

## The ones that measure slightly above

| level class | vs same-distance random | periods |
|---|---|---|
| volume point of control | **+1.44pp** [+0.89, +1.96] | 14 of 14 |
| session VWAP | **+1.10pp** [+0.63, +1.55] | 12 of 14 |
| value-area low | +0.15pp | 9 of 14 |
| a retest after a clean departure vs a "micro" retest | nothing | |
| levels whose prior touches were rejected violently | +1.6pp [+0.7, +2.4] | 12 of 14 |

The point of control and VWAP are real and consistent at a point and a half. The pre-declared bar for a
level class to be worth drawing was two points, chosen in advance because the whole measured level effect
over a random line was about four points and the daily close had claimed less than two over the swing level
already drawn; a class that cannot clear two points against a matched visited-price control is adding no
mechanism. Neither clears it. They are the only two members of the whole level family
that are on the right side of zero with any consistency, and the explanation is not mysterious: both are
summaries of where the day's volume traded — VWAP its average, the POC its mode — so they sit in the
middle of the day's range by construction,
and the middle of a range is where price spends its time.

## What a trade at these levels does

The direct trade tests are in Chapter 9 (rails) and Chapter 11 (the fair-value gap limit). The pattern
holds across them: a resting limit at a visible level loses to a resting limit at an arbitrary price the
same distance away in the same momentum state, by 0.05–0.08R. The single exception found in the whole
project is in the next chapter.

## The chapter's argument in one sentence

Among the computed levels, the ones everybody watches are touched *less* than a random price, the ones
that are volume-weighted averages are touched a point more, and no class in either group reaches the
two points that would make a limit order at it break even.
