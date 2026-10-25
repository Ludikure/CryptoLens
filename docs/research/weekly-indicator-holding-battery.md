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

Run 1, 2026-10-25, `flow_data/weekly_battery_run1.txt` (fee 0.0855%/side); robustness `weekly_battery_fee025.txt`.

**Amendment A1 (made after a crash, before any result was read):** NEAR's panel file ends 2024-08 with gaps and has
102 complete weeks, so under a year remained after the 80-week warm-up and the shift null could not be drawn. Panel
coins with < 365 window days are skipped; NEAR is the only one. The panel is 23 coins.

**0 of 35 SUPPORTED.** Arms A+B: 24 INCONCLUSIVE, 6 NOT SUPPORTED (the volatility target alone and all four oscillator
rules). Arm C: 2 INCONCLUSIVE (its ceiling), 3 NOT SUPPORTED. Holdout not opened.

The window is shared and longer than the parent's (80-week warm-up): BTC from 2013-03 (B&H +79.7%/yr), ETH from
2017-12 (+24.1%), XRP from 2018-07 (+20.1%), panel from 2021-07 or later (**B&H median −37.9%/yr, negative on 17 of 23**).
The reference close > SMA40 scores +23.5%/yr timing alpha on BTC here.

### BTC: the trend family again, and two rules a little better than the moving average

| BTC 2013-03 → 2025-12 | CAGR | Sharpe | max DD | invested | trades | timing alpha | random % | Holm | cycles (alpha/yr) |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---|
| B&H | +79.7% | 0.74 | −85% | 100% | | 0 | | | |
| close > Hull MA 20 | +77.7% | 0.96 | −77% | 54% | 58 | **+25.7%** | 99.1 | 0.28 | +46 / +16 / +28 / +3 |
| Coppock rising | +70.4% | 0.85 | −70% | 50% | 37 | +23.9% | 98.4 | 0.45 | +46 / +7 / +27 / +13 |
| vol target × close > SMA40 | +78.8% | **1.14** | **−55%** | 59% | 17 | +23.8% | 98.9 | 0.32 | +38 / +17 / +25 / +7 |
| REF close > SMA40 | +90.0% | 0.94 | −71% | 69% | 17 | +23.5% | 98.2 | ref | +35 / +22 / +24 / +5 |
| Supertrend 10×3 | +79.5% | 0.91 | −71% | 60% | 7 | +23.2% | 97.2 | 0.71 | |
| Heikin-Ashi green | +70.8% | 0.87 | −77% | 56% | 76 | +20.7% | 96.7 | 0.80 | |
| ROC 52 > 0 | +72.0% | 0.75 | −86% | 76% | 9 | +9.9% | 83.2 | 1.00 | |
| Donchian 52/26 | +56.1% | 0.65 | −81% | 64% | 5 | +7.2% | 79.3 | 1.00 | |
| vol target 60% alone | +62.4% | 0.79 | −78% | 85% | | −1.5% | 35.0 | 1.00 | |
| Stochastic < 20 → > 80 | +3.5% | 0.08 | −81% | 38% | 11 | −18.8% | 7.0 | 1.00 | |
| CCI < −100 → > 100 | +4.6% | 0.11 | −82% | 40% | 9 | −19.1% | 3.9 | 1.00 | |

