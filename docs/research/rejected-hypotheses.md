# The graveyard — rejected hypotheses

Everything tested and discarded, with the number that killed it. **Consult before
re-proposing anything** — "did we try X?" lives here. Methodology for all of these:
[[edge-methodology]]. When something here gets revived and works, move it to its own note
and link back.

## Trade without a stop and control risk by position size instead — REJECTED on the bot's trades 2026-12-11
[[no-stop-sizing]], pre-declared `f1d1b19`, from a YouTube video. Same entries and targets, stop removed,
each position sized by the symbol's trailing-year 99th-percentile adverse move (W) instead of the stop
distance; compared per unit of worst-case risk (RU).
```
bot shorts (1 ATR / 5R)   RU stop +0.198  no stop +0.014  Δ -0.184 [-0.335, -0.027]  1/11 half-years
                          per trade, % of price: +0.38% vs +0.42% (same); W / stop 14.9x
app LONG (4 ATR / 1.5R)   Δ +0.029 [-0.013, +0.070] INCONCLUSIVE; per trade +0.55% vs +0.17% (CI clear)
app SHORT (2 ATR / 1.5R)  Δ -0.006 [-0.075, +0.062] INCONCLUSIVE
no-stop shorts held 30d   worst trade -10.4 RU, worst week -2.0 RU per trade (stop: -1.43 R, -1.16 R)
```
The stop does not cost the trade anything; it buys ~15x the position for the same worst case. The one
real effect: the app's 4 ATR LONG stop cuts winners in % of price, which per unit of risk is a wash
and is flattered by survivor-only coins. Don't re-propose "no stop, size small" for the bot's shorts.

## Daily order-book depth (Vision bookDepth, lagged 2 days) as crypto-model features (v16) — REJECTED 2026-12-08
[[ml-v16-depth-taker]], pre-declared `ab50e8a`. v14's exact configuration (B) vs the same plus five depth
features (D: log depth within ±1% / ±5%, imbalance at 1% / 5%, depth vs its 30-day median), three
walk-forward folds 2024-07 → 2026-09, ~20k rows each.
```
mean dAUC D - B   -0.0012 [-0.0031, +0.0005]   folds -0.0018 / +0.0001 / -0.0020   (noise columns: +0.0005)
depth share of D's splits  1.0%
taker/clamp fix, B(v16) - B(v15)   +0.0007 / +0.0005 / +0.0000
```
Indistinguishable from Gaussian noise columns. Liquidity and size are already in volume and ATR. Don't
re-propose daily or lagged depth; intraday depth at ±1% cannot be served (the live book is too shallow on
BTC/ETH). The taker fix stays as a correctness fix.

## Retrain v14's configuration on fresh data to fix its Oct–Nov shortfall (v15) — REJECTED 2026-12-08
[[ml-v15-retrain-2026-12]], pre-declared `4cd7bee`, Amendment A1 (run 1 invalid: stale Vision 404 cache
dropped June 2026; fixed `dbf8b1f`, full regen, same test re-run). Held-out 2026-10-01 → 12-05, 4,745 rows.
```
I  (shipped v14)            AUC 0.5912  top-decile 0.614
C  (same config, < Sep 29)  AUC 0.5827  top-decile 0.599   C - I  -0.0085 [-0.0279, +0.0080]
C0 (same config, < Jun 30)  AUC 0.5805                     C - C0 +0.0022  <- fresh months add nothing
```
Fails all three legs of the ship bar. The shortfall since October is not a staleness a retrain fixes; a
next model needs new inputs, not more rows of the same 110 features.

## Large BTC inflows into offshore exchanges predict declines (whale deposits) — INCONCLUSIVE 2026-12-07
[[whale-inflow-test]], pre-declared `7915d39`; series built from the public chain with our own
point-in-time exchange labels ([[whale-exchange-flows-feasibility]]: OKX/Binance/Bybit/Bitstamp/HTX
reserve lists + co-spend expansion, 400 GB BigQuery). Exchange-hours ≥ 1,000 BTC, major nine
offshore exchanges, entry 1–2h after recognition, vs half-year × momentum-matched hours.
```
development 2020-2025   24h excess -0.878% [-1.305, -0.455]  median -0.463%  1,644 hours / 270 weeks
  2020-22               -1.126%     2023-25  +0.346% [-0.050, +0.746]   <- sign flips
  SHORT net             mean +0.148%  median -0.204%                     <- fails the net bar
post-hoc same-week ctl  24h -0.112% [-0.511, +0.239]   4h -0.073%        <- the effect was WHICH WEEK
```
Inflows bunch in sell-off weeks; the hour itself carries nothing within its week, and since 2023 the
sign is positive. Coverage has fallen to 19% of vendor inflow volume (Coinbase/ETFs unobservable).
Holdout not opened. Closed; don't re-propose whale-alert style inflow signals without Coinbase data.

## Skip shorts entered after a bounce off a fresh 90-day low — INCONCLUSIVE 2026-11-23
[[bounce-low-short]], pre-declared `fd6558a`. The paper bot's 1 ATR / 5R / 72h short, take-all on
24 symbols; state = 90-day low set ≤ 7 days ago and close ≥ 2 ATR above it.
```
development 2020-2025   state -0.216R [-0.349, -0.077]  rest -0.001R   24/24 coins, 9/11 half-years, 9/9 grid
                        vs momentum-matched -0.258R   at the low, no bounce +0.305R   target hit 5.7% vs 10.4%
holdout 2026 H1 (once)  state +0.143R [-0.405, +0.834]  rest +0.077R   21 weeks           <- did not confirm
```
Development passed every SUPPORTED criterion; the holdout did not confirm, so INCONCLUSIVE by the
rule. Not a rejection: a strong development result that a short holdout could neither confirm nor
contradict. The periods where it did not lose (2022H2, 2025H2, 2026 H1) were falling markets, and
so is the current one; 2022H1 also fell and it lost there. Do not gate the bot on it; a forward tag
on paper shorts is the next step.

## Liquidation clusters as MAGNETS (price is drawn to liquidity) — NO SUPPORT 2026-09-20
[[liquidation-magnet]], pre-declared `e75ecf8`. Does price REACH a cluster more often than a
same-distance, same-occupancy visited price? 1,070 events, 25,974 candidate buckets, 10 symbols.
```
unmatched gap                     +12.09pp [+5.14, +18.73]  33/40 symbol-weeks  <- the illusion
MATCHED (distance x occupancy)     -0.16pp [-3.69,  +2.79]  22/40              <- the answer
shuffled labels, matched           -3.51pp    long clusters +1.65pp   short +0.04pp
floor raised to 1.5%               +0.78pp    72h window    +3.03pp [-0.35, +7.41]
HOT median distance 2.25% vs COLD 3.75%; HOT trailing hours 4.4 vs 1.4  <- the whole effect
```
PROJECTED clusters (the version with a mechanism) were tested too: naive -14.03pp (they sit ahead
of price: 71% of HOT buckets never traded), matched +3.69pp [-5.37, +11.05], 26/40 weeks, shuffle
+0.83pp - fails two of three criteria, a lead at best, nothing ships.
Clusters form where price lingers and price returns to where it lingers. Formally INCONCLUSIVE (27
days of feed gives +-3-4pp, the NOT SUPPORTED bar needs the CI under +1pp), but the point estimate
is zero and every control agrees. The overlay stays a stop-placement tool, not a target list.

