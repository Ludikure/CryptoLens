# Pre-declared: does FADING the channel rails make money? (long the bottom rail, short the top)

**Status: RESULT IN — REJECTED (2026-09-18). Pre-declaration committed at `540ea37` before any
number in the RESULT section was computed. No amendments.**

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

## RESULT (2026-09-18) — REJECTED. Fading the rails LOSES money, in every half-year, at both scales.

`python3 channel_fade_test.py`, exactly as pre-declared (one harness fix before any control
number existed: pandas keys a one-column list-groupby by tuple, so the unconditional control
pool was empty and the first run crashed after printing the arms table. Nothing pre-declared
changed). 24 symbols, 2020-01 → 2026-06. CIs are the wider cluster bootstrap (calendar week).

### Q1 — does fading the rails make money? FAIL, and not narrowly (G1, net R per filled trade)

| scale | book | trades | gross R | net R | 95% CI | periods > 0 |
|---|---|---:|---:|---:|---|---:|
| **N=10** | **POOLED `channel`** | 8,560 | **−0.0875** | **−0.1259** | [−0.163, −0.090] | **0/13** |
| N=10 | LONG the bottom rail | 4,480 | −0.0939 | −0.1321 | [−0.211, −0.054] | 3/13 |
| N=10 | SHORT the top rail | 4,080 | −0.0806 | −0.1192 | [−0.194, −0.045] | 2/13 |
| N=10 | POOLED `horizontal` | 8,823 | −0.0642 | −0.1038 | [−0.156, −0.051] | 1/13 |
| N=3 | POOLED `channel` | 24,494 | −0.0490 | −0.0864 | [−0.110, −0.064] | **0/13** |
| N=3 | POOLED `horizontal` | 26,175 | −0.0414 | −0.0796 | [−0.109, −0.052] | 0/13 |

**It loses BEFORE fees.** This is not [[channel-breakout]]'s "about zero": the CI excludes zero
at both scales and the book is negative in all 13 half-years. G2, G3 and the 0.1 ATR
penetration fill are all worse or equal (−0.177, −0.126, −0.185 at N=10). Both scales agree in
sign, so the headline stands.

### Q2 — is the rail special? Yes — in the WRONG direction

| contrast (G1, pooled) | N=10 | N=3 |
|---|---|---|
| `channel − depth-matched` | **−0.0823** [−0.125, −0.041] | **−0.0531** [−0.080, −0.025] |
| `horizontal − depth-matched` | −0.0510 [−0.106, +0.006] | −0.0371 [−0.067, −0.007] |
| `channel − randslope` | −0.0729 [−0.112, −0.037], 1/13 | −0.0372 [−0.060, −0.013], 2/13 |
| `channel − horizontal` | −0.0222 [−0.071, +0.025] → INCONCLUSIVE | −0.0068 [−0.035, +0.023] → INCONCLUSIVE |

Sanity gate PASSED: matched-control mean −0.044 vs an unconditional same-depth limit −0.024
(N=10), −0.023 vs −0.029 (N=3). Any filled resting limit loses a little — it fills because
price is moving against it — and **a limit sitting ON a rail loses 0.05-0.08R MORE than one the
same distance away in the same momentum state.** The ordering is monotone in how "real" the
level is: random slope −0.053 → matched random price −0.044 → horizontal pivot −0.104 →
fitted rail −0.126. When price comes back to a level everyone can see, it tends to go through
it. Same sign as [[level-monthly-extremes]] (crypto monthly lows hold significantly worse than
matched lows) and the momentum thesis behind `BB_EXTREME`.

### Secondary cuts (G1, pooled `channel`)

| cut | N=10 | N=3 |
|---|---|---|
| fade WITH the line's slope | −0.115 (0/13) | −0.072 (0/13) |
| fade AGAINST the line's slope | −0.155 (1/13) | −0.126 (3/13) |
| falling channel, **LONG the bottom rail — the bottoms the user marked** | **−0.177** (n 648) | **−0.147** (n 1,930) |
| falling channel, SHORT the top rail — the tops the user marked | −0.089 [−0.203, +0.026] | −0.047 [−0.127, +0.039] |

Buying the bottom rail of a falling channel is the worst cell in the test. Shorting its top
rail is the least bad and still not positive. Fill rate per line: channel 50% vs horizontal
47% (N=10) — the projected line was NOT reached less often under this definition.

### Predictions scored

1. Q1 fails, pooled net within ±0.05R of zero — **half held.** It fails, but I had the
   magnitude wrong by 2-3×: −0.126 / −0.086, CI excluding zero. I predicted "no edge"; the
   data says "negative edge".
2. `channel ≤ horizontal` on G1 at both scales — **held** (−0.022, −0.007; inconclusive as a
   contrast, as the power note expected).
3. `channel − depth-matched` inside ±0.03R, the rail's price is not special — **FAILED.** It is
   special, negatively, at both scales with CIs excluding zero.
4. WITH-slope beats AGAINST-slope, neither clears zero — **held.**
5. `channel` fills less often than `horizontal` — **failed** (50% vs 47%).

### What this does and does not say

Two companion tests now bracket the chart pattern: trading the BREAK of the line nets about
zero ([[channel-breakout]]) and trading the BOUNCE off it loses ~0.09-0.13R per trade. The line
is not neutral — price returning to a visible rail is mildly more likely to go through than a
matched price is — but the breakout test shows that effect is too small to pay fees once you
wait for a confirming close. **Untested lead, not a finding:** a stop-ENTRY at the rail in the
break direction is not the mirror of this book (G1's 2/6 geometry is asymmetric, and both
sides pay fees), so nothing here prices it; it would need its own pre-declaration.

Scope: crypto only, surviving large caps, mechanical lines from the last two pivots — not a
discretionary trader's choice of which lines matter. **No production change.** The app builds
horizontal swing levels and proposes pullback entries near them; this result is one more
reason the prompt must not describe a level retest as a reason to enter.
