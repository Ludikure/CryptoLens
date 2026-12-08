# v16: does historical order-book depth add information to the crypto model? — NOT INFORMATIVE 2026-12-08

**Status: NOT INFORMATIVE (run 2026-12-08, pre-declared at `ab50e8a`, no amendments).** Mean ΔAUC D − B
**−0.0012 [−0.0031, +0.0005]**, 1 of 3 folds positive. Depth is dropped; nothing is staged; v14 stays.
The taker and clamp fixes stay in the training pipeline as correctness fixes (+0.0000 to +0.0007 AUC).
Sections above "Results" are the pre-declaration, unchanged.

Related: [[ml-v15-retrain-2026-12]] (the retrain that failed and motivated this), [[ml-v14-drift-2026-10]],
[[edge-methodology]].

User, 2026-12-08, on the two new inputs the v15 result pointed to (historical depth; the taker ratio
meaning different things in training and serving): *"can this be added?"*, then *"Go"*.

## What is known before running

**1. The taker ratio, measured against serving.** The ML feature is served from `fetchLiveDerivatives`
(`src/index.ts`): fapi `takerlongshortRatio`, `period=4h`, `limit=1`. On 7,183 rows the box archived
(BTC, ETH, LINK, ZRX, Apr → Dec 2026), its `buyVol` equals the taker-buy volume of the **last closed 4h
window** summed from Vision futures 5-minute klines, on 100% of rows written 10+ minutes after a close.
In the first 5 minutes after a close it is a partial value 81% of the time (682 of 838: neither that
window nor the one before), and the previous window 10%. **The model's decision is made in those
minutes** (the cron scores the new bar on the first tick after the close), so serving is wrong too,
not only training.

- **Training fix (done, `scripts/fetchers/vision.ts`):** the ratio is now taker-buy / (volume − taker-buy)
  of the 4h futures kline for the bar's own window, which the backtest evaluates at the bar's close.
  Against the box's settled values: within 0.5% on 99.9% of 6,179 rows (p99 error 0.24%). The old
  source, one arbitrary 5-minute row from the daily metrics file, is no longer read. Coverage also
  extends back to each symbol's futures listing (2019–2020 for most) instead of 2021-12.
