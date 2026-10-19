# Pre-declared: "gaps get filled" — the CME weekend gap and the fair-value gap (G1)

**Status: DONE 2026-10-18. Pre-declared at `5e40c4f`; one labelled amendment (a descriptive mark-out added
after the run was read; no verdict depends on it). Result: weekend gaps DO get touched again sooner than
same-size weekday moves — +10pp at 72h on BTC and ETH, CIs clear — and by 7 days the difference is gone
on BTC (+1.7pp) and under the bar on ETH (+7.1pp); fading the gap loses −0.19 to −0.34R; the close-to-close
mark-out is no different from a weekday's. Fair-value gaps are touched again 75–78% of the time within
72h, and so is a level the same distance away on a matched bar: excess 0.0 / +1.0pp. Zero SUPPORTED. One
lead under the bar: a resting limit at a BULLISH FVG midpoint nets +0.038R per opportunity, +0.036R
[+0.006, +0.067] over the matched random limit, 8/12 half-years.**

Related: [[ta-canon-coverage]] (G1), [[level-chart-lines]] (the same-distance random control),
[[channel-rail-fade]] (limits at visible levels lose), [[level-daily-close]], [[edge-methodology]].

User: *"ok, run it."* — after the canon review found the gap claims to be the most-repeated crypto TA
claims with no vault entry. Schabacker (1930) named the gap types; Nison's "windows become support";
the ICT canon's fair-value gap; the "95% of CME gaps fill" folklore (no sourced study exists).

## Common

