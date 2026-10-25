# Weekly RSI buy-low / sell-high thresholds: the full grid, on a century of non-crypto data

**Status:** PRE-DECLARED 2026-10-25, before the grid was computed on any data. The 16-cell crypto grid
(25/30/35/40 × 50/60/70/80) already exists in [[weekly-holding-systems]]; the out-of-domain data has only been scored
for one cell (RSI < 30 → > 70, [[weekly-trend-out-of-domain]]). Results are appended below the line.
**Script:** `ml-training/weekly_rsi_grid.py`. Data: `flow_data/ext/longhist/` (132 instruments, 152 series).

## Question

User: *"I think we should also test different ratios like rsi < 40 and > 60, or any other combination."*

On crypto the grid was already run: the RSI 30 entries made money with timing at chance; the 35/40 entries were
worse than random on BTC (RSI < 40 → > 60: +4%/yr, 14th random percentile). BTC has 3–5 entries per cell, which
cannot separate one threshold from another. The 152 long-history series have hundreds of entries per cell. **Does
any buy-below-E / sell-above-X pair time the market, and is the answer a plateau or one lucky cell?**

## Rules

Weekly RSI 14 (Wilder), long/cash: enter at the first weekly close with RSI < E, exit at the first weekly close with
RSI > X. **E ∈ {20, 25, 30, 35, 40, 45}, X ∈ {50, 55, 60, 65, 70, 75, 80}: 42 cells.** Nothing else varies (RSI
length, no stops). Execution, warm-up (60 weeks), fees (0.05%/side, 0.25% robustness), peg exclusion and weekly bars
exactly as in [[weekly-trend-out-of-domain]].

## Measures, per series and cell

- Timing alpha (net − average exposure × the instrument's return, annualised) and the random-timing percentile over
  every circular shift of at least half a year (computed exactly by FFT; the switch count is held fixed).
- Trades: entries, completed trades, win rate of completed trades, median weeks held, and the trade **open at the end**
  with its unrealised return (the rule never sells at a loss, so a loser stays open — the survivorship channel).

## Grid-level control (fixed here)

The best of 42 cells is selected on the same data it is judged on. Null for the maximum: 1,000 replicates; in each,
every series' positions in every cell are circularly shifted by the same fraction u of its length (u uniform on
[0.1, 0.9], the same u across cells and series, so cell-to-cell and calendar correlation are kept), and the statistic
is recomputed. **Statistic: the median timing alpha across all series**; grid p = share of replicate maxima ≥ the
real maximum.

## Verdict (per cell; a cell WORKS OUT OF DOMAIN only if all hold)

1. median timing alpha > 0 in ≥ 4 of 5 groups (index, stock, fund, future, fx);
2. ≥ 60% of series above their random-timing median;
3. grid p < 0.05 (for the selected cell);
4. survivorship check: with the 49 stocks removed, median alpha > 0 in ≥ 3 of the 4 other groups;
5. at 0.25%/side, median alpha > 0 in ≥ 3 of 5 groups;
6. plateau: at least half of its grid neighbours (E ± 5, X ± 5) pass criterion 1.

Otherwise NOT SUPPORTED if criterion 1 fails in ≥ 3 groups or criterion 2 is under 50%; else INCONCLUSIVE.
The crypto arm (BTC/ETH/XRP from 2011–2016, 24-coin panel from 2020) is re-run on the same 42 cells and is
descriptive only.

## Predictions (written before running)

1. No cell works out of domain (grid p > 0.05).
2. Every cell's all-series median timing alpha lies within ±2%/yr.
3. FX: median alpha ≤ 0 in most cells (FX trends; R8 was −0.43% there).
4. The user's cell, RSI < 40 → > 60: all-series median alpha between −1% and +1%/yr.
5. Higher exits beat lower exits for a given entry in the equity groups (index, stock): the gain is in letting the
   rebound run.
6. Win rates of completed trades are above 70% in most equity cells, and the open-at-end trades are where the losses
   sit.

---

## Results

*(appended after the run)*
