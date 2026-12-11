# No stop, small size — PRE-DECLARED 2026-12-11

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
