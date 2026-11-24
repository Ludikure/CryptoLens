# Pre-declared: shorting after a bounce off a fresh 90-day low

**Status: DONE 2026-11-23. Pre-declared and committed at `fd6558a`; no amendments. Result:
INCONCLUSIVE. Development (2020–2025) passed every SUPPORTED criterion: shorts after a bounce off a
fresh 90-day low −0.22R vs −0.00R for other shorts, all 24 coins negative, 9 of 11 half-years, 9 of
9 grid cells. The one holdout look (2026 H1, 21 weeks) did not confirm: +0.14R [−0.41, +0.83]. All
five of my predictions failed. No change to the paper bot.**

Related: [[live-validation]] (the paper trader), [[flow-presample-h3-h4]] (H3: price recovers after
a liquidation cascade, the most consistent directional lead here), [[conditional-direction-search]],
[[edge-methodology]], [[rejected-hypotheses]].

User, 2026-11-23, after reviewing the paper trader: *"I feel like entering a short after a price
bounced after 90 day low is unrealistic. It costed paper both $1200 in a few trades."* Then *"Yes,
set it up."*

## Where the hypothesis came from (disclosed)

Two looks happened before this note, and both are outside the data below (the hourly archive ends
2026-07-31):

1. **The paper trader's 30 trades (Sep 11 → Nov 18, 2026).** Seven shorts came within ~4 days of
   the coin's 90-day low: three were stopped (SOL Nov 16, XRP Nov 17, XRP Nov 18: −$816) and four
   won (ADA Nov 12, ADA Nov 17, SOL Nov 18, BTC Nov 18: +$2,348). With a "low within 3 days" cut the
   matching trades lost $652; with 7 days, +$15.
2. **A take-all short on Coinbase 1h data, 5 coins, same weeks** (1 ATR / 5R / 72h, my own simulator,
   not `_payoff`): state (low ≤ 7 days, bounce ≥ 2 ATR) +1.08R per bar vs +0.25R for every other bar,
   84 bars. That is the OPPOSITE of the hypothesis, in one bear phase.

Neither look touched 2020 → 2026-07.

## The question

Does a SHORT entered after the price has bounced off a fresh 90-day low do worse than other shorts,
badly enough that the paper bot should skip it?

## Definitions

- **Data:** `vision_backfill/klines_long`, 24 symbols, hourly → 4H on the UTC grid (complete bars
  only, `_canon_common.bars4h`). **Development** 2020-01 → 2025-12-28; **holdout** 2025-12-29 →
  2026-07-31, opened once and only if development returns SUPPORTED.
