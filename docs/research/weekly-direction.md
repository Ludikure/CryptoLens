# Weekly direction from weekly indicators — pre-declaration

**Question (user, 2026-10-19):** *"test if on a weekly time frame you can predict direction by SMA or RSI or any
combination of indicators."* Never tested here: every direction measurement in the vault is on 4H or daily bars at
4h–30d horizons ([[conditional-direction-search]], [[ma-cross-direction]], [[trend-systems-holding]]); weekly bars
appear only as level sources ([[strategy-levels]] Finding 4). Related: [[edge-methodology]], [[rejected-hypotheses]].

Status: **RUN 2026-10-19 — 0 SUPPORTED on either panel, under the pre-declared control and under the amended one.** Pre-declaration committed at `e3a7440` before any number was computed; results below.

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


## Results (2026-10-19)

Script `ml-training/weekly_direction.py`; full log `ml-training/flow_data/weekly_direction_run4.txt`; cells in
`flow_data/weekly_direction_cells.csv` (pre-declared base) and `weekly_direction_amended.csv` (shift-null base).

| panel | symbols | symbol-weeks | distinct weeks | development weeks | P(up 1w) on development |
|---|---|---:|---:|---:|---|
| long | BTC 2011 →, ETH 2016 →, XRP 2016 → | 1,847 | 791 | 748 | BTC 0.568, ETH 0.528, XRP 0.472 |
| cross | 24 coins 2020 → | 7,340 | 342 | 311 | pooled 0.481 (4w 0.455) |

**Headline: 0 of 84 cells × 2 horizons SUPPORTED on either panel, under either control; the walk-forward models fail
their bar on both panels and both targets; the holdout was not opened.**

### A defect in the pre-declared control, found by the second control

Under the symbol × year base the trend states read systematically *against* their claim — above the SMA → fewer up
weeks than the year, below → more (long 4w: above SMA10 −5.2pp, below +7.1pp; cross: the same pattern) — and the
circular-shift diagnostic flagged 19–50 of 76–80 cells as "beyond their own shift band" where 4 were expected. That
is not the market. **The year's base contains the weeks that switched the state on**: a persistent state is on after
a run of up weeks, which lift the year's P(up); the state's own forward weeks are then compared with an inflated base.
An iid simulation (weekly returns drawn with each symbol-year's actual drift and volatility, 200 reps, cross-panel
structure) reproduces it: above SMA40 **−2.0pp** [−3.0, −1.1], below SMA40 +1.8pp, RSI 30–40 +2.4pp, RSI 60–70 −2.4pp,
12w up −1.6pp — with no predictability in the data. The pre-declared base is therefore reported but **not used for
judgment**; the amendment is disclosed here, made after the run, and recorded as a rule in [[edge-methodology]].

**Amended base:** the circular-shift null itself — P(up | state) against the distribution of P(up | the same state
shifted by k ≥ 52 weeks, one k for every symbol per shift, 1,000 shifts), which keeps the state's persistence, the
cross-section and the drift mix and breaks only the alignment. (Run 1's shift control drew an independent offset per
symbol, which destroyed the week clustering and halved the null spread; fixed before any verdict was read.) Judgment
under the amended base uses the pre-declared bar unchanged (Holm across the panel's judged cells, lower CI of the
claimed excess > +5pp, mean and median with the claim, net > 0).

### Trend and momentum states (amended base, claimed excess in pp)

| state | long 1w | long 4w | cross 1w | cross 4w |
|---|---:|---:|---:|---:|
| above SMA10 / below | +1.9 / +1.6 | −0.6 / −1.6 | +0.3 / +0.4 | +0.4 / +0.9 |
| above SMA20 / below | +1.4 / +1.6 | 0.0 / −0.1 | 0.0 / +1.3 | −0.5 / +2.6 |
| above SMA40 / below | +0.4 / −0.4 | +0.9 / +1.2 | −1.7 / +0.9 | **−4.1** / +2.3 |
| SMA10 > SMA40 / < | +0.9 / +0.5 | +1.4 / +2.1 | −1.8 / +0.8 | **−6.4** / +0.3 |
| MACD histogram > 0 / < 0 | +2.0 / +1.5 | +0.9 / +0.3 | −0.5 / +1.9 | −2.8 / +2.4 |
| last week up / down | +0.7 / +0.8 | +0.4 / +0.6 | +1.7 / +1.3 | +2.7 / +2.5 |
| 12w up / down | +0.8 / +0.3 | −1.6 / −3.1 | 0.0 / +0.5 | +0.8 / +2.2 |

Every always-on state sits within ±2pp of its null at one week on both panels (fee-sized moves in P(up): a 2pp
edge on a 55/45 proposition is worth ~0.1% a week before costs). At four weeks the alt panel's uptrend states lean
**against** the claim (SMA10 > SMA40 → P(up 4w) 0.411 vs null 0.475), the chase-extended-trend pattern of
[[ma-cross-direction]] and [[cond-direction-states]] at weekly scale; CIs span zero.

### RSI zones (amended base)