## Forward liquidation heatmap (Coinglass-style, from OI deltas) — REJECTED 2026-09-19
[[liquidation-heatmap-forward]], pre-declared `1e0541a`. Forward map = OI increases attributed to
the prevailing price, spread over 10/25/50/100x (40/30/20/10), clusters removed when price trades
through them; graded on the box's OWN observed liquidations, 10 symbols, 2026-08-23 → 09-19,
113,718 events, within visited buckets only (liq $ per hour spent).
```
forward map HOT vs COLD          2.23x [1.77, 2.68]  39/40 symbol-weeks   <- looks strong
SAME map pasted on another coin  2.05x [1.66, 2.50]  40/40                <- kills it
where the two disagree, own map  1.08x [0.61, 1.78]  16/38                <- coin flip
prior-7d-extreme rule (1 line)   2.75x [1.76, 4.70]  39/40                <- beats the model
50/50 long-short split           2.23x  (identical - long_percent adds nothing)
tiers alone: 25x 2.24 | 50x 1.89 | 10x 1.71 | 100x 1.33
```
The model knows the distance profile (positions liquidate at 1/leverage from recent price), not
where THIS coin's positions sit. The observed map + the 7d-extreme rule carry the whole effect.

## CryptoCred's TA rules — entries, management, level quality — REJECTED 2026-09-19
[[cryptocred-battery]], pre-declared `25a6137`, 24 symbols, 4H, 2020 → 2026-06, Holm per battery.
```
B1 entry signals vs momentum-matched bars (3R, net)   0/24 SUPPORTED; S4 OTE short, S7 RSI short NOT SUPPORTED
   SFP / CDC reclaim / flip-retest limit               all within ±0.03R of an equally strong bar
   leads: TK cross LONG +0.108R (p 0.055)   RSI-50 held LONG +0.057R, 13/13 half-years (p 0.070)
B2 management vs HOLD (app geometry, paired)           0/12 material
   M4 trail under swings, no target, LONG  +0.030R 12/13, seed-median Holm 0.060
   M5 stop on the 4H close, LONG           +0.019R (under the 0.02 bar), −0.012R SHORT
   M6 the live 6h tighten rule             −0.004 / +0.001R — immaterial
B3 level hold rate vs same-distance random            0/7 REAL
   first retest / rounded / age / MSB-origin / fib ext  all under +0.9pp
   L4 "violent" pre-break touches  +1.6pp [+0.7, +2.4], 12/14, Holm 0.001 — under the +2pp bar
   prior-day H/L + weekly open     −0.5pp [−1.0, −0.1], 1/14 — WORSE than random
```
Facts: an LTF close beyond a level is undone by the HTF close 31% (4H) / 37% (daily) of the time;
93% of breaks retest; a break that lingers near the level fails 79% vs 53%; no equilibrium swing.

## Tight stops / far targets on 1H-2H-4H scale (e.g. risk 0.25 ATR for 0.75) — REJECTED 2026-09-19
[[intraday-geometry-grid]], pre-declared `b60a332`. 300 cells: ATR scale {1H,2H,4H} × stop
{0.25…3 ATR} × R:R {1…5} × {both, momentum, fade, long, short}; BTC/ETH/SOL/XRP/DOGE 5-minute
paths, 0.18% round trip; best cell per scale chosen on 2020-24, judged once on 2025-26.
```
net R ≈ −(fee in R) everywhere; gross within ±0.04R of zero; win rate = the zero-edge rate
fee in R:  0.25 ATR stop → 0.78 (1H) / 0.53 (2H) / 0.36 (4H);   3 ATR stop → 0.07 / 0.04 / 0.03
carried (3 ATR × 5R × momentum):  1H −0.055R   2H −0.021R   4H +0.003R [−0.05,+0.06]   all FAIL
```
A tight stop never changes the odds, only the fee's share of R. Any intraday idea needs a GROSS edge
above its fee in R first (1 ATR stop: 0.20R / 0.13R / 0.09R).

## Spot flow + derivatives positioning → BTC direction (4h / 24h / 72h) — REJECTED 2026-09-19
[[flow-positioning-direction]], pre-declared at `cc8ffaa`, dev verdicts `0e36916` before a one-time
holdout (2025-09 → 2026-09). Three-exchange spot aggressive flow (Binance/Bybit/OKX), Binance perp
flow, OI in BTC, per-8h funding; 31,584 hourly predictions; fixed models, 4 purged folds, Holm.
```
Layer A  flow / OI within ±0.002 log-loss of a price-vol baseline; funding HURTS (+0.05..+0.24)
H1 spot-supported continuation   wrong sign in dev (0/4 folds), flat in holdout
H2 leverage-driven fragility     untestable: the conjunction occurs 0 (dev) / 1 (holdout) times
H3 post-liquidation recovery     predicted sign 3-4/4 folds, fails Holm (27 events); holdout 24h
                                 +0.36σ p 0.03 on 9 events - a lead, not a finding
H4 persistent selling            untestable at z≥1 (3 events); exploratory z≥0.5: predicted sign
H5 regime rule (H3 72h side/lo)  adopted on 5 events, FAILED holdout
Trading rule (24h, after costs)  -45%/yr net (baseline -59%); both lose BEFORE costs
```
Price-up and aggressive-buying are nearly the same event, so "rally without buying" barely exists.
Follow-up on unseen 2020-10..2022-11 ([[flow-presample-h3-h4]]): H3 positive at every horizon (72h
+0.51σ, 12 events), INCONCLUSIVE after Monte Carlo correction; positive at 24h/72h in all three
disjoint periods (49 events) — the lead to re-test with time. H4 at z≥0.5 did not replicate.

## ⚠️ "S/R levels are real locations (+4.3pp vs random)" — RETRACTED 2026-09-19
[[level-chart-lines]]. The [[strategy-levels]] control discarded every random line within ~0.6%
of ANY past swing price — 98.4% of crypto candidates — so it compared levels with the prices the
market only ever passed through. Same events vs a random price at the same distance:
```
crypto  original method +4.29pp  →  distance-matched  -1.27pp [-2.00,-0.60]
stock   original method +5.57pp  →  distance-matched  -0.73pp [-1.35,-0.12]
chart's own lines, crypto:  S/R clusters -0.67 · swings -0.80 · VAH -1.16 · VAL +0.15
                            VWAP +1.10 · POC +1.44 (14/14 half-years; under the +2pp bar)
```
Price "rejects" ~9 times in 10 at ANY horizontal line. Every `LV.sample_control`-based "vs
random" number (daily close +6.69, channel +4.09, "visited prices hold 5-7pp better") inherits the
filter; within-object comparisons do not. **Before quoting a level effect, check what the control
was allowed to be.**

## FADING the channel rails (long the bottom, short the top) — REJECTED 2026-09-18
[[channel-rail-fade]], pre-declared at `540ea37`, no amendments. Resting limit at the line, first
fill per line, 2 ATR stop / 6 ATR target / 72h, net of 0.171%, per FILLED trade:
```
N=10 pivots  pooled -0.126 [-0.163,-0.090]  gross -0.088   0/13 periods   8,560 trades
N=3  pivots  pooled -0.086 [-0.110,-0.064]  gross -0.049   0/13 periods  24,494 trades
rail - depth-matched random limit (same momentum state)   -0.082 / -0.053   CI excludes 0
falling channel, LONG the bottom rail (the marked bottoms) -0.177 / -0.147   the worst cell
falling channel, SHORT the top rail                        -0.089 / -0.047   least bad, not > 0
```
Loses BEFORE fees, in every half-year, at both scales. The rail is special in the WRONG
direction: monotone in how visible the level is (random slope -0.053 → matched price -0.044 →
horizontal pivot -0.104 → fitted rail -0.126). With [[channel-breakout]] this brackets the
pattern: the break nets ~0, the bounce loses. Untested lead only: a stop-ENTRY at the rail.

