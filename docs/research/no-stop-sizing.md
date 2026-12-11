# No stop, small size — PRE-DECLARED 2026-12-11 · RESULT: NOT SUPPORTED on the bot's trades

**Status: run 2026-12-11 (`f1d1b19` pre-declared, no amendments).** On the scanner / paper-bot shorts,
the stop earns **+0.198 per unit of worst-case risk against +0.014 without it** (Δ −0.18 [−0.34, −0.03],
1 of 11 half-years): NOT SUPPORTED. Per trade in percent of price the two are the same (+0.38% vs
+0.42%); the stop's value is that it sits ~15× closer than the worst 3-day move, so the same risk buys
~15× the position. On the app's setups both sides are INCONCLUSIVE. Results at the end.

**Nothing in "The test" or "The verdict rule" was written after seeing a result.** The predictions are
recorded before running, so a wrong one stays on the record as one.

Related: [[stop-width]], [[stop-target-joint]], [[break-even-stop]], [[cryptocred-battery]],
[[intraday-geometry-grid]], [[llm-selection-test]], [[tail-frequency-by-coin]], [[bounce-low-short]].

## What prompted this

User, after a YouTube video ("What Brokers Don't Tell You About Stop Losses"): *"He is saying not to use
a stop loss and basically to control your allocation and size of the trade"*, then *"Test it"*.

The claim: drop the stop, and control risk by making the position small enough that the worst move is
survivable. The vault has never tested the no-stop end. Stop width was measured at 2 / 3 / 4 ATR on
LONG (wider better, 10/10 periods) and 1 / 2 / 3 ATR on SHORT; break-even, trailing, close-only and time
stops were all immaterial. The claim is about **risk per trade**, so it cannot be judged on R (a
no-stop trade has no R) or on percent of price (that ignores the size difference). It is judged on
return **per unit of worst-case risk** at the same risk budget.

## The test

**Populations (both already exist; nothing is selected here):**

- **P1 — the scanner / paper-bot shorts (PRIMARY).** `llm_selection/proposals.pkl.gz`: every row the
  `/opportunities` logic would have proposed 2021-01 → 2026-06 (walk-forward out-of-fold SHORT head,
  EV floor, greed cancel; built for [[llm-selection-test]]). 57,921 SHORT rows, 23 symbols. The one
  population here with a measured edge (+0.19R net take-all). The bot's geometry: market entry at the
  4H close, 1 ATR stop, 5 ATR (5R) target, 72h.
- **P2 — the app's analysis setups (SECONDARY).** The envelope's tradable bars as [[break-even-stop]]
  defines them (`maxAllowed != FLAT`, aligned LONG or SHORT, `envelope_exports_ml/`), 24 symbols, at the
  shipped geometry: LONG 4 ATR stop @ 1.5R, SHORT 2 ATR stop @ 1.5R, 72h, market entry.

**Arms, all through `_payoff.simulate` (1.2.0, `anchor='bar_close'`, 0.171% round trip):**

| arm | stop | target | exit |
|---|---|---|---|
| **S** (incumbent) | the population's stop | the population's target (same ATR distance) | 72h |
| **N72** (PRIMARY challenger) | none | same target | 72h |
| **N720** | none | same target | 30 days |

The ONLY difference between S and N72 is the stop. "No stop" is `stop_atr = 1e4` (never reachable);
`_payoff`'s R is then in units of 10,000 ATR and is converted back to percent of price, exactly:
return % = oppR × stop_atr × atrPercent (net of the fee).

**Sizing at equal worst-case risk.** The risk budget is the same for every trade.
- S: the worst case is the stop. Return per unit of risk (RU) = R, i.e. `oppR`.
- N: the worst case is **W = the 99th percentile of the symbol's adverse excursion over the same
  holding horizon** (SHORT: highest high above the entry; LONG: lowest low below it; 72h for N72, 720h
  for N720), computed on **every** 4H decision time of that symbol, using only excursions whose
  window had ENDED before the signal's decision time, over the trailing 365 days (minimum 1,080
  values = 180 days; rows without W are dropped from every arm). RU = net return % / W %.

A trader following this sizes every no-stop position at budget / W instead of budget / stop distance.

**Statistic.** Per population and side: mean ΔRU = RU(N72) − RU(S), paired on the same rows. 95% CI
from a week-clustered bootstrap (decision week across all symbols, 2,000 draws, seed 11). Half-years
with ΔRU > 0. The same for N720 − S.

