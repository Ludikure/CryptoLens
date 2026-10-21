# Planted-signal test: would the stock-replication method find an edge if one existed?

**Status: RUN 2026-10-20.** Pre-declared above the Results section before any verdict was computed; one labelled
post-hoc diagnostic (D1). **The machinery is honest (false-positive rate 0–3.5% per cell, bootstrap coverage nominal) but
one-sided: it finds a +0.19R LONG edge at n = 800 and a +0.30R one at n = 300, and is blind to SHORT edges below ~+0.46R /
+0.61R, and it reports about three quarters (0.74–0.81) of a 20-session edge.** Script `ml-training/planted_signal_test.py`
(new; imports `stock_replication.py` unchanged). Outputs `ml-training/flow_data/planted_signal_*.txt|csv`.

Related: [[stock-replication]] (the method under test), [[edge-methodology]], [[candlestick-battery]], [[canon-remainder]].

## Why

The book will say "on stocks, pattern X is INCONCLUSIVE / NOT SUPPORTED". That sentence only means something if the method
would have said SUPPORTED to a real edge of a stated size, and would rarely say it to nothing. Neither has been measured.
This test measures both, end to end, on the same data, simulator, control pool, bootstrap and verdict rule.

## What is held fixed

Everything in `stock_replication.py` that produces a verdict, imported, not re-implemented: `load` (long panel, 63 stocks,
2009-05 -> development end 2025-12-28), `wilder_atr`, `sim` (next-open entry, 2 ATR stop, 6 ATR target, gap fills, stop
precedence, 0.05% cost), the momentum-matched control and symbol x half-year base (`attach`), `judge` (week-cluster bootstrap,
seed-median p, Holm, the verdict rule: SUPPORTED = P(correct) CI lower bound > 0.55 AND excess-R CI lower bound > 0;
NOT SUPPORTED = P upper < 0.55 AND excess-R upper < +0.02; judged only with >= 50 events in >= 30 weeks) and `wrc`.
The pool of bars is built by copying the pool block of `per_symbol` (the arm detectors are not needed); the script asserts
that copy equals `per_symbol`'s pool on every column used, on every symbol, before anything else runs.
Long panel only (the primary panel); the wide-panel replication gate is not applied, so every false-positive rate here is
an upper bound for the full rule.

## 1. Placebo: how often does nothing pass?

Events are random pool bars. A cell is a draw of **n events in w distinct weeks** — the spread real cells have:
**n = 100 in 80 weeks, n = 300 in 200 weeks, n = 800 in 400 weeks** (real cells: triangle bottom SHORT 147 / 111,
triangle top SHORT 443 / 247, broadening bottom 773 / 368, double bottom 860 / 411). Weeks drawn at random from the
development weeks, events allocated to them (each week >= 1), each event a random pool bar in that week. No two events
of the same symbol within H + 5 sessions (the planted arm needs this so drifts do not compound; the placebo uses the same
draw so the two are comparable at size 0). Four settings: H = 20 (patterns, Grimes) and H = 5 (candlesticks), LONG and SHORT.
**200 replications per (n, H, side).** Reported: rate of SUPPORTED, NOT SUPPORTED; the rate at which the excess-R CI excludes
zero on each side (nominal 2.5% each) and the direction CI excludes the cell's own base (nominal 5%) — a direct check of the
week-cluster bootstrap's coverage.

**Placebo families.** 200 families of 88 cells, each cell matched to one real cell's (side, H, n, weeks) from
`flow_data/stock_replication_cells.csv` (14 A + 10 B + 64 C cells), no spacing rule (real cells overlap), run through
`judge` (Holm across the 88) and `wrc` (B = 2000). Also the 14-cell arm-A family on its own, because that is the family the
broadening bottom came from. Reported: P(>= 1 SUPPORTED), WRC p <= 0.05 rate, and P(a cell at least as strong as the real
broadening bottom). "As strong" is declared three ways: (a) SUPPORTED with excess R >= +0.142 and P >= 0.609;
(b) SUPPORTED with excess R >= +0.142 and direction vs base >= +8.4pp; (c) Holm-adjusted p <= 0.0056 (its Holm p in arm A).

## 2. Planted edge, at the price level

For each event bar i (signal close) of side s and hold H, the real price path after the signal is bent: every OHLC of bar
i + k is multiplied by f_k, with f_1 = 1 (the entry open is untouched), f_k = exp(s g (k - 1)) for 2 <= k <= H, and
f_k = exp(s g (H - 1)) for k > H (later bars shifted so the series stays continuous). g = d ATR_i / (c_i (H - 1)): the drift
totals **d ATR by the exit close**, realised as small overnight gaps (0.01–0.05 ATR a night at the sizes used). Candle shapes,
intraday ranges and the noise are the real ones. The bent series then goes through everything: ATR, r1 / r6, the simulator,
the forward return used for direction, the pool and therefore the control cells.

