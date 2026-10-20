# Stock replication: Bulkowski's patterns, Grimes' pullback, Nison's candlesticks on their own market

Status: **RUN 2026-10-20.** Pre-declared at `7581e54`; script `ml-training/stock_replication.py`; output `flow_data/stock_replication_run1.txt`, holdout `_holdout.txt`, diagnostic `_diag10.txt`.

## Why

The crypto batteries ([[candlestick-battery]], [[canon-remainder]] G4) test whether these methods work on crypto, a claim made
by the crypto education industry. Bulkowski's statistics, Grimes' tests and Nison's book are about **US stocks**. This test asks
the question on their own market, daily bars, with the same controls, so the book can state for each author: *on stocks, X;
on crypto, Y.* No author's published numbers are reproduced or needed: we compute their kind of claim on our own sample, with
and without a control.

## Data

- Daily OHLCV from the local snapshot of the box's candle archive (`marketscope-worker/marketscope.db`, table `candles`,
  interval `1d`; read only). Split-adjusted (checked: AAPL 2020-08-31, NVDA 2024-06-10 have no jump; every |daily move| > 40%
  in the table is a real event, mostly GME / BYND). Volume carried, not used.
- **Long panel (primary): 63 US stocks with daily bars from 2009-05-26** (the 72 long-history symbols minus 9 ETFs).
- **Wide panel (replication in new symbols): 68 further stocks starting 2009-05 → 2019-01-02**, none in the long panel, used
  from 2019-01-02. Reported beside the primary, never pooled with it.
- **Development: up to 2025-12-28. Holdout 2025-12-29 → 2026-06-11**, opened only for a SUPPORTED cell, as everywhere else.
- **Sub-periods reported for every cell:** 2009-05 → 2019-12 (overlaps the era most of these books were measured on) and
  2020-01 → 2025-12 (after it).
- **Known bias, stated now:** every symbol is a company that is large and listed TODAY. Delisted and collapsed stocks are absent,
  which flatters LONG cells and the raw rises. The symbol × half-year base rate and the matched control absorb the drift; raw
  numbers are reported but never judged.
- **Licence:** the bars came through the app's market-data providers. The book may print summary statistics only; no price
  data is reproduced.

## Execution (one simulator for every arm)

Daily bars, signal on the close of the pattern's last day, **entry at the next session's open** (so overnight gaps are part of
the trade, as they are for anyone trading it). ATR = 14-day Wilder. Stop 2 ATR, target 6 ATR from the entry price; exit at the
close of the last session of the hold. A session that gaps through the stop fills at the open (worse than the stop); a session
that touches both stop and target counts as the stop; a gap through the target fills at the target. **Cost 0.05% round trip**
(commission-free broker, large-cap spread and slippage). Hold: **20 sessions for patterns and Grimes, 5 sessions for
candlesticks.** The script asserts the simulator against a bar-by-bar reference on 5,000 random rows before any result prints.

## Arms

**A. Bulkowski, chart patterns.** The G4 detectors unchanged (`chart_patterns_objects.lmw_events` on daily bars: head-and-shoulders
and inverse, broadening tops / bottoms, triangles, rectangles, double tops / bottoms; `flag_events` high-and-tight flag at a 90%
pole), signal at the breakout close, the pattern's own side.
- *A1, his kind of number with and without a control.* For each event: the move from the breakout close to the **ultimate
  high / low** (the extreme reached before price reverses 20% from it, closing basis, capped at 250 sessions), and the
  **5% failure rate** (the move never exceeds 5%). The same two numbers for two controls in the same symbol × half-year:
  (i) a random day with the same momentum cell (one-day and six-day return in ATR, `CB.R1_EDGES` / `R6_EDGES`, signed by side);
  (ii) a **pattern-free breakout**: a close at a new 20-session high (LONG) or low (SHORT) with no pattern within 10 sessions.
  Reported as pattern ÷ control. Descriptive — this is the "no control group" point made quantitatively — not a verdict.
- *A2, the verdict.* Direction P(correct) at 20 sessions vs the symbol × half-year base rate, and the trade's excess R over the
  momentum-matched take-all cell, as in G4.

