# Clean-room replication — design choices (written BEFORE any result was computed)

Inputs used: prereg.md, SPEC_SUPPLEMENT.md, the candle DB (read-only), published definitions from memory.
Nothing under ml-training/ or docs/ was read. Headline numbers in the auto-loaded CLAUDE.md are ignored.

## Data and panels
- `candles`, interval '1d', non-USDT symbols. Data quality checked: no duplicates, no non-positive prices, OHLC consistent.
- Long panel rule (supplement): non-ETF symbols whose first bar is on/before 2009-05-26. **This rule yields 62, not 63.**
  The nearest candidate is AVGO (first bar 2009-08-06). I follow the written rule (62 symbols) and put AVGO in the wide
  panel (which then has 69, not 68). Discrepancy reported, not resolved by guessing.
- Wide panel: remaining non-ETF symbols starting on/before 2019-01-02; signals (events and pool bars) only from 2019-01-02;
  earlier bars are used only as indicator warm-up / pattern look-back.
- Development: all data is physically cut at 2025-12-28 for the main run. Forward windows that would need later bars are
  dropped (trade and direction), and the A1 ultimate-move scan is truncated at the cut. Holdout loaded only if a cell is
  SUPPORTED-and-replicated.
- Warm-up: a bar is valid as signal if index ≥ 30 and ATR > 0.

## Indicators
- ATR: Wilder 14 (seed = mean of first 14 TR, TR_0 = H−L), ATR_t uses bar t.
- r1 = (C_t − C_{t−1})/ATR_t, r6 = (C_t − C_{t−6})/ATR_t; bins on side·r1 / side·r6 with the supplement's edges
  (np.digitize, right-open bins).
- EMA20: standard alpha = 2/21, seeded with SMA of first 20 closes.

## Simulator (one for every arm)
- Signal at close of day t; entry E = open_{t+1}; risk unit = 2·ATR_t.
- LONG: stop = E − 2·ATR_t, target = E + 6·ATR_t (SHORT mirrored). Sessions t+1 … t+N (N=20 patterns/Grimes, 5 candles).
- In each session j: stop is touched if low_j ≤ stop (LONG); fill = min(open_j, stop) (gap through → open).
  Target touched if high_j ≥ target; fill = target (gap through target fills AT target, as specified).
  If both touched in the same session → stop. First touched session ends the trade. Else exit at close_{t+N}.
- R = side·(exit − E)/(2·ATR_t) − 0.0005·E/(2·ATR_t)  (0.05% round trip charged on entry notional).
- Vectorised implementation is asserted equal (|Δ| < 1e-9) to a slow bar-by-bar loop on ≥ 5,000 random rows per hold
  before any result prints.

## Pool, controls, direction
- Take-all pool: every valid bar, both sides, holds 5 and 20. Cell = symbol × half-year × r1-bin × r6-bin, ≥ 5 pool bars;
  events without a valid cell are dropped from the cell entirely (both direction and R) so one n describes the row.
- exR = event R − cell mean R.
- Direction: fwd_H = C_{t+H}/C_t − 1 from the signal close; correct = sign(fwd_H) == side (0 = incorrect).
  Base = symbol × half-year share of pool bars with sign(fwd_H) == side; reported event-weighted.
- **Verdict as written:** SUPPORTED if P(correct) CI-lo > 0.55 AND exR CI-lo > 0; NOT SUPPORTED if P CI-hi < 0.55 AND
  exR CI-hi < 0.02; else INCONCLUSIVE. Judged only with ≥ 50 events in ≥ 30 distinct weeks, else "n/j" (not judged).
  The rule compares P(correct) with an absolute 0.55, not with the base; I apply it literally and report P − base beside it.
- CIs: 95% percentile, week-cluster bootstrap (calendar ISO week of the signal date; all stocks in a week = one cluster),
  2,000 resamples. p (one-sided, H0: mean exR ≤ 0) = share of resamples with mean ≤ 0, median over 20 seeds × 1,000
  resamples. Holm across each arm's judged cells. Holm is reported; it is not part of the written verdict rule, so a
  SUPPORTED cell failing Holm (adj p ≥ 0.05) is flagged, not overturned.
- WRC per arm: judged cells; statistic = max cell mean exR; weeks (union of all calendar weeks with any event in the arm)
  resampled jointly, 2,000 resamples, each cell recentred by its full-sample mean; p = share of resample maxima ≥ observed max.
- Sub-periods: signal date ≤ 2019-12-31 and ≥ 2020-01-01. Wide panel reported beside every cell whose long-panel exR point
  estimate is positive, and used as the replication check for SUPPORTED cells (same sign of exR required).

## Arm A — chart patterns
### LMW detector (Lo, Mamaysky & Wang 2000)
- Rolling window of 38 sessions (l = 35 + d = 3), closing prices, ending at day t (only data ≤ t is used).
- Nadaraya–Watson Gaussian kernel smoother on the time index. Bandwidth: LMW use 0.3 × the cross-validated bandwidth.
  I compute leave-one-out CV bandwidth (grid 1.0–10.0 step 0.5) on 3,000 random long-panel windows, take the median h*,
  and use a FIXED h = 0.3·h* for every window (rounded to 0.1, floor 1.0). This uses only prices, no outcomes.