## Trendline / channel BREAKOUT as an entry — REJECTED 2026-09-18
[[channel-breakout]], pre-declared at `93c69d8`. Prompted by a hindsight-drawn BTC 4H falling
channel ("riding these could have made thousands"). 24 symbols, 2020-01 → 2026-06, ~9,400
breaks per side, market entry at the 4H close, 2 ATR stop / 3R / 72h, net of 0.171%:
```
LONG  channel   gross +0.010  net -0.026  [-0.095,+0.047]  7/13 periods
SHORT channel   gross +0.090  net +0.055  [-0.026,+0.134]  6/13 periods
channel - horizontal (same pivot)   LONG -0.039 (4/13)   SHORT -0.012     12/12 cells negative
channel - momentum-matched bars     LONG -0.022          SHORT +0.018     (amended control)
falling line broken UP (the chart)  LONG -0.042, the WORST subset, and 83% of all breaks
```
The line loses to "close above the last swing high" and to a RANDOM slope through the same
pivot; a breakout bar is no better than any equally strong bar. **Method trap:** the
pre-declared matched control excluded bars BEFORE events (selection on the future) and read
+0.14/+0.20R "PASS" until the control's own mean (−0.20R vs take-all −0.04R) gave it away.
Untested and still open: trailing exits / pyramiding on breaks ([[strategy-variance-harvest]]).

## Stop × target, jointly — REJECTED 2026-08-27

**Both sides fail period consistency at 5 of 10 half-year windows.** Design and bar pre-declared at
e286e31 in [[stop-target-joint]]; full map there.

- SHORT `2 ATR @ 1.5R` → `1 ATR @ 5R`: **+0.0340R**, CI [+0.0132, +0.0559], gross agrees (+0.0692),
  effective n 4,444 — clears magnitude, power and the fee control, and dies on **5/10 periods**.
- LONG `4 ATR @ 1.5R` → `3 ATR @ 5R`: +0.0186R, under the +0.0200 bar, and also **5/10 periods**.

Real in aggregate over the window, not stable within it — a regime finding, not a geometry finding.
Partial support does not ship, so the shipped stops and targets are unchanged.

**What survives as a measurement rather than a rule:** the reward:risk gradient is LARGER than the
stop gradient (+0.056R across the R:R range at a fixed 2 ATR LONG stop, against +0.0362R for the
whole 2→4 ATR stop-width effect), and the app's shipped SHORT geometry sits in the worst region of
its own grid. Neither is actionable without a period criterion it can pass.

## ⚠️ Crypto direction prediction — RETRACTED, was a leak (2026-06-02)
The [[edge-crypto-direction-model]] (94.7% dual-gate, `pUp` head) **and** the indicator
direction edge were artifacts of the daily in-progress-candle leak ([[edge-leak-daily-candle]]).
Clean: crypto direction ~50% even at ML≥85%; first-passage ordering pinned at the random-walk
null (`barrier_ordering.py`); live forward test 3/7. **Do not re-attempt direction/timing
prediction without first confirming the higher-TF slice drops the in-progress bar.** The real
edge is variance, not direction: [[strategy-variance-harvest]].

## Strategy structures that DON'T monetize the variance edge (2026-06-02)
On clean data + Binance fees, tail-gated convex baseline = single-shot trailing +0.060R/signal
([[strategy-variance-harvest]]). What failed against it:
```
fixed +1.5R/-1R bracket        EV→0 gross at the 40% random-walk null, negative after costs
ML_WIN gating (vs tail gate)   −0.110 vs −0.061  (predicts the body that hits your stop)
blind re-entry after stop      −0.031 .. −0.061  (re-bets the random entry direction)
wide fixed targets (TP 8/12)   only 1-4% ever fill — a non-binding cap, not a level reached
```
What *did* beat it (kept, in [[strategy-variance-harvest]]): pyramiding into winners (+0.216),
breakout-reset re-entry (+0.157). The difference is start-vs-continuation: blind re-entry
re-bets the random start; pyramiding/breakout press an *established* (mildly persisting) move.

## Tradeable at Coinbase Intro-1 fees — REJECTED (2026-06-02)
The variance-harvest strategy is net-negative (−0.04..−0.07R) at Coinbase derivative fees
(~0.23-0.28% round-trip); break-even is ~0.165%. Viable only on a cheaper venue (Binance
regular ~0.06-0.13%). Not a model problem — a cost-tier problem. `strategy_stop_sweep.py`.

## Rejection at a major S/R level → short-horizon direction — REJECTED (2026-07-14)
"Given a CONFIRMED rejection (wick pierces a major level, closes back away), is the 3-4 bar
continuation tradeable?" Motivated as an *observed event at a known location*, not a momentum
prediction — the category that could carry an edge where direction-prediction (a coin flip here)
does not. `ml-training/level_rejection_direction.py` (740k crypto / 207k stock loose events;
300k / 80k strict-wick, on the same validated swing-level detection as `level_validation.py`).
```
DIRECTION hit-rate (continuation)   crypto 50.1-50.4%   stock 50.2%   ← coin flip, both horizons
  crypto support→LONG     +1.8pp vs base P(up)     (just the known upward drift)
  crypto resistance→SHORT −1.0 to −1.7pp           (WORSE than base — anti-predictive)
gross EV/trade            crypto +0.005..+0.059%   stock ~0   → break-even round-trip ≤0.06%
walk-forward @0.10% fees  0-2 / 6 positive folds   (negative EVERY year incl. 2022 bear)
```
Files under the same coin-flip null as every other direction test. Fully consistent with
[[strategy-levels]]: a level was thought a real REACTION *location* (+4.3pp hold rate — retracted 2026-09-19, a control artifact) but that reaction
carries **no tradeable directional EV** — a location, not a direction signal. Short horizons are
where fees bite hardest, and there was no gross edge to spend on them anyway. The "it's an observed
event, not a prediction" framing did not rescue it.

## Direction primitives (vs the [[edge-direction-primitive]] union)
Sweep: `ml-training/direction_primitive_sweep.py`, re-validated `edge_revalidate.py`.
```
hStochCross (4H Stoch alone)      stocks +0.047R   too noisy
hMacdCross  (4H MACD alone)       stocks +0.107R   modest, fires less than dStoch
hEmaCross / dEmaCross             stocks +0.014-0.028R   fires on too many noise bars
dStack (bull/bear EMA stack)      stocks +0.007R   stale state, not a transition
dDivergence (RSI divergence)      stocks −0.006R   contrarian, contradicts rising-edge ML
bias AND Stoch agree (intersect)  stocks +0.222R, n=90   high EV but tiny volume
```
Intersection has the best per-trade EV but trades too rarely — reserved as a possible
future "priority alert" tier (triple-confirmation: bias+Stoch+MACD all agree, untested,
likely high-EV very-low-N).

## Stoch-only notification gate — SHIPPED then ROLLED BACK same day (2026-05-30)
Added Stoch-cross as a filter *on top of* bias-alignment (intersection) as the notify gate.
`ml-training/notification_compare.py`: **−80% total R** on both markets, per-trade EV
slightly worse too. The earlier "dStoch+ML → +0.129R" finding was on the *full* universe
(no bias prefilter); once aligned-bullish/bearish is already required, Stoch becomes
redundant and over-restricts. The **union** resolves this — that's the shipped state.

## Stock direction model — REJECTED (2026-05-30)
Own note: [[edge-stock-direction-rejected]]. selection 62.4% → holdout 53.0%, flat across
all regimes, actively wrong at high confidence. Stocks' 24h direction is unpredictable.

## Exhaustion gate — NEGATIVE
Hypothesis: gate entries on momentum exhaustion. Tested (user-requested). Crypto:
exhaustion uncorrelated / *positively* correlated with EV (i.e. fading exhaustion loses).
Stocks: marginal. No gate shipped. Related: BB-extreme finding (don't fade band touches,
−0.052R EV) in [[strategy-targets-bands]].

