# v15 crypto retrain: does five months of fresh data beat the decaying v14? — PRE-DECLARED 2026-12-07

**Status: pre-declared, not yet run.** Results will follow this section unedited.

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