- **Data:** `vision_backfill/klines_long/`, 24 symbols, hourly OHLC, 2020-01-01 → 2026-07-31.
  Development < **2025-12-29** (the sister notes' boundary); the holdout is opened ONCE, only for a
  cell that passes on development.
- **Clusters:** calendar weeks; every CI a week-cluster bootstrap (5,000 draws; joint resampling for
  differences). Fee 0.171% round trip. Both claims are "price returns to a level" claims, so both are
  judged against **what price does at a level of the same size that nobody is watching**.

## G1a — the CME weekend gap (BTC primary; ETH replication)

- **Gap:** CME trades Sun 17:00 → Fri 16:00 America/Chicago. Spot proxy: `P_close` = BTC spot close of
  the hourly bar ending Fri 16:00 CT; `P_open` = spot close of the bar ending Sun 17:00 CT (DST
  handled by the zone). gap = P_open / P_close − 1. **Caveat stated now:** the futures gap is the spot
  weekend move plus the basis change; the spot proxy measures the weekend move, which is what the
  gap IS; the basis term is a few bp.
- **Fill:** after the reopen bar, price trades back to `P_close` (gap up: a later low ≤ P_close; gap
  down: a later high ≥ P_close) within **24h, 72h, 7d, 30d**. Reported for all gaps and for |gap| ≥ 0.5%.
- **Control:** weekday pseudo-gaps of the same 49-hour span: Mon → Wed, Tue → Thu, Wed → Fri, each
  16:00 → 17:00 CT, fill measured identically from the span's end. Excess = weekend fill rate −
  control fill rate **within |gap| bins** (<1%, 1–2%, 2–4%, >4%), pooled with the weekend bin weights.
- **Trade:** fade the gap at the reopen close (short a gap up, long a gap down), target = the fill,
  stop = 1 × |gap| beyond the reopen, 72h time stop at the mark; net of fee; same on the controls.
- **Verdict:** SUPPORTED if at 7d the excess ≥ +10pp with CI lower bound > 0 AND the fade's net mean
  and median R > 0. NOT SUPPORTED if the excess CI upper bound < +5pp. INCONCLUSIVE otherwise.
- **Power:** ~310 development weekends; fill rates near 70% give an excess se ≈ 3.5pp (CI ± 7pp). A
  +10pp effect is detectable; a true ZERO lands INCONCLUSIVE with "at the control's rate" — stated now.
  ETH shares the weeks, so it replicates the sign, not the power.

## G1b — the fair-value gap (24 symbols, 4H)

- **Object:** 4H bars from the hourly series on the 00:00 UTC grid (`CB.to_4h`). Bullish FVG at bar i:
  `low[i+1] > high[i−1]` with gap ≥ 0.1 ATR(14); bearish mirror. Zone = [high[i−1], low[i+1]];
  **consequent encroachment (CE)** = the zone midpoint; formation = the close of bar i+1.
- **Fill:** after formation, a touch of the CE within **6 / 18 / 42 / 180 bars** (24h / 72h / 7d / 30d);
  full fill = a touch of the far edge, reported alongside.
- **Control:** bars with no FVG in the same symbol × half-year × r1 bin × r6 bin (signed in the FVG's
  direction, `CB.R1_EDGES / R6_EDGES`, cells ≥ 5 bars), with a level at the SAME relative distance
  from the close as the event's CE. Control touch rates are precomputed on a distance grid and
  interpolated at each event's distance. Excess = FVG touch − matched touch.
- **Trade (the ICT entry):** resting limit at the CE after formation, `_payoff` 1.2.0 `entry_mode='limit'`,
  wait 72h, hold 72h, 2 ATR stop, 6 ATR target, per OPPORTUNITY (unfilled = 0), vs the same limit at
  the same depth on the matched bars (the control [[channel-rail-fade]] used).
- **Verdict:** SUPPORTED if the 72h CE-touch excess ≥ +5pp with CI lower bound > 0 AND the limit
  trade's oppR mean > 0 and exceeds the control's with CI lower bound > 0. NOT SUPPORTED if the
  excess CI upper bound < +2pp. INCONCLUSIVE otherwise.
- **Power:** FVGs of ≥ 0.1 ATR are a few percent of 4H bars → thousands per side over ~310 weeks;
  CI on the excess ≈ ± 3pp; NOT SUPPORTED is reachable.

## Predictions, recorded before running

1. CME: raw fill within 7d 65–80% for |gap| ≥ 0.5%, the "95%" figure reached only at 30d and only
   because every level near price is eventually revisited; the size-matched weekday control fills
   within ± 5pp of it at every horizon; the fade trade nets ≈ −fee. Verdict INCONCLUSIVE at zero.
2. FVG: CE touched within 72h in 55–70% of cases; the matched control within ± 3pp; the limit trade
   at the CE −0.03 to −0.08R per opportunity and no better than the matched limit, as every visible
   level has scored. Verdict NOT SUPPORTED or INCONCLUSIVE at zero; zero SUPPORTED cells.
3. Fill rates fall monotonically with |gap| size in both arms alike.

## Amendments

- **A1 (2026-10-18, after the pre-declared run was read; descriptive only):** added the plain close-to-close
  mark-out TOWARD the fill at 24h / 72h / 7d with no stop, weekend vs weekday, because the fade trade's
  loss could have been its stop rather than the direction. No verdict uses it. `--cme-only` re-runs G1a.

## Results (2026-10-18)

### G1a — CME weekend gap (spot proxy), development, |gap| ≥ 0.5%

| | BTC weekend (n 213) | BTC weekday ctrl (n 815) | size-matched excess | ETH weekend (n 245) | ETH ctrl (n 853) | excess |
|---|---:|---:|---|---:|---:|---|
| filled within 24h | 48.8% | 26.6% | **+9.5pp** [+2.9, +15.9] | 49.0% | 29.7% | **+10.4pp** [+4.7, +16.1] |
| within 72h | 66.2% | 42.6% | **+10.3pp** [+4.3, +16.2] | 66.1% | 46.2% | **+10.5pp** [+4.8, +16.0] |
| **within 7d (verdict horizon)** | 74.6% | 61.8% | **+1.7pp** [−4.1, +7.5] | 77.6% | 62.8% | **+7.1pp** [+2.0, +12.1] |
| within 30d | 86.4% | 77.7% | +1.7pp [−2.7, +6.1] | 85.7% | 77.7% | +3.1pp [−1.3, +7.1] |
| median time to fill (of those filled in 7d) | 17h | 39h | | 15h | 28h | |
| fade trade, net R (mean / median / win) | **−0.335** / −1.05 / 40% | −0.108 / −0.10 / 47% | | **−0.185** / −1.01 / 46% | −0.094 / −0.11 / 48% | |
| mark-out toward the fill, 72h, no stop (A1) | −0.42% (median +0.10) | −0.38% | −0.05 [−0.91, +0.81] | −0.06% | −0.40% | +0.34 [−0.67, +1.38] |

All gaps (no size floor): BTC fills 59 / 74 / 81 / 90% at 24h / 72h / 7d / 30d; the raw "95%" is not
reached at 30 days. By size at 7d (weekend / weekday): <1% 0.88 / 0.94 · 1–2% 0.82 / 0.79 · 2–4% 0.63 /
0.64 · >4% 0.54 / 0.39 (n 35). By year the weekend 7d fill runs 72–92% with no trend.

**Reading.** The folklore has a true half and a useless half. True: after a weekend the first days of
the week revisit the Friday close more often than a weekday move of the same size — about ten points
more within 72 hours, on both coins, CIs clear. A thin weekend move has a reverting component in its
PATH. Useless: by a week the difference is 2 points on BTC (not significant) and 7 on ETH (under the
+10 bar); the close-to-close mark-out is no different from a weekday's (the mean even runs with the
gap, the median against it — the fat-tail split again); and fading the gap with a stop at one gap-width
loses 0.2–0.3R because the stop is hit before the fill in most of the cases that do fill. Verdict rule:
**INCONCLUSIVE on both coins** (the 7d excess is under +10pp and the fade loses). The ETH 7d CI clears
zero; it is reported as a fact under the bar, not a result.

