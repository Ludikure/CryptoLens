# Weekly RSI buy-low / sell-high thresholds: the full grid, on a century of non-crypto data

**Status:** RUN 2026-10-25. **No cell works out of domain** (0 of 42; 16 INCONCLUSIVE, 26 NOT SUPPORTED; grid p 0.454). Pre-declared at `75db3a5`, before the grid was computed on any data. The 16-cell crypto grid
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

Run 2026-10-25, `flow_data/weekly_rsi_grid_run1.txt`, per-series rows in `weekly_rsi_grid_{ood,crypto}.csv`.
Implementation check before reading results: cell 30/70 reproduces the parent's R8 timing alpha on 40 series to
1e-16. One display-only fix after the first run: the crypto panel table crashed on an empty row (no coin reached
RSI < 20); the out-of-domain section had already printed and nothing in it changed.

### All 152 series, median timing alpha per year (0.05%/side)

| entry \ exit | > 50 | > 55 | > 60 | > 65 | > 70 | > 75 | > 80 |
|---|---:|---:|---:|---:|---:|---:|---:|
| < 20 | +0.02 | +0.00 | +0.00 | +0.00 | +0.04 | +0.02 | +0.00 |
| < 25 | +0.16 | +0.02 | +0.00 | +0.00 | +0.26 | **+0.32** | +0.08 |
| < 30 | +0.21 | +0.09 | −0.02 | −0.02 | +0.28 | +0.24 | +0.16 |
| < 35 | +0.03 | −0.07 | −0.26 | −0.32 | −0.04 | +0.05 | +0.01 |
| < 40 | −0.06 | −0.23 | **−0.25** | −0.40 | −0.22 | −0.14 | +0.10 |
| < 45 | −0.30 | −0.34 | −0.40 | −0.32 | −0.10 | +0.07 | +0.15 |

(%/yr; bold: the best cell and the user's RSI < 40 → > 60.) Share of series above their random-timing median: 36–57%.

- **The whole grid sits within ±0.4%/yr.** The best cell, RSI < 25 → > 75 (+0.32%), is what the best of 42 random
  timings looks like: the replicate maximum has median +0.30% and 95th percentile +0.49%. **Grid p 0.454.**
- **The groups pull in opposite directions and cancel.** Stocks and futures are positive in almost every cell
  (stocks +0.0 to +1.2%, futures up to +1.6%); indices are positive for entries at 30 or deeper (+0.3 to +1.7%,
  best with a 70–75 exit) and negative for shallow entries at low exits; funds about zero; **FX is negative in all 42
  cells** (−0.1 to −1.3%): currencies trend, so buying weakness loses.
- **Shallower entries are worse** off crypto, as on crypto: RSI < 40 and < 45 cells are mostly NOT SUPPORTED, with
  33–41% of series above random at exits 50–70.
- **The user's cell, RSI < 40 → > 60: −0.25%/yr, 41% of series above random, positive in 2 of 5 groups (stock,
  future): NOT SUPPORTED.**
- **0.25%/side** changes little: the positive cells lose ~0.05–0.1 pp, shallow-entry cells up to 0.6 pp.

### Trades (pooled)

Completed trades win 60–85% of the time, rising with both a deeper entry and a higher exit (RSI < 45 → > 80: 85%;
< 20 → > 50: 60%). That is the exit doing it, not skill: a trade closes only after RSI has recovered, and the timing
alpha of the same cells is zero. Holding time goes from 7–22 weeks (exit at 50) to 200–276 weeks (exit at 80). Trades
open at the end of the data are the unrealised side: 40–100% of them are under water, median −4% to +7%.

### Crypto (descriptive, to 2025-12-29)

- **BTC:** RSI < 20 and < 25 never fired. RSI < 30 cells −1.9% to +2.3%/yr (43rd–60th percentile, 3 entries). The
  shallower the entry, the worse: < 35 −3 to −8%, **< 40 −10 to −14%** (9th–19th percentile; < 40 → > 60: −12.3%),
  < 45 −14 to −30%. On BTC, buying a mild dip has meant buying the early part of a bear market.
- **ETH** positive at < 30 (+7 to +17%, 2 entries) and mixed elsewhere; **XRP** positive almost everywhere (best < 35 →
  > 70, +32%, 3 entries). One to eight entries per cell: these rank luck.
- **24-coin panel:** median +2 to +21%/yr, the 2022 bottom seen by every coin at once (one episode, see
  [[weekly-holding-systems]]).

### Verdict and predictions

**0 of 42 cells WORKS OUT OF DOMAIN**; 16 INCONCLUSIVE (all with RSI 25–30 entries or exits of 75–80), 26 NOT
SUPPORTED. Every cell fails criterion 2 (no cell has 60% of series above random) and criterion 3.

1. No cell works (grid p > 0.05): **held** (0.454).
2. All-series medians within ±2%/yr: **held** (±0.4%).
3. FX ≤ 0 in most cells: **held** (all 42 negative).
4. RSI < 40 → > 60 between −1% and +1%: **held** (−0.25%).
5. Higher exits beat lower ones in equities: **half** — on indices for deep entries, not on single stocks, where the
   lowest exits are as good or better.
6. Win rates above 70% in most equity cells, losses in the open trades: **mostly** — 60–85% pooled; open trades
   are under water in 40–100% of cases but their median is near zero.

**Conclusion.** No RSI threshold pair times the market. A buy-low / sell-high RSI rule earns roughly what its time in
the market earns, wins most closed trades because of how it exits, and its small sign depends on the asset class:
slightly positive on stocks and futures, negative on currencies. On BTC, shallower entries than 30 have been
clearly worse than random.
