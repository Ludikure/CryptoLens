# Pre-declared: the academic trend survivors, run as HOLDING systems with a universe-wide correction (G3)

**Status: DONE 2026-10-18. Pre-declared at `3f63067`; one labelled implementation fix (A1). Result: the literature's
claim is exactly reproduced and exactly as weak as Sullivan–Timmermann–White said. On BTC 28 of 33 trend rules beat
buy-and-hold on Sharpe and all 33 have a smaller drawdown; the best (a 50-day average with a 1% band) reads Sharpe
1.17 vs 0.66 at −59% vs −77%. White's Reality Check across the 33 rules: p = 0.72 (ETH 0.82, SOL 0.66, XRP 0.78,
basket 0.43). The best of 33 correlated rules on six years of data is indistinguishable from the best of 33 by luck.
NOT SUPPORTED on all four coins, INCONCLUSIVE on the basket; the holdout was not opened. Lead under the correction:
Kaufman's efficiency-ratio gate on the 50-day rule is the top rule on SOL, XRP and the basket with half the
volatility.**

Related: [[ta-canon-coverage]] (G3), [[regime-hold]] (the one configuration run so far), [[ma-cross-direction]]
(the 50/200 cross per bar), [[external-paper1-audit]] (a trend rule whose headline was the best of 216
configurations), [[edge-methodology]].

## What this asks

Every per-bar trend test here is at chance. The literature's claim is different: trend rules judged as
holding systems over YEARS beat buy-and-hold on risk-adjusted terms, mostly by missing the long declines
(Brock–Lakonishok–LeBaron 1992; Gerritsen et al. 2020 on BTC 2010–19; Detzel et al. 2021 on BTC 2011–18;
Hudson & Urquhart 2021: "no predictability for Bitcoin out of sample"). Sullivan–Timmermann–White 1999
showed that the best of such a universe, uncorrected, always looks good. This test runs the universe on
2020–2025 crypto and corrects across it.

## Definitions