**Control contamination.** The pool is rebuilt on the bent series. The event bar and the neighbours whose forward windows
overlap the drift are in the control pool exactly as the bars of a real pattern with a real edge would be — so the
contamination is the same as a real pattern's by construction, not more. To size it, the excess R is also computed against
the cells of the ORIGINAL series ("clean control"); the gap between the two is the dilution.

**Planted size, in R.** The true planted edge of a replication is the paired mean of sim(bent) - sim(original) over its events
(same bars, same side) — what the edge is worth to the trade itself, stops and target included. Before any verdict, a
calibration pilot (paired deltas only, 4,000 random events per H / side, no control, no verdict) maps d to that delta, and d
is set for target edges **0, +0.05, +0.10, +0.20, +0.30, +0.50, +0.75R**. (+0.50 and +0.75 are added to the requested sweep in
case 80% is not reached by +0.30.) The realised true delta is reported per setting.

Settings: H = 20, LONG and SHORT, n = 100 / 300 / 800, 7 sizes, **200 replications each**; H = 5, LONG and SHORT, the same,
**100 replications each** (compute). Reported per setting: SUPPORTED rate (detection), each leg's pass rate separately
(direction lower bound > 0.55; excess-R lower bound > 0), measured excess R (rebuilt and clean control) vs true delta, and the
direction lift P(correct) - base the edge produces.

## 3. Sanity, required before reporting

- At d = 0 the bent series is the original; the planted arm's rates must equal the placebo's within Monte Carlo error.
- Measured excess R must track the true delta (mean over replications) to within the dilution measured by the clean control;
  any larger gap is investigated before a number is reported.

## Predictions, recorded before running

1. **The absolute 0.55 direction bar is asymmetric.** The LONG base at 20 sessions on these surviving stocks is ~0.59 (real
   cells), above the bar, so the direction leg is close to free for LONG; the SHORT base is ~0.44, so a SHORT needs ~+11pp of
   direction to pass at all. At 5 sessions LONG base ~0.53, SHORT ~0.45.
2. **Placebo SUPPORTED:** H = 20 LONG 1–3% at n = 300 / 800 (essentially the excess-R leg's 2.5% times a direction pass rate
   that grows with n); SHORT ~0% at every n; H = 5 LONG <= 1.5%, SHORT ~0%.
3. **Coverage:** the excess-R CI excludes zero 5–10% of the time on H = 20 (above nominal, because 20-session holds overlap
   adjacent weeks that the bootstrap treats as independent), ~5% on H = 5.
4. **Placebo NOT SUPPORTED:** LONG ~0% (direction upper bound rarely < 0.55); SHORT 2–8%. The method almost never rejects a
   true-zero LONG edge either.
5. **Detection, H = 20 LONG (>= 80% SUPPORTED):** ~+0.30R at n = 300, ~+0.20R at n = 800, not reached by +0.50R at n = 100.
6. **Detection, H = 20 SHORT:** below 50% at every size <= +0.30R and every n — the direction leg binds.
7. **Bias:** measured excess R = 0.85–0.97 x the true delta, the shortfall growing with n (contamination).
8. **Families:** P(>= 1 SUPPORTED among 88 placebo cells) 20–50%, mostly from large LONG candlestick cells; P(a cell as strong
   as the broadening bottom, definition (b)) <= 10% in the 88-cell family, <= 5% in the 14-cell family; WRC rejects at 5% in
   ~5% of families.

## Results (2026-10-20)

Run: `python3 planted_signal_test.py all --reps 200` then `report` and `diag`; full tables in
`flow_data/planted_signal_report.txt`. Parity asserted first: the copied pool equals `SR.per_symbol`'s on all 63 symbols x
10 columns; event oppR equals the pool column; a d = 0 bend is the identity. Monte Carlo error on a rate from 200 replications
is about ±1.5pp near 2% and ±3pp near 80% (100 replications for H = 5 planted: ±4pp).

### 1. Placebo: nothing almost never passes

| hold, side | base | SUPPORTED n=100 / 300 / 800 | NOT SUPPORTED n=100 / 300 / 800 | excess-R CI excludes 0 (nominal 5%) |
|---|---|---|---|---|
| 20 sessions LONG | 0.576 | 2.0% / 1.0% / 3.5% | 0% / 0% / 0% | 7.5% / 4.5% / 5.0% |
| 20 sessions SHORT | 0.422 | 0% / 0% / 0% | 4.0% / 4.5% / 8.0% | 6.5% / 3.0% / 4.5% |
| 5 sessions LONG | 0.545 | 2.0% / 0% / 0% | 1.0% / 0% / 1.5% | 6.0% / 4.0% / 5.0% |
| 5 sessions SHORT | 0.454 | 0% / 0% / 0% | 3.0% / 6.0% / 9.0% | 4.0% / 3.0% / 3.0% |