| zone | long 1w P(up) vs null | long 4w | cross 1w | cross 4w |
|---|---|---|---|---|
| < 30 | 15 weeks (under-powered) | 0.913 (23 rows: 2011, 2015, 2018, 2022 — every BTC bear bottom) | 0.423 vs 0.465 | 0.515 vs 0.437 (+7.8pp, p 0.27; mean +6.8%, median +2.1%) |
| 30–40 | 0.560 vs 0.534 | 0.544 vs 0.534 | 0.511 vs 0.471 (+4.1pp, p 0.01) | 0.464 vs 0.441 |
| 40–50 | 0.501 vs 0.517 | 0.503 vs 0.516 | 0.447 vs 0.482 (−3.5pp, p 0.00) | 0.399 vs 0.454 (−5.5pp, p 0.01) |
| 50–60 | 0.521 vs 0.527 | 0.534 vs 0.526 | 0.477 vs 0.488 | 0.452 vs 0.470 |
| 60–70 | 0.507 vs 0.545 | 0.472 vs 0.546 (−7.4pp, p 0.10) | 0.507 vs 0.493 | 0.479 vs 0.473 |
| > 70 ("overbought") | **0.603 vs 0.537 (+6.5pp, p 0.09)** | 0.615 vs 0.544 (+7.1pp) | 0.497 vs 0.484 | 0.521 vs 0.465 (+5.6pp) |

Overbought continues rather than reverses, on both panels and both horizons (none past Holm). Weekly RSI < 30 on BTC
is the folklore's "generational bottom" — 23 rows in four bear markets, 91% up a month later, +24% mean — and it is
**descriptive**: 15 weeks cannot be judged, and on the 24-coin panel the same state is up 52% of the time with a
median of +2%: on alts it is not a bottom signal.

### Combinations and the named set-ups

Nothing clears Holm on either panel. Cells with a shift p < 0.05: 7/76, 2/76 (long 1w, 4w), 9/80, 9/80 (cross), where
3.8–4.0 are expected; minimum Holm 0.076 / 0.380 / 0.080 / 0.080. The pairwise grid's best cell never beats its
better component by more than its CI. *Triple confirmation*, *trend + dip*, *pullback in uptrend* (9 weeks), *bear
rally*, *euphoria* and Murphy's weekly–daily combination are all within noise of their nulls.

**Leads (INCONCLUSIVE by the rule; none opens the holdout):**

- **Murphy's 4-week rule, breakout up → next week up (long panel):** P(up) 0.660 vs null 0.536, **+12.4pp [+6.7,
  +18.2]**, shift p 0.001, **Holm 0.076**, 209 weeks; mean +6.4%, median +3.5%. The only cell anywhere with a lower CI
  above the +5pp bar — and on the 24-coin panel the same cell reads **−0.1pp** (0.513 vs 0.514, 164 weeks). The long
  panel is BTC 2011–2019 for most of its weeks; the rule does not replicate on 2020–25 alts.
- **Weekly RSI crossing below 50 → the next four weeks down:** long P(up 4w) 0.368 vs null 0.513 (−14.5pp, p 0.005,
  Holm 0.38, 57 weeks; mean −2.4%, median −3.6%); cross 0.360 vs 0.465 (−10.5pp, p 0.006, Holm 0.45, 103 weeks;
  mean −2.9%, median −6.0%). **The same cell, same sign, p < 0.01 on both panels**, each failing its own Holm — the
  most replicated lead in this battery and still under every bar. At one week it is −7.7pp (p 0.20) / −1.9pp (p 0.64).
- Cross panel, 1 week: SMA10 > SMA40 with RSI < 40 (a deep dip in a weekly uptrend) +18pp on 32 weeks (p 0.012,
  Holm 0.92); weekly above SMA40 with daily RSI < 40 +9.5pp on 76 weeks (p 0.022, Holm 1.0) — the pullback-into-
  trend family that [[gap-fill-myths]]' bullish-FVG limit and [[canon-remainder]]'s streaks also belong to.

### "Any combination": the model

| panel | target | LR AUC by fold | LGBM AUC by fold | bar |
|---|---|---|---|---|
| long | up-1w | 0.511 / 0.516 / 0.495 | 0.487 / 0.531 / 0.538 | FAIL / FAIL |
| long | up-4w | 0.554 / 0.468 / 0.501 | 0.508 / 0.489 / 0.508 | FAIL / FAIL |
| cross | up-1w | 0.490 / 0.473 / 0.476 | 0.544 / 0.479 / 0.494 | FAIL / FAIL |
| cross | up-4w | 0.395 / 0.511 / 0.462 | 0.543 / 0.398 / 0.473 | FAIL / FAIL |

Shuffled-label AUCs span the same range (0.40–0.58); no top-decile lower CI is above zero in all three folds for any
model. Sixteen weekly indicator values, in any combination a two-leaf tree or a logistic regression can form, do not
order next-week or next-month direction.

### Predictions scored

1. Held — no single state clears +5pp at one week under either base; the one cell with a lower CI above +5pp is a
   breakout rule that fails Holm and does not replicate across panels.
2. Half — RSI < 30 is rare (1.3% / 2.2% of weeks) and under-powered as predicted; RSI > 70 is 14% of the long
   panel's weeks, not < 8%; its point estimate leans to continuation, as predicted.
3. Held — the one-week momentum sign is within ±2pp on both panels.
4. Mostly held — no combination beats its components beyond noise; the battery has 2–9 cells past p 0.05 where 4
   are expected and nothing past Holm. The pre-declared base's battery statistics (cross-panel WRC p 0.021 / 0.032)
   were carried by the base artifact and rare cells and are superseded by the amended analysis.
5. Held — AUC 0.40–0.55, never above 0.55 in all three folds.
6. **Failed, in the interesting direction** — under a clean null the drift lives in the null, and the alt panel's
   weekly uptrend states lean 4–6pp *against* continuation at four weeks.

**Verdict for the question asked:** on a weekly timeframe, SMA position, SMA crosses, RSI zones and crosses, MACD,
Stochastic RSI, Bollinger %B, momentum, Donchian breakouts, their pairwise combinations, six named set-ups and a
walk-forward model over all of them do not predict next-week or next-month direction on BTC/ETH/XRP since 2011 or on
24 coins since 2020 past the fee-sized ±2pp, with two leads under the bar for a forward look. No code change.