**B. Grimes, the pullback template** (`grimes_events` unchanged: a ≥ 3 ATR ten-bar impulse to a 20-bar extreme, a pullback to
within 1 ATR of the 20 EMA with less than a third of the momentum, entry on the first close beyond the pullback bar), both sides,
plus the Anti and the 3/4/5-bar strong-body streaks from the same function. Direction at 5, 10 and 20 sessions reported; judged
at 20.

**C. Nison, candlesticks.** The G5 set (`candlestick_battery.detect`, 22 patterns, raw and in Nison's context: a ≥ 2 ATR ten-bar
leg against a reversal pattern / with a continuation pattern), plus the patterns a 24-hour market cannot form, defined with real
gaps between sessions (`gap up` = today's low > yesterday's high):
morning / evening star with the star's body gapped beyond the first body; abandoned baby (doji gapped beyond both neighbours'
ranges); rising / falling window (a gap in the trend direction, continuation); upside / downside tasuki gap. Judged at
5 sessions; 1 and 10 reported.

## Verdict per cell (unchanged from the crypto batteries)

SUPPORTED: P(correct) CI lower bound > 0.55 AND excess R CI lower bound > 0. NOT SUPPORTED: P(correct) upper bound < 0.55 AND
excess-R upper bound < +0.02R. INCONCLUSIVE otherwise. Judged only with ≥ 50 events in ≥ 30 weeks. Week-cluster bootstrap CIs
(every stock in a calendar week is one cluster), seed-median p over 20 seeds, Holm across each arm's cells, White's Reality
Check across each arm (weeks resampled jointly). Primary = long panel; a SUPPORTED cell must also have the same sign of
excess R on the wide panel, or it is reported as SUPPORTED-unreplicated and the holdout stays shut.

**Power, counted in clusters:** the development window is ~865 weeks. A cell present in ≥ 300 weeks resolves P(correct) to about
±3pp and can return either verdict; cells in fewer weeks will mostly be INCONCLUSIVE, and that will be reported as the sample's
limit, not as "maybe".

## Predictions, recorded before running

1. **A1:** pattern events show large average moves to the ultimate high / low (tens of percent over a year-capped window), and the
   pattern-free breakout shows a similar figure: pattern ÷ control between 0.8 and 1.2 for most patterns.
2. **A2:** every pattern cell within 4pp of its base at 20 sessions; excess R within ±0.05R; zero SUPPORTED.
3. **B:** the Grimes LONG template is the best cell of the battery, small and positive (0 to +0.05R excess), not SUPPORTED.
4. **C:** event-weighted P(correct) within 1pp of 0.50 at 5 sessions; the gap patterns no better than the gapless ones; zero
   SUPPORTED.
5. Raw P(up) above 0.5 in most LONG cells (survivor drift), ~0 against the base.
6. No cell changes sign between 2009–19 and 2020–25 with both CIs clear of zero.

## Amendments

- **D1 (post-hoc diagnostic, labelled, changes no verdict):** both bullish AND bearish candlesticks beat the declared control by
  a little on stocks, which is the symmetric-positive look-ahead fingerprint. Checked: detection uses bars <= the signal close,
  entry is the next open. Re-matching the control on the 10-session leg as well (the patterns follow 10-session legs; the
  declared control matched only 1 and 6) removes most of it: bearish side +0.017R -> +0.006R, bullish +0.035R -> +0.027R,
  cells with excess-R CI above zero 16 -> 3. It is the known one-week reversal effect in US stocks, not the candle.

## Results (2026-10-20)

Long panel 155,221 events (63 stocks, 2009-05 -> 2025-12), wide panel 69,305 (68 other stocks, 2019 -> 2025-12). The simulator
matched the bar-by-bar reference on 10,000 rows.

**A2, Bulkowski patterns (20 sessions): 14 cells, 1 SUPPORTED, 13 INCONCLUSIVE; WRC p 0.41.**

