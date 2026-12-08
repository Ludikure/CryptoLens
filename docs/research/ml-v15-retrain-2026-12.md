# v15 crypto retrain: does five months of fresh data beat the decaying v14? — PRE-DECLARED 2026-12-07

**Status: FAIL (run 2, final per Amendment A1, 2026-12-08): C − I −0.0085 [−0.0279, +0.0080]; v14 stays.
Run 1 was INVALID (June 2026 missing from every symbol; October funding and basis wrong) and is kept
below for the record; the pre-declared section is unedited.**

Related: [[ml-v14-drift-2026-10]] (the October diagnostic, "no retrain"), [[ml-model-versions]],
[[edge-methodology]].

User, 2026-12-07: *"I think at this point we may have accumulated more of derivatives data. Can we
verify on that and perhaps retrain our ml model?"*

## What is known before any candidate is trained

**1. v14 is now decaying on clean data, not only live.** The October diagnostic scored the shipped
model on bars regenerated to Oct 11 and found 0.672, so no retrain. Regenerated again to Dec 7
(`csv_exports_v15_tail2/`, 75 symbols, the production runner, `--no-d1`), scored with
`scripts/drift-auc.ts`, daily-downsampled:

| month | regen AUC (v14) | live AUC (box `ml_calibration`) |
|---|---:|---:|
| 2026-07 | 0.681 | 0.677 |
| 2026-08 | 0.690 | 0.644 |
| 2026-09 | 0.654 | 0.598 |
| 2026-10 | 0.624 | 0.604 |
| 2026-11 | 0.572 | 0.570 |
| 2026-12 (to Dec 5) | 0.530 (292 rows) | 0.862 (504 rows) |
| walk-forward at ship | 0.674 | |

Jul 6 → Dec 5 overall: **0.635**, inside October's "inconclusive → retrain anyway, ship only on the
bar" band, and November alone is under its 0.60 decay line. Live and regen now agree (Oct 0.60 vs
0.62, Nov 0.57 vs 0.57): what was a pipeline gap in September is decay now.

**2. "More derivatives data" does not reach the model.** Training derivatives come from Binance's
public Vision dumps (funding 2020+, OI / long% / taker 2021-12+), not from the box. The box's own
`derivatives_history` has full OI / taker / long% only since 2026-04 (~15k rows a month), plus
`oi_snapshots` (970k rows since June), `depth_snapshots` (750k since July) and `liquidations` (4.6M
since August), none of which are model features. And v14 barely uses derivatives: **19 of its 2,187
splits** (longPct 5, funding 8, taker 2, others 1 each).

**3. Train/serve agreement on derivatives, measured on 123k box rows (Apr → Dec) matched to the
Vision 5-minute row at the same time:**

| field | agreement |
|---|---|
| open interest | median ratio 1.000 on every coin; ~10% of box rows off by > 5% on every coin alike (the box archives repeated, stale copies) |
| long % | median diff 0.00pp, corr 0.997, 92.6% within 1pp |
| **taker ratio** | **corr 0.015**: serving uses fapi's 1-hour ratio, training uses Vision's 5-minute ratio (sd of log 0.18 vs 0.98; outside 0.9–1.1 53% vs 89% of the time). Same feature name, different quantity |

The taker mismatch is a real train/serve defect; with 2 splits in v14 it cannot explain the decay.
It is NOT fixed in this run (fixing it is a fetcher change and a separate decision). Also known and
not fixed: `basisPct` is 0 for every symbol in Oct and Dec 2026 and for 30–40% of rows Jul–Sep
(Vision monthly premium-index files missing); v14 has 0 splits on it.

Also found reading the code: Vision's metrics files are not chronological, so "last row per 4H
bucket" in `scripts/fetchers/vision.ts` picks an arbitrary 5-minute row inside the bucket (never
after it, so no look-ahead). Noted, not fixed.

## Data

Full regeneration with the current runner (`scripts/backtest.ts --no-d1`, Vision candles and
derivatives), 2020-01-01 → 2026-12-07, the 77 v14 symbols, into `ml-training/csv_exports_v15/`.
This is cleaner than v14's own data (the 2026-08-26 VIX/DXY leak fix; v14 is not reproducible from
this environment) and is what serving computes. Loading, label (`goodR = fwdMaxFavR ≥ 1.5`), row
exclusions, defaults for missing columns and the daily downsample are `calibrate_v14.load_data`,
unchanged.

