# MarketScope Research Vault

Linked notes for the empirical research behind MarketScope's edge — backtest findings,
EV measurements, model decisions, and (critically) the **rejected** hypotheses and *why*
they were rejected. This is the "why" layer that doesn't belong in always-loaded
`CLAUDE.md`: it's the archive you consult when you ask "did we ever try X?" or "why
isn't the system doing Y?".

**This is plain markdown** — version-controlled with the code, readable by Claude Code,
and openable as an [Obsidian](https://obsidian.md) vault (point Obsidian at this folder
for the graph/backlink view). Links use `[[note-name]]` wikilink syntax.

## Conventions
- One idea per note. A finding, a rejected hypothesis, a methodology.
- Every empirical claim cites its script (`ml-training/*.py`) and the measurement basis
  (holdout / WF folds / sample size). No unsourced numbers.
- When a finding supersedes or rejects another, link both ways.
- Dates are absolute. "Pre-cost" and "survivorship" caveats stated where they apply.

## Map of content

### Edge & direction
- [[edge-methodology]] — frozen holdout, timestamp-split WF, the leakage trap. Read first.
- [[edge-leak-daily-candle]] — 🚨 the in-progress-candle leak that
  faked crypto direction. Read alongside the two notes below — it retracts them.
- [[edge-direction-primitive]] — bias ∪ dStoch union; the 12-primitive sweep. ⚠️ leak-tainted.
- [[edge-crypto-direction-model]] — dedicated direction head, 94.7% holdout. ⚠️ RETRACTED (leak).
- [[edge-stock-direction-rejected]] — same recipe → chance on stocks. The kill-test (clean).
- [[live-validation]] — the dual-gate scoreboard: turning backtest into a forward record.

### What the signal actually is
- [[strategy-variance-harvest]] — 🟢 the current truth: ML_WIN predicts *magnitude not
  direction*; barrier-ordering, shuffle-null, conditional-drift; the convex/trailing/pyramiding
  strategy; asymmetric downside-cascade drift + upside convexity; fees/venue decide viability.

### ML models
- [[ml-model-versions]] — v11 crypto / v13 stock, reliability tables, the "own-data" trap.
- [[no-stop-sizing]] — no stop, position sized by the worst 3-day move, vs the stop at equal worst-case risk: bot shorts +0.014 vs +0.198 per unit of risk, NOT SUPPORTED; app setups INCONCLUSIVE (2026-12-11).
- [[ml-v16-depth-taker]] — daily order-book depth (lagged 2 days) as five extra features: ΔAUC −0.0012 [−0.0031, +0.0005], NOT INFORMATIVE; taker ratio now from 4h futures klines in training (2026-12-08).
- [[ml-v15-retrain-2026-12]] — v15 retrain (v14 config on data to 2026-09-29) vs v14 on Oct–Dec 2026: −0.0085 AUC, FAIL; fresh months add +0.002. v14 stays (2026-12-08).
- [[ml-additive-heads]] — meta / quantile / conformal / direction heads; phase experiments.

### Strategy & execution
- [[strategy-targets-bands]] — band defaults, crypto runner widening, target selection.
- [[strategy-counter-trend]] — counter-trend reversal setups.
- [[strategy-levels]] — S/R validation: tags are noise; the "+4.3pp vs random" was a control artifact (retracted 2026-09-19, [[level-chart-lines]]).
- [[flow-positioning-direction]] — multi-exchange spot flow, perp flow, OI, funding → BTC direction at 4/24/72h: REJECTED (H3 the only lead).
- [[exchange-flow-direction]] — on-chain exchange in/outflows (Coin Metrics, daily) → BTC 7-14d: outflows → LONG at zero in R (INCONCLUSIVE); inflow-marked 24h declines don't bounce (+0.31R lead, fails the bar by its CI lower bound). Follow-up closed it.
- [[weekly-rsi-threshold-grid]] — weekly RSI buy-below / sell-above, 42 threshold pairs on 152 long-history series: none times the market (grid p 0.454, ±0.4%/yr); FX negative in every cell; RSI < 40 → > 60 −0.25% (BTC −12%).
- [[weekly-direction]] — weekly SMA / RSI / MACD / StochRSI / %B / momentum / breakout states, combinations and a model → next 1–4 weeks, BTC/ETH/XRP since 2011 + 24 coins since 2020: 0 SUPPORTED; the symbol × year base is contaminated for persistent states (rule in edge-methodology); two leads under the bar.
- [[tail-frequency-by-coin]] — descriptive: calendar weeks per year beyond ±10/20/30/50% on BTC/ETH/SOL/XRP (BTC: no 30% week in six years), and the return distribution after a 3-ATR up bar; written for the book's chapters 24 and 27.
- [[exchange-flow-mechanism]] — the mechanism (more inflow → less bounce, across all decline days) is flat on BTC and ETH; ETH does not replicate the tail (+0.07R, 6/13). INCONCLUSIVE by rule, closed as a lead.
- [[notify-gate-coverage]] — the push gate re-expressed as the strongest 10% of live bars (pre-declared 2026-10-11); the calibrated-65 level had come to pass ~65% of bars.
- [[ml-v14-drift-2026-10]] — live v14 AUC 0.48-0.60 vs 0.674 WF for four months; the decay-vs-pipeline diagnostic and the retrain plan, pre-declared 2026-10-11.
- [[flow-presample-h3-h4]] — H3 (post-flush recovery) on unseen 2020-22 data: right sign everywhere, INCONCLUSIVE; re-test with time.
- [[external-paper1-audit]] — Bysik & Ślepaczuk 2026 (hourly ML + cost-aware retention): retention is a cost filter, not an edge; headline = best of ~216 configs, gap to B&H = omitted funding. Covered.
- [[intraday-geometry-grid]] — tight stops / far targets at 1H-2H-4H scale, 300 cells, 5 coins: net ≈ −fee everywhere; REJECTED.
- [[fomc-surprise-btc]] — Fed rate SURPRISES move BTC: 2.8× the 2h range, hawkish → down (r −0.41); contemporaneous, not a forecast.
- [[liquidation-magnet]] — are liquidation clusters magnets? +12pp naive, −0.16pp once distance and time-at-price are matched.
- [[liquidation-heatmap-forward]] — a Coinglass-style forward liquidation map graded against the observed one: 2.23x, but another coin's map scores 2.05x; NOT SUPPORTED.
- [[level-chart-lines]] — the chart's own lines (S/R clusters, VWAP, POC/VA) vs a same-distance random price: none is a level.
- [[strategy-mixed-gate]] — 🟡 OPEN: the `biases_MIXED` ML gate sits above the base rate of the
  cell it unlocks (ML≥70 = 6.3% of bars). Pre-declared test, nothing shipped, nothing measured yet.

