# Edge measurement methodology

How every EV/accuracy claim in this vault is measured. If a number wasn't produced this
way, distrust it. Related: [[edge-direction-primitive]], [[edge-crypto-direction-model]],
[[rejected-hypotheses]].

## Frozen holdout (the non-negotiable)
`ml-training/_harness.py` reserves the most recent **6 months** (`HOLDOUT_MONTHS = 6`,
boundary ≈ `t_max − 6mo`) as a frozen holdout. **Only `selection_df` may ever feed model
fitting or threshold/hyperparameter choices.** `holdout_df` is touched once, at the end of
a phase, to report the final number. Every phase script imports `split_holdout()` so
experiments are compared apples-to-apples on the same split.

## The leakage trap (why old WF numbers were wrong)
The original walk-forward scripts split by **row index** with a 48-*row* purge. With 159
stock symbols sharing each timestamp, 48 rows ≈ 0 elapsed time — so the "purge" leaked
across correlated symbols. The fix (`edge_revalidate.py` / `_harness.wf_clean`):

- Split by **timestamp**, not row index.
- **14-day time embargo** between train and validation.
- **5 folds spanning the 2022 bear**, so a finding has to survive a real downtrend.

Re-running the leaky sweeps clean reproduced the per-trade numbers within ~0.03R — the
leakage was real but **immaterial** here, because it only affects which bars the ML model
*selects*; each trade's R resolves from genuinely-future candles in a separate file, and
`fwdMaxFavR` is direction-agnostic. So no circularity. See [[edge-direction-primitive]]
for the clean-vs-leaky comparison.

**This does not rescue every claim.** The residual risks that methodology *can't* fix:
survivorship (no delisted symbols) and execution cost (pre-slippage/funding). Those are
real and unmodeled — only [[live-validation]] measures them.

## Standard scorecard
`_harness.scorecard()` resolves a setup bar-by-bar (SL-first tie-break on same-bar
stop+target) and reports win%, EV/trade in R, total R, coverage. `_resolve()` is the
canonical fill simulator: `SL_ATR=1.0, TP_ATR=1.5, HORIZON=6` bars (24h on 4h candles).

## Overfit check pattern
Always report **selection accuracy vs holdout accuracy**. A large positive gap =
memorization. Examples:
- Crypto direction model: selection 68.4% / holdout 69.1% (gap −0.7) → generalizes. ✅
- Stock direction model: selection 62.4% / holdout 53.0% (gap +9.5) → memorizes. ❌
  (see [[edge-stock-direction-rejected]])

## Key files
- `ml-training/_harness.py` — holdout split, model factory, scorecard, fill sim.
- `ml-training/edge_revalidate.py` — clean multi-fold WF spanning 2022 bear.
- `ml-training/edge_validation.py` — `FEATURES` list (111), feature loader, candle index.

## Power is counted in clusters, not events (2026-10-17)
A pre-declared power statement must use the CLUSTER count the headline CI will be built on. Here
that is calendar weeks with events: the 24 crypto symbols share each week and move together, so a
week-cluster CI is ~2.5× wider than one computed from event counts. [[indicator-regime-sweep]]
declared ±0.07R from 4k events and realised ±0.18R — it could never have returned its own
NOT-SUPPORTED verdict. Compute `overlap_eff_n` / the week count first; if the detectable effect is
above the bar, say so in the pre-declaration and lower expectations, do not run and discover it.

## A direction claim carries the mean AND the median (2026-10-17)
[[conditional-direction-search]] selected a state that is DOWN 57-58% of the time at 24h/72h, confirmed
on the holdout at 69% — and whose mean forward return is +1.1%, because the minority of squeezes that
keep running are huge. A naked short loses 1.3% per trade; a stopped short loses 0.1R. Accuracy on a
fat-tailed variable is not expectancy. Every direction result is reported with P(side), the mean and the
median of the forward return, and the tail share; and the economic bar (net after fees > 0) applies on
DEVELOPMENT as well as on the holdout — a rule that tests it only on the holdout will pass a losing
trade whenever the holdout period happens to lack the tail.

## An outcome-defined onset contaminates same-timescale features (2026-10-17)
[[rally-precursors]] profiled the bars that STARTED a +15%/72h move and found them to be down bars
(r1 −1.37 sd vs crash onsets). That is the definition, not the market: the first bar whose forward
window clears the threshold is mechanically one whose close sits below the previous close, since the
two windows share their future. Every feature on the same timescale (streaks, 4H RSI/%B/MACD/Stoch, r6)
inherits the bias. Profile onsets only with features lagged behind the onset, or — better — condition
every bar on the feature and read P(outcome | feature), which has no onset at all.

## A "same regime" control at a horizon of weeks measures regime age (2026-10-18)

In [[ma-cross-direction]] the pre-declared second control — bars in the same SMA50/200 regime more than
30 days after the latest cross — read +17pp in the cross's favour at 30 days on both sides, which looked
like "the cross beats the regime". It was the regime decaying: P(claimed direction | 30d) falls from 0.41
in the regime's first month to 0.33 in months 3–6 (bull), and from 0.61 to 0.46 (bear, mean +9%). The
cross day was indistinguishable from the first month of its own regime.

**Rule:** a control drawn from "the same state, later" must be matched on time-in-state whenever the
horizon is long enough for the state to age — or reported by age bins, as that note now does. A
state-vs-state excess at a horizon of weeks is a claim about the state's lifecycle until shown otherwise.

## A battery-level rejection with no cell-level pass is a lead list, not a result (2026-10-18)

[[canon-remainder]] G4: 38 pattern cells, none with a P(correct) lower bound past 0.55, and a White's Reality Check
across the battery of p = 0.014, carried by cells of 80–150 events. The universe-wide test says "not all noise"; the
cell rule says "nothing here is established". Both are right. **Rule:** when WRC rejects and no cell passes its own
bar, report the cells that carry the maximum as leads for a forward look (or a fresh period), never as findings, and
do not open the holdout for them — the holdout is for cells that passed, and a battery-max is the definition of a
selected cell. Also recorded again today: pandas 3 parses date strings at ms/µs resolution, so `astype('int64') //
1e9` is wrong by 10³–10⁶; convert with `total_seconds()` (second occurrence this week, [[conditional-direction-search]]).


## A base computed over the window that produced a persistent state is contaminated (2026-10-19)

[[weekly-direction]] pre-declared "P(up | state) − the symbol × year P(up)". For a persistent state that is the wrong
control: the state is on after the weeks that lifted the year's base, so its forward weeks are compared with an inflated
number. An iid simulation with the real per-year drift and volatility reads above-SMA40 **−2.0pp** and below **+1.8pp**
with no predictability in the data — the size of the "effect" the battery showed. **Rule:** for a state that persists,
the base must be out of sample in time, or the null must be the state itself shifted (circular shift by ≥ 52 weeks,
**one offset for every symbol per shift** — independent offsets destroy the week clustering and halve the null spread,
which run 1 of that battery also did). The within-year "trend states reverse" reading is the base, not the market.