## The test

- **Held-out window H:** rows with timestamp in **[2026-10-01, 2026-12-05)** (every label complete).
- **Incumbent I:** the shipped `marketscope-worker/src/ml-model-crypto.json` (v14).
- **Candidate C:** the incumbent's configuration exactly (LightGBM depth 4, 150 trees, lr 0.03,
  `mk_lgb` parameters, the 110 v14 features, `calibrate_v14.weights` time decay relative to its own
  newest row), trained on v15 rows with timestamp **< 2026-09-29** (a 2-day gap; the label is 24h).
- **Scoring:** both models exported to the worker's JSON tree format and evaluated by one Python
  port of `ml-predict.ts` (`val < split_condition`, missing → 0), on the RAW probability (before
  calibration, whose 0.85 cap creates ties). The port must first reproduce `drift-auc.ts`'s
  calibrated A_regen on `csv_exports_v15_tail2` Jul 6 → Dec 5 (0.635 and the six monthly values)
  to ±0.001, or nothing else runs.
- **Statistic:** ΔAUC = AUC(C) − AUC(I) on H; 95% CI from a day-cluster bootstrap (UTC days
  resampled, 2,000 draws, both models on the same draw). Also top-decile precision for each.

**Ship rule.** C's configuration displaces v14 only if **ΔAUC ≥ +0.005 AND the CI lower bound > 0
AND C's top-decile precision on H is not more than 0.005 below I's.** If it passes, the model staged
for shipping is the same configuration refit on all v15 rows with complete labels (< 2026-12-05),
calibrated from its walk-forward out-of-fold predictions by `calibrate_v14.fit_calibration`, written
to `ml-training/models_v15/` only. Copying it into the worker and app, the model-version registries,
and the box deploy are the user's call.

**Power.** H is ~65 UTC days × ~75 symbols ≈ 4,600 daily rows. Two models of the same
configuration score highly correlated predictions, so I expect the paired CI half-width at
~0.01–0.015: a true gain under ~+0.012 will most likely NOT ship. That is intended; the bar is for
a change worth the deploy.