- **Serving fix (not done; needed before any model ships):** read the ratio from the closed 4h fapi
  kline (`/fapi/v1/klines?interval=4h`, the completed bar's taker-buy volume) instead of
  `takerlongshortRatio`, so the value at the decision is final.
  **Done after the result, at the user's request (`1ae91a3` on `cal-grader-fix`):** `fetchLiveDerivatives`
  reads `/fapi/v1/klines?interval=4h&startTime=<last closed window>`, and the 5-minute derivatives cache
  is invalidated when the closed window changes (`derivCacheFresh`). Deployed 2026-12-08 (`/health` serves `1ae91a39cb78`).

**2. `derivativesCombined` was clamped ±2 in training and ±3 in serving.** 12.5% of training rows have
three or four derivative signals agreeing. Training now clamps ±3 (`scripts/derivatives.ts`).

**3. Depth cannot be measured live in the bands Vision publishes.** The box's live book
(`fapi/v1/depth`, 500 levels) spans a median ±0.14% on BTC and ±0.37% on ETH (±1.9–2.0% on SOL, XRP,
LINK, ZRX, BAND). Vision's `bookDepth` gives cumulative notional within ±1, 2, 3, 4, 5% of price every
~30 s, daily files, 2023-01-01 onward. So depth enters as a **slow liquidity feature lagged two days,
built in serving from the same Vision daily files**: identical in training and serving by construction,
blind to intraday book changes.

**4. v14 barely uses derivatives** (19 of 2,187 splits; 2 on taker, ~1 on `derivativesCombined`), so I
expect the two fixes to move walk-forward AUC by almost nothing. They are correctness fixes; they are
reported, not gated.

## Data

- `ml-training/csv_exports_v16/`: full regeneration, same runner and settings as v15 run 2
  (`--no-d1`, 2020-01-01 → 2026-12-07, the 77 v14 symbols) with only the two fixes above.
- `ml-training/flow_data/ext/bookdepth/<SYM>.csv` (`bookdepth_backfill.py`): per symbol per UTC day,
  the median over the day's snapshots of bid and ask notional within 1..5%, and the median imbalance at
  1% and 5%. PEPE reads `1000PEPEUSDT`.

## The five depth features (fixed; no others, no tuning)

| feature | definition (from the day's medians) |
|---|---|
| `bdDepth1` | log10(bid + ask notional within 1%) |
| `bdDepth5` | log10(bid + ask notional within 5%) |
| `bdImb1` | median over snapshots of (bid − ask)/(bid + ask) at 1% |
| `bdImb5` | the same at 5% |
| `bdDepthChg` | `bdDepth1` − median `bdDepth1` of the previous 30 available days (≥ 20 required) |

**Lag:** a row whose decision falls on UTC day D (decision = bar open + 4h) reads day **D − 2**'s file.
Rows without a file (before 2023, before a listing, missing days) carry NaN, which training (`fillna(0)`)
and the serving evaluator (missing → 0) both read as 0.

## The test (`ml-training/retrain_v16.py run`)

- **B:** v14's configuration exactly (LightGBM d4, 150 trees, `mk_lgb`, 110 features, `calibrate_v14.weights`),
  v16 data. **D:** the same plus the five depth features. Nothing else differs.
- **Walk-forward, three test folds**, each trained on all rows before the fold start minus 8 days (v14's
  48-bar purge): 2024-07-01 → 2025-04-01, 2025-04-01 → 2026-01-01, 2026-01-01 → 2026-09-29. Every test
  row has depth available two days earlier (files from 2023-01-01). ~20k rows and ~270 days per fold.
- Scored with `retrain_v15`'s port of `ml-predict.ts` on the raw probability; `verify()` must pass first.
- **Statistic:** mean over the three folds of AUC(D) − AUC(B); 95% CI from a day-cluster bootstrap
  within each fold (2,000 draws, folds drawn together, seed 11).

**Rule. INFORMATIVE only if mean ΔAUC ≥ +0.005 AND the CI lower bound > 0 AND D beats B in at least 2 of
3 folds.** Otherwise NOT INFORMATIVE: depth is dropped and nothing goes forward.

**Scale of the null,** measured before this commit with `retrain_v16.py selftest` (depth replaced by
Gaussian noise, on v15 data; it reveals nothing about depth): mean ΔAUC +0.0005 [−0.0013, +0.0021], per
fold −0.0006 / +0.0010 / +0.0010. Adding columns changes LightGBM's `colsample_bytree` draws, so D and B
differ by ~±0.001 per fold even when the new columns are never used. The bar is 5× that.

**If INFORMATIVE**, `run` stages `D_full` and `B_full` (all v16 rows < 2026-12-05, calibrated from their
own walk-forward out-of-fold predictions) in `ml-training/models_v16/` with their sha256 printed. **Then a
forward confirmation, also fixed now:** after the data exists (regenerate in March 2027), score `D_full`,
`B_full` and the shipped v14 on **2026-12-08 → 2027-02-28**, a window no model or decision here has seen.
Ship bar against v14: ΔAUC ≥ +0.005, day-bootstrap CI lower bound > 0, top-decile precision not more
than 0.005 below. Shipping additionally needs the serving changes (the depth fetch and features, the
closed-kline taker ratio) and the user's command.

**Reported, not in the rule:**
- B on v16 vs B_old (the same configuration on v15 data) per fold: what the taker/clamp fix does
  offline. The sd of log(`takerRatioRaw`).
- Depth's share of D's splits in a full refit.
- I, B and D on H (2026-10-01 → 12-05, trained < 2026-09-29). **This window was already used** by the v15
  test, and the shortfall there is why depth was proposed, so it carries no weight here.

## Predictions (mine, before running)

1. NOT INFORMATIVE: mean ΔAUC D − B between −0.002 and +0.004.
2. Depth takes 3–8% of D's splits, mostly `bdDepth1`/`bdDepth5` acting as coin size.
3. B vs B_old: |Δ| < 0.002 in every fold.
4. sd of log(taker) on 2022+ rows between 0.08 and 0.25 (Vision's 5-minute value: 0.98).
5. On H, D − I < 0.

## Results (run 2026-12-08)

Data: `csv_exports_v16` complete, 77/77 symbols, 7.8h regen, no errors. Row-for-row identical to v15
(same timestamps per symbol, June 2026 present, 13,500 rows); the only columns that differ are
`takerRatioRaw` (915,562 rows), `takerSignal` (600,760) and `derivativesCombined` (570,529). Depth: 77
files, 2023-01-01 → 2026-12-06; most symbols miss 3–7 days, three of them archive-wide (2023-02-08/09,
2026-10-08); listings and delistings account for the rest (MATIC/POL, JUP, TIA, SEI, PENDLE, ICX/STORJ).
BTC sanity: 2,880 snapshots a day, median $269M within ±1%, $1.0B within ±5%; ZRX $0.38M within ±1%.
Depth coverage on 2023+ rows after the two-day lag: 99.7% (`bdDepthChg` 98.5%). `verify()` passed (the
port reproduces `drift-auc.ts` to 4 decimals in every month).

**Primary (the rule):**

| fold | B | D | Δ D − B | top decile B / D |
|---|---:|---:|---:|---|
| 2024-07-01 → 2025-04-01 | 0.6874 | 0.6857 | −0.0018 | 0.782 / 0.788 |
| 2025-04-01 → 2026-01-01 | 0.6940 | 0.6941 | +0.0001 | 0.789 / 0.789 |
| 2026-01-01 → 2026-09-29 | 0.6568 | 0.6548 | −0.0020 | 0.785 / 0.785 |
| **mean** | | | **−0.0012 [−0.0031, +0.0005]** | |

Mean ≥ +0.005 ✘ · CI lower > 0 ✘ · ≥ 2/3 folds ✘ → **NOT INFORMATIVE.** The result sits inside the
noise selftest's range (−0.0006 / +0.0010 / +0.0010): depth is indistinguishable from Gaussian noise
columns. Nothing staged.

**Reported:**
- Depth's share of D's splits in a full refit: **1.0%** (`bdImb5` 7, `bdDepth1` 6, `bdImb1` 5,
  `bdDepth5` 2, `bdDepthChg` 2: 22 splits of ~2,200). The trees barely use it.
- The taker/clamp fix, B (v16) − B_old (v15): **+0.0007 / +0.0005 / +0.0000** per fold. Offline it is
  worth nothing measurable, as expected from 2 of 2,187 v14 splits on taker. It stays because training
  now matches what serving computes.
- `takerRatioRaw` sd(log) on 2022+ rows: **0.138** (Vision's 5-minute value: 0.98). 1.25% of 2022+ rows
  carry the neutral 1 because no futures kline exists for the window: all of PEPE (the kline fetch asks for
  `PEPEUSDT`, not `1000PEPEUSDT`, as every PEPE derivative already did in training and live), INJ
  2022-01 → 08 and ICP 2022-06 → 09 (gaps in the futures archive), and ~35 scattered rows per symbol.
- H (already seen, no weight): I 0.5912 · B 0.5838 · D 0.5883; D − I −0.0029. B on v16 data matches
  v15's C (0.5827) within 0.001.

## Predictions scored

1. NOT INFORMATIVE, Δ in [−0.002, +0.004]: **held** (−0.0012).
2. Depth 3–8% of splits, mostly `bdDepth1`/`bdDepth5` as coin size: **failed** — 1.0%, and the
   imbalance features took more splits than the size features.
3. |B − B_old| < 0.002 in every fold: **held** (max 0.0007).
4. Taker sd(log) in [0.08, 0.25]: **held** (0.138).
5. D − I < 0 on H: **held** (−0.0029).

4 of 5. The one that failed failed toward "less information", not more.

## What this closes

Daily order-book depth from Vision, as a slow lagged liquidity feature, carries nothing the 110 features
lack: what it could say about a coin's size and liquidity is already in volume, ATR and the coin's own
history. **Don't re-propose daily or lagged depth features.** Untested and not testable from this
archive: intraday depth at the decision (Vision publishes it, but the live book cannot reach ±1% on
BTC/ETH, so serving could not reproduce it).

The serving-side taker fix (read the closed 4h kline instead of `takerlongshortRatio`) was needed before
any future model ships, because training now computes the closed-window ratio; made the same day
(`1ae91a3`, above).
