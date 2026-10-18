# Pre-declared: direction after a golden cross or a death cross (daily SMA50 / SMA200)

**Status: DONE 2026-10-18. Pre-declared and committed at `53eb627`; no amendments. Result: of 10 cells,
5 NOT SUPPORTED and 5 INCONCLUSIVE, zero SUPPORTED, holdout not opened. The first bars after a cross lean
slightly AGAINST it (golden 4h 44% up); at 7 and 30 days the cross tracks the market's own drift (the
alt universe is up only 43% of 30-day windows) and nothing survives Holm. One thing learned about the
control: a "same regime" comparison at a month's horizon measures regime AGE, not the cross. No code change.**

Related: [[conditional-direction-search]] (46 states, S19–S22 regime continuation at chance),
[[indicator-regime-sweep]] (P7 daily EMA cross, inconclusive), [[regime-hold]] (the 200D as a holding
rule — the one thing near this that paid), [[edge-direction-primitive]] (`dEmaCross` rejected as a
primitive), [[edge-methodology]], [[rejected-hypotheses]].

User, 2026-10-18: *"did we test for direction after cross of death or golden cross? 24H and 72H or 4H?"*
then *"we should test them."*

## What this asks that has not been asked

The cross EVENT. Being in the regime (price above/below the 200D, EMA stacks, the app's `emaRegime`)
has been measured at 24h/48h/72h three times and sits within 2pp of the base rate. `dEmaCross` is a
price-vs-EMA20/50/200 count, not a 50/200 cross. [[regime-hold]] holds a position for months. Nobody
here has asked what the first bars, days and weeks after the 50-day average crosses the 200-day look
like — the most-watched trend signal in the retail canon.

## Definitions

- **Data:** `csv_exports_v14`, 77 crypto symbols, 4H rows, 2020-01 → 2026-06-29. Timestamps are the
  bar's OPEN and `price` is that bar's close (verified on BTC 2020-06-15/16). The **daily close** is the
  price of the 20:00 UTC row (the bar that closes at midnight). Each symbol's daily series is put on a
  full calendar so moving-average windows are calendar-aware; a day with no 20:00 row is missing.
- **Averages:** simple moving averages of the daily close, 50 and 200 days (≤ 2 / ≤ 10 missing days
  tolerated). Secondary, reported but not in the verdict: EMA50 / EMA200 on the same series.
- **Events:** **golden** = SMA50 > SMA200 today and SMA50 ≤ SMA200 the previous valid day; **death** =
  the reverse. Known at midnight UTC. Claim: golden → UP, death → DOWN.
- **Horizons:** 4h, 24h, 72h from the export's `fwdReturn4H/24H/72H` at the event row (percent, from
  the row's own close — the daily close), and **7d, 30d** from the daily series. The user asked for the
  first three; the last two are the horizons a 50/200 cross is normally said to speak to.
- **Correct** = sign of the forward return matches the claim (a zero return is incorrect). **Signed
  return** = forward return × claim sign; **net** = signed − 0.171 (round trip).
- **Clusters:** calendar weeks. Every CI is a week-cluster bootstrap (5,000 draws); p two-sided from
  the bootstrap, taken at the seed-median over 20 seeds (standing rule).
- **Cells:** 2 sides × 5 horizons = **10**. Holm across the 10 on the primary statistic.
- **Holdout:** the last 6 months (boundary t_max − 6 × 30.44 d = 2025-12-29, as in the sister notes),
  opened ONCE and only for cells that pass on development.

## Controls

1. **Base rate** (primary): P(correct) minus the base rate of the claimed direction over ALL valid
   daily-close bars of the same symbol × half-year. The 72h base rate leans down (48.4% up), so a death
   cross gets no credit for the market's own drift.
2. **Same regime, no cross:** P(correct) minus P(correct) over bars in the SAME regime (SMA50 above /
   below SMA200) more than 30 days after the latest cross, same symbol × half-year. This separates the
   moment of the cross from the regime it begins — the regime itself is already known to be at chance.

## Verdict rule, per cell

- **SUPPORTED:** Holm p < 0.05 on the base-rate excess AND the week-cluster CI lower bound of
  P(correct) > 0.50 AND the excess over the same-regime control has a CI lower bound > 0 AND mean AND
  median net signed return > 0 on development. Then the holdout is opened for that cell; it is
  **CONFIRMED** if P(correct) > 0.5 and net mean > 0 there, else **FAILED ON HOLDOUT**.
- **NOT SUPPORTED:** the CI upper bound of P(correct) is under 0.55 (the vault's direction bar is
  excluded).
- **INCONCLUSIVE** otherwise. Descriptively, a cell whose point estimate is within ±3pp of its base
  rate with the base rate inside the CI is reported as "at chance" — a description, not a verdict.

## Power, counted in clusters

A 50/200 cross happens roughly once or twice a year per coin: ~600–1,000 events in all, but they
cluster — when BTC crosses, most alts cross in the same fortnight — so the effective count is the
60–130 event-weeks per side. The week-cluster se on P(correct) will be ~3–5pp, a CI half-width of
6–10pp. Consequences, stated now: SUPPORTED needs a development hit rate near 58–60%; a true 52–55%
effect comes back INCONCLUSIVE; NOT SUPPORTED needs a point estimate at or under ~48%. For a coin flip
the honest expected verdict is INCONCLUSIVE with an "at chance" description, not NOT SUPPORTED.

## Also reported (descriptive, not verdicts)

By calendar year at 72h and 30d. Every cross on BTC, ETH, SOL and XRP with its 72h / 7d / 30d
return. The EMA50/200 version of the 10 cells. The mean cumulative return path for days 1–30 after a
golden and a death cross against the same-regime path.

## Predictions, recorded before running

1. 4h / 24h / 72h: P(correct) within 3pp of the base rate on both sides; no Holm p < 0.05.
2. 7d / 30d: golden has a positive mean with a median near zero and the base rate inside the CI;
   death at 30d sits at 52–56% P(down), carried by 2022 — INCONCLUSIVE.
3. The excess over the same-regime control is within ±3pp in every cell: the cross adds nothing to
   the regime it starts.
4. 600–1,000 events; 60–130 event-weeks per side.
5. Zero SUPPORTED; the holdout is not opened.
6. BTC has ≤ 10 crosses in the sample; more than half of its golden crosses are followed by a
   positive 30 days (the 2020–21 bull), which is the anecdote the signal's reputation rests on.

## Amendments

(labelled, if any)

## Results (2026-10-18)

77 symbols, 144,970 daily closes. Development (< 2025-12-29): **golden 360 events in 119 weeks, death 396
in 123**; holdout 13 / 10, not opened. Unconditional P(up) at the daily close on development: 4h 49.0% ·
24h 49.9% · 72h 49.0% · 7d 47.4% · **30d 43.2%** — this universe bleeds at a month (33% of 30-day
windows up in 2022, 32% in 2025).

| SMA50/200 | n | P(correct) [CI] | base | excess vs base [CI] | Holm | vs settled regime | net mean / median | verdict |
|---|---:|---|---:|---|---:|---|---|---|
| golden 4h | 360 | **0.439** [0.387, 0.497] | 0.496 | −0.057 [−0.108, −0.000] | 0.41 | −0.032 | −0.52% / −0.44% | NOT SUPPORTED |
| golden 24h | 360 | 0.519 [0.452, 0.585] | 0.510 | +0.010 | 1.00 | +0.012 | +0.00 / +0.33 | INCONCLUSIVE (at chance) |
| golden 72h | 360 | 0.481 [0.386, 0.572] | 0.507 | −0.027 | 1.00 | −0.002 | +0.55 / −0.33 | INCONCLUSIVE (at chance) |
| golden 7d | 360 | **0.417** [0.332, 0.498] | 0.506 | −0.089 [−0.172, −0.010] | 0.29 | +0.003 | +1.52 / **−2.62** | NOT SUPPORTED |
| golden 30d | 360 | **0.403** [0.309, 0.502] | 0.473 | −0.070 [−0.158, +0.020] | 0.81 | +0.169 [+0.056, +0.279] | +2.44 / **−6.75** | NOT SUPPORTED |
| death 4h | 396 | 0.460 [0.407, 0.514] | 0.504 | −0.044 | 0.80 | −0.036 | −0.02 / −0.27 | NOT SUPPORTED |
| death 24h | 396 | 0.457 [0.405, 0.509] | 0.500 | −0.043 | 0.80 | −0.007 | −0.15 / −0.59 | NOT SUPPORTED |
| death 72h | 396 | 0.500 [0.438, 0.561] | 0.520 | −0.020 | 1.00 | +0.018 | −0.09 / −0.15 | INCONCLUSIVE (at chance) |
| death 7d | 396 | 0.538 [0.457, 0.618] | 0.539 | −0.001 | 1.00 | +0.047 | +0.76 / +1.07 | INCONCLUSIVE (at chance) |
| death 30d | 395 | 0.638 [0.551, 0.715] | **0.600** | +0.038 [−0.035, +0.104] | 1.00 | +0.174 [+0.077, +0.263] | +2.22 / +6.74 | INCONCLUSIVE |

"Correct" = the cross's direction; "net" = signed return − 0.171%, positive means the cross's way.

**Reading.**
- **4h / 24h / 72h — the horizons asked about: at chance, leaning against the cross.** Three cells sit
  4–6pp UNDER their base rate (golden 4h 43.9% up, raw p 0.045; death 4h/24h 46% down). Best Holm 0.41.
  The first bars after a cross do not go the cross's way; they go slightly the other way, and not
  reliably enough to trade.
- **7d:** after a golden cross the next week is DOWN 58% of the time (−8.9pp vs base, raw p 0.029,
  Holm 0.29) with a median −2.6% and a mean +1.5% — a few continuations carry the mean. The death
  cross's 53.8% equals its base (53.9%).
- **30d:** golden → up 40% (base 47%), death → down 64% (base 60%). Both are the market's drift; the
  cross adds −7pp on one side and +4pp on the other, neither near Holm.
- **The settled-regime control at 30d (+17pp both sides) is NOT the cross — it is regime age.** By
  days since the cross, P(claimed direction) at 30d: bull regime 0.403 (day 0) · 0.412 (days 1–30) ·
  0.356 (31–90) · 0.331 (91–180) · 0.420 (180+); bear regime 0.638 · 0.614 · 0.569 · **0.458** (91–180,
  mean 30d **+9.0%**) · 0.596. The cross day is indistinguishable from the first month of its regime; the
  excess comes from months 2–6, when the regime decays — a 3–6-month-old bear regime rallies. This is
  the chase-into-extended-trend finding seen from the regime side.
- **The inversion worth noting:** at a month, the SMA50 > SMA200 regime has P(up) 33–42% at EVERY age,
  the bear regime 39–54%. In probability the daily 50/200 regime is anti-predictive on this universe;
  in means it is not (bull mean +1 to +4%, the right tail). Mean and median disagree in sign in 4 of
  the 10 cells.
- **EMA50/200:** the same picture; golden 7d moves from 41.7% to 52.7% with the definition — noise.
- **Mean path** (cross vs settled regime, % from the cross close): golden d1 +0.18 / +0.03, d3 +0.72 /
  +0.06, d7 +1.69 / +0.10, d30 +2.61 / +0.32; death d1 −0.02 / +0.12, d3 −0.08 / +0.34, d7 −0.93 / +0.85,
  d30 −2.39 / +4.40. The means go the cross's way on both sides; the medians do not (golden).

**The four coins the user trades (descriptive, whole sample, 30d after the cross):** BTC 11 crosses —
golden up 3 of 5 (+28, −12, +10, +37, −9), death down 4 of 6. ETH 11 — death crosses were followed by
30d UP in 4 of 6 (2021-08 +47%). SOL 11 — death crosses followed by 30d up in 5 of 6 (+63%, +56%).
**XRP 18 — every one of its 9 golden crosses was followed by a down 30 days (−1 to −31%), and 6 of 9
death crosses by an up one (+87% in 2021-07).** Post-hoc, one coin, n = 18: an anecdote, recorded
because it is the opposite of the signal's reputation.

**Predictions scored.** 1 mostly held (no Holm; three cells beyond 3pp, all against the cross). 2 half:
golden's mean is positive but the median is −2.6% / −6.8%, not near zero; death 30d reads 63.8%
against a 60% base (the +4pp I meant, at a level I did not foresee). **3 FAILED at 30d** (+17pp both
sides) for the reason above — the pre-declared control was mis-specified at a month's horizon, and that
is recorded as a rule in [[edge-methodology]], not re-worded here. 4 held (756 events, 119/123
weeks). 5 held. 6: BTC had 11 crosses, not ≤ 10; 3 of 5 golden up at 30d, held.

**Verdict:** the golden/death cross carries no direction at 4h, 24h or 72h, and at 7–30 days it carries
the market's drift and a slight lean against itself. Nothing ships. `ml-training/ma_cross_direction.py`;
outputs `flow_data/ma_cross_cells.csv`, `ma_cross_events.csv`.