## ML enhancement phases 4/5/6 — NEGATIVE (the wins were phases 1–2)
8-phase ML enhancement plan (`ML_ENHANCEMENTS_PLAN.md`). Wins → [[ml-additive-heads]]
(Phase 1 triple-barrier meta-labeling, Phase 2 conformal abstention). Negatives:
- **Phase 4 (context features)** — no holdout lift.
- **Phase 5 (path-dependent / sequence features)** — no holdout lift.
- **Phase 6 (model ensemble)** — no holdout lift over the single calibrated model.
Recurring theme: the ML quality gate + dStoch were already near-saturated on *entry
quality*; the remaining edge was in **direction** (crypto only) and **execution** (targets/
bands), not more entry-quality features.

## A/B testing — COLLAPSED (2026-05-30)
Not "rejected" but retired: n=1 user can't generate statistical power. Both prompt-version
constants set equal. Infra preserved (`promptVersion` TaskLocal, deterministic bucketing)
to restart if user count grows. The worker's union-notification change had also created an
asymmetric UX for baseline users whose prompt couldn't interpret Stoch-routed notifications.

## S/R strength tags (WORN / FLIP_ROLE) — REJECTED as predictors
`ml-training/level_validation.py`, 58k+ retests. Test-count and FLIP_ROLE do **not** predict
hold vs break — 3+-tested levels hold as often as fresh (crypto 88.7% vs 89.1%), flip is
flat/backwards. The `WORN_Nx_distrust` rule had no basis. **But the levels themselves are
real** (RETRACTED 2026-09-19 — the control excluded prices near any swing; vs a same-distance random price they hold −1.3/−0.7pp): swing levels hold +4.3pp vs random lines on both markets (so the *detection* stays;
only the *strength scoring* was decoration). Acted on: neutralized prompt tags + removed the
`entry_at_worn_level_4+_tests` conviction downgrade. Full write-up: [[strategy-levels]].

## Volume as a level-strength signal — REJECTED
`ml-training/volume_at_level.py` (daily OHLCV w/ volume). Neither formation volume (swing-bar
vol vs avg) nor volume-at-price (volume-profile node) predicts hold/break: ±1-2pp across
within-symbol terciles, non-monotonic, inconsistent sign (crypto high-formation-vol holds
−2pp). The "high-volume node = strong S/R" thesis fails. SIXTH and final strength metric to
fall — level strength is unrankable. [[strategy-levels]]

## Fibonacci ratios as special S/R — REJECTED (location artifact)
`ml-training/level_validation_fib.py`. Fib levels hold +6.7pp (crypto) vs a far random line
— but vs **random retracement ratios in the same leg** they win by **+0.1pp** (450k samples).
The edge is being a mid-range line, not the Fibonacci ratio; 0.618 "best" was noise. Golden
ratio = pareidolia. Fib levels redundant with the swings they're built from. [[strategy-levels]]

## HTF level folklore (weekly > daily > 4H) — REJECTED
`ml-training/level_validation_htf.py`. Daily closes are the strongest class; "weekly is
stronger S/R" is false — weekly close middling (good on stocks, weak crypto +3.0pp), weekly
high/low weak-to-random on crypto (+0.3pp). Higher TF ≠ stronger level. [[strategy-levels]]

## Recency-weighted direction training — REJECTED
Time-decay sample weighting (used for the *quality* model) biases a *direction* model
toward UP in a bull market. The crypto + stock direction models use **uniform weights**.
See `calibrate_direction_stocks.py` note + [[edge-crypto-direction-model]].

## Liquidation zones predict BIG MOVES (magnitude, not direction) — REJECTED (2026-06-04)
Follow-up to the heatmap *direction* null: do liquidation clusters predict big moves *either
way* (the tail-head target)? `ml-training/liq_bigmove_test.py` + `liq_bigmove_auc.py` on the
Coinglass set (25 majors, ~6mo 4H, real `long_liq`/`short_liq` + reconstructed ex-ante
near-price fuel). Predicting a big RAW move (top-decile, ≥6.8%/24h), frozen holdout:
**volatility alone AUC 0.824; vol + liquidation 0.812 (−0.012, *worse*); liquidation alone
0.558 (~random).** Vol-controlled (near-fuel tercile within each vol half): more fuel →
*fewer* big moves in both regimes (−1.5pp low-vol, −3.1pp high-vol) — backwards from the
cascade-magnet thesis. Realized liquidation *spikes* (actual data, not reconstructed) also
add nothing beyond vol. Mechanism: liquidations are the *effect* (the cascade IS the move),
not a leading predictor; whatever positioning signal exists is already in OI/funding/vol
features, and **volatility itself** (vol clustering) is the real big-move predictor — already
in the tail head (`atrPercent`/`atrPercentile`/BB bandwidth). Implication: do NOT build a
Coinglass liquidation feed into the model. Liquidation zones stay a **risk-map visual** (where
a cascade *could* accelerate IF price reaches them), never a quantitative predictor. Caveat:
6mo/25-symbol single-regime data + single-leverage (25×) reconstruction — but the realized-liq
null is the reliable half. Consistent with the earlier heatmap-direction null
([[edge-direction-primitive]]).

## Whale-trade flow ($100k+ futures prints) as ML features — REJECTED (2026-07-05)
The `large_*` archive columns (broken until 2026-07-04: spot trades, 0.5-UNIT threshold ≈
cents on cheap alts; fixed to futures + $100k notional, `WHALE_NOTIONAL_USD`) were never model
features. Backfilled 2yr of consistent whale flow from **Binance Vision** daily futures
aggTrades dumps (`marketscope-worker/scripts/backfill-whale-trades.ts` → per-4h-bucket
buy/sell vol+count, BTC/ETH/ADA/XRP/SOL) and tested 6 engineered features (imbalance 4h/24h,
activity z-scores 7d, imbalance momentum, buy-share vs week) against the production 111 on
the leak-clean v11_fixed bars, conservative one-bucket lag, canonical WF + purge
(`ml-training/whale_feature_test.py`). **Δ AUC negative in 0/4 folds (goodR), inconsistent on
tail4, both samplings.** Pre-declared robustness sweep (`whale_feature_sweep.py`): alt
windows (2d/30d/8h/48h), whale×vol interactions, XGBoost cross-check, 72h slow target — **no
variant passed** (best cell 3/4 folds at noise-level mean). Key nuance: **standalone whale
features hit AUC ~0.57 on every target/fold** — the data is REAL but REDUNDANT: whale
activity proxies the same volatility/activity state already encoded in volume ratio, ATR
percentile, ADX, and derivatives features. Direction-flavored whale features (imbalance,
buy-share) sit at/below 0.5 univariate — whales don't predict direction either. Untested
residual: minutes-scale whale prints for entry timing (different labels; execution-layer
question). Keep: the fixed collector + backfill script (data useful for display/whale-trap
context); do NOT add whale columns to the feature set.

## Policy-catalyst proximity → volatility — REJECTED (2026-08-22)

`ml-training/news_catalyst_test.py` + `news_backfill.py`, design pre-declared in
[[news-catalyst-test]]. 986 Fed press releases 2020-2026 (177 `monetary`) vs BTCUSDT 4H bars from
`csv_exports_v14`. Question: does being within 24h of a policy release raise `goodR`?

**Clean null.** Pre-declared bar was +3.0pp in 0-24h on FED_MONETARY with positivity in ≥5/7 years;
actual **-0.8pp, 4/7**. Day-of-week-stratified (the honest comparison, see below): **-0.57pp**
FED_MONETARY, **-1.68pp** FED_ALL, **+1.20pp** at 0-48h. Nothing near the bar in either direction.
Forward up/down excursions symmetric (+2.71% vs +2.50%), consistent with direction being a coin flip.
Do NOT add catalyst proximity to the feature set.