- Extrema: sign changes of the smoothed first difference; each mapped to the actual max (min) close within ±1 session.
  Consecutive same-type extrema after mapping are merged (keep the more extreme). The last extremum must be at least 3
  sessions before t (the d lag).
- Five-extremum patterns use the LAST five extrema of the window (E1…E5, E5 most recent):
  HS: E1 max, E3 > E1, E3 > E5, E1,E5 within 1.5% of their mean, E2,E4 within 1.5% of their mean.  IHS mirror.
  BTOP: E1 max, E1 < E3 < E5, E2 > E4.  BBOT: E1 min, E1 > E3 > E5, E2 < E4.
  TTOP: E1 max, E1 > E3 > E5, E2 < E4.  TBOT: E1 min, E1 < E3 < E5, E2 > E4.
  RTOP: E1 max, tops within 0.75% of their mean, bottoms within 0.75% of theirs, lowest top > highest bottom. RBOT mirror.
- Doubles use all extrema in the window: E1 = first extremum (max for DTOP); Ea = highest later max; E1, Ea within 1.5%
  of their mean; t_a − t_1 > 22 sessions; Ea ≥ 3 sessions before t. DBOT mirror.
- Breakout (signal) — the first close beyond the level in the 20 sessions after the last extremum (E5 or Ea); if that
  first close happens before the detection day t the pattern is discarded (already broken before it was recognisable):
  HS → SHORT, close < neckline (line through E2,E4 extrapolated). IHS → LONG, close > line through E2,E4.
  BTOP → SHORT, close < E4.  BBOT → LONG, close > E4.  (Named side; broadening patterns are taken on their named side only.)
  Triangles and rectangles have no named side: both breakouts are separate cells. TTOP/TBOT: upper line through the last
  two peaks, lower through the last two troughs; RTOP/RBOT: upper = max top, lower = min bottom. Break up → LONG, down → SHORT.
  DTOP → SHORT, close < lowest close between E1 and Ea.  DBOT → LONG, close > highest close between them.
- Cells (15): HS_S, IHS_L, BTOP_S, BBOT_L, TTOP_L, TTOP_S, TBOT_L, TBOT_S, RTOP_L, RTOP_S, RBOT_L, RBOT_S, DTOP_S, DBOT_L, FLAG_L.
### High-and-tight flag (Bulkowski), LONG only
- Pole: a close P at day b with P / min(close over [b−42, b]) ≥ 1.90 (≥ 90% rise in ≤ 2 months = 42 sessions).
- Flag: sessions b+1 … t−1, length 3–20; P is the highest close of [b, t−1]; min low of the flag ≥ 0.80·P (≤ 20% retrace).
- Breakout: close_t > max high over [b, t−1], and close_{t−1} not above it. One event per pole high (b).
- Universal dedupe: one event per (symbol, cell, signal date).
### A1 (descriptive)
- Ultimate move from the signal close, closing basis: LONG tracks running max M of closes from C_t; stops at the first
  close ≤ 0.8·M or after 250 sessions (or the dev cut); move = M/C_t − 1. SHORT mirror (running min, stop at close ≥ 1.2·m,
  move = 1 − m/C_t). Failure = move < 5%.
- Control (i): every pool bar's ultimate move; the event's control value = mean of its symbol × half-year × r1 × r6 cell
  (≥ 5 bars), side-signed. Control (ii): pattern-free breakouts = close > max of previous 20 closes (LONG) / < min (SHORT),
  with no arm-A event signalled in [t−10, t] for that symbol (backward-looking only, so the control does not select on the
  future); event's control = mean breakout move in its symbol × half-year (≥ 3 breakouts).
- Ratios = mean(event move) / mean(control value) over events having a control, and the same for failure rates.

## Arm B — Grimes, Anti, streaks (hold 20, judged at 20; direction at 5/10/20 reported)
- Grimes LONG: impulse extreme i: C_i is the highest close of [i−19, i] and C_i − C_{i−10} ≥ 3·ATR_i.
  Pullback bar j = bar with lowest low in (i, k−1], 2 ≤ j − i ≤ 10, no high above high_i in (i, k−1]; low_j within 1 ATR_j
  of EMA20_j (|low_j − EMA20_j| ≤ ATR_j); "less than a third of the momentum": (C_i − C_j)/(j − i) < (1/3)·(C_i − C_{i−10})/10.
  Trigger k: first close > high_j, k − j ≤ 5 (scan k = j+1…). One event per impulse extreme i (first valid trigger).
  If a new lower low appears before a trigger, j moves to it (re-checked). SHORT mirror.
- The Anti (Raschke): %K = 7-session raw stochastic of closes vs high/low, %D = 10-session SMA of %K. LONG at t when
  D_t > D_{t−3} (slow line rising), K_{t−1} < K_{t−2} < K_{t−3} (fast line pulled back ≥ 2 sessions), K_{t−1} < D_{t−1}
  (pulled to/below the slow line) and K_t > K_{t−1} (hook). SHORT mirror.