**The week-cluster bootstrap is calibrated**: the spread of the placebo excess R across replications equals the CI's implied
standard error to within 5% in every setting (e.g. 20-session LONG n = 800: sd 0.051, CI half-width / 1.96 = 0.051), and each tail
holds about 2.5%. In the 88-cell families, where events overlap as real ones do, the tails are 1.3–2.3% each. **A true-zero cell is
INCONCLUSIVE 91–100% of the time; a LONG 20-session cell is essentially never NOT SUPPORTED**, because the direction upper bound
almost never falls under 0.55 when the base is 0.58.

### 2. Planted edge: detection probability (SUPPORTED rate)

Drift d ATR by the exit close; true edge = paired sim(bent) - sim(original). Calibration: 20 sessions, +0.30R needs d = 0.80 ATR
LONG / 0.89 SHORT; 5 sessions 0.62 / 0.63 ATR.

| true edge (R) | 20s LONG n=100 | 300 | 800 | 20s SHORT n=100 | 300 | 800 | 5s LONG n=100 | 300 | 800 | 5s SHORT n=100 | 300 | 800 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 0 | 1% | 1% | 3% | 0% | 0% | 0% | 0% | 3% | 3% | 0% | 0% | 0% |
| +0.05 | 2% | 5% | 12% | 0% | 0% | 0% | 4% | 12% | 26% | 0% | 0% | 0% |
| +0.10 | 5% | 11% | 34% | 0% | 0% | 0% | 7% | 38% | 80% | 0% | 0% | 0% |
| +0.20 | 17% | 46% | 83% | 1% | 0% | 0% | 44% | 92% | 100% | 3% | 11% | 20% |
| +0.30 | 33% | 83% | 100% | 3% | 1% | 0% | 84% | 100% | 100% | 32% | 70% | 97% |
| +0.50 | 75% | 100% | 100% | 21% | 62% | 94% | 100% | 100% | 100% | 93% | 100% | 100% |
| +0.75 | 96% | 100% | 100% | 89% | 100% | 100% | 100% | 100% | 100% | 100% | 100% | 100% |

**Smallest edge detected >= 80%** (interpolated): 20-session LONG **0.57R / 0.30R / 0.19R** at n = 100 / 300 / 800; 20-session
SHORT **0.71 / 0.61 / 0.46R**; 5-session LONG 0.29 / 0.18 / 0.10R; 5-session SHORT 0.45 / 0.37 / 0.28R.
Which leg binds: on LONG it is the excess-R leg (the direction leg is free, base above 0.55); on SHORT it is the direction leg —
the excess-R leg alone would reach 80% at 0.27R (n = 300) and 0.18R (n = 800) on 20 sessions, but at +0.30R the SHORT
P(correct) is only 0.54 against a 0.42 base, a +10pp lift that still sits under the absolute 0.55 bar.

Direction lift a planted edge produces (P(correct) - base): 20-session +0.30R ≈ +8pp LONG / +10pp SHORT; +0.50R ≈ +12 / +16pp.

### 3. Bias of the measured edge

| | measured / true, 20 sessions | 5 sessions | clean control (original cells) / true |
|---|---|---|---|
| LONG | 0.74–0.79 | 0.89–0.92 | 0.97–1.05 |
| SHORT | 0.76–0.81 | 0.84–0.89 | 0.95–1.05 |

(ratios over the 12 settings per row with sizes >= +0.20R, where the ratio is not dominated by noise; flat in n; the clean
column's ±5% is the placebo noise of the events' own excess R.) **Sanity passed:** against the original
series' cells the measured excess equals the planted edge (the identity exR_clean = exR_placebo + delta), and at size 0 the planted
arm reproduces the placebo rates within Monte Carlo error. **The method under-reports a real edge by ~22% on 20-session holds and
~11% on 5-session holds.**

**D1 (post-hoc diagnostic, labelled; changes no number above).** Where the dilution comes from (20-session LONG, +0.30R,
100 replications each at n = 300 / 800): true +0.306 / +0.304; measured +0.232 / +0.234; dropping from the control pool the event
bar itself +0.252 / +0.253; dropping the H bars after it +0.256 / +0.258; the H bars before it +0.232 / +0.236; **all bars within
±H of an event +0.298 / +0.307**. The shortfall is local: the bars in the event's own ±20-session neighbourhood share most of its
forward window, fall into similar momentum cells, and carry part of the edge into the control. Not a pool-wide contamination
(that is why it does not grow with n). A real pattern with an edge that begins at its signal is diluted the same way.

### 4. Families: how often does nothing produce a broadening bottom?

200 placebo families of 88 cells, each matched to a real cell's side, hold, n and weeks, events allowed to overlap.

