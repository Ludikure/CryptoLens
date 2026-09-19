# Audit: Bysik & Ślepaczuk (2026), "Machine Learning-Based Bitcoin Trading Under Transaction Costs"

**Status: DONE (2026-09-19) — covered; not reproduced. Placebo pre-declared at `c673967`; the data check
forced a labelled window/convention amendment; the pre-declared prediction failed (see RESULT).**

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

## RESULT (2026-09-19) — not a new mechanism; the headline is a best-of-216 whose edge equals the funding it omits

### Data check (pre-declared) — FAILED as declared, then resolved (amendment, labelled)

On 2018-01 → 2026-01 buy-and-hold gave ARC 26.3% against the paper's 56.3%. The paper's 27 test folds
of 3 months end 2026-01-01, so its out-of-sample window starts **2019-04-01**: there B&H reproduces
**ARC 57.3%** (paper 56.3%) and **max DD −77.2%** (−77.8%). Its **Sharpe (0.82) does not reproduce**
under mean/sd (1.03) — a different convention — so every comparison was made **relative to
buy-and-hold in one convention**: the paper's headline is Sharpe ×1.33, ARC +9.1pp, max DD +10.4pp
better. A first placebo run on the wrong window was discarded unread for decisions.

### Placebo (pre-declared) — the prediction FAILED

The same rule (0.20% bar, 10 bp per change, long-only, close-to-close) driven by skill-free i.i.d.
forecasts, calibrated to 251 changes, 1,000 seeds per exposure:

| time in market | Sharpe / B&H p50 (p95) | ARC − B&H p50 | P(Sharpe ≥ ×1.33) |
|---|---|---|---|
| 50% | 0.62 (1.05) | −37.1pp | 0.3% |
| 70% | 0.75 (1.10) | −26.9pp | 0.4% |
| 90% | 0.87 (1.06) | −14.1pp | 0.0% |

Random timing LOSES to buy-and-hold (on/off exposure costs Sharpe ≈ √exposure), so the paper's
×1.33 sits above the 95th percentile at every exposure. **I predicted it would sit inside the band;
it does not.** Post-hoc (labelled): random-SIGN forecasts whose size scales with trailing 24h
volatility — the realistic no-skill null for a return regression, i.e. pure volatility timing — reach
×1.33 in at most 1.2% of runs. Neither random timing nor volatility timing produces the headline.

### Why that still does not make it an edge

1. **Selection.** About **216 configurations** were run (3 models × 3 feature tiers × 3 selection
   rules × 2 losses × 2 execution modes × 2 directions); the headline was not pre-specified.
   Neighbouring long-only cost-aware XGBoost variants score **Sharpe 0.27** (OHLCV only), 0.83
   (IC-best, ARC 50.5% — below B&H), 1.06, 1.09 and **1.22** (OHLCV+TA). With ~216 tries, a
   1-in-250 result is expected more often than not (~58% if independent). The paper's own paired
   block bootstrap agrees: ΔSharpe vs B&H +0.27, CI [−0.46, +0.95], **Holm p 0.89**.
2. **Funding omitted.** The data are Binance USD-M futures; a long perp paid **+12.8%/yr on
   average (2020-2025)** — ~9.0-11.5%/yr at 70-90% time in market, **the same size as the +9.1pp
   ARC gap**. On spot there is no funding, but at the user's venue spot costs 0.25-0.60%/side, not
   10 bp: ~251 changes cost roughly an extra 11%/yr. Coinbase dated futures carry the basis
   (~10%/yr contango) — the same drag under another name. **At executable costs the gap to
   buy-and-hold closes on every route available to this user.**
3. **No execution delay:** the position chosen at the close of hour t earns t → t+1, filled at the
   close that produced the signal.
4. **The features are Mode 1** (OHLCV + technical indicators + EGARCH) — the category this vault has
   closed for direction at 4h-30d. The paper's 1-hour horizon is shorter than anything tested here,
   and it is the one untested dimension.

### Answer to the audit question

**Is the cost-aware retention rule materially different from MarketScope's logic?**
- **As an execution rule — yes.** MarketScope's setups exit on fixed stops, targets and time; the
  flow test's trading rule lost 18-23%/yr to turnover exactly because nothing held a position
  through weak signals. The retention band is a sound, reusable principle: *do not trade unless the
  forecast clears the round-trip cost by a margin*. Worth adopting for any FUTURE signal that
  clears its own bar (e.g. H3), and for the paper bot's exit logic.
- **As a source of returns — no.** It adds no information. The paper's edge, if any, lives in hourly
  OHLCV/TA forecast timing, is fragile across neighbouring choices, is not significant against
  buy-and-hold by the authors' own test, and is the size of the funding it leaves out.

**Recommendation: record as covered; do NOT reproduce the ML search.** Reproducing would re-run a
Mode-1 search whose best case, at this user's costs, ties buy-and-hold. The unseen data available
(2026-01 → 2026-09) holds ~25 position changes — no power to confirm anything.