### G1b — fair-value gap, 24 symbols, 4H, development

39,551 FVGs of ≥ 0.1 ATR (20,116 bullish, 19,435 bearish), 313 weeks; median CE distance 2.0% of
price, median gap 1.1%.

| | bull CE touch | matched level | excess | bear CE touch | matched | excess |
|---|---:|---:|---|---:|---:|---|
| within 24h | 63.7% | 63.2% | +0.4pp [−1.5, +2.3] | 61.5% | 60.0% | +1.5pp [−0.6, +3.6] |
| **within 72h** | 78.1% | 78.2% | **−0.0pp** [−1.8, +1.7] | 75.3% | 74.3% | **+1.0pp** [−1.0, +3.0] |
| within 7d | 85.8% | 85.9% | −0.0pp | 83.6% | 82.6% | +0.9pp |
| within 30d | 93.1% | 92.9% | +0.1pp | 91.5% | 91.1% | +0.4pp |
| full fill (far edge) within 72h | 71.4% | | | 68.3% | | |

| limit at the CE, wait 72h, hold 72h, 2 ATR / 6 ATR, per opportunity | n | filled | oppR | CI | half-yrs+ | matched random limit | FVG − matched |
|---|---:|---:|---:|---|---:|---:|---|
| bullish FVG, LONG | 20,072 | 76% | **+0.038R** | [−0.018, +0.094] | **8/12** | +0.002R | **+0.036R** [+0.006, +0.067] |
| bearish FVG, SHORT | 19,374 | 74% | −0.010R | [−0.067, +0.043] | 3/12 | −0.020R | +0.010R [−0.020, +0.041] |
| both | 39,446 | 75% | +0.015R | [−0.012, +0.041] | 6/12 | −0.009R | +0.024R [+0.003, +0.046] |

**Reading.** "FVGs get filled" is numerically true — three in four are revisited within three days,
nine in ten within a month — and it is exactly as true of a price the same distance away from a bar
with the same displacement that has no gap in it. The FVG is not a level. **Verdicts: bull NOT
SUPPORTED, bear INCONCLUSIVE** (the touch excess upper bounds are +1.7 and +3.0pp against a +2pp bar).
The one thing in this test worth remembering is the trade, not the level: a resting LONG limit at the
midpoint of a bullish FVG nets +0.038R per opportunity, positive in 8 of 12 half-years, and beats the
depth-matched random limit by +0.036R with a CI clear of zero — the first visible-level limit in this
vault that has not lost to its control (the rails lost −0.08R to theirs, [[channel-rail-fade]]). Its
absolute CI includes zero and its bearish mirror is at zero, so it is a **lead under the bar**. The
post-hoc reading, flagged as such: a bullish FVG midpoint is the middle of a strong up bar's range, so a
limit there is a mechanical pullback-into-an-impulse entry — Grimes' template (G4) — and should be
tested as that, not as a gap.

### Predictions scored

1. CME: raw 7d fill 65–80% — held (75 / 78%); "95%" only at 30d — held, not even then (86%); control
   within ±5pp at every horizon — **failed at 24h and 72h** (+10pp, CIs clear), held at 7d and 30d on
   BTC; fade ≈ −fee — the fade lost far more than the fee (−0.19 to −0.34R); verdict INCONCLUSIVE — held.
2. FVG: CE touched within 72h in 55–70% — slightly under (75–78%); matched within ±3pp — held;
   limit at the CE −0.03 to −0.08R and no better than the matched limit — **failed on the bullish side**
   (+0.038R, +0.036R over the control); zero SUPPORTED — held.
3. Fill falls with |gap| in both arms alike — held (0.88 → 0.54 and 0.94 → 0.39).

`ml-training/gap_fill_myths.py`; outputs `flow_data/g1_cme_gaps.csv`, `g1_fvg_events.csv`, `g1_fvg_trades.pkl`.
