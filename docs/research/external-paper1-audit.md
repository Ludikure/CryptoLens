# Audit: Bysik & Ślepaczuk (2026), "Machine Learning-Based Bitcoin Trading Under Transaction Costs"

**Status: AUDIT + PRE-DECLARED PLACEBO. The paper was read in full before this note; the placebo
design below was written and committed before any placebo number was computed.**

Source: https://arxiv.org/html/2606.00060v1. Related: [[regime-hold]], [[five-hypotheses]] (H3
defensive flat), [[flow-positioning-direction]] (Layer C died of turnover), [[what-we-tried]].

## What the paper actually does (from the text)

| item | paper |
|---|---|
| forecast | 1-hour-ahead log return r̂(t+1), XGBoost / LSTM / iTransformer on OHLCV + 10 TA features + EGARCH vol |
| signal | sign of r̂; long-only: 1 if r̂ > 0 else 0; long-short: ±1 |
| **the rule** | move to the new position only if \|r̂\| > λ·c·\|Δpos\|, else **keep the current position**; λ = 2, c = 10 bp → **0.20%** to enter/exit, **0.40%** to reverse |
| execution | close-to-close: the position chosen at t earns the return t → t+1; **no execution delay** |
| costs | 10 bp per unit of position change, "all-in"; **no funding** although the data are Binance USD-M futures |
| walk-forward | 27 folds, 12m train / 3m validation / 3m test, hyperparameters (1,350 XGBoost trials) chosen on validation; λ fixed a priori |
| headline | long-only XGBoost: ARC 65.4%, Sharpe 1.09, MDD −67.4%, **251 trades** vs buy-and-hold 56.3% / 0.82 / −77.8% |
| no-filter version | 10,619 trades, 73.5% ARC **before costs** |
| the paper's own test | ΔSharpe vs buy-and-hold +0.27, 95% CI [−0.46, +0.95], **Holm p 0.89** — not significant |
| not reported | time in market; any matched-exposure benchmark; funding |

## Is the retention rule materially different from what MarketScope tested?

**As a source of returns — no.** The rule adds no information; it suppresses position changes. A
1-hour return forecast rarely exceeds 0.20%, so the position changes ~251 times in 70,128 hours —
an average hold of ~280 hours (~12 days). A long-only book held that long, flat occasionally, is
the structure of [[regime-hold]] / the defensive-flat test ([[five-hypotheses]] H3: 218% vs 306%
buy-and-hold, max DD −60% vs −88%), and its reported profile (a bit more return, a bit less
drawdown, no significant Sharpe gain) is that test's profile.

**As an execution mechanism — partly.** MarketScope's setups have fixed stops, targets and time
exits; nothing retains a position through a weak signal. And [[flow-positioning-direction]]'s
trading rule lost 18-23%/yr to turnover precisely because it had no such band. So the mechanism is
worth one bounded check — whether it turns a no-skill forecaster into the paper's numbers.

## The placebo (pre-declared)

**Question:** can the paper's headline be produced by the same rule driven by forecasts with NO
skill, at comparable exposure? If yes, the result is exposure + retention, not prediction.

- **Data:** Binance BTCUSDT spot 1h, 2018-01-01 → 2026-01-01 (the paper's out-of-sample span).
  **Data check first:** buy-and-hold must reproduce the paper's ARC 56.3% and Sharpe 0.82 within a
  few points, or the conventions differ and nothing is compared.
- **Placebo forecasts:** i.i.d. normal r̂ ~ N(μ, s), independent of price. s and μ set so that the
  rule produces **251 ± 25 position changes** and a target **time in market** of 50 / 60 / 70 / 80 /
  90%. 1,000 seeds per exposure.
- **Rule, costs, timing:** exactly the paper's — λ = 2, c = 10 bp, long-only, close-to-close, no
  funding.
- **Reading:** where the paper's ARC 65.4% / Sharpe 1.09 / MDD −67.4% falls in the placebo
  distribution at each exposure. **If the paper's Sharpe is below the 95th percentile of the
  placebo at any exposure between 60% and 90%, its result is not distinguishable from random
  timing at that exposure** — consistent with its own Holm p 0.89.
- **Funding estimate (the paper omits it):** Binance BTCUSDT funding paid by a long, 2019-09 →
  2025-12, annualised and scaled by exposure, reported next to the ARC gap to buy-and-hold.

## Prediction

The paper's Sharpe sits inside the placebo's 5th-95th percentile band at 70-90% exposure, and
funding for a long-biased perp book is of the same order as its +9pp/yr ARC gap over buy-and-hold.

## RESULT

*(not yet run)*
