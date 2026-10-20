# Stock replication: Bulkowski's patterns, Grimes' pullback, Nison's candlesticks on their own market

Status: **PRE-DECLARED 2026-10-20, not yet run.** Script to be written after this commit: `ml-training/stock_replication.py`.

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

(none)

## Results

(not run)