- **Trade (the paper bot's structure):** `_payoff` 1.2.0, `side='SHORT'`, `anchor='bar_close'`,
  `entry_mode='market'` at the 4H close, `stop_atr=1.0`, `tp_atr=5.0` (5R), `hold_h=72`,
  `fee_pct=0.171`, no break-even. ATR = 14-bar mean true range on 4H (`_canon_common.atr`). Every
  4H close is an opportunity (take-all); the statistic is net `oppR`.
- **State at a 4H close:** the trailing 90-day low (540 contiguous 4H bars, this bar included; a
  hole in the series voids the state) was set within the last **D** days, and the close is at least
  **B × ATR** above that low.
- **Primary cell:** D = 7 days, B = 2 ATR. **Grid (plateau check, not judged per cell):** D ∈ {3, 7,
  14} × B ∈ {1, 2, 3}.
- **Rest:** every other development 4H close with a valid state on the same symbols.
- **Clusters:** calendar weeks; every CI is a week-cluster bootstrap (5,000 draws); state − rest
  resamples weeks jointly.

## Statistics

1. **E_state:** mean net R of the state's shorts, with CI, median and target-hit share.
2. **Δ = E_state − E_rest**, with CI.
3. Half-years with ≥ 20 events: count with E_state < 0.
4. The bot's five tradable coins (BTC, ETH, SOL, XRP, ADA): E_state and its sign.
5. Grid: number of the 9 cells with E_state < 0.
6. Reported, not in the verdict: **control 2**, state minus the momentum-matched cell expectation
   (symbol × half-year × 1-bar × 6-bar return in ATR, signed for SHORT; the canon batteries'
   control), which asks whether the 90-day-low context matters beyond the bounce's momentum;
   **control 3**, shorts after a fresh low with NO bounce (< 1 ATR) — shorting at the low instead.

## Verdict (bar: 0.10R per skipped trade)

- **SUPPORTED** (the bot should skip these shorts): E_state CI upper bound < 0 **and** Δ ≤ −0.10R
  with CI upper bound < 0 **and** E_state < 0 in ≥ 2/3 of qualifying half-years **and** E_state < 0
  on the five bot coins **and** ≥ 7 of 9 grid cells negative. Then the holdout, once: E_state < 0
  confirms; otherwise the result is INCONCLUSIVE.
- **NOT SUPPORTED:** E_state CI lower bound > −0.10R — skipping these shorts cannot be shown to save
  even 0.10R per trade (this includes a state that does better than zero, where skipping would cost).
- **INCONCLUSIVE:** anything else.

## Power (computed before any state outcome was read)

19,700 development state events in **139 weeks** across 24 symbols (fresh 90-day lows cluster in
market-wide sell-offs). Width from a placebo — the state's rows moved by ±1–3 years, one offset for
every symbol, so the week clustering is kept and the outcomes say nothing about the state: **95% CI
half-width ≈ 0.25R** (0.20–0.29). MDE at 80% power ≈ 0.36R. So:

- SUPPORTED needs the state's shorts to lose at least ~0.25R each on average;
- NOT SUPPORTED needs them to make at least ~+0.15R;
- anything between returns INCONCLUSIVE, and that is the most likely outcome. It would mean the
  data cannot justify a rule either way, not that there is no effect.

## Predictions (mine, before running)

1. INCONCLUSIVE overall.
2. Δ > 0 on development: fresh 90-day lows mark bear phases, where shorts do better than average
   (the sign the Sep–Nov 2026 look showed).
3. Control 2 near zero (|Δ vs matched| < 0.10R): the context adds nothing beyond momentum.
4. Control 3: shorting AT the low (no bounce) does worse than shorting after the bounce.
5. The half-years do not agree in sign.

## What would change

Only SUPPORTED plus a confirming holdout would justify a gate in the paper bot, and that gate would
be a separate decision for the user. Any other verdict leaves the bot's entry rule as it is.

`ml-training/bounce_low_short.py` (`power` / `dev` / `holdout`).

## Results

### Development, 2020-01 → 2025-12-28 (24 symbols)

| | n | weeks | mean net R | 95% CI | median | target hit |
|---|---:|---:|---:|---|---:|---:|
| **state** (low ≤ 7d, bounce ≥ 2 ATR) | 19,700 | 139 | **−0.216** | [−0.349, −0.077] | −1.04 | 5.7% |
| rest | 240,742 | | −0.001 | | −1.05 | 10.4% |
| **state − rest** | | | **−0.215** | [−0.350, −0.075] | | |

| criterion | needed | got |
|---|---|---|
| E_state CI upper < 0 | yes | −0.077 ✔ |
| Δ ≤ −0.10R, CI upper < 0 | yes | −0.215, −0.075 ✔ |
| half-years negative (≥ 20 events) | ≥ 8 of 11 | **9 of 11** ✔ (2022H2 +0.04, 2025H2 +0.08) |
| bot's 5 coins negative | yes | −0.214 [−0.384, −0.048] vs rest −0.057 ✔ |
| grid cells negative | ≥ 7 of 9 | **9 of 9** (−0.14 to −0.25R) ✔ |

**Development verdict: SUPPORTED.** Diagnostics run after the verdict, before the holdout,
development only: all 24 symbols negative (−0.05 to −0.59R); leave-one-symbol-out −0.20 to
−0.23R; excluding ICP's flat-filled 2022 stretch changes nothing (−0.216).

- **Control 2**, state minus the momentum-matched cell: **−0.258R** [−0.393, −0.115]. The 90-day-low
  context matters beyond the bounce's own momentum.
- **Control 3**, shorting a fresh low with no bounce (< 1 ATR): **+0.305R** (n 2,709). Shorting AT the
  low paid; shorting after the bounce lost.
- **Mechanism:** the stop is hit equally often (67.6% vs 67.5%). What differs is the target: 5.7% vs
  10.4%. After a bounce, the 5R target sits beyond the fresh low, and price rarely gets there within
  72h.

### Holdout, 2025-12-29 → 2026-07-28 (one look)

| | n | weeks | mean net R | 95% CI | target hit |
|---|---:|---:|---:|---|---:|
| state | 3,403 | 21 | **+0.143** | [−0.405, +0.834] | 10.9% |
| rest | 25,830 | | +0.077 | | 10.6% |
| state − rest | | | +0.066 | [−0.393, +0.637] | |

Bot's 5 coins +0.134R (rest +0.078); 10 of 23 symbols negative. **Not confirmed → final verdict
INCONCLUSIVE**, as the rule states.

### Predictions

All five failed: (1) not INCONCLUSIVE on development; (2) Δ was negative, not positive; (3) control 2
was −0.26R, not ~0; (4) shorting at the low did BETTER than after the bounce; (5) the half-years
agreed (9 of 11).

### Reading

Six years of development data say these shorts lose about 0.2R each, consistently, on every coin.
Seven months of holdout say they did not in 2026 H1, with a CI too wide (±0.6R, 21 weeks) to
contradict development either. Note the periods where the state did NOT lose: 2022H2, 2025H2, the
2026 holdout and the Sep–Nov 2026 Coinbase look are all falling markets. But 2022H1 also fell and the
state lost there (−0.22R). So "it only fails in bears" is a post-hoc reading, not a finding, and it
points AGAINST skipping these shorts in the current market.

**No change to the bot.** The cheap next step is forward: tag each paper short with this state and
compare after a few months; the holdout cannot be reused.

**Forward tag live since 2026-11-24** (`4796d9e`): every new paper short carries
`entryTags.bounceLow90`, and `GET /paper` returns `forwardTests.bounceLow90` (in-state vs not;
the 30 earlier trades stay untagged because they are where the hypothesis came from). At deploy all
five bot coins were in the state (low 2.7 days earlier, bounce 3.5–4.8 ATR). Expect it to take many
months: the state covers ~8% of bars, so the in-state count will grow by a trade or two a month.