- **Data:** daily closes at 00:00 UTC from the hourly series (`vision_backfill/klines_long/`), BTC, ETH,
  SOL, XRP (the user's four) and an equal-weight basket of the 24; 2020-01-01 → 2025-12-28 development,
  **holdout 2025-12-29 → 2026-07-31**, opened once for the single best development rule per asset if it
  passes.
- **Execution:** a signal on day t's close is acted on at day t+1's close (no look-ahead). **Long / cash on
  spot**, fee 0.0855% per switch (half the 0.171% round trip). A long/short variant is reported gross of
  funding, labelled, with no verdict.
- **Rule universe (declared in full; nothing added after):**
  1. price vs SMA(n), n ∈ {5, 10, 20, 50, 100, 200} — Detzel's hold-or-cash rules (6)
  2. MA crossovers fast/slow ∈ {(1,50), (1,150), (5,150), (1,200), (2,200), (5,200)} — BLL's VMA set (6),
     plus (5,20), (4,18), (10,50), (20,100), (50,200) — Murphy's systems and the golden cross (5)
  3. the (1,50) and (1,200) crossovers with a 1% band (BLL's filtered VMA) (2)
  4. trading-range breakout / Donchian: long on a close above the n-day high, flat on a close below the
     n-day low, n ∈ {20, 50, 55, 100, 150, 200} — BLL TRB and the Turtle rules (6)
  5. filter rules: long after an x% rise from the trough since the last exit, flat after an x% fall from
     the peak, x ∈ {1, 2, 5, 10}% (4)
  6. Kaufman: price vs KAMA(10, 2, 30) (1); SMA(50) and (1,200) gated by efficiency ratio ER(10) above its
     trailing-year median (2)
  7. the benchmark: [[regime-hold]]'s 200D EMA + 20-day slope, long above a rising EMA, flat otherwise (1)
  Total **33 rules** per asset; buy-and-hold is the reference.
- **Statistics:** CAGR, annualised volatility, Sharpe (daily, √365), max drawdown, time in market, switches
  per year, all net. **Universe-wide correction: White's Reality Check** — stationary bootstrap (mean block
  10 days, 2,000 draws) of the daily (rule − B&H) excess return matrix, test statistic = max over rules of
  the mean excess; p = P(max* ≥ observed). Also the per-rule bootstrap CI on Sharpe − Sharpe_B&H.
- **Verdict per asset:** SUPPORTED if the best rule's Sharpe exceeds B&H's by ≥ 0.3 with WRC p < 0.05 AND its
  max drawdown is smaller than B&H's, AND on the holdout its Sharpe exceeds B&H's. NOT SUPPORTED if no rule
  exceeds B&H's Sharpe on development, or the best rule's WRC p > 0.5. INCONCLUSIVE otherwise. The drawdown
  comparison is reported for every rule regardless, because that is the literature's actual claim.
- **Power, stated now:** six years of daily data give a Sharpe standard error near 0.4; only differences of
  that order are detectable; the WRC across 33 correlated rules is conservative. Expect INCONCLUSIVE.

## Predictions, recorded before running

1. BTC: the best rule beats B&H on Sharpe by 0.1–0.4 with a smaller drawdown (≈ −50% vs −77%) and a lower
   CAGR; WRC p 0.1–0.5 — not significant. The 50/200 golden cross is mid-pack.
2. SOL and XRP: more rules beat B&H (the alts bleed between pumps), still WRC-insignificant.
3. KAMA and the ER-gated variants within ±0.1 Sharpe of their plain rules. The 1% band helps the
   whipsaw-prone (1,50) and hurts nothing else.
4. Verdict INCONCLUSIVE on every asset; no holdout opened.

## Amendments

- **A1 (2026-10-18, implementation):** run 1 grouped hourly bars into days as 01:00 → 01:00 UTC rather than the
  declared midnight close (no look-ahead: signal and return used the same boundary, and execution is a full day
  later). Fixed to midnight; run 2 is the result. Verdicts and the ordering of the top rules did not change; the
  BTC best rule moved from `price>SMA50` (Sharpe 1.13) to its 1%-band cousin (1.17).

## Results (2026-10-18)

Long / cash on spot, signal at close t executed at close t+1, 0.0855% per switch, 2,188 development days
(SOL 1,929), 33 rules per asset.

| asset | B&H CAGR / Sharpe / maxDD | rules > B&H Sharpe | smaller maxDD | best rule | best CAGR / Sharpe / maxDD | **WRC p** | verdict |
|---|---|---:|---:|---|---|---:|---|
| BTC | +51.8% / 0.66 / −77% | 28 / 33 | 33 / 33 | MA1/50 with 1% band | +63.9% / **1.17** / −59% | **0.72** | NOT SUPPORTED |
| ETH | +68.2% / 0.62 / −79% | 19 / 33 | 33 / 33 | TRB20 (Donchian 20) | +77.7% / 0.95 / −59% | **0.82** | NOT SUPPORTED |
| SOL | +103.5% / 0.60 / −96% | 25 / 33 | 33 / 33 | SMA50 gated by ER | +133.9% / **1.48** / **−42%** | **0.66** | NOT SUPPORTED |
| XRP | +43.7% / 0.35 / −83% | 10 / 33 | 21 / 33 | SMA50 gated by ER | +65.2% / 0.89 / −49% | **0.78** | NOT SUPPORTED |
| basket-24 | +25.1% / 0.26 / −87% | 27 / 33 | 29 / 33 | SMA50 gated by ER | +64.8% / 1.27 / −44% | 0.43 | INCONCLUSIVE |

Named rules (Sharpe, Δ vs B&H, maxDD):

| rule | BTC | ETH | SOL | XRP | basket |
|---|---|---|---|---|---|
| price > SMA50 (Detzel) | 1.09 (+0.43) −60% | 0.76 (+0.15) −57% | 1.08 (+0.49) −71% | 0.31 (−0.04) −72% | 0.80 (+0.55) −69% |
| **SMA50 if ER(10) high (Kaufman)** | 0.99 (+0.33) −44% | 0.57 (−0.05) −49% | **1.48 (+0.88) −42%** | **0.89 (+0.54) −49%** | **1.27 (+1.01) −44%** |
| golden cross MA50/200 | 0.66 (+0.00) −56% | 0.56 (−0.05) −65% | 0.45 (−0.15) −77% | 0.05 (−0.30) −92% | 0.14 (−0.12) −88% |
| price > SMA200 | 0.77 (+0.11) −55% | 0.81 (+0.19) −60% | 0.64 (+0.04) −71% | **−0.02 (−0.37) −94%** | 0.47 (+0.21) −66% |
| TRB55 (Turtle) | 0.88 (+0.22) −48% | 0.68 (+0.07) −68% | 0.78 (+0.18) −80% | 0.35 (−0.00) −79% | 0.29 (+0.03) −84% |
| regime-hold (EMA200 + slope) | 0.62 (−0.04) −56% | 0.57 (−0.05) −63% | 1.08 (+0.48) −60% | 0.04 (−0.31) −89% | 0.35 (+0.10) −67% |
| price > KAMA | 0.44 (−0.22) −65% | 0.88 (+0.27) −57% | 0.93 (+0.33) −78% | 0.57 (+0.22) −66% | 0.73 (+0.48) −65% |
| filter 5% | 0.72 (+0.06) −62% | 0.74 (+0.13) −66% | 0.43 (−0.17) −73% | 0.63 (+0.28) −67% | 0.76 (+0.51) −57% |

Long/short with the best rule, gross of funding (descriptive, no verdict): BTC Sharpe 0.90, ETH 0.75, SOL 0.83,
XRP 0.62 — below the long/cash version on every coin before funding is even charged.

**Reading.**
- **The literature reproduces.** Most trend rules beat buy-and-hold on Sharpe, every one of them has a smaller
  drawdown on BTC, ETH and SOL, and the mechanism is the one the papers describe: a 50-day rule was flat for the
  2022 decline. On BTC the best rule turned −77% into −59% at a higher CAGR.
- **And it is exactly as weak as STW said.** Across the 33 rules the Reality Check p is 0.66–0.82 on the four
  coins: the best rule's excess over buy-and-hold is well inside what the best of 33 correlated rules shows on six
  years of a single price path by chance. Hudson & Urquhart's "no predictability for Bitcoin out of sample" is the
  same statement. **NOT SUPPORTED** by the pre-declared rule (WRC p > 0.5); the basket's 0.43 is INCONCLUSIVE.
- **The golden cross is the worst of the named rules** — at or below buy-and-hold on every asset, −0.30 on XRP,
  and the 200-day rule on XRP has a NEGATIVE CAGR over six years (−1.6%, −94% drawdown): on a coin that spends
  years below its 200-day average and rallies through it in weeks, the slow rules buy every top.
- **The one consistent thing is Kaufman's noise gate.** "Long above the 50-day only when the 10-day efficiency ratio
  is above its trailing-year median" is the top rule on SOL, XRP and the basket, at half the volatility (39–57%
  vs 85–119%) and the smallest drawdowns in the table (−42 to −49% vs −83 to −96%). It does this by being in the
  market ~40% of the time. It is still one rule of 33 under a correction that says the best of 33 proves nothing,
  and SOL/XRP/basket are not independent paths. **Lead under the bar**, the only one from this test.
- **No holding rule solves the user's problem.** On BTC the best rule's drawdown is still −59%; on the alts the
  rules' CAGRs are large because the coins' are, and nothing here changes the size-not-side verdict: these rules
  are long when the trailing return is positive, which is a statement about variance, not direction.

**Predictions scored.** 1: BTC best beats B&H by 0.1–0.4 Sharpe — +0.51, slightly over; smaller DD — held; lower
CAGR — **failed** (63.9% vs 51.8%); WRC 0.1–0.5 — 0.72, insignificant as predicted but higher; golden cross
mid-pack — held (at B&H). 2: SOL yes (25/33), XRP no (10/33) — half; WRC insignificant — held. 3: KAMA / ER
within ±0.1 — **failed**: the ER gate adds +0.4 to +0.9 Sharpe on the alts and the basket by halving volatility.
4: INCONCLUSIVE everywhere — the rule returned NOT SUPPORTED on the four coins, stricter than predicted.

`ml-training/trend_systems_holding.py`; `flow_data/g3_trend_rules.csv`.