**The trap this one exposed, which is the reusable part:** the naive numbers looked like a large
NEGATIVE effect (FED_ALL 0-24h **-10.8pp**, z=-10.4) — entirely a day-of-week artifact. BTC goodR
runs Mon 57.9 / Fri 34.8 / Sat 24.6 / Sun 59.1, a 34pp swing. Releases are dated on weekdays, and a
conservative end-of-day timestamp pushes the measurement window onto the following day (Fri/Sat for
most releases — the two worst days), while a ">72h from any event" baseline systematically excludes
weekends (83% weekday vs a calendar-neutral 71%). Event window and baseline end up on opposite ends
of a strong seasonal gradient. **Any event study on crypto must stratify by day-of-week before
believing an effect** — every economic, regulatory and corporate calendar clusters on weekdays, so
this artifact is available to manufacture a double-digit "finding" in any of them.

**Kept regardless:** the news collector itself (`src/news.ts`) — it was shipped as narrative context
and explicitly not as an edge, and this result confirms that label rather than contradicting it.
Not tested: H3 (chase-guard FLATs on catalyst days), pre-declared underpowered at ~50 FOMC events.

## Liquidation features → ML_WIN — REJECTED (2026-08-22)

`ml-training/liquidation_feature_test.py`, design pre-declared in [[liquidation-features]]. Prior-day
aggregated liquidation features (total USD, long/short asymmetry, 30d z-score, magnitude×OI-move)
over 26,416 daily bars on the 12 symbols with complete 2019+ history.

**Mean ΔAUC +0.0006, positive in 1/3 folds** against a pre-declared bar of +0.005 in all folds.

**The diagnostic that makes this conclusive rather than inconclusive:** the split-share criterion
PASSED — the trees spend 4.64% of splits on these four features, *more than the entire 20-feature
derivatives group earns in production (0.82%)*. So this is not the thin-coverage artifact of the
2026-07-05 audit. The model reaches for them and gains nothing, which is the signature of
**redundancy**: forced-flow magnitude substitutes for volatility already encoded in `atrPercentile`,
`volumeRatio`, `dAdx`, `oiChangePct`. Identical to the whale-feature rejection — same family, same
failure.

Even `liqAsymmetry` (22 splits) failed to help, despite being the one input nothing else encodes:
a 27:1 short-to-long day (2026-08-19, $311M vs $11M) is apparently inferable from what the model
already has. **Do not add liquidation columns to the feature set.** Tick-level data is kept for the
heatmap/cascade work, which asks a different question.

## Cascade exhaustion / continuation — REJECTED (2026-08-22)

`ml-training/cascade_exhaustion.py`, pre-declared in [[cascade-exhaustion]]. 32 symbols, 69,776
symbol-hours of per-event liquidation data. Does an extreme one-sided cascade (99th pctl hour, ≥70%
one side) change forward 24h volatility?

**Long flush 0.90x baseline, short squeeze 1.29x — opposite directions, so the "consistent across
sides" criterion fails and neither reaches the ±20% bar.** The long-side exhaustion is REAL but
small (episode CI [0.85x, 0.93x] excludes 1.0); the short-side continuation is suggestive
(CI [0.99x, 1.37x], 74 episodes). Not shipped: a 10% shift in a volatility baseline that varies far
more than that hour-to-hour cannot change a stop or a target, which is the only place it would act.

**Design flaw recorded:** criterion 2 assumed the sides would agree in sign. They do not. If ever
re-run, test the sides separately with separate bars. The bar was not re-interpreted to rescue the
result.

## Loosening the `biases_MIXED` ML gate — REJECTED (2026-08-23)

`ml-training/mixed_gate_test.py`, executing the design pre-declared 2026-07-24 in
[[strategy-mixed-gate]]. 489,906 affected bars (non-aligned, calibrated ML in [50,70)).

**All three variants negative in every fold, gross AND net:** gate→60 −0.0325R gross / −0.0511R net;
gate→55 −0.0320 / −0.0506; MODERATE-cap −0.0255 / −0.0441. Ship bar wanted positive net in all folds
beating control by +0.02R. **Gate stays at 70.**

Gross EV is already negative, so this is not a fee-margin rejection — the trades lose before costs.

Context: a 12-month envelope replay measured **86.6% of BTC 4H bars auto-FLAT**, this rule being the
largest single contributor (48.5% of all bars). High firing frequency confirmed; loosening is not the
remedy. The internal contradiction (gate at 70 unlocking a cell whose base rate is 61%) is now an
accepted cost WITH evidence rather than an open question.

Caveat recorded: the pre-declared bands (TP1 1.0 ATR vs 2.0 ATR stop) are unfavourable geometry, so
this rejects the window-as-traded, not the existence of an edge in MIXED bars.

## Daily-close levels as a level source — REJECTED 2026-08-28

**Claim:** daily closes are the strongest S/R class (crypto +5.8pp vs random, beating the
4H swings the app uses); adding them as a level source is "the one genuinely actionable
find" of [[strategy-levels]] Finding 4.

**Killed by:** a matched control. The original comparison was against random lines 0.5-3.0
ATR from price, which differ from a daily close in three ways at once — visited price,
distance 0 at formation, day boundary — only the last being the hypothesis. Evaluating
EVERY 4H close as a level and splitting on the day boundary matches all three:

| | daily close | other 4H close | gap | periods+ |
|---|---:|---:|---:|---:|
| crypto | 91.36% | **91.62%** | **−0.26pp** | 4/10 |
| stock | 85.65% | 83.99% | +1.66pp | 10/10 |

Pre-declared bar was ≥2.0pp on crypto AND ≥7/9 periods AND same sign on both markets.
**All three fail.** An arbitrary 4H close beats the random control by **+6.95pp**, more than
the daily close (+6.69) or the 4H swing (+5.13) — the effect is "the market traded here",
not "a day ended here". All six hour buckets lie in a 0.85pp band, boundary hour second worst.

The stock gap is real (10/10) but is the **afternoon bar vs the morning bar** (+1.70pp by
within-session position, reproducing it) — intraday, not calendar, and structurally absent
from a 24/7 tape.

**Seventh level-selection metric to measure flat**, after test-count, flip-role, timeframe,
Fibonacci ratio, formation volume and volume-at-price. The standing conclusion: prices the
market recently traded at hold ~7pp better than prices it has not, and *which* traded price
you pick has never mattered.

**Nothing shipped** — it had sat NOT YET IMPLEMENTED for three months. Full write-up:
[[level-daily-close]]. Script: `ml-training/level_daily_close_test.py`.

## Monthly extremes as a level source — REJECTED 2026-08-28

**Claim:** reversals cluster at monthly maximums/minimums, or close to them.

**Matched control:** the trailing-W-bar extreme anchored at a NON-month-end bar, same window
length — identical object (the highest/lowest price of the trailing ~30 days, known at
formation), differing only in whether the window ends on a calendar boundary.

| market | arm | gap vs matched | 95% CI | periods+ | verdict |
|---|---|---:|---|---:|---|
| crypto | monthly HIGH | +1.68pp | [−0.03, +3.53] | 6/9 | inconclusive |
| crypto | monthly LOW | **−2.19pp** | [−3.67, **−0.64**] | 3/9 | **inverted** |
| crypto | monthly CLOSE | −0.68pp | [−1.66, +0.26] | 6/9 | not supported |
| stock | monthly HIGH | −0.62pp | [−1.41, +0.20] | **2/9** | not supported |
| stock | monthly LOW | −0.39pp | [−1.42, +0.58] | 4/9 | not supported |
| stock | monthly CLOSE | +0.95pp | [−0.01, +1.88] | 6/9 | not supported |

Pre-declared bar was ≥ +2.0pp on crypto AND ≥7/9 periods AND same sign on stocks. **The only
cell not rejected outright — crypto monthly high — fails all three on its own point estimate.**

**Crypto monthly LOWS hold significantly WORSE than a matched non-calendar low** (CI excludes
zero). Both crypto extremes also sit below the random-line control. Consistent with the
momentum thesis: on a 24/7 tape a widely-watched extreme is where the stops are, and price
runs them. Same shape as Finding 4's weekly high at +0.3pp.

