# Weekly indicator battery as holding systems: momentum, channels, Ichimoku, SAR, DMI, oscillators, volume, volatility, valuation

**Status:** PRE-DECLARED 2026-10-25. Written before anything was computed. Results are appended below the line.
**Script:** `ml-training/weekly_indicator_battery.py`. Parents: [[weekly-rsi-ma-combos]] (`bc5e53e`),
[[weekly-holding-systems]], [[weekly-direction]], [[trend-systems-holding]].

## Question

User: *"Try other indicators on weekly. This is an unexplored territory I feel."*

What the vault already has on weekly bars: [[weekly-direction]] scored SMA, RSI, MACD, StochRSI, %B, momentum,
Donchian 4-week, ADX and combinations as **next-week / next-month direction states** (0 of 168). [[weekly-holding-systems]]
and [[weekly-rsi-ma-combos]] held RSI, SMA, EMA, MACD and their combinations **as positions**. Every other weekly
indicator has never been held as a position here. [[trend-systems-holding]] (G3) held Donchian, KAMA and the ER gate,
but on **daily** bars.

## Method (inherited from [[weekly-rsi-ma-combos]], unchanged)

- **Data:** BTC Bitstamp from 2011, ETH Coinbase 2016, XRP Bitstamp 2016, the 24-coin hourly panel from 2020.
  Weekly bars Monday → Sunday, complete weeks only, volume summed.
- **Execution:** weekly state at the Sunday close, traded at the next daily close; long or cash (fractional for the
  volatility-target rules); fee 0.0855% per side, 0.25% robustness run. Development < 2025-12-29.
- **Warm-up 80 weeks** (Ichimoku needs 52 + 26), shared by every rule and B&H on an asset. Hysteresis rules take entries
  only after it.
- **Judged without leaning on B&H's drift:** timing alpha = annualised mean of (net − average exposure × coin return);
  circular-shift random timing (2,000 shifts ≥ 26 weeks); BTC halving-cycle windows (cuts 2016-07-09, 2020-05-11,
  2024-04-20); the panel, where B&H lost money on most coins; White's Reality Check on timing alpha across the rules.
- **Reference:** close > SMA40, the best BTC rule of the parent (timing alpha +24.8%/yr), is re-run in this window.
  "Beats the simple MA" = timing alpha above it on BTC AND in the panel median. Descriptive.

## Rules (fixed here; none added after the run)

**Arm A: trend and state rules (26), all assets.**

| | Rule | n |
|---|---|---:|
| A1 | time-series momentum: ROC n > 0, n ∈ {13, 26, 52} weeks | 3 |
| A2 | Donchian: in on close > prior n-week high, out on close < prior m-week low; (20, 10), (52, 26) | 2 |
| A3 | Supertrend ATR 10 × {3, 2} | 2 |
| A4 | Ichimoku (9/26/52): close above the cloud; Tenkan > Kijun | 2 |
| A5 | Parabolic SAR (0.02, 0.2): close > SAR | 1 |
| A6 | DMI 14: +DI > −DI; +DI > −DI and ADX > 20 | 2 |
| A7 | Aroon 25: up > down | 1 |
| A8 | close > Hull MA 20; close > KAMA (10, 2, 30) | 2 |
| A9 | TRIX 15 > 0 (one-week change of the triple EMA) | 1 |
| A10 | Coppock curve (WMA10 of ROC14 + ROC11) > 0; Coppock rising | 2 |
| A11 | KST > its 9-week signal | 1 |
| A12 | weekly Heikin-Ashi candle green | 1 |
| A13 | Bollinger (20, 2): in on close > upper band, out on close < middle; Keltner (EMA20 ± 2 ATR10) the same | 2 |
| A14 | OBV > its 20-week SMA; close > VWMA 20 | 2 |
| A15 | volatility target: position = min(1, 60% / 12-week realised vol); the same × (close > SMA40) | 2 |

**Arm B: oscillator mean reversion (4), all assets.** Stochastic %K 14 < 20 → out at > 80; CCI 20 < −100 → > +100;
Bollinger %B < 0 → > 1; StochRSI < 0.2 → > 0.8.

**Arm C: BTC valuation and cycle rules (5), BTC only.** Mayer multiple (close / 200-day SMA) < 1 → out at > 2.4;
Mayer < 0.8 → > 2.4; MVRV (our own series, [[onchain-own-series-resume]]) < 1 → > 3.5; MVRV < 1.5 → > 3; close
≤ 1.1 × 200-week SMA → out at Mayer > 2.4 (from 2016, when the 200-week SMA exists).

## Verdict rule

Arms A and B share one family (30 rules) per asset: Holm and WRC are across those 30.

**SUPPORTED** only if all hold: BTC random-timing Holm p < 0.05; BTC timing alpha > 0 and WRC p < 0.05; ≥ 5 completed
BTC trades (waived for the two volatility-target rules, which are almost always partly invested); timing alpha > 0 in
≥ 3 of 4 BTC cycle windows; random percentile > 50 on ETH and XRP; timing alpha > 0 on ≥ 60% of panel coins with a
position. **NOT SUPPORTED** if the BTC percentile < 50, or BTC timing alpha < 0 and the panel median ≤ 0. Otherwise
INCONCLUSIVE. Only SUPPORTED rules open the holdout.

**Arm C cannot be SUPPORTED**: one asset, no replication, at most four cycles. It is reported with the same statistics
(Holm and WRC across its 5) and its ceiling is INCONCLUSIVE.

## Predictions (mine, before the run)

1. No rule SUPPORTED.
2. Arm A on BTC: most rules have timing alpha > 0 and random percentile > 85, like the MA rules; **no rule beats the
   simple MA** (BTC and panel together) by more than 5 pp/yr.
3. The slow rules (ROC 52, Donchian 52/26, Ichimoku cloud) do best on BTC; the fast ones (Heikin-Ashi, PSAR,
   Supertrend × 2) do worst.
4. Arm B: timing alpha < 0 on BTC for at least 3 of 4 (selling at overbought exits the trend); NOT SUPPORTED for them.
5. Arm C: MVRV < 1 → > 3.5 has 2–3 BTC trades, all winners, positive timing alpha; INCONCLUSIVE by construction.
6. Panel: every rule's median CAGR stays negative.

---

## Results