**Harness check, before any comparison is read:** the S arm on P1 must reproduce the population's
own `r_SHORT_5R` (correlation ≥ 0.99, mean within 0.01R). If it does not, the run stops.

## The verdict rule (per population × side, N72 vs S; N720 vs S judged the same way)

- **SUPPORTED** (no stop + sizing beats the stop): ΔRU CI lower bound > 0, AND ΔRU > 0 in ≥ 2/3 of
  half-years, AND the no-stop arm's realised P(RU < −1.1) ≤ 2% (the sizing actually held the worst case).
- **NOT SUPPORTED** (the stop is better per unit of risk): ΔRU CI upper bound < 0.
- **INCONCLUSIVE** otherwise.

**Fee-dilution clause, declared now because it can decide the reading.** A no-stop position is far
smaller, so its fee is far smaller per unit of risk. On a population whose net edge is negative, N
can "win" only because it trades less money. So the same ΔRU is also reported GROSS (fee-free); if net
and gross disagree in sign, the result is read as **fee dilution, not support for dropping the stop**.

## Reported, not judged

- Per trade in percent of price (no sizing): does removing the stop earn more per trade?
- Position size per 1% of risk: 1 / stop distance vs 1 / W (the capital the method lets you use).
- Tails: worst single trade in RU, P(RU < −1.1) and P(RU < −2), the worst week (mean RU of that
  week's trades).
- Robustness: W at the trailing MAX instead of the 99th percentile; S with 0.05R slippage on every
  stopped trade (the paper bot measured ~0.03R on majors, 0.144R on ADA); P1 restricted to the bot's
  four coins (BTC, ETH, SOL, XRP).
- Not modelled, stated: funding / basis carry (≈0.1% over 72h; up to ~1% over 30 days, in favour
  of shorts in most of 2021–25), and liquidation on a leveraged account (a no-stop position at
  budget / W is ~1× notional or less, so liquidation is not reached; that is the method's premise).

## What I expect (recorded before running)

1. **P1: NOT SUPPORTED, decisively.** S ≈ +0.19 RU; N72 under +0.05 RU, because W is several times
   the 1 ATR stop. ~80% confident.
2. W / stop distance ≈ 5–10× on P1 (W ≈ 10–25% on alts over 72h, BTC lower), so the no-stop
   position is 5–10× smaller per unit of risk.
3. Per trade in percent of price, N72 earns MORE than S on P1 (the 1 ATR stop cuts trades that later
   reach the target). ~55% confident; this is the part of his intuition that may be right.
4. N720 is worse than N72 in RU (W grows faster with the horizon than the return does).
5. P2 (near-zero edge): net ΔRU positive by fee dilution, gross ΔRU ≤ 0 → read as fee dilution.
6. Realised P(RU < −1.1) for N72 between 1% and 3% (a trailing 99th percentile underestimates the
   next regime's tail).

## Results (2026-12-11)

**Harness check passed:** the S arm reproduces the bot population's own `r_SHORT_5R` exactly (corr
1.0000, mean diff +0.0000R, 57,921 rows). Rows without 180 days of W history left every arm (P1 57,085;
P2 LONG 30,638; P2 SHORT 44,703).

**The worst case W, and what it does to size** (medians):

| | stop distance | W 72h | W / stop | position per 1% of risk: stop / no stop |
|---|---:|---:|---:|---|
| P1 bot shorts (1 ATR) | 2.45% | BTC 19%, others 35% | **14.9×** | 41% / **2.9%** of equity |
| P2 app LONG (4 ATR) | 13.2% | BTC 24%, others 36% | 2.6× | 8% / 2.9% |
| P2 app SHORT (2 ATR) | 5.3% | BTC 20%, others 35% | 6.8× | 19% / 2.9% |

W is in effect the trailing year's worst 3-day episode (1% of ~2,190 overlapping windows is one or two
episodes). Over 30 days it is 61% (LONG) to 121% (SHORT): a no-stop short held a month can be ~0.8% of
equity per 1% of risk.

**Primary: N72 vs S, per unit of worst-case risk (RU)**

| | RU stop | RU no stop | Δ [95% CI, week-clustered] | half-years Δ>0 | gross Δ | verdict |
|---|---:|---:|---|---:|---|---|
| **P1 bot shorts** | **+0.198** | +0.014 | **−0.184 [−0.335, −0.027]** | 1/11 | −0.256 [−0.408, −0.100] | **NOT SUPPORTED** |
| P2 app LONG | −0.014 | +0.015 | +0.029 [−0.013, +0.070] | 8/12 | +0.020 [−0.022, +0.062] | INCONCLUSIVE |
| P2 app SHORT | +0.005 | −0.002 | −0.006 [−0.075, +0.062] | 7/12 | −0.036 [−0.104, +0.032] | INCONCLUSIVE |

**N720 (no stop, up to 30 days) vs S:** P1 −0.192 [−0.353, −0.024], 1/11 → NOT SUPPORTED; P2 LONG
+0.049 [−0.007, +0.103], 9/12 → INCONCLUSIVE (closest to a pass, see survivorship below); P2 SHORT
−0.021 [−0.102, +0.052] → INCONCLUSIVE.

**Per trade in percent of price, no sizing** (net):

| | stop | no stop 72h | Δ | no stop 30d | stopped |
|---|---:|---:|---|---:|---:|
| P1 bot shorts | +0.383% | +0.418% | +0.035% [−0.432, +0.472] | +0.894% | 64% |
| P2 app LONG | +0.170% | **+0.547%** | **+0.377% [+0.206, +0.558]** | +2.805% | 17% |
| P2 app SHORT | −0.132% | −0.095% | +0.037% [−0.241, +0.297] | −0.244% | 41% |

**Tails of the no-stop arm** (the sizing's own test): at 72h P(RU < −1.1) 0.09–0.14%, worst trade
−1.6 to −2.8 RU. At 30 days the shorts broke through it: worst trade **−10.4 RU** (P1) and −7.5 RU
(P2 SHORT), P(RU < −2) 0.14–0.22%, and the worst week averaged **−2.0 / −2.3 RU** per trade against
−1.16 / −1.06 R with the stop. The stopped arm's worst trade was −1.43 R.

**Robustness (P1):** W at the trailing max −0.189 [−0.347, −0.025] (NOT SUPPORTED); **S with 0.05R
slippage on every stop −0.152 [−0.305, +0.007] and the bot's four coins only −0.128 [−0.280, +0.012]
cross zero by a hair (INCONCLUSIVE)**; the gross Δ stays clearly negative in every variant
(−0.21 to −0.26). P2 at the trailing max: unchanged readings.

## Reading

1. **On the trades the bot actually takes, the video's method costs ~93% of the profit at the same
   risk.** The stop does not hurt the trade (same % per trade with or without it); it lets the
   position be ~15× bigger for the same worst case. Dropping it and sizing for the worst 3-day move
   turns +0.20 RU into +0.01 RU. The primary verdict is NOT SUPPORTED; two robustness variants touch
   zero at the CI edge, none changes the point estimate's size or sign.
2. **His intuition is right about one thing, on longs:** the app's 4 ATR LONG stop cuts winners —
   +0.55% vs +0.17% per trade without it, CI clear, and +2.8% held 30 days. Per unit of risk that
   becomes +0.03 RU (72h) and +0.05 RU (30d, 9/12 half-years), neither CI clear. And the 24 coins are
   SURVIVORS (no LUNA, FTT, delisted tokens): holding longs without a stop is exactly the strategy that
   survivorship flatters most, so the 30-day long number is an upper bound.
3. **A short without a stop is the method's failure mode.** Sized for the trailing year's worst
   episode, a month-long short still lost 10× its "worst case" once and averaged −2 RU per trade in
   its worst week.
4. The fee-dilution clause did not decide anything: net and gross Δ agree in sign in every primary row.

## Predictions scored

1. P1 NOT SUPPORTED, N72 under +0.05 RU — **held** (+0.014), though "decisively" was too strong: two
   robustness variants touch zero.
2. W / stop 5–10× on P1 — **failed on magnitude**: 14.9×; W was 19% (BTC) / 35% (alts), above the
   10–25% I guessed.
3. N72 earns more per trade in % of price on P1 — **half**: right sign (+0.035%), CI ±0.45%.
4. N720 worse than N72 in RU — **2 of 3** (P2 LONG the exception).
5. P2: net Δ positive by fee dilution, gross ≤ 0 — **failed**: LONG positive both ways, SHORT negative
   both ways.
6. Realised P(RU < −1.1) for N72 1–3% — **failed**: 0.09–0.14%; the trailing 99th percentile of
   overlapping windows is the year's worst episode, more conservative than I thought. (At 30 days the
   tail did break through, on shorts.)

No code change. The bot's 1 ATR stop and the app's stops stay. `ml-training/no_stop_sizing.py`.