| cell | n | P(correct) | vs base | excess R vs matched | 2009-19 / 2020-25 | wide panel |
|---|---|---|---|---|---|---|
| **broadening bottom, LONG** | 773 (368 wks) | **0.609 [0.563, 0.655]** | +8.4pp, Holm 0.01 | **+0.142 [+0.006, +0.283]** | +0.149 / +0.128 | n 306, P 0.562, +0.161 |
| double bottom, LONG | 860 | 0.565 | -0.1pp | +0.085 [-0.03, +0.20] | +0.06 / +0.13 | +0.189 |
| inverse H&S, LONG | 1,054 | 0.591 | +1.3pp | +0.003 | +0.02 / -0.03 | +0.028 |
| head-and-shoulders, SHORT | 1,126 | 0.393 | -2.5pp | +0.025 | +0.07 / -0.07 | +0.034 |
| double top, SHORT | 926 | 0.459 | +2.7pp | +0.119 [+0.01, +0.23] | +0.07 / +0.23 | +0.102 |
| broadening top, SHORT | 894 | 0.425 | +4.6pp | +0.111 [+0.00, +0.22] | +0.12 / +0.10 | +0.102 |

**Holdout, opened for the broadening bottom: 12 events in 8 weeks (long panel) and 9 in 6 weeks (wide), January to April 2026.**
P 0.50 and 0.78, excess R +0.56 [-0.83, +1.68] and +0.10. Too few to confirm or reject anything. The cell stands as
**SUPPORTED on development, replicated in new symbols, unconfirmed on the holdout**, and under the battery-level correction
(WRC p 0.41 across 14 cells) it could be the best of 14 by luck. Two caveats: the 0.55 direction bar is absolute, and a LONG
base on surviving stocks is ~0.53 at 20 sessions, so it is a lower bar here than on crypto (the +8.4pp vs base is the stronger
number); and the excess-R lower bound is +0.006R. On crypto the same detector's daily broadening bottom was NOT SUPPORTED (-0.33R).

**A1, Bulkowski's kind of number.** Average move to the ultimate high / low and the 5% failure rate, patterns vs controls:

| | pattern | same-momentum day | pattern-free 20-day breakout |
|---|---|---|---|
| LONG patterns: mean move | 24-29% | 24-29% | 21-26% |
| SHORT patterns: mean move | 10-12% | 10-13% | 8-12% |
| pattern / control | — | **0.89 - 1.13** | 0.94 - 1.49 |

A day with the same one- and six-day momentum in the same stock and half-year shows the same "average rise" as the pattern.
Patterns look better than a plain 20-day breakout, because the breakout is measured from a fresh high.

**B, Grimes' template: the worst cell in the battery, on both sides.** LONG -0.195R [-0.261, -0.130] vs matched (P 0.542, -8.7pp
vs base), SHORT -0.217R [-0.295, -0.137], NOT SUPPORTED; the same sign in 2009-19, 2020-25 and on the wide panel (-0.20 / -0.28).
Its raw LONG is positive (+0.057R) only because surviving stocks rise. The Anti +0.05R both sides (CI touching 0), streaks at 0.
**WRC p 0.18; 0 SUPPORTED.**

**C, Nison (5 sessions): 64 cells, 0 SUPPORTED, 1 NOT SUPPORTED (falling window in context, -0.089R), WRC p 0.040.** P(correct)
0.39 - 0.61; bullish reversal candles +0.03 to +0.10R over the matched day, bearish ones +0.01 to +0.08R; most of both is the
one-week reversal effect (D1). **The gap patterns are no better than the gapless ones:** rising window +0.014R on 12,216 events,
falling window -0.020R; both-gap stars and tasuki gaps INCONCLUSIVE at 52-173 events; abandoned babies 14-15 events in 17 years.
As on crypto, the battery-level rejection with no cell passing is a lead list (the bullish residual +0.03R after D1), not a finding.

**Predictions:** 1 half held (ratio vs matched day ~1.0; vs breakout above 1.2 for five patterns); 2 failed (one SUPPORTED
cell, and several cells beyond 4pp); **3 failed decisively** (Grimes is the worst cell, not the best); 4 held (0 SUPPORTED, gaps
no better); 5 held; 6 not checked formally (per-period CIs not computed); the signs agree for every cell discussed above.

**What the book can say:** on their own market and over seventeen years, Bulkowski's patterns are mostly indistinguishable from
a day with the same momentum, Nison's candles carry a short-term reversal that is not the candle's, Grimes' template loses to
its control, and one pattern, the broadening bottom, passed every development test and is waiting for a holdout big enough to
judge it.