**The stock month-end close is ~90% the afternoon-bar effect.** A month-end close is always an
afternoon bar and the control is ~50% afternoon, so the +1.70pp afternoon effect from
[[level-daily-close]] predicts +0.85pp of the observed +0.95pp. Residual ~0.10pp.

**Eighth level-selection metric to measure flat or inverted**, after test-count, flip-role,
timeframe, Fibonacci ratio, formation volume, volume-at-price and the day boundary.

Full write-up: [[level-monthly-extremes]]. Script: `ml-training/level_monthly_test.py`.

## Sloped trendlines / channels as a level source — REJECTED 2026-08-28

**Claim:** price bounces between two sloping trendlines; channels are levels.

**Matched control:** a HORIZONTAL line at the same anchor pivot — the incumbent the app
already builds. Secondary control: the same anchor with a RANDOM slope.

| comparison | crypto | stock |
|---|---|---|
| channel vs horizontal | **−1.12pp** [−1.36, −0.86] | **−1.75pp** [−2.17, −1.33] |
| periods positive | **0 of 10** | 1 of 10 (n=64 stub) |
| paired subset | −0.33pp [−0.62, −0.05] | −0.81pp [−1.28, −0.34] |
| channel vs **random slope** | −0.21pp [−0.48, +0.07] | **+0.03pp** [−0.40, +0.45] |

**The sloped line is significantly WORSE than a flat line through the same pivot, on both
markets, in 19 of 20 half-year periods.** First of nine level tests where the tested object
underperforms the incumbent rather than matching it.

**The trap, in its purest form:** a fitted trendline beats a *random line* by +4.09pp
(crypto) / +4.23pp (stock). Measured against nothing it looks like a large, consistent, real
effect — which is presumably why the technique is universally believed. Against the right
control it loses.

**The fitted slope carries no information**: indistinguishable from a randomly drawn slope
through the same anchor on both markets. The anchor does all the work.

A projected line is also ~21-24% less often reached than the horizontal from the same anchor.
Regression channels lose to horizontal too (89.32 vs 89.81 crypto; 83.97 vs 85.09 stock).

Ninth level-selection metric to measure flat, and the first to measure negative. No code
change — the app has no channel concept and the prompt never mentions one; the value is
preventive. Full write-up: [[level-trend-channels]]. Script:
`ml-training/level_channel_test.py`.

## An LLM choosing take/skip over the scanner's proposals — REJECTED 2026-08-28

**Claim:** an AI judge selecting which of the system's proposals to take beats taking them all.

**Test:** 1,825 blinded proposals (symbol, date, price withheld; exactly the population the
scanner would have shown — OOF SHORT head, base-rate LONG, floor, greed cancel), two judges at
temperature 0 on a verbatim committed prompt, against take-all and against the EV already on the
card. Pre-declared bar: gap ≥ +0.05R, day-clustered CI excludes 0, ≥ 8/11 half-years, beats the
card, coverage ≥ 20%.

| arm | coverage | gap vs take-all | CI | periods+ |
|---|---:|---:|---|---:|
| card number (top half by EV) | 50% | **+0.120** | [−0.028, +0.277] | **8/10** |
| DeepSeek v4-pro TAKE | 30% | +0.007 | [−0.186, +0.216] | 7/10 |
| Claude Sonnet 5 TAKE | **5%** | −0.023 | [−0.428, +0.401] | — |

DeepSeek's picks ARE the population, in both directions. Sonnet declined to select (90 of
1,825) even when told the structure is +EV and that skipping everything is abstention, and its
picks did slightly worse. **The model's own EV number beat both** — a model trained on 110
features outperforms a language model reading a printout of them.

Cost ~$14. Nothing ships; the take/skip decision stays with the user and the journal measures
it. Full write-up with amendments and scored predictions: [[llm-selection-test]]. Scripts:
`ml-training/llm_selection_{build,run,analyze}.py`.


## Exchange outflows forecast a BTC rise — INCONCLUSIVE at zero, 2026-10-10

**Claim (user):** *"if we knew inflows and outflows of exchanges we could maybe predict what btc
will do."* Coins leaving exchanges = accumulation = up; arriving = distribution = down.

**Test:** Coin Metrics community daily exchange in/out/supply, z-scored over 90 days; event = the
normal 10th-percentile tail; entry at market in the 04:00 UTC bar AFTER the value publishes,
through `_payoff` 1.2.0 (2 ATR / 3R / 168h, net of fees) against the momentum-matched control;
return arm on 3,221 daily closes; shuffle, lag, day-of-week and regime diagnostics. Pre-declared
at `b8edc84` after a disclosed exploratory look. [[exchange-flow-direction]].

| | excess vs matched | CI | half-years+ |
|---|---:|---|---:|
| outflow → LONG (the claim) | **−0.009R** | [−0.26, +0.25] | 6/13 |
| inflow → SHORT | +0.310R | [−0.001, +0.63] | 8/11 |
| inflow → LONG (mirror) | −0.397R | [−0.62, −0.17] | 1/12 |

The proposed side does what any LONG in the same state does. The other side is a lead the rule
cannot call: large-inflow days follow 24h declines, and those declines fail to bounce (matched
rows +1.47% over 7d, inflow days −0.05%). A filter on buying a dip, not a short — **until the same-day follow-up** ([[exchange-flow-mechanism]],
`ml-training/exchange_flow_mechanism.py`): the slope of bounce on inflow across ALL decline days is
flat on BTC (ρ −0.054 [−0.15, +0.04]) and ETH (−0.023), and ETH's replication of the tail trade is
+0.07R, 6/13 half-years, inside the shuffle band. **Closed as a lead**; the forward log is not
recommended. Daily vendor-aggregate exchange flows, both directions: nothing usable.
`ml-training/exchange_flow_test.py`.

## A bull indicator set vs a bear indicator set — INCONCLUSIVE, under-powered, 2026-10-17

**Claim (user):** *"did we test if certain set of indicators work better during bear rally vs bull
rally?"* — i.e. the same signal, on an equally strong move, inside a bear vs inside a bull.