**Reported, not in the rule:**
- **C0**: the same configuration trained on v15 rows < 2026-06-30 (v14's own cutoff), scored on H.
  Separates "fresh data helps" (C − C0) from "clean features / this pipeline" (C0 − I).
- AUC by month on H for I, C0 and C.
- The full-data refit's three standard walk-forward folds beside v14's at ship (0.672 / 0.670 /
  0.678), and its calibration reliability.

No configuration or feature-set challengers in this run.

## Predictions (mine, before running)

1. C beats I on H, ΔAUC between +0.005 and +0.03.
2. The CI lower bound lands within ±0.01 of zero: shipping is close to a coin flip.
3. C0 ≈ I on H (|Δ| < 0.005): the leak fix and pipeline do not matter for crypto.
4. All three models score lower in November than in October.
5. The refit's walk-forward folds are within ±0.005 of v14's.

`ml-training/retrain_v15.py` (`verify` / `run`).

## Amendment A1 (2026-12-08, after run 1 had been read)

**Defect.** `scripts/fetchers/vision.ts` cached every Vision 404 as a permanent "never exists" marker,
including 404s for files not yet published. The July 5 regen recorded June 2026's spot monthly klines
as 404; the daily-file fallback covers only the last 75 days, so this regeneration silently dropped
**2026-05-31 20:00 → 2026-07-01 00:00 for all 75 symbols** with data then. The October regen did the same to
October 2026 funding (forward-filled from September 30) and premium-index klines (`basisPct` = 0, the
"Vision files missing" noted above: they exist). 1,334 premature markers in the cache; the files return
HTTP 200 now. Every daily indicator with a lookback across June (EMA200, ATR percentile, regime age) is
also off for the months after the gap, which includes all of H.

**Found by** a post-hoc check of why C0 lost to I (below): the 2,175 rows in v14's data and not in
v15's were all June 2026.

**Fix** `dbf8b1f`: a marker written before the file was due (monthly: 15 days after month end; daily:
3 days after the day) is re-requested. Verified: BTC 4H May 25 → Jul 5 returns 246 bars (180 in June)
where it returned 66.

**Re-run:** the full regeneration again into `csv_exports_v15/` (run 1's data kept as
`csv_exports_v15_run1_cachebug/`), then `retrain_v15.py run` with nothing else changed: same window,
cutoffs, configuration, seed, bootstrap and ship rule. Run 1's numbers were seen before this amendment;
the re-run's verdict is final whichever way it goes.

**Also affected, not re-run:** the "regen AUC (v14)" column in the first table came from
`csv_exports_v15_tail2/`, built with the same cache, so its features carry the same June hole in their
lookback and the October funding/basis defect. The live column is independent and shows the same decay
(Oct 0.60, Nov 0.57), so finding 1 stands; the regen numbers by month will be re-read from the corrected
data (the run prints I by month on H).

## Run 1 (INVALID: defective data; kept for the record)

H: 4,745 rows, 73 symbols, 65 days, base rate 0.493. C trained on 149,568 rows, C0 on 142,870.
Evaluator verified (all seven drift-auc values to ±0.001); C's JSON export equals native LightGBM.

| model | AUC on H | top-decile precision |
|---|---:|---:|
| I (v14) | 0.5953 | 0.624 |
| C0 (< Jun 30) | 0.5781 | 0.595 |
| C (< Sep 29) | 0.5779 | 0.610 |

ΔAUC C − I **−0.0175 [−0.0382, +0.0014]**; C0 − I −0.0172 [−0.0309, −0.0040]; C − C0 −0.0003.
By month (I / C0 / C): Oct 0.624 / 0.619 / 0.616 · Nov 0.573 / 0.544 / 0.542 · Dec 0.533 / 0.501 / 0.475.
Ship rule: FAIL on all three legs. Full-data refit folds 0.666 / 0.677 / 0.666 (v14 0.672 / 0.670 / 0.678).

**Post-hoc checks (labelled; they found the defect):**
- Seed spread (5 seeds): C 0.5764 ± 0.0039, C0 0.5815 ± 0.0036. The gap to I is not seed noise.
- v14's configuration retrained on the stored `csv_exports_v14/` reproduces I exactly (0.5953 at seed 42).
  So v14 IS reproducible from its stored data; what this environment cannot reproduce is the CSVs.
- On the 142,870 rows both datasets share, 93 of 110 features are identical; 17 differ (VIX, VIX3M term
  structure, DXY momentum on 66–69% of rows: the 2026-08-26 same-day cross-asset leak fix; derivatives
  on 0.5–2.9%). Labels agree on 99.99%. Swapping v14's values for those 17 into C0's data changes
  nothing (0.5800 vs 0.5800); dropping them costs 0.006.
- Dropping the 2,175 v14-only rows from v14's data takes its retrain from 0.5936 to 0.5838: one missing
  month, the most recent and most heavily weighted before the cutoff, accounts for about two thirds of
  the C0 − I gap.

## Post-hoc note on finding 1 (2026-12-08, live data only, not affected by the cache defect)

13,320 graded live crypto rows Jul 6 → Dec 5 (box `ml_calibration`, the corrected direction-aware
label), day-cluster bootstrap:

- **Underperformance is established:** AUC **0.623 [0.582, 0.662]** over 152 days against 0.674
  expected from walk-forward. Jul–Aug 0.659 [0.599, 0.715] was consistent with expectation; Oct–Nov
  **0.590 [0.519, 0.666]** is not.
- **A trend is NOT established:** Jul–Aug minus Oct–Nov = +0.069 [−0.017, +0.157]. Single months carry
  ±0.07–0.10 (Nov 0.570 [0.474, 0.673]). "Decaying" overstated it; "below its estimate since October" is
  what the data supports.
- **It is not one part of the model failing.** Splitting each month's AUC into ranking coins against each
  other on the same day vs timing which days move (day-mean prediction): October lost the timing (0.503)
  and kept the ranking (0.649); November kept the timing (0.595) and lost the ranking (**0.478**, below
  chance). 46% of v14's splits (1,006 of 2,187: day of week, ETH/BTC ratio and its 6-bar change, Fear &
  Greed, VIX, VIX term structure, DXY momentum) are on features identical for every coin at a timestamp,
  so they can only time days. November's base rate (0.45) was the lowest of the period.

