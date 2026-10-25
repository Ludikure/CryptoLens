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

Run 1, 2026-10-25, `flow_data/weekly_trend_ood_run1.txt` (fee 0.05%/side); robustness `weekly_trend_ood_fee025.txt`.
No amendments. 152 series evaluated (132 instruments, FX both ways); no series fell under the 2% peg filter (HKD's
1983 move and FRED's noon-rate noise keep it above), so nothing was skipped.

**R1 close > Hull MA 20: DOES NOT GENERALISE. R2 close > SMA 40: PARTIAL.**

| R1 vs R2 | groups with median alpha > 0 | instruments above random median | S&P 500 decades positive |
|---|---:|---:|---:|
| R1 close > HMA 20 | 1 / 5 | 51% | 1 / 10 |
| R2 close > SMA 40 | 3 / 5 | 62% | 8 / 10 |

### Group medians (timing alpha per year; 0.05% per side)

| group (n) | R1 HMA20 | R2 SMA40 | R7 ROC52 | R8 RSI<30→>70 | B&H CAGR | R2 max DD vs B&H |
|---|---:|---:|---:|---:|---:|---|
| index (23) | −0.07% | **+0.85%** | +0.18% | +1.05% | +6.3% | −42% vs −65% |
| stock (49) | −2.73% | −1.20% | −0.25% | +0.58% | +12.0% | −65% vs −69% |
| fund (18) | −0.92% | +0.02% | +0.06% | +0.26% | +9.4% | −31% vs −52% |
| future (22) | −1.35% | −1.28% | −0.05% | +1.62% | +5.5% | −66% vs −72% |
| fx (40) | +0.42% | **+0.94%** | +0.75% | −0.43% | 0.0% | −35% vs −56% |
| all (152) | −0.40% | +0.03% | +0.20% | +0.28% | +7.0% | −46% vs −65% |

- **Off crypto, timing alpha is about a percent a year, not twenty.** Every group median for every rule is within ±3%.
- **The fast rule is the worst trend rule off crypto.** R1 trails R2 in all five groups (median −0.2 to −1.1 pp), is
  behind on 61–78% of instruments, and on the S&P 500 it is negative in 9 of 10 decades (−1.4%/yr overall, random
  percentile 18). Its crypto record does not travel.
- **The slow rules carry a small, general effect**: SMA 40 and 12-month momentum (R7, the literature's rule) are
  positive on indices and currencies, flat on funds, and negative on single stocks and on front-month futures (where
  roll jumps sit in the price). S&P 500, R2 by decade: +5.7 / +2.3 / +1.9 / +0.9 / +1.2 / +2.1 / −1.0 / +2.7 / **−2.7**
  / +1.8% (1930s → 2020s).
- **The 2010s were bad for every trend rule** (only 18–34% of instruments positive), the post-2008 "trend drought" the
  literature reports.
- **What every trend rule does everywhere is cut the drawdown**: median max drawdown −46% against −65% for SMA 40,
  paid for with lower return (+4.9% against +7.0% median CAGR). The same trade it made on crypto.
- **Currencies trend in both directions**: 85–95% of the 40 FX series above the random median for R2 / R6 / R7, with
  zero drift to ride, the cleanest timing evidence in the set.
- **Mean reversion earns a little off crypto and was neutral on it**: RSI < 30 → > 70 has positive timing alpha on indices, stocks,
  funds and futures. (Correction 2026-10-25: an earlier draft said it "lost −4% to −19% on crypto"; that range belongs to the battery's other oscillator rules. RSI < 30 → > 70 itself made money on crypto — BTC +15%/yr, ETH +19%, XRP +11%, every trade a winner — with timing at the 62nd random percentile on BTC, i.e. about zero, and it trailed B&H only through exposure.) On a survivor list of 49 stocks that recovered from every dip,
  part of that is selection.

### Fees

At 0.25% per side R2 drops to 2 of 5 groups (funds turn −0.57%) and **DOES NOT GENERALISE**; R1 0 of 5. That fee is
10–20× the cost of trading an index ETF or a future, so 0.05% is the realistic case; the effect is small enough that
costs decide it.

### Predictions

1. R2 PARTIAL or GENERALISES, positive on indices, futures, FX, weakest on single stocks — **mostly held** (PARTIAL;
   futures negative).
2. R1 weaker than R2 off crypto in ≥ 3 groups — **held** (5 of 5).
3. Group medians within ±4%/yr — **held.**
4. S&P 500 R2 positive in most decades before 2010 and ≤ 0 in the 2010s — **held** (the 1990s also negative).
5. R8 negative in ≥ 3 groups — **failed**: positive in 4.

### What this means for the crypto results

- **close > Hull MA 20 is a crypto-only result.** Across 152 non-crypto series and nine decades of S&P 500 it is the
  weakest trend rule. Its forward test ([[weekly-hma20-holdout]]) continues as pre-declared, but this is evidence
  against it: what made it best on crypto is probably crypto's path, not a general property.
- **Slow weekly trend-following is a real, general, small effect**: about +1%/yr of timing on indices and currencies,
  smaller or negative elsewhere, and a consistent ~20-point cut in drawdowns. Crypto's +20%/yr is either crypto being
  far more trending than anything else, or three cycles of luck; this data cannot say which.
- The practical reading is the one the crypto tests already gave: **a slow weekly trend filter is a drawdown tool**.