- Strong-body streaks: strong bar = |C−O| ≥ 0.6·(H−L) and |C−O| ≥ 0.5·ATR, colour = sign(C−O). Event at the bar where a
  run of same-colour strong bars first reaches N = 3, 4, 5. Side = continuation (colour). Cells: STREAK3/4/5 × L/S.
- Cells (10): GRIMES_L/S, ANTI_L/S, STREAK3_L/S, STREAK4_L/S, STREAK5_L/S.

## Arm C — candlesticks (hold 5, judged at 5; 1 and 10 reported)
TA-Lib-style references: avgBody10 / avgRange10 = mean over the 10 bars BEFORE the pattern's first bar; long body >
avgBody10; short body < avgBody10; doji: body ≤ 0.1·avgRange10; very short shadow < 0.1·avgRange10; "equal" price: within
0.05·avgRange10. us = upper shadow, ls = lower shadow, body = |C−O|.
22 gapless patterns (side):
1 HAMMER (L): short body, ls ≥ 2·body, us very short. 2 HANGMAN (S): same shape.
3 INVHAMMER (L): short body, us ≥ 2·body, ls very short. 4 SHOOTSTAR (S): same shape.
5 ENGULF_BULL (L): bar1 black, bar2 white, O2 ≤ C1, C2 ≥ O1, body2 > body1. 6 ENGULF_BEAR (S) mirror.
7 HARAMI_BULL (L): bar1 long black, bar2 short white body strictly inside bar1 body. 8 HARAMI_BEAR (S) mirror.
9 PIERCING (L): bar1 long black, bar2 long white, O2 < L1, C2 > midpoint of body1, C2 < O1.
10 DARKCLOUD (S): bar1 long white, bar2 long black, O2 > H1, C2 < midpoint, C2 > O1.
11 MORNSTAR (L): bar1 long black, bar2 short body, bar3 white with C3 > midpoint of body1 (no gap required).
12 EVESTAR (S) mirror.
13 3SOLDIERS (L): three white long bodies, closes rising, O_k within previous body, upper shadows very short. 14 3CROWS (S) mirror.
15 DRAGONFLY (L): doji, us very short, ls ≥ 0.6·range. 16 GRAVESTONE (S): doji, ls very short, us ≥ 0.6·range.
17 MARUBOZU_W (L, continuation): long white body, both shadows very short. 18 MARUBOZU_B (S, continuation).
19 TWEEZER_BOT (L): bar1 black, bar2 white, lows equal. 20 TWEEZER_TOP (S): bar1 white, bar2 black, highs equal.
21 RISING3 (L, continuation): bar1 long white; bars 2–4 short bodies with highs ≤ H1 and lows ≥ L1; bar5 long white, C5 > C1.
22 FALLING3 (S, continuation) mirror.
Gap patterns (gap up = today's low > yesterday's high):
23 MORNSTAR_GAP (L): MORNSTAR + max(O2,C2) < min(O1,C1). 24 EVESTAR_GAP (S): mirror (min(O2,C2) > max(O1,C1)).
25 ABANDBABY_BULL (L): bar1 long black, bar2 doji with H2 < L1, bar3 white with L3 > H2 and C3 > C1 + 0.3·body1.
26 ABANDBABY_BEAR (S) mirror.
27 RISING_WINDOW (L, continuation): L_t > H_{t−1}. 28 FALLING_WINDOW (S, continuation): H_t < L_{t−1}.
29 UPTASUKI (L, continuation): bar1 white, bar2 white with L2 > H1, bar3 black with O3 inside body2 and H1 < C3 < O2.
30 DOWNTASUKI (S) mirror.
- Context: leg = (C_{f−1} − C_{f−11}) / ATR_{f−1}, f = the pattern's first bar. Reversal pattern in context: leg ≤ −2 for a
  LONG, ≥ +2 for a SHORT (a leg against the pattern's side). Continuation (marubozu, three methods, windows, tasuki): leg
  ≥ +2 for LONG, ≤ −2 for SHORT (with).
- Cells: 30 patterns × {raw, ctx} = 60.

## Bandwidth outcome (computed before any pattern result; no outcome data used)
- LOO-CV on 3,000 random windows chose the grid floor h* = 1.0 in ≥ 75% of windows (daily closes are close to a random walk,
  so CV prefers interpolation). By the pre-stated rule h = max(1.0, 0.3·h*) = **1.0**. The bandwidth is therefore set by
  the floor of my rule, not by CV; this is recorded as a limitation (LMW's own CV values are not reproducible here).
- Simulator assertion: vectorised == bar-by-bar on 11,955 random rows (both holds, both sides), max |Δ| = 0
  (out/simcheck.txt); ultimate-move function == loop on 3,000 rows.
- Implementation fixes made during smoke tests on AAPL, before any outcome was computed: Grimes SHORT "new extreme"
  check had a sign error (fixed); harami tested bar1 for "short body" instead of bar2 (fixed). Harami bar-2 "short" uses
  bar 2's own 10-bar reference (TA-Lib convention).
