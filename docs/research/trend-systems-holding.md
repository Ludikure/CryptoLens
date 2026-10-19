# Pre-declared: the academic trend survivors, run as HOLDING systems with a universe-wide correction (G3)

**Status: PRE-DECLARED 2026-10-18. No conditional number computed before the commit carrying this note.**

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

(labelled, if any)

## Results

(to be written)
