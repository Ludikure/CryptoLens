# Pre-declared: direction after a golden cross or a death cross (daily SMA50 / SMA200)

**Status: PRE-DECLARED 2026-10-18. Results below are to be filled in after the commit that carries this
note; no conditional number has been computed yet.**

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

## Results

(to be written)