- 21 of the 26 arm-A rules sit at the 85th–99th random-timing percentile with +10% to +26%/yr timing alpha. **WRC
  across the 30: p 0.108** (the parent's 32 MA/RSI rules gave 0.035 in a shorter window); best Holm 0.28.
- **The slow rules are the weakest trend rules**, not the strongest: ROC 52, Donchian 52/26, TRIX, Ichimoku Tenkan >
  Kijun. The fast, responsive ones (Hull MA, Coppock turning, Heikin-Ashi, SAR) do as well as or better than SMA40.
- **Every oscillator mean-reversion rule loses** (−4% to −19%/yr): selling at overbought exits the trend.
- **Volatility targeting alone earns no timing alpha** (−1.5%); combined with SMA40 it has the best Sharpe (1.14) and
  drawdown (−55%) of the battery at the same timing alpha. That is a sizing effect, not a timing one.

### Replication: one rule passes every replication leg

| | BTC | ETH | XRP | panel: coins alpha > 0 | panel median alpha | panel median CAGR (B&H −37.9%) | coins CAGR > 0 |
|---|---:|---:|---:|---:|---:|---:|---:|
| close > Hull MA 20 | 99.1 | 97.5 | 83.7 | **78%** | **+15.4%** | −2.1% | 48% |
| Coppock rising | 98.4 | 60.7 | **2.5** | 78% | +14.9% | **+3.2%** | 57% |
| Heikin-Ashi green | 96.7 | 94.8 | 84.1 | 74% | +6.0% | +1.7% | 52% |
| REF close > SMA40 | 98.2 | 73.3 | 62.5 | 22% | −10.5% | −16.5% | 13% |
| Supertrend 10×3 | 97.2 | 46.9 | 5.1 | 22% | −14.5% | −19.1% | 17% |

(random-timing percentiles for BTC / ETH / XRP)

- **close > Hull MA 20 passes all three replication legs** (ETH and XRP above 50, 78% of panel coins with positive
  timing alpha) and is positive in 4 of 4 BTC cycle windows. It fails SUPPORTED only on the multiple-testing legs:
  Holm 0.28, WRC 0.11. It is the nearest any weekly rule has come.
- **Heikin-Ashi green also passes every replication leg** (its BTC Holm 0.80). Both are fast rules that leave a falling
  coin within a few weeks.
- **On the falling panel, the slow rules are the worst**: SMA40, ROC 26/52, Supertrend 10×3, TRIX, Ichimoku cloud all
  have median timing alpha −10% to −21%. Three rules have a median CAGR at or above zero where B&H lost 38% a year
  (Coppock rising +3.2%, Heikin-Ashi +1.7%, Bollinger breakout 0.0%).
- The panel is one period (2021-07 → 2025-12: a bear, a recovery, a second decline), so 78% of 23 coins is closer to
  one regime seen 23 times than to 23 tests.
- XRP's best rule is StochRSI < 0.2 → > 0.8 (+47.7%/yr, Holm 0.00 on XRP alone). It is −4% on BTC, −2% on ETH and −0.9%
  on the panel: one coin's path.

### Arm C: BTC valuation rules

| | trades (entry → exit) | timing alpha | random % |
|---|---|---:|---:|
| close ≤ 1.1 × 200-week SMA → out at Mayer > 2.4 | 2015-08 $210 → 2017-12 $11,613; 2018-12 $3,497 → 2021-01 $32,006; 2022-06 $20,555 → open | +24.0% | 97.8 |
| MVRV < 1 → out at > 3.5 | 2014-10 $329 → 2017-06 $2,667; 2018-11 $3,727 → 2021-02 $47,943; 2022-06 $20,555 → open | +9.0% | 77.5 |
| Mayer < 1 → out at > 2.4 | 2014-03 $455 → 2017-12; 2018-03 $8,597 → 2021-01; 2021-05 $38,840 → open | −8.8% | 10.7 |

Every trade is a winner (as with weekly RSI < 30), and the 200-week rule's timing alpha matches the best trend rule.
Two completed trades each; WRC across the 5 p 0.070. The 200-week rule's first window is negative only because the
average did not exist before 2016 and the rule sat in cash. **The Mayer rules lose**: Mayer < 1 recurs in mid-cycle
dips (2014-03, 2018-03, 2021-05), and the third entry rode the whole 2022 bear.

### Fees

At 0.25% per side: still 0 SUPPORTED; BTC WRC 0.146. close > Hull MA 20 keeps +24.2%/yr on BTC, +31.0% on ETH, +14.8%
on XRP and +13.9% panel median, and still passes every replication leg; Heikin-Ashi (76 BTC trades) loses 2 pp; Coppock
rising's panel median CAGR falls to +1.6%. The fast rules survive the higher fee.

### Predictions

1. No rule SUPPORTED — **held.**
2. Most arm-A rules positive with random percentile > 85 on BTC (21 of 26) — **held**; "no rule beats the simple MA
   by > 5 pp on BTC and the panel together" — held as worded, but **two rules beat it on both** (Hull MA +2.3 / +25.8
   pp, Coppock rising +0.4 / +25.4 pp), which I did not expect.
3. Slow rules best, fast rules worst — **failed, reversed.**
4. Arm B negative on BTC for ≥ 3 of 4 — **held** (4 of 4).
5. MVRV < 1 → > 3.5: 2–3 BTC trades, all winners, positive alpha, INCONCLUSIVE — **held.**
6. Every panel median CAGR negative — **failed** (Coppock rising +3.2%, Heikin-Ashi +1.7%).

### Reading

The user's sense that weekly is unexplored was half right. Momentum, channels, DMI, Ichimoku, SAR, Supertrend, Aroon,
TRIX, KST, OBV and band breakouts all land where the moving averages landed: timing alpha on BTC, nothing that clears
the correction across the family. The new information is **which kind of trend rule carries over**. Fast rules that
leave within weeks (Hull MA 20, Heikin-Ashi) replicate on ETH, XRP and the falling alts; the slow ones that won the
"buy-and-hold" comparison on BTC (SMA40, 52-week momentum) are the worst on coins that fell. close > Hull MA 20 is the
first weekly rule to pass every replication leg; it fails only the multiple-testing legs, after 30 rules here and
~100 weekly rules across the four notes. **Lead, not finding.** The honest next test is forward: it is one rule,
fixed now, and the holdout (2025-12-29 →) is ten months.