## Run 2 (final, per Amendment A1)

Fresh regeneration with the fixed fetcher (`dbf8b1f`): 77/77 symbols, 27,056 s, no errors. Checked before
the run: June 2026 present for all 75 symbols trading then (180 4H bars each; MATIC and XMR end earlier);
October funding non-zero on 98% of rows and basis restored; through 2026-Q1 the per-quarter coverage of
funding and basis is identical to v14's stored CSVs. Remaining gaps, the same for every model scored:
December basis is 0 (the monthly premium-index file is not published until mid-January; 292 H rows),
PEPE has no derivatives (the futures symbol is 1000PEPEUSDT), BNB funding is partial, and low-volume
coins carry long runs of exactly-zero basis in Vision's premium-index klines where serving reads a
non-zero mark/index basis (a train/serve difference that applies to v14 too; v14 has 0 splits on basis).

H: 4,745 rows, 73 symbols, 65 days, base 0.493. C trained on 151,818 rows; **C0 on 145,045, exactly v14's
row count** (run 1: 142,870 — the missing June). Evaluator verified again (all seven drift-auc values);
C's JSON export equals native LightGBM.

| model | AUC on H | top-decile precision | Oct | Nov | Dec (292) |
|---|---:|---:|---:|---:|---:|
| I (v14) | **0.5912** | **0.614** | 0.6145 | 0.5733 | 0.5378 |
| C0 (< Jun 30) | 0.5805 | 0.595 | 0.6137 | 0.5573 | 0.4937 |
| C (< Sep 29) | 0.5827 | 0.599 | 0.6090 | 0.5607 | 0.5246 |

- ΔAUC **C − I −0.0085 [−0.0279, +0.0080]** (primary)
- C0 − I −0.0108 [−0.0259, +0.0032]
- C − C0 +0.0022 [−0.0115, +0.0135]

**Ship rule: FAIL on all three legs** (ΔAUC under +0.005, CI lower bound under 0, top decile 0.599 vs the
0.609 floor). Nothing staged; `models_v15/` not written. Full-data refit walk-forward folds 0.664 / 0.683 /
0.656 (mean 0.667; v14 at ship 0.672 / 0.670 / 0.678), top decile 0.778 / 0.746 / 0.764.

The I column by month is the corrected regen reading Amendment A1 promised (raw probability, H's daily
rows): Oct 0.615, Nov 0.573, Dec 0.538, against the defective tail2 column's 0.624 / 0.572 / 0.530. The
shape of finding 1 is unchanged; the October number was 0.01 high.

**Predictions scored:**
1. C beats I by +0.005 to +0.03 — **failed** (−0.0085).
2. CI lower bound within ±0.01 of zero — **failed** (−0.028; not close to a coin flip, close to a clear no).
3. C0 ≈ I, |Δ| < 0.005 — **failed** (−0.011, CI across zero).
4. All three models lower in November than October — held.
5. Refit folds within ±0.005 of v14's — **failed** on every fold (−0.008, +0.013, −0.022).

**What it says.**
- **Five more months of data add nothing measurable:** C − C0 +0.002 [−0.012, +0.014]. A model that saw
  July–September does no better on October–December than one that stopped at June.
- **The rebuilt data is not better than v14's own:** C0 − I −0.011, CI across zero. The two datasets now
  have the same rows; they differ in the 17 cross-asset and derivative columns run 1 listed (the
  2026-08-26 same-day VIX/DXY leak fix among them). Not attributed further.
- **v14's shortfall since October is not something a retrain of the same configuration fixes.** A fresh
  model trained through late September scores as badly or slightly worse on the same months. What
  changed is outside what these 110 features describe, or it is noise in a 65-day window; this test cannot
  tell which. A next model needs new information (e.g. historical order-book depth, which Vision has from
  2023, or the taker ratio made to mean the same thing in training and serving), pre-declared separately.

**Correction (2026-12-08), finding 3:** the ML feature is served from `fetchLiveDerivatives`
(`src/index.ts`), which reads fapi `takerlongshortRatio` at **period=4h**, not 1h; the 1h call feeds only
the LLM prompt's enrichment. The box rows compared above come from that same 4h path, so the
measurement (corr 0.015) stands; only the label was wrong. Training takes one 5-minute row from inside
the 4H bucket.