**Test:** [[indicator-regime-sweep]], pre-declared `028ab33`. 12 production indicator events × 2
sides (the shipped Stoch / bias / union primitives, MACD, EMA, RSI, BB, divergence, ADX on daily and
4H), 24 symbols, 2020 → 2026-06, G1 trade (2 ATR / 3R / 72h, net of fees) against the momentum-matched
control INSIDE each regime (BTC trailing 90-day return; secondary: the app's `emaRegime`).
Statistic Δ = excess(RISING) − excess(FALLING), bar ±0.04R, Holm across 24.
```
shipped primitives     Delta     week-cluster 95% CI
  daily Stoch  LONG   -0.016    [-0.19, +0.16]       4H Stoch LONG  +0.008  [-0.11, +0.12]
  daily Stoch  SHORT  -0.086    [-0.30, +0.13]       4H Stoch SHORT -0.005  [-0.15, +0.13]
  union        LONG   +0.024    [-0.13, +0.18]       union    SHORT -0.046  [-0.24, +0.16]
24/24 INCONCLUSIVE, every Holm p 1.00.  A regime switch worth >= 0.2R/trade is EXCLUDED.
raw take-all by regime  LONG +0.017 RISING / -0.161 NEUTRAL / -0.041 FALLING  (the bad tape is BTC FLAT)
```
The power statement was computed from events and missed by 2.5×: 24 crypto symbols share each week,
so the week-cluster CI counts ~weeks, and no family can reach NOT REGIME-DEPENDENT at 0.04R on this
dataset. Lead only, post-hoc and under every bar: daily bearish crosses (Stoch/MACD/EMA) short
better in a FALLING regime (pooled +0.115R [−0.03, +0.27] vs +0.019R in RISING, 21/24 symbols,
p 0.29). No code change. `ml-training/indicator_regime_sweep.py`.

## Direction is predictable in SOME circumstances — one state found, and it loses money, 2026-10-17

**Claim (user):** *"There must be a time that is predictable enough for things to repeat based on the
prior events. Market cannot be so unique."* **Test:** [[conditional-direction-search]], pre-declared
`bed7750`: 46 mechanism-motivated states (cascades, squeezes, funding, OI, crowding, basis, fear/greed,
regimes, volatility, BB, divergence, streaks, sessions, post-FOMC, the shipped primitives as controls)
× 4h / 24h / 72h on 77 symbols, 2020 → 2026-06, Holm across 138, a frozen 6-month holdout; plus k-NN
analogs and a clean direction model by confidence.
```
Holm-significant: 10 of 132, ALL "after aggressive buying -> down", 51-58%
  S3 4H bar >= +3 ATR -> DOWN   dev 57.5% / 58.0% (24h/72h)   holdout 68.8% [0.62, 0.79]  <- PREDICTABLE by the rule
     but mean 24h return +1.10% vs median -1.22%; P(r > +10%) 13.8%; naked SHORT -1.27%/trade;
     with a 2 ATR stop -0.10R [-0.26, +0.06], 3/8 half-years                <- NOT TRADEABLE
  S11 OI surge + price up 55.0% (4h), S30 four up bars 54.1%, S6 blow-off 54.7%: facts under the bar
  cascade -> UP next 4h: 67-81% on 52-931 events, Holm fails (the H3 lead, a fourth time)
  fear/greed, funding, basis, crowding, regimes, sessions, weekend, bias, Stoch: within 3pp of 50%
analogs  >= 0.7 agreement: 52.4% (24h) / 53.4% (72h), shuffled 48%; never 55% in a block
model    AUC 0.50-0.55, top decile 42-60% across folds
```
Right 57% of the time on a fat-tailed variable loses money. Standing rule: a direction claim carries
mean AND median, and the economic bar applies on development. No code change; forward-logging S2/S3
on the box is the one option left. `ml-training/cond_direction_*.py`.

## Conditions that preceded significant rallies carry direction — NOT SUPPORTED, 2026-10-17

**Claim (user):** *"evaluate conditions that preceded significant rallies."* **Test:**
[[rally-precursors]], pre-declared `78c2b23`. Rally = +15%/72h (5.4% of bars), the control = a −15%
crash of the same size; 35 features profiled over onsets; 308 feature-decile cells scored on the
directional lift [P(rally) − P(crash)] − unconditional gap, Holm; a LightGBM rally model with crash,
random-label and lag-30 controls and `_payoff` LONG on its top decile.
```
plain lift, top decile:  atrPercent  rallies 2.7x base  crashes 2.3x   bandwidth 2.3x / 1.8x   30d run-up 2.2x / 1.8x
directional lift, best cells (volatile UPTRENDS): +3 to +4pp, Holm >= 0.25 everywhere, 0 of 308 selected
rally model: AUC 0.66-0.73 (random 0.49-0.53, lag-30 0.46-0.57 - timely); same score ranks CRASHES 0.55-0.63
  top decile rallies 2.0-3.0x, crashes 1.9-2.2x; directional lift +1.8/+7.0/+2.5pp (1 of 3 CIs clear)
  LONG mean 72h +0.3 to +2.7% ... _payoff LONG +0.009R [-0.07, +0.09] app geometry, -0.12R convex
profile: the only clear directional gap runs the OTHER way - crashes follow bigger 7d/30d run-ups (d -0.48/-0.23) and OI build-ups (-0.38)
```
Rallies and crashes share their precursors. The detector is the tail head with a longer horizon.
Method lesson: an outcome-defined ONSET mechanically selects a counter-move bar (r1 read −1.37 sd between
rallies and crashes) and contaminates every same-timescale feature; condition on all bars instead.
`ml-training/rally_precursors.py`, `rally_model.py`.

## Direction after a golden / death cross (daily SMA50/200) — NOT SUPPORTED at 4h–7d, drift at 30d, 2026-10-18

**Claim (user):** *"did we test for direction after cross of death or golden cross? 24H and 72H or 4H?"*
**Test:** [[ma-cross-direction]], pre-declared `53eb627`. 77 coins, 360 golden / 396 death crosses on
development (119 / 123 weeks), P(cross direction) vs the symbol × half-year base rate and vs the settled
regime, week-cluster CIs, Holm across 10; holdout not opened.
```
golden  4h 43.9% up (base 49.6, raw p 0.045, Holm 0.41)   24h 51.9%   72h 48.1%   7d 41.7% (median -2.6%)   30d 40.3% (base 47.3, median -6.8%)
death   4h 46.0% down (base 50.4)   24h 45.7%   72h 50.0%   7d 53.8% (= base)   30d 63.8% (base 60.0, Holm 1.00)
vs settled regime at 30d: +17pp both sides = regime AGE, not the cross (bull P(up30d) 0.41 at days 1-30 -> 0.33 at 91-180;
  bear P(down) 0.61 -> 0.46, mean +9.0%). EMA50/200: same. XRP: 9 of 9 golden crosses followed by a down 30 days (post-hoc).
```
The first bars after a cross lean slightly against it; at a week and a month it carries the universe's
own drift (P(up 30d) 43%). Five NOT SUPPORTED, five INCONCLUSIVE, zero SUPPORTED. The 50/200 regime is
anti-predictive in probability at a month on this universe at every age, positive only in the mean.
`ml-training/ma_cross_direction.py`.

## "Gaps get filled" — CME weekend gap INCONCLUSIVE (fills sooner, not more), fair-value gap NOT SUPPORTED, 2026-10-18

**Claims:** the CME weekend gap gets filled (folklore: "95%"); the ICT fair-value gap gets filled / acts as a
level. **Test:** [[gap-fill-myths]], pre-declared `5e40c4f`. Spot-proxy weekend gaps on BTC/ETH vs same-size
49h weekday moves; 39,551 4H FVGs on 24 symbols vs a same-distance level on momentum-matched bars; the
fade and the CE-limit trades.
```
CME  BTC |gap|>=0.5% (n 213): filled 49/66/75/86% at 24h/72h/7d/30d; weekday same-size 27/43/62/78%
     size-matched excess +9.5 / +10.3 / +1.7 / +1.7pp  (72h CI [+4.3,+16.2]; 7d CI [-4.1,+7.5]); ETH 7d +7.1 [+2.0,+12.1]
     fade at the reopen (target fill, stop 1 gap): -0.335R mean, median -1.05, win 40%; close-to-close mark-out = weekday's
FVG  CE touched 78% (bull) / 75% (bear) within 72h; matched same-distance level 78% / 74%; excess -0.0 [-1.8,+1.7] / +1.0 [-1.0,+3.0]
     limit at the CE: bull +0.038R [-0.018,+0.094], 8/12, +0.036R over the matched random limit [+0.006,+0.067]  <- LEAD, under the bar
```
Weekend moves are revisited sooner (a reverting PATH component in the first 72h), not more often by a
week, and not profitably. An FVG is revisited exactly as often as any price the same distance away. The
bullish-FVG limit is a pullback-into-impulse entry and belongs to G4. `ml-training/gap_fill_myths.py`.

## Alts follow BTC with a lag (hourly) — NOT SUPPORTED, the sign is the other way, 2026-10-18

**Claim:** "alts follow BTC with a lag" / Dow's confirmation of the averages. **Test:** [[btc-alt-lead-lag]],
pre-declared `5e40c4f`. 23 alts, hourly, 2020 → 2025-12; cross-correlation at lags 0–24h with a within-week
shuffle control; the catch-up trade after a BTC 2σ hour vs base rate and vs small-BTC-move hours matched on
the alt's own move; the reverse.
```
corr(alt[t+k], BTC[t]):  k=0 +0.679   k=1 -0.019 [-0.029,-0.009]   k=2 -0.013   k=3 -0.010   k=24 -0.031;  no alt positive at k=1
catch-up after BTC 2 sigma: P(alt goes BTC's way) 45.3% (1h) / 46.8% (4h) / 47.4% (24h); vs matched +0.6pp; net -0.19 to -0.37%
laggard filter ("hasn't moved yet"): 47-48%; reverse (alt index -> BTC): 45-47%
```
Contemporaneous co-movement, then a slight reversal that is the alt's own-move mean reversion, below
fees. `ml-training/btc_alt_lead_lag.py`.

## Trend rules as HOLDING systems (33 rules, long/cash) — NOT SUPPORTED after the data-mining correction, 2026-10-18

**Claim (the literature):** MA, breakout and filter rules beat buy-and-hold on risk-adjusted terms by missing the
long declines. **Test:** [[trend-systems-holding]], pre-declared `3f63067`. 33 rules (Detzel SMAs, BLL crossovers
and TRB, filters, KAMA, Kaufman's ER gate, regime-hold), daily, signal → next close, fee per switch, BTC/ETH/SOL/
XRP and a 24-coin basket, 2020 → 2025-12, White's Reality Check across the universe.
```
BTC  B&H Sharpe 0.66 DD -77%   28/33 rules beat on Sharpe, 33/33 smaller DD   best MA1/50 band 1%: Sharpe 1.17, DD -59%   WRC p 0.72
ETH  0.62 / -79%   19/33, 33/33   best TRB20 0.95 / -59%                     WRC p 0.82
SOL  0.60 / -96%   25/33, 33/33   best SMA50 if ER high 1.48 / -42%          WRC p 0.66
XRP  0.35 / -83%   10/33, 21/33   best SMA50 if ER high 0.89 / -49%          WRC p 0.78
basket 0.26 / -87% 27/33, 29/33   best SMA50 if ER high 1.27 / -44%          WRC p 0.43 (INCONCLUSIVE)
golden cross 50/200: at or below B&H on every asset (XRP -0.30); price>SMA200 on XRP: CAGR -1.6%, DD -94%
```
The papers reproduce and the best of 33 correlated rules on one six-year path is indistinguishable from luck.
Lead under the correction: Kaufman's efficiency-ratio gate (top rule on 3 of 5, half the volatility, ~40% time in
market). `ml-training/trend_systems_holding.py`.

## Candlestick patterns (22, raw and in context, 4H and daily) — 0 of 91 cells, 2026-10-18

**Claim:** Nison's candle set signals reversal / continuation; context (a prior leg) makes it work. **Test:**
[[candlestick-battery]], pre-declared `3f63067`. 111,314 events on 24 symbols; direction at 72h / 3d vs the base
rate; `_payoff` 2 ATR / 6 ATR / 72h vs the momentum-matched cell; Holm + WRC across the battery.
```
event-weighted P(correct) 0.5006; cells with >= 1,000 events: P 0.47-0.54, excess R -0.09..+0.07; Holm min 0.27; WRC p 0.068
raw 0.503 vs in-context 0.501; 90 INCONCLUSIVE, 1 NOT SUPPORTED, 0 SUPPORTED
rare cells with a clear excess R: three white soldiers 4H +0.44R (n 170, P 0.61); long-legged doji after a down leg, daily, +0.44R (n 133)
```
Common candles are at chance on tens of thousands of events; the two positives are rare and at the edge of what
91 cells produce by chance. A one-hour daily look-ahead in run 1 made every daily cell read +1R on both sides —
caught, recorded in [[edge-leak-daily-candle]]. `ml-training/candlestick_battery.py`.

## The remainder of the canon — patterns, calendar, leftover indicators, breadth / premium, on-chain — 0 SUPPORTED, 2026-10-18

**Test:** [[canon-remainder]], pre-declared `ba10911`; five batteries on 24 symbols (77 for breadth), 2020 → 2025-12.
```
G4 patterns   34,580 events, 38 breakout cells: 37 INCONCLUSIVE, 1 NOT SUPPORTED (daily broadening bottom -0.33R); Holm min 0.06; WRC p 0.014
              carried by: 5-bar strong streaks continue (+0.74R up / +0.30 down, n 80/83); tight 4H rectangles break DOWN and continue (+0.47 / +0.53R, n 150/99)
              H&S +0.15R [-0.02,+0.32]; doubles -0.08; Grimes pullback -0.01/-0.07; the Anti +0.02; flag -0.14 (n 105); retests +0.04R pooled; busted trades nothing
G7 calendar   expiry day |ret| 0.88/0.81x (BTC/ETH), the day BEFORE 0.73/0.74x [CIs clear of 1], NYSE holidays 0.74/0.77x; every direction cell at chance
              turn of month +0.30% [-0.26,+0.86]; day 1 of the month up 57% (+0.9%), last day 43% - a flip under the bar
G8 leftovers  26 entries: P(correct) 0.465-0.527, WRC p 0.59; MFI-80 short -0.08R NOT SUPPORTED; volume-confirmed break up +0.06R [-0.06,+0.18] over unconfirmed
              floor pivots / CPR touched LESS than a same-distance random level: R1 -3.1pp, S1 -2.9pp, BC -2.0pp (CIs clear)
              VR(6/18/42) 0.98/0.96/0.99, Hurst(R/S) 0.56: a random walk in variance
G9 cross-sec  118 cells, 0 past 55%: narrow breadth -> next day +4-7pp (BTC and alts); most alts down today -> BTC up 57% tomorrow; ETH/BTC falling -> alt week +5pp
              Coinbase premium D10 +2.4pp @24h; Kimchi D10 +3.0pp @4h (19 months) - monotone, under the fee
G10 on-chain  hash ribbons 25 signals = ordinary days (+180d +38% vs +51% all days); MVRV<1 8 episodes, +180d +92%, P 0.89 - every bottom, three bears, not a test
```
`ml-training/chart_patterns_objects.py`, `calendar_effects.py`, `leftovers_battery.py`, `cross_section_states.py`, `onchain_descriptive.py`.



## Weekly direction from weekly indicators (SMA, RSI, MACD, StochRSI, %B, momentum, breakouts, combinations, a model) — 0 SUPPORTED, 2026-10-19

User: *"test if on a weekly time frame you can predict direction by SMA or RSI or any combination of indicators."*
Pre-declared at `e3a7440` ([[weekly-direction]]). Two panels: BTC/ETH/XRP weekly bars from 2011/2016 (748 development
weeks) and the 24-coin panel from 2020 (311 weeks); 84 cells × next 1 / 4 weeks; base-rate, circular-shift and WRC
controls; Holm; a walk-forward logistic / LightGBM model on 16 weekly indicator values. **0 SUPPORTED on either panel
under either control; holdout not opened.** Every always-on state (SMA sides, crosses, MACD sign, momentum signs) is
within ±2pp of its null at one week; at four weeks the alt panel's uptrend states lean 4–6pp *against* continuation.
Overbought (RSI > 70) continues, not reverses (+6.5pp at 1w on the long panel, p 0.09). Weekly RSI < 30 on BTC marked
every bear bottom (23 rows, 91% up a month later) — descriptive; on alts the same state is a coin flip. Model AUC
0.40–0.55. **A defect in my pre-declared control:** a symbol × year base is contaminated for persistent states (iid
simulation: above SMA40 −2.0pp, below +1.8pp with no predictability); judged on the shift null instead, disclosed as an
amendment. Leads under the bar: Murphy's 4-week breakout → next week up on the long panel only (+12.4pp, Holm 0.076,
−0.1pp on alts); weekly RSI crossing below 50 → the next four weeks down on BOTH panels (−14.5 / −10.5pp, p 0.005 /
0.006, Holm 0.38 / 0.45). Script `ml-training/weekly_direction.py`.
