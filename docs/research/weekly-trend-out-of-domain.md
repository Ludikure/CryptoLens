# Weekly trend rules out of domain: a century of stocks, indices, funds, futures and currencies

**Status:** PRE-DECLARED 2026-10-25. Written after the download and before any rule was computed on the new data.
Results are appended below the line. **Scripts:** `ml-training/longhist_download.py`, `ml-training/weekly_trend_ood.py`.
Parents: [[weekly-indicator-holding-battery]], [[weekly-rsi-ma-combos]], [[weekly-hma20-holdout]].

## Question

User: *"Would it make sense to train ML on a weekly …"* → (no; the limit is independent data) → *"Yes. Download any
instrument that has many years of data."*

On crypto, weekly trend rules earned +16–26%/yr of timing alpha on BTC, but BTC has three cycles, and the corrections
for the ~100 rules tried left every one INCONCLUSIVE. **Is weekly trend-following a property of markets or of BTC's
short history?** Instruments with decades of data can answer that without tuning anything: the rules below were
chosen on crypto and are applied unchanged. Every year of this data is out of sample for them.

## Data (downloaded 2026-10-25, `flow_data/ext/longhist/_manifest.csv`)

132 instruments, all public:

| group | n | source | first data | notes |
|---|---:|---|---|---|
| index | 23 | Yahoo | S&P 500 1927, NYSE 1965, Nikkei 1965, Nasdaq 1971, others 1979–1997 | price indices (no dividends); ^SPGSCI is a commodity index |
| stock | 49 | Yahoo, dividend- and split-adjusted | 1962–1986 | large US companies still listed today: a **survivor list chosen with hindsight** |
| fund | 18 | Yahoo, adjusted (total return) | 1980–1996 | Vanguard / Fidelity / T. Rowe funds incl. long Treasuries, bonds, high yield, gold miners, energy, REITs |
| future | 22 | Yahoo front-month, unadjusted | 1997–2002 | metals, energy, grains, softs, livestock, bonds, equity index; **roll jumps are in the price** |
| fx | 20 | FRED H.10 noon rates | 1971–1995 | close only; each pair tested in both directions (series and 1 / series), 40 series |

**Exclusion fixed here:** a series whose annualised daily-return volatility is below 2% over its history is a peg and is
dropped (expected: HKD). Kellogg (K) failed to download (acquired) and is not in the 49.

## Method

- Weekly bars from trading days: Monday → Friday calendar weeks with ≥ 3 trading days; the current incomplete week is
  dropped. Signal at the week's last close, traded at the next trading day's close (position earns from the day after).
- Long or cash, cash earns 0. Fee 0.05% per side (0.25% robustness). Annualisation uses each series' own trading days
  per year.
- Each rule starts after a 60-week warm-up.
- **Timing alpha** (net − average exposure × the instrument's return, annualised): rate-invariant to first order, so
  cash earning 0 instead of T-bills does not bias it. **Random-timing percentile**: 2,000 circular shifts of at least
  26 weeks.
- Decades: timing alpha per calendar decade for every instrument with ≥ 5 years in that decade.

## Rules (8, close-only so every series can carry them)

| | rule | role |
|---|---|---|
| R1 | close > Hull MA 20 | **primary** (the crypto battery's best-replicating rule, under forward test) |
| R2 | close > SMA 40 | **secondary** (the crypto MA test's best BTC rule) |
| R3 | close > EMA 20 | descriptive |
| R4 | RSI 14 > 50 | descriptive |
| R5 | Coppock curve rising | descriptive |
| R6 | ROC 13 > 0 | descriptive |
| R7 | ROC 52 > 0 (classic 12-month time-series momentum) | descriptive |
| R8 | RSI < 30 → out at > 70 | mean-reversion control |

## Verdict (for R1 and R2 separately)

Groups: index, stock, fund, future, fx (both directions pooled).

- **GENERALISES:** median timing alpha > 0 in ≥ 4 of 5 groups, AND ≥ 60% of all instruments with random-timing
  percentile > 50, AND S&P 500 timing alpha > 0 in ≥ 6 of its 10 decades (1930s–2020s).
- **DOES NOT GENERALISE:** median timing alpha ≤ 0 in ≥ 3 of 5 groups, OR < 50% of instruments above the 50th
  percentile.
- Otherwise **PARTIAL**.

Instruments within a group share a market (49 US stocks are partly one bet), so the shares are descriptive and the
group and decade counts carry the weight. Descriptive, not judged: R1 − R2 per group (does the fast rule beat the slow
one off crypto?); R3–R8 the same tables.

## Predictions (mine, before the run)

The literature (time-series momentum across futures since the 1960s; the 10-month SMA on US stocks since 1900) says
trend timing exists across markets, smaller in the last fifteen years.

1. **R2 (SMA 40): PARTIAL or GENERALISES**, positive on indices, futures and FX; weakest on single stocks.
2. **R1 (HMA 20) is weaker than R2 off crypto**: in calmer markets a fast rule whipsaws more relative to the trend it
   catches. Median R1 − R2 < 0 in at least 3 groups.
3. Timing alpha off crypto is small: group medians within ±4%/yr (crypto's was ~20%).
4. S&P 500: R2 positive in most decades before 2010, ≤ 0 in the 2010s.
5. R8 (RSI < 30 → > 70) has negative median timing alpha in ≥ 3 groups.

---

## Results
