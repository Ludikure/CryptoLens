# Appendices

## A. Data, code and the reproducibility record

**Data.** Binance spot and USD-margined perpetual klines (hourly for 24 symbols, 4-hour with 110 engineered
features for 77 crypto symbols and 159 US stocks), 2020-01 → 2026-06/07; Binance Vision daily archives
(aggregated trades, open interest, funding); Bybit and OKX spot trades (five-minute aggregates);
Coinbase Exchange hourly BTC-USD (2020 → 2026); Upbit KRW-BTC and KRW-USDT hourly; Bitstamp and Coinbase Exchange daily BTC, ETH and XRP (2011 →, for the weekly panel and for valuing
realized cap); the Bitcoin hash rate from block headers (mempool.space's chain-derived daily series) and realized cap
computed from Google's public copy of the Bitcoin ledger (`bigquery-public-data.crypto_bitcoin`), both ours (Chapter 23);
Coin Metrics community daily exchange-flow estimates (used for analysis only, none reproduced; Chapter 22); the SF Fed's Monetary
Policy Event-Study Database (FOMC surprises); the project's own forced-liquidation feed (ten symbols,
from 2026-08-23) and paper-trading log. Development ends 2025-12-29; the holdout runs from 2025-12-29 to the end of each
data set (six to seven months, through 2026-06 or 2026-07) and was opened only for cells that passed development.

**Method.** Every test is a Python script in `ml-training/` reading those files, with a research note in
`docs/research/` committed *before* the script ran. Shared machinery: `_payoff.py` (the trade simulator —
market and resting-limit entries on hourly paths, ATR stops and targets, time exits, fees; versioned, with
parity tests), `_canon_common.py` (bars, matched-cell controls, week-cluster bootstrap, Holm, White's
Reality Check), `channel_breakout_test.py` and `level_validation.py` (the momentum bins and the ATR series
every battery reuses).

**The record.** Pre-declaration commit → results commit, by chapter:

- **Chapter 1, 8** — `level-chart-lines.md` · pre-declared `2b1715f` · scripts `chart_levels_test.py`, `level_control_diagnostic.py`
- **Chapter 5** — `regime-hold.md`, `five-hypotheses.md` · pre-declared (frozen 2026-08-23) · scripts `regime_hold_test.py`, `h1_horizon_test.py`
- **Chapter 6** — `ma-cross-direction.md` · pre-declared `53eb627` · results `5072e80` · script `ma_cross_direction.py`
- **Chapter 7** — `conditional-direction-search.md` · pre-declared `bed7750` · results `967dc03` · script `cond_direction_*.py`
- **Chapter 7** — `rally-precursors.md` · pre-declared `78c2b23` · results `1fd0cc3` · scripts `rally_precursors.py`, `rally_model.py`
- **Chapter 5** — `indicator-regime-sweep.md` · pre-declared `028ab33` · results `b8a0c65` · script `indicator_regime_sweep.py`
- **Chapter 9** — `channel-breakout.md`, `channel-rail-fade.md`, `level-trend-channels.md` · pre-declared `93c69d8`, `540ea37` · scripts `channel_breakout_test.py`, `channel_fade_test.py`, `level_channel_test.py`
- **Chapter 8, 10, 16, 26** — `cryptocred-battery.md` · pre-declared `25a6137` · scripts `cred_signals.py`, `cred_management.py`, `cred_levels.py`
- **Chapter 11** — `gap-fill-myths.md` · pre-declared `5e40c4f` · results `676433d` · script `gap_fill_myths.py`
- **Chapter 12** — `liquidation-magnet.md`, `liquidation-heatmap-forward.md` · pre-declared `e75ecf8`, `1e0541a` · script `liq_heatmap.py`
- **Chapter 13** — `candlestick-battery.md` · pre-declared `3f63067` · results `25c5225` · script `candlestick_battery.py`
- **Chapter 14, 15, 20, 16, 19** — `canon-remainder.md` · pre-declared `ba10911` · results `1d2f090` · scripts `chart_patterns_objects.py`, `calendar_effects.py`, `leftovers_battery.py`, `cross_section_states.py`
- **Chapter 23** — `canon-remainder.md` (G10, descriptive) · pre-declared `ba10911` · results `1d2f090` · scripts `onchain_own_series.py` (hash rate, realized cap, MVRV from public data; `sql` writes the BigQuery query), `onchain_descriptive.py --source own`
- **Chapter 17** — `trend-systems-holding.md` · pre-declared `3f63067` · results `25c5225` · script `trend_systems_holding.py`
- **Chapter 16, 17, 28** — `weekly-direction.md` · pre-declared `e3a7440` · results `b2e9756` · script `weekly_direction.py`
- **Chapter 24, 27** — `tail-frequency-by-coin.md` (descriptive) · script `tail_frequency_by_coin.py`
- **Chapter 19** — `btc-alt-lead-lag.md` · pre-declared `5e40c4f` · results `676433d` · script `btc_alt_lead_lag.py`
- **Chapter 21** — `fomc-surprise-btc.md`, `news-catalyst-test.md` · pre-declared `35ac4f9` · scripts `fomc_surprise_test.py`, `news_catalyst_test.py`
- **Chapter 22** — `flow-positioning-direction.md`, `flow-presample-h3-h4.md`, `exchange-flow-direction.md`, `exchange-flow-mechanism.md`, `funding-carry.md` · pre-declared `cc8ffaa`, `4966bf8`, `b8edc84`, `947d84f` · results `0e36916` · scripts `flow_direction_test.py`, `flow_presample_test.py`, `exchange_flow_test.py`, `exchange_flow_mechanism.py`
- **Chapter 24, 25** — `strategy-variance-harvest.md`, `stop-width.md`, `stop-target-joint.md` · pre-declared `e286e31` · scripts `barrier_ordering.py`, `strategy_pyramid.py`, `conditional_drift.py`, `phase3_stop_width_test.py`
- **Chapter 26** — `break-even-stop.md`, `intraday-geometry-grid.md` · pre-declared `263abbe`, `b60a332` · scripts `break_even_test.py`, `intraday_geometry_grid.py`
- **Chapter 13, 14, 15 (US stocks)** — `stock-replication.md` · pre-declared `7581e54` · results `29cb8ec` · script `stock_replication.py` (daily bars of 63 US stocks 2009–2025 and 68 more from 2019, from the app's market-data archive)
- **Chapter 3** — `edge-leak-daily-candle.md`, `external-paper1-audit.md` · pre-declared `c673967` · scripts `direction_leak_audit.py`, `paper1_placebo.py`

The synthesis the book is drawn from is `docs/research/what-we-tried.md`; the graveyard with every
killing number is `rejected-hypotheses.md`; the methodology and its standing rules is
`edge-methodology.md`; the eight-book coverage map is `ta-canon-coverage.md`.

## B. The battery tables

The full cell-level tables are in the notes above and in `ml-training/flow_data/` as CSV (`g1_*` through
`g10_*`, `ma_cross_cells.csv`, `cond_direction_states_dev.csv`, `rally_precursors_cells.csv`, `weekly_direction_cells.csv`,
`weekly_direction_amended.csv`). A summary of
every verdict the book reports:

| battery | cells | supported | not supported | inconclusive |
|---|---|---|---|---|
| indicator × regime (Ch. 5) | 24 | 0 | 0 | 24 |
| conditional direction states (Ch. 7) | 138 | 1 (and not tradeable) | — | — |
| rally-precursor cells (Ch. 7) | 308 | 0 | — | — |
| golden / death cross (Ch. 6) | 10 | 0 | 5 | 5 |
| CryptoCred entries / management / levels (Ch. 8, 16, 26) | 24 / 12 / 7 | 0 / 0 / 0 | 2 / — / 6 | — / — / 1 |
| gap fill, CME and FVG (Ch. 11) | 2 coins + 2 sides | 0 | 1 | 3 |
| BTC → alt lead-lag (Ch. 19) | 6 + correlations | 0 | all | — |
| trend holding systems (Ch. 17) | 5 assets × 33 rules | 0 | 4 assets | 1 |
| candlesticks (Ch. 13) | 91 | 0 | 1 | 90 |
| chart patterns (Ch. 14, 15) | 38 breakout + 17 busted | 0 | 2 | 53 |
| calendar (Ch. 20) | 16 size cells + turn of month | 0 size, 0 direction | — | — |
| leftover indicators (Ch. 16) | 26 | 0 | 1 | 25 |
| cross-sectional states (Ch. 19) | 118 | 0 | 44 | 74 |
| US stocks: Bulkowski patterns (Ch. 14) | 14 | 1 (holdout too small) | 0 | 13 |
| US stocks: Grimes, the Anti, streaks (Ch. 15) | 10 | 0 | 1 | 9 |
| US stocks: Nison candlesticks incl. gap patterns (Ch. 13) | 64 | 0 | 1 | 63 |
| weekly indicator states, combinations and model (Ch. 16, 17) | 84 cells × 2 horizons × 2 panels | 0 | 50 | 118 (24 under-powered) |

## C. Reading the eight books: a verdict each

- **Murphy, *Technical Analysis of the Financial Markets* (1999).** The encyclopedia of the chart canon.
  Every chapter maps to a tested result here and none of its signal rules survives on crypto; its risk chapter is
  fine; its open-interest rule 1 is contradicted on perpetuals. Read it to know what everyone else is
  looking at.
- **Bulkowski, *Encyclopedia of Chart Patterns* (3rd ed., 2021).** The most statistical book in the field.
  Its statistics have no control group. On crypto its "average rise after a pattern" measures as the
  average rise after a strong bar; on US stocks, 2009–2025, the average move to the ultimate high after a
  pattern is 0.89 to 1.13 times the move after a day with the same momentum. One pattern, the broadening
  bottom bought on stocks, passed development on two samples and awaits a holdout. Chapter 14.
- **Nison, *Japanese Candlestick Charting Techniques* (2nd ed., 2001).** Twenty-two patterns at 50.06% on
  111,314 crypto events; his context rule adds nothing. On US stocks, with the gap patterns crypto cannot form,
  0 of 64 cells supported on 124,354 events; the small excess left is the one-week reversal of the leg the
  pattern sits on. Chapter 13.
- **Kaufman, *Trading Systems and Methods* (6th ed., 2019).** The systems encyclopedia, with code. Its
  trend-system comparisons reproduce here and fail the correction; its efficiency-ratio noise gate is the
  one lead the trend chapter produced. Its testing chapters are good.
- **Grimes, *The Art and Science of Technical Analysis* (2012).** The one practitioner who tests against a
  baseline; his "two forces" framing is this book's central finding stated in 2012; his pullback template
  is at zero on crypto and, in this mechanical form, 0.2R a trade below its control on US stocks. Worth reading for the method, not the trades.
- **Aronson, *Evidence-Based Technical Analysis* (2007).** The methodology the field ignored: objective
  rules, controls, data-mining bias, White's Reality Check, 6,402 rules on the S&P with zero survivors. The
  book this one is a crypto appendix to.
- **Douglas, *Trading in the Zone* (2000).** No rules to test. Its central prescription — run the edge
  mechanically and stop judging trades — is consistent with this book's results; its suggested twenty-trade
  sample is, by this book's arithmetic, too small to tell an edge from luck.
- **López de Prado, *Advances in Financial Machine Learning* (2018).** Not technical analysis; the method
  of the volatility model. Triple-barrier labels, meta-labeling and purged cross-validation are already
  his; two concrete notes for the next retrain.

## D. Glossary

- **ATR** — average true range, the typical bar-to-bar movement of a coin, used as the unit for stops,
  targets and distances so that coins of different prices and volatilities compare.
- **R** — one unit of risk: the distance from entry to the initial stop. A trade that makes twice what it
  risked is +2R. "Per opportunity" means an unfilled resting order counts as 0R.
- **Base rate** — how often the outcome happens anyway, in the same coin over the same half-year. Every
  hit rate in the book is reported against it, because a 64% "down" rate in a market that is down 60% of
  the time is four points, not fourteen.
- **Matched control** — the comparison that differs from the claim in only the one respect the claim is
  about: a random price the same distance away; a bar with the same one- and six-bar return in ATR that
  did not form the pattern; the same map on a different coin.
- **Cluster** — the unit of independent evidence. Coins move together, so the book counts calendar weeks
  (and, where wider, coins) rather than events when it builds a confidence interval.
- **Holm** — a correction for testing many cells at once; the smallest p-value is multiplied by the number
  of cells, the next by one fewer, and so on.
- **White's Reality Check** — a correction for picking the best rule from a universe: resample the data,
  recompute every rule, and ask how often the best of the resampled universe beats the real best.
- **Holdout** — the last six to seven months of data (from 29 December 2025), set aside before any test was designed and opened once, for a
  result that already passed on the earlier data.
- **Supported / not supported / inconclusive** — the three verdicts, against bars written down before the
  test ran. *Inconclusive* means the data could not tell at this sample size; it never means "maybe".
- **Lead** — a positive result that did not clear its bar, listed for a forward look on new data and
  never treated as a finding.
