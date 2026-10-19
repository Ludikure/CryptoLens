# Weekly direction from weekly indicators — pre-declaration

**Question (user, 2026-10-19):** *"test if on a weekly time frame you can predict direction by SMA or RSI or any
combination of indicators."* Never tested here: every direction measurement in the vault is on 4H or daily bars at
4h–30d horizons ([[conditional-direction-search]], [[ma-cross-direction]], [[trend-systems-holding]]); weekly bars
appear only as level sources ([[strategy-levels]] Finding 4). Related: [[edge-methodology]], [[rejected-hypotheses]].

Status: **PRE-DECLARED, not yet run.** Committed before any number was computed.

## Data

- **Long panel** (daily exchange candles → weekly bars, Monday 00:00 UTC → Sunday close): BTC Bitstamp 2011-08-18 →,
  ETH Coinbase 2016-05-18 →, XRP Bitstamp 2016-12-16 → (`ml-training/flow_data/ext/chain/*_1d.csv`, public exchange APIs).
- **Cross panel**: the 24 hourly symbols (`vision_backfill/klines_long/`), 2020-01 → 2026-07, hourly → midnight-UTC daily
  → weekly. Weeks with fewer than 7 daily bars are dropped.
- **Development:** weeks whose outcome window closes on or before **2025-12-28**. **Holdout:** 2025-12-29 →, opened once,
  only for cells that are SUPPORTED on development ([[edge-methodology]]).
- **Outcome:** sign of the close-to-close log return over the next **1 week** (primary) and **4 weeks** (secondary).
  Fee for the economic bar: 0.171% round trip (one round trip per trade at either horizon).

## Indicators (weekly closed bars; a state at week t's close is scored on week t+1)

Trend: price vs SMA 10 / 20 / 30 / 40 weeks; SMA10 vs SMA40 (the weekly 50/200), SMA10 vs SMA30. RSI(14): zones
< 30, 30–40, 40–50, 50–60, 60–70, > 70; events: crosses above 50, below 50, leaves 30 upward, leaves 70 downward.
MACD(12,26,9): histogram sign, histogram rising / falling two weeks, signal cross up / down. StochRSI(14,14,3,3): K/D
cross up / down, K < 20 / > 80. Bollinger(20, 2) %B: > 1, 0.8–1, 0–0.2, < 0. Momentum: sign of the 1-, 4-, 12-week
return; Murphy's 4-week rule (close above the prior 4-week high / below the prior 4-week low). ADX(14) > 25 / < 20.

Combinations: SMA20 side × RSI (< 40 / 40–60 / > 60); SMA40 side × MACD histogram sign; SMA20 side × last-week sign;
SMA40 side × StochRSI cross; RSI (coarse) × MACD sign; SMA10>SMA40 × RSI (coarse); and six named canon set-ups —
*pullback in uptrend* (above SMA40, RSI < 45, last week down), *capitulation* (below SMA40, RSI < 30), *euphoria*
(above SMA40, RSI > 75), *bear rally* (below SMA40, 4-week return > 0, RSI 50–60), *triple confirmation* (above SMA20,
MACD histogram > 0, RSI 50–70), *trend + dip* (SMA10 > SMA40, last week down), plus Murphy's weekly–daily combination
(weekly above SMA40 and **daily** RSI(14) < 40 at the week's last day).

**Claimed direction per cell** is the canon's: trend / momentum / breakout states → continuation; oversold and
overbought zones (RSI < 30, > 70; %B < 0, > 1; StochRSI K < 20, > 80) → reversal; crosses → the direction of the cross;
named set-ups → the direction their name trades. Every cell reports P(up) regardless, so a continuation reading of an
"overbought" cell is visible.

"Any combination": a **walk-forward model** on all the weekly indicator values (distance to each SMA in %, RSI, MACD
histogram / price, %B, StochRSI K and D, 1/4/12-week returns, 4-week realised volatility, ADX, Donchian position, daily
RSI at week end): logistic regression and LightGBM (depth 2, 100 trees, min 50 rows per leaf), three expanding folds
on development at 40 / 55 / 70 / 100% of weeks, 4-week embargo, targets up-1w and up-4w; AUC, P(up) in the top and
bottom confidence deciles vs the fold base rate with a week-cluster CI; a shuffled-label control.

## Controls

1. **Base rate** — P(up) over the same symbol × calendar year on development; excess = P(up | state) − base. Weekly
   crypto drifts up (BTC ≈ 55–57% of weeks since 2011), so "above the SMA → up 58%" is the drift until shown otherwise.
2. **Circular shift** — each symbol's state columns shifted by a random offset of ≥ 52 weeks (keeps the states'
   autocorrelation, breaks the alignment); 300 shifts give the null distribution of the largest |excess| across all
   cells. The battery's maximum is read against it.
3. **White's Reality Check** across cells, weeks resampled jointly (block length 4 for the 4-week horizon).
4. **Mean AND median** forward return per cell, and net mean after the fee in the claimed direction, on development
   ([[edge-methodology]] 2026-10-17 rule).

CIs are week-cluster bootstraps (weeks are the clusters; the 24 cross-panel coins share each week). For the 4-week
horizon the bootstrap resamples blocks of 4 consecutive weeks.

## Judgment

Per cell and horizon, with ≥ 30 weeks in the cell: **SUPPORTED** = Holm-adjusted two-sided p < 0.05 (across all cells
× horizons in the panel), lower CI of the excess in the claimed direction > **+5pp**, mean and median same sign as the
claim, net mean > 0, on development — and the same sign on the other panel where the state exists. **NOT SUPPORTED** =
upper CI of the claimed excess < +5pp. Otherwise **INCONCLUSIVE**. Model bar: AUC > 0.55 in all three folds and the
top-decile excess lower CI > 0 in all three.

## Power, computed from weeks

Development weeks: BTC ≈ 748, ETH ≈ 500, XRP ≈ 470 (long panel, ≈ 750 distinct weeks); cross panel ≈ 310 weeks × 24
coins, which the week clusters reduce to ≈ 310. A state active half the time has ≈ 375 (long) / 155 (cross) weeks: a
proportion's 95% half-width is ≈ ±5pp / ±8pp, so the +5pp bar is reachable only for the always-on states (SMA sides,
RSI halves, MACD sign, momentum signs). A state active 10% of weeks (RSI < 30, > 70, the named set-ups, crosses) has
±11–18pp and **can only return INCONCLUSIVE**; those cells are descriptive by construction and are said to be.

## Predictions (recorded before running)

1. No single indicator state clears +5pp over the symbol-year base at 1 week on either panel. Trend states show
   P(up) > 50% and ≈ the drift.
2. RSI < 30 and > 70 are rare (< 8% of weeks) and INCONCLUSIVE by power; RSI > 70's point estimate leans to
   continuation (up), not the canon's reversal.
3. The 1-week momentum sign is flat to slightly negative (1–3pp of reversal), the own-move reversal seen on every
   lower timeframe here.
4. No combination beats its best component by more than noise; the grid's maximum sits inside the circular-shift band.
5. Model AUC 0.50–0.56, not above 0.55 in all three folds.
6. At 4 weeks the trend states carry the drift (≈ 60% vs ≈ 55% base) with CIs spanning the base: INCONCLUSIVE.

Script: `ml-training/weekly_direction.py`.