| | 88-cell family | 14-cell arm-A family |
|---|---|---|
| >= 1 SUPPORTED cell | **26.5%** (>= 2: 4.0%) | 12.0% |
| (a) SUPPORTED, excess R >= +0.142, P >= 0.609 | 13.0% | 6.0% |
| (b) SUPPORTED, excess R >= +0.142, vs base >= +8.4pp | **8.5%** | **2.0%** |
| (c) Holm-adjusted direction p <= 0.0056 | 1.5% | 1.0% |
| WRC p <= 0.05 (should be 5%) | 2.5% (A 4.0%, B 3.0%, C 5.5%) | — |

Per placebo cell: SUPPORTED 1.3% on 20-session LONG cells, 0.45% on 5-session LONG cells, 0% on SHORT cells. The real arm-C
WRC p (0.040) is at the 3rd percentile of the placebo families' (it is the one-week reversal of [[stock-replication]] D1, which
the placebo, built on random bars, does not contain); the real arm-A WRC p (0.41) is at the 38th.

**For the broadening bottom:** a world with no edge anywhere produces, among 14 arm-A-shaped cells, a SUPPORTED cell as good on
all three of its numbers 2–6% of the time, and among all 88 cells 8.5–13%. It is unusual but not rare at the battery's scale; and
by the bias in section 3, if its edge is real and starts at the signal, its true size is about +0.142 / 0.77 ≈ **+0.18R**, an edge
this method detects at n ≈ 800 about 80% of the time.

### Predictions

1 held (LONG base 0.576 / SHORT 0.422 at 20 sessions; 0.545 / 0.454 at 5). 2 held (20-session LONG 1.0–3.5%, SHORT 0%; 5-session
LONG 2% at n = 100, slightly over the <= 1.5% predicted, 0% above). **3 failed**: coverage is nominal on 20-session holds as well —
the overlap of adjacent weeks does not inflate the false-positive rate. 4 held. 5 held (0.30R / 0.19R / 0.57R). 6 held (SHORT <=
3% at every size <= +0.30R). **7 failed**: the measured edge is 0.74–0.81 of the truth on 20-session holds, not 0.85–0.97, and it
does not grow with n — the dilution is local, not pool-wide. 8 held (26.5%; 8.5% and 2.0%; WRC 2.5–5.5%), except that the
SUPPORTED cells came about equally from the 12 twenty-session LONG cells and the 32 five-session LONG cells, not mostly from the
latter.

### Defects in the original pipeline (reported, not fixed in `stock_replication.py`)

1. **The control pool is not purged around events**, so a real edge starting at the signal is reported at ~78% (20 sessions) /
   ~89% (5 sessions) of its size. Conservative — it cannot create a false positive — but every "excess R" in [[stock-replication]],
   and in the crypto batteries that share the matched-cell construction, is shrunk toward zero by about this much. Purging the
   ±H neighbourhood of each event restores it (D1). (Note the standing rule against exclusion windows that extend BEFORE an event:
   that rule is about events whose definition depends on the bars before them; it applies to real patterns, so a fix must be
   tested on them, not assumed from this placebo.)
2. **The absolute 0.55 direction bar is asymmetric on drifting stocks.** The LONG 20-session base is 0.58, above the bar, so the
   direction leg is no constraint and a LONG pattern can be SUPPORTED while its direction is below its own base; the SHORT base is
   0.42, so a SHORT needs its P(correct) CI to clear a bar 13pp above its base and the method cannot see a SHORT edge under ~+0.46R even at 800 events, though the
   excess-R leg alone would see +0.18R. It also makes NOT SUPPORTED nearly unreachable for a LONG 20-session cell (0% of placebos):
   the Grimes LONG template, at -0.195R [-0.261, -0.130], is INCONCLUSIVE for this reason alone.
3. **Holm is computed on the direction p-value only and never enters the verdict**, so a SUPPORTED cell is not corrected for the
   number of cells; the protection is the WRC on the battery. Measured: 26.5% of 88-cell no-edge families contain a SUPPORTED cell.
4. Minor: "week" is `ts // 604800`, epoch weeks starting Thursday 00:00 UTC, not calendar weeks as the note says. Coverage measured
   nominal, so it is harmless here.
5. Minor: P(correct) is measured from the signal close, so it includes the overnight gap to the entry open that the trade cannot
   capture. It moves the direction leg, not the excess-R leg.

**What this test does not cover.** The placebo is random bars, so it measures the statistical machinery, not confounding: a real
pattern selected on a return predictor the control does not match (the 10-session leg in [[stock-replication]] D1) can pass with
no edge of its own at a higher rate than these. The planted edge is a deterministic drift on every event; an edge that lives in
a minority of events, or only in the payoff tail, was not tested. The wide-panel replication gate was not applied, so the
false-positive rates are upper bounds for the full rule.
