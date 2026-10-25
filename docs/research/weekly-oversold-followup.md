# Weekly RSI < 30 follow-up: cycle-keeping exits, and buying on oversold with no exit

**Status:** PRE-DECLARED 2026-10-24. Written before either arm was computed. Results are appended below the line.
**Script:** `ml-training/weekly_oversold_followup.py`. Parent: [[weekly-holding-systems]] (`cc7d5ce`).

## Question

The parent found that weekly RSI < 30 buys sit near BTC's cycle lows, and that the RSI 60–70 exit gives the cycle
back. The user approved both follow-ups the parent named. Both reuse the parent's data, bars, execution (weekly signal,
traded at the next daily close), fee (0.0855% per side), development window (< 2025-12-29) and holdout rule.

## Arm X: the same entry with exits that keep the cycle

**Entries:**
- weekly RSI < 30 (the user's rule);
- RSI < 35, as a robustness check.

**Exits (10).** These are fixed here and none is added after the run. "Armed" means the exit can only fire after the
arming condition has been met during the trade.

| | Exit |
|---|---|
| X1 | weekly close ≤ (1 − k) × the highest weekly close since entry; k ∈ {30, 40, 50}% |
| X2 | weekly close < SMA n, armed once a close has been above SMA n; n ∈ {20, 40, 50} |
| X3 | RSI falls below 70 after having been > 80, or below 60 after having been > 80 |
| X4 | time: 104 or 156 weeks after entry |

That makes 20 rules. The statistics are the parent's:
- CAGR, Sharpe, max drawdown, exposure and the trade list;
- the circular-shift random-timing percentile (2,000 shifts of at least 26 weeks);
- Holm across the 20 rules;
- WRC against B&H.

**The verdict rule is the parent's**, including at least 5 completed trades to be SUPPORTED. BTC has at most four RSI
< 30 episodes, so **the ceiling for every BTC rule is INCONCLUSIVE**. This arm describes; it cannot prove.

## Arm D: buying on oversold, with no exit

A saver puts in $100 every week. Nothing is sold, and cash earns 0. Strategies:

| | Strategy |
|---|---|
| D0 | Plain DCA: buy $100 every week. The benchmark. |
| D1 | Hold contributions as cash. Deploy the whole pile in every week whose close has RSI < 30; RSI < 35 and < 40 as variants. |
| D2 | Half and half: $50 DCA every week; the other $50 accumulates and is deployed as in D1 at RSI < 30. |

Buys execute at the next daily close, with the fee on each buy. Terminal wealth is BTC value plus undeployed cash, at
the last development close.

**Primary statistic:** terminal wealth ÷ D0's.
- Start-date grid: one start each January from 2013 to 2023, all ending 2025-12-28.
- The share of start years in which the strategy beats D0.

**Random-timing control:** circularly shift the strategy's set of deployment weeks (at least 26 weeks), keeping its
count of deployment weeks; 2,000 shifts per start year. Reported as the percentile of the real ratio.

**Replication:** ETH and XRP (start years 2017 onward), and the 24-coin panel (start 2021-01): the share of coins beating
D0.

**Verdict for D1 at RSI < 30:**
- SUPPORTED only if it beats D0 in at least 80% of BTC start years, AND the median random percentile is ≥ 95, AND it
  beats D0 on ETH, XRP and at least 60% of the panel.
- NOT SUPPORTED if it beats D0 in under 50% of start years.
- Otherwise INCONCLUSIVE.

The same four or so BTC episodes carry every start year, so a pass would be noted as resting on them.

## Predictions

1. **X:** the trailing exits (40–50%) and the SMA40/50 exits keep most of each cycle. BTC CAGR is within 25 points of
   B&H; max drawdown is −50 to −70%; random percentile 70–95. INCONCLUSIVE by trade count.
2. **X:** the 30% trail and SMA20 exits are stopped out early in at least one cycle, and are worse than the 40–50% /
   SMA50 versions.
3. **D1 at RSI < 30 beats DCA for starts before the 2018 and 2022 lows and loses badly for later starts.** From 2023,
   no RSI < 30 week occurs before 2025-12, so the pile sits in cash while BTC roughly quadruples. Beats D0 in 40–70% of
   start years, so INCONCLUSIVE or NOT SUPPORTED.
4. **D1's random percentile is high (≥ 90) in the start years where it deploys at all.** Deploying at oversold weeks
   beats deploying at random weeks; the cost is the idle cash, not the timing.
5. **D2 sits between D0 and D1 on every start year** and, by construction, never loses more than half of D1's
   shortfall.

---

## Results

*(to be appended after the run)*
