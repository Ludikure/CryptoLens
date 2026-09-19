# Pre-declared: does FADING the channel rails make money? (long the bottom rail, short the top)

**Status: PRE-DECLARATION. Written and committed before any number in the RESULT section was
computed.**

Related: [[channel-breakout]], [[level-trend-channels]], [[rejected-hypotheses]],
[[edge-methodology]].

## The claim

User, 2026-09-18, marking the touches on a hindsight-drawn BTC 4H falling channel: *"doesn't it
make sense to long at the bottoms where I marked and short at tops?"* [[channel-breakout]]
measured the BREAK; this measures the BOUNCE, as P&L. [[level-trend-channels]] measured hold
RATE only, and a ~90% "hold" is a 0.5 ATR reaction that a random line also gets ~85% of the
time, so it says nothing about money.

## What can actually be traded

A line needs two pivots to exist, so the first two touches are untradeable by construction —
they DEFINE the line. The tradeable event is the **next touch after pivot 2 confirms**.

- Pivots: strict swing extremes vs N bars each side, known only at p+N. **Two scales, both
  pre-declared: N=10 (PRIMARY — the multi-day pivots a chartist actually connects; the chart
  that prompted this joins lows 3-5 days apart) and N=3 (secondary — the app's
  `MarketStructure` scale, comparable with every previous level test, ~5× the events).**
  The N-parameterised `swings` must reproduce `LV.swings` exactly at N=3 or the script refuses
  to run.
- Line: the two most recent confirmed pivots of one kind. Superseded when a newer pivot of that
  kind confirms; abandoned 120 bars after confirmation; **dead once a 4H close is ≥ 0.5 ATR
  beyond it** (`LV.BREAK_ATR` — the same event [[channel-breakout]] trades). |slope| > 0.5
  ATR/bar dropped.
- Order: at each 4H close while the line is live and price is on the correct side of it, a
  resting LIMIT at the line's value for the NEXT 4H bar, good for that bar only (`wait_h=4`),
  re-placed each bar. Support line → BUY; resistance line → SELL. **One trade per line: the
  first fill consumes it.** Orders deeper than 6 ATR are not placed.
- The losing last touch is in the sample by construction: an order placed at bar j−1 can fill
  inside the very bar that then closes through the line.

## Payoff

`_payoff.simulate`, `anchor='bar_close'`, new `entry_mode='limit'` (module 1.1.0: per-row
resting price; everything after the entry price is the pullback code path). **Startup
assertion: `limit` with `limit_px = price − sg·d·ATR` must reproduce `pullback` at depth d
bit-for-bit, or the script refuses to run.** Fill = first hourly touch, at the limit price;
the fill bar counts toward the stop (conservative). Fee 0.171% round trip although a resting
order would pay maker — conservative. Same three geometries as [[channel-breakout]] so the two
results are comparable and no new fork opens: **G1 PRIMARY stop 2 ATR / target 6 ATR**, G2
1/5, G3 2/3, all 72h. Robustness: fill only if price trades THROUGH the limit by 0.1 ATR
(`trigger_penetration_atr`), G1 only.

Rows >1% off the path's 4H close are dropped up front (the ICPUSDT flat-fill found in
[[channel-breakout]]).

Metric: **net R per FILLED trade.** An unfilled resting order is no trade and costs nothing, so
per-opportunity scoring (the module's default emphasis) would only dilute by the fill rate;
fill rates are reported beside it, because a rail that is rarely reached is rarely useful.

## Arms

| arm | construction | isolates |
|---|---|---|
| `channel` | the fitted line | the claim |
| **`horizontal`** | same anchor pivot, slope 0 — "buy the retest of the last swing low" | **the incumbent** |
| `randslope` | same anchor, slope drawn from slopes seen so far | does the FITTED slope matter? |
| **`depth-matched`** | for each filled trade, 10 random bars from the same symbol × half-year × r1 bin × r6 bin (edges as [[channel-breakout]]), a limit the SAME ATR depth from that bar's close, same wait/geometry; the filled ones are its controls | **is the rail's PRICE special, or does any limit that far away, in that momentum state, do the same?** |

**The depth-matched control uses NO exclusion window around events.** [[channel-breakout]]'s
pre-declared control excluded bars before events, selected on the future and manufactured a
+0.14R "pass". A control bar may therefore coincide with a real rail touch by chance, which
biases the contrast slightly toward zero; that direction is acceptable. **Sanity gate: the
control's mean must sit near an unconditional same-depth limit's; if it does not, that is a
defect to find before anything is read.**

## Verdict rule (G1, net, per pivot scale; N=10 is the headline)

**Q1 — does fading the rails make money?** On the POOLED both-rails book (what the claim is):
mean > 0, wider-cluster CI lower bound > 0, positive in ≥ 70% of half-year periods with n ≥ 40.
Sides reported separately.

**Q2 — is the rail special?** ALL of: `channel − horizontal` ≥ +0.02R with CI lower > 0;
`channel − depth-matched` ≥ +0.02R with CI lower > 0; `channel > horizontal` in ≥ 70% of
periods. CI upper < +0.02R → NOT SUPPORTED; CI spanning it → INCONCLUSIVE.

If N=10 and N=3 disagree in sign on Q1 the headline is INCONCLUSIVE regardless.

## Pre-declared secondary cuts (never decisive)

- Trade WITH the channel's slope (short the top of a falling line, long the bottom of a rising
  one) vs AGAINST it (long the bottom of a falling line — half of what the user marked).
- True channel: the concurrent opposite line slopes the same way.
- Fill rate per line, channel vs horizontal ([[level-trend-channels]] found a projected line is
  reached 21-24% less often).

## Power, stated before running

`channel_fade_test.py --counts` (detection only, NO payoff computed): N=10 gives 9,801 LONG /
8,882 SHORT `channel` lines (~220k resting-order rows each); N=3 gives 28,003 / 26,791. More
lines at N=10 than I guessed, so if roughly half fill the pooled book is ~9k trades at N=10 and
~27k at N=3. With per-trade sd ≈ 1.2R and a week-cluster design effect of 3-5, Q1 resolves
≈ ±0.04-0.05R at N=10 and ≈ ±0.03R at N=3. A Q2 contrast sitting at the +0.02R bar will
probably be INCONCLUSIVE at N=10; that is reportable as such and is not a null.

## Predictions, recorded before running

1. Q1 fails at both scales: pooled net within ±0.05R of zero, CI spanning zero. A resting limit
   is adversely selected — it fills when price is moving against it.
2. `channel ≤ horizontal` in point estimate at both scales, as in both previous channel tests.
3. `channel − depth-matched` inside ±0.03R: the rail's price is not special.
4. Fading WITH the channel's slope beats fading AGAINST it, but neither clears zero.
5. `channel` lines fill less often than `horizontal`.

Scored in RESULT. Prediction 3 of [[channel-breakout]] only "held" after I repaired my own
control, so the sanity gate above is there to catch the same failure here.

## RESULT

*(not yet run)*