### The graveyard
- [[break-even-stop]] — the tracker's +1R break-even / half-off rule vs holding the stop: no material difference in expectancy; lower variance, higher win rate. Stays.
- [[ta-canon-coverage]] — the TA canon (Schabacker 1930 → Murphy → Bulkowski → ICT) mapped to the vault: every rule family's status and pointer; the untested ones ranked G1–G10 with designs.
- [[cryptocred-rules-map]] — CryptoCred's 12 TA lessons: ~110 rules mapped to the vault (tested / worth testing / closed category). All now tested.
- [[cryptocred-battery]] — every untested CryptoCred rule in three pre-declared batteries: 0/24 entry signals, 0/12 management rules, 0/7 level classes clear their bars; leads: TK cross, RSI-50, trailing LONG, "violent" levels.
- [[what-we-tried]] — **START HERE for "has this been tested?"** Synthesis of every strategy and
  feature tried, grouped by the SIX WAYS a hypothesis dies. Read before proposing anything.
- [[rejected-hypotheses]] — everything tested and discarded, with the numbers that killed it.


## The 2026-08-23 arc — direction closed, crash signal characterised

Twenty pre-declared tests in one session. Read [[what-we-tried]] first for the synthesis.

**Strategy tests (all failed their bars):**
- [[regime-hold]] — multi-month trend holds. Captured the 2025-26 bear (+74.7% vs −67.8%) and lost
  it all in the chop. My funding prediction was refuted by −34.6pp.
- [[five-hypotheses]] — longer horizons · cross-sectional momentum · defensive flat · ML_WIN as
  size · selling volatility. Five for five.
- [[untested-four]] — multi-asset trend · crash probability · conditional direction · dynamic R:R.
  T3 caught two of my own false positives (wrong null, non-independent observations).
- [[vol-conditioned-tail]] — passed 5/5 criteria and was overturned by its controls.
- [[regime-rotation]] — rotation loses to equal-weight and ties random.
- [[mechanism-diversification]] — passed its bar, then the window sweep qualified it heavily.
- [[mechanism-portfolio]] — the permutation control INVERTED; a random allocation beat two of three.

**The crash-overlay arc (T9→T15) — the one thing that survived:**
- [[crash-overlay]] — 7/7 on a window that could not test the bull case.
- [[full-cycle-overlay]] — bull coverage added; failed the decisive bull-retention criterion but the
  underlying claim got STRONGER (benchmark window became representative).
- [[persistence-override]] — a lookahead in my own mask inverted the ranking; caught and corrected.
- [[t9-attribution-audit]] — 5/7. Signal real, protection EPISODIC (absent through five 2023-25
  drawdowns).
- [[tail-only-overlay]] — confirmation destroys the lead time that is the entire source of value.
- [[entry-filter]] — cheap errors, cheap benefits. The declared endpoint for the branch.
- [[continuous-sizing]] — a 25% floor fixed 2021 and destroyed 2022.

**Replication and attribution (T16→T20):**
- [[replication]] — **REPLICATES** leave-one-symbol-out on 4 assets; 9 of 15 crash clusters are
  asset-specific, so not one bet counted four times.
- [[mechanism-decomposition]] — signal is asset-specific price structure, not systemic stress.
- [[price-structure-decomposition]] — it lives in TREND/MOMENTUM (−0.0501 AUC); price structure is
  net NOISE; tail shape was **never in the feature set**.
- [[momentum-index]] — my linear position score failed; reported as my inadequate baseline.
- [[activity-index]] — activity projection also failed, on six FRESH assets. Both projections
  negative → the information is interactive, not linear.

**Structural premium:**
- [[funding-carry]] — the only mechanism needing no forecast. ~8% net covered at Coinbase; dead if
  the spot leg must be bought. `GET /basis` monitors it.

## The two caveats that touch almost everything
1. **Survivorship** — the symbol universe only contains instruments that trade today. No
   delisted tokens. Real, unmodeled, can't be fixed with the current data.
2. **Execution** — all R/EV figures are pre-slippage, pre-funding, measured on the raw
   24h direction or excursion. Live net-of-cost is lower. [[live-validation]] is the only
   thing that will measure the real gap.
