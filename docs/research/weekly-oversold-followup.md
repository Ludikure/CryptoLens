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

Run 2026-10-24, `ml-training/weekly_oversold_followup.py`. Output: `flow_data/weekly_oversold_run2.txt`, CSVs
`weekly_oversold_{X,D}.csv`. **Nothing is SUPPORTED. Arm D is NOT SUPPORTED. The holdout was not opened.**

**Amendments.** Both are labelled; neither changes a rule or a threshold.

- **A1, applied before the run.** Entries count only once the parent's warm-up window has started. This removes the
  carried-in position the parent's M3 suffered from.
- **A2, a display bug fixed after run 1.** The 24-coin panel contains BTC, ETH and XRP. Their rows merged into the
  long-panel tables of arm D, which gave BTC twelve start years, and the panel share excluded those three coins.
  Run 2 tags the panel rows; arm X's output is byte-identical.
- **Added after seeing run 1, descriptive only:** the average price paid per coin by D1, relative to DCA.

### Arm X: a better exit recovers part of the cycle, and still does not beat holding

BTC, 2012-08 → 2025-12. B&H: CAGR +94.6%, Sharpe 0.85, max DD −85%. WRC p across the 20 rules is 0.815.

| Entry RSI < 30, exit | CAGR | Sharpe | max DD | random pct | BTC trades |
|---|---:|---:|---:|---:|---|
| sell > 70 (the parent's rule) | +15.0% | 0.59 | −36% | 62.5 | +74%, +123%, +67% |
| trail 40% | +52.2% | 0.90 | −66% | 59.4 | +3,072%, +103%, +327% (open) |
| < SMA50, armed | +53.1% | 0.87 | −66% | 62.5 | +3,182%, +103%, +347% |
| RSI > 80, then < 70 | +39.8% | 0.82 | −63% | 65.8 | +203%, +1,317%, +106% |
| **hold 156 weeks** | **+87.0%** | **1.14** | −63% | **91.5** | +6,179%, +1,234%, +419% |
| trail 30% | +24.9% | 0.67 | −50% | 50.8 | +927%, +137%, −19% |
| < SMA20, armed | +4.7% | 0.19 | −50% | 37.9 | −3%, +137%, −19% |

**What the cycle-keeping exits do:**

- **They triple the CAGR of the RSI 70 exit,** to about 40–53%.
- **They still trail B&H by 40–55 points a year.** B&H was already long during the 2012–14 run before the first
  oversold week. Each rule also gives back 40–50% from the top before it exits.
- **Their Sharpe sits at about B&H's,** and their drawdown is −63% to −70% against −85%.
- **Exits that are too tight are worse.** The 30% trail and the SMA20 exit sold in November 2022, at −19%, near that
  cycle's low.

**The best rule, "buy at RSI < 30 and hold three years":**

- It is the only one ahead of B&H on Sharpe (+0.29).
- Its random percentile is 91.5 on BTC, 88 on ETH and 92 on XRP, and it beats random timing on 83% of the panel's
  coins.
- **It is still not evidence.** It is the halving cycle's length chosen with hindsight, it is the best of 20 rules on
  three trades, and WRC p is 0.82.

The RSI < 35 entries are worse with almost every exit.

### Arm D: saving cash for oversold weeks loses to plain DCA, in every BTC start year

Saving $100 a week and deploying the whole pile at weekly RSI < 30 (D1). Terminal wealth at 2025-12-28 as a multiple
of plain $100/week DCA:

| BTC start | 2013 | 2014 | 2015 | 2016 | 2017 | 2018 | 2019 | 2020 | 2021 | 2022 | 2023 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| D1 RSI < 30 ÷ DCA | 0.45 | 0.71 | 0.24 | 0.37 | 0.75 | 0.92 | 0.55 | 0.73 | 0.92 | 0.65 | 0.55 |
| random pct | 92 | 87 | 39 | 76 | 100 | 96 | 87 | 91 | 84 | 64 | — |
| avg price paid ÷ DCA's | 1.64 | 1.01 | 2.95 | 1.86 | 0.86 | 0.67 | 1.12 | 0.77 | 0.51 | 0.53 | — |
| cash never deployed | 26% | 29% | 31% | 34% | 38% | 43% | 49% | 57% | 69% | 86% | 100% |

- **The split rule does not rescue it.** Half DCA, half saved (D2) sits between the two, as it must: 0.62–0.96, never
  above DCA.
- **The other assets agree.** ETH beats DCA in 1 of 7 start years and XRP in 0 of 7.
- **Verdict: NOT SUPPORTED.**

**Why buying the bottoms loses to buying every week:**

- **Each oversold week is better than a random week.** The random percentile is high, median 87, so the timing
  itself is fine.
- **The cash waits.** On BTC, oversold weeks came three times in thirteen years. Money saved during an uptrend is
  spent at the next bottom, and that bottom is usually higher than what DCA paid during the uptrend. Starting in
  2015, the saver paid 2.95× DCA's average price.
- **Nothing was deployed after June 2022.** Everything contributed from mid-2022 is still cash at 2025-12, while BTC
  rose about 4×.
- **Looser entries do not change this.** RSI < 35 and < 40 beat DCA in 2 of 11 BTC start years. XRP at RSI < 35 beats
  it in 6 of 7, a single-asset result.

**The 24-coin panel looks better and is one episode.** Started 2021-01, D1 beats DCA on 79% of coins (median 1.63×,
random pct 95). That is the 2021 top bought by DCA against the 2022 bottom bought by the saver. It is the same cycle
the BTC 2021 column shows (0.92 there, because BTC's 2021 drawdown was shallower than the alts').

### Predictions

| # | Prediction | Outcome |
|---|---|---|
| 1 | The 40–50% trail and SMA40/50 exits come within 25 points of B&H, random pct 70–95 | **Failed.** 40–55 points short, pct 52–62. SMA40 failed badly (+16%). |
| 2 | The 30% trail and SMA20 exits are worse | Held |
| 3 | D1 beats DCA in 40–70% of start years | **Failed, and worse than predicted: 0 of 11.** The cost is not only the cash idle at the end; the deployed cash also buys higher than DCA did. |
| 4 | Random pct ≥ 90 where D1 deploys | Half held: median 87, range 39–100 |
| 5 | D2 sits between D0 and D1 | Held, by construction |

### What it means

Weekly RSI < 30 marks good weeks to buy BTC. **None of the ways tested here of acting on it alone beat simply holding
BTC or simply buying every week.**

- **Selling early (RSI 60–70)** forfeits the cycle.
- **Cycle-keeping exits** recover about half the gap. The only rule ahead of holding is a hindsight three-year hold on
  three trades.
- **Waiting in cash for the signal** costs more than the signal saves.

Untested: using the signal only to buy *extra* on top of regular DCA, from outside money. That is a different
question, because it adds capital, and every oversold week so far has been a good one to add.
