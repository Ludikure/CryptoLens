# Pre-declared: the remainder of the canon queue — G4 patterns, G7 calendar, G8 leftovers, G9 cross-section, G10 on-chain

**Status: PRE-DECLARED 2026-10-18. No conditional number computed before the commit carrying this note.**

Related: [[ta-canon-coverage]] (the queue), [[gap-fill-myths]], [[btc-alt-lead-lag]], [[trend-systems-holding]],
[[candlestick-battery]] (the first five run today), [[edge-methodology]].

## Common

Hourly OHLCV, 24 symbols (`vision_backfill/klines_long/`), 4H and midnight-grouped daily bars built from it;
77-symbol 4H closes (`csv_exports_v14`) where breadth needs the wide universe. Development < 2025-12-29;
holdout 2025-12-29 → 2026-07-31, opened once for a SUPPORTED cell. Week-cluster bootstrap CIs; fee 0.171%.
Trades through `_payoff` (market or limit, 2 ATR stop, 6 ATR target, 72h) against the momentum-matched cell
mean (symbol × half-year × r1 × r6, the G5 machinery). Direction judged at 72h / 3 days against the symbol ×
half-year base rate. Holm within each battery and **White's Reality Check across each battery's cells**
(week-resampled). Verdict per cell as in [[candlestick-battery]]: SUPPORTED if P(correct) CI lower > 0.55 and
excess-R CI lower > 0; NOT SUPPORTED if P(correct) CI upper < 0.55 and excess-R CI upper < +0.02R; else
INCONCLUSIVE. A cell is judged with ≥ 50 events in ≥ 30 weeks.

## G4 — chart patterns as objects

- **Lo–Mamaysky–Wang detector:** Nadaraya–Watson kernel smoothing of closes (Gaussian, bandwidth = 0.3 × the
  Silverman rule) over a rolling 35-bar window; local extrema of the smoothed series; every run of five
  consecutive extrema classified by LMW's ten definitions (tolerance 1.5%): head-and-shoulders and inverse,
  broadening top / bottom, triangle top / bottom, rectangle top / bottom, double top / bottom. Pattern completes
  at the fifth extremum; the trade is in the pattern's canonical direction at the close of the completing bar.
- **Bulkowski's flag:** a rise of ≥ 90% (daily) / ≥ 25% (4H) over ≤ 40 bars followed by 3–15 bars whose range
  is ≤ 25% of the rise; trade LONG on the close above the consolidation's high. **Measured-move target** is
  reported (reach rate of a 1 × pole projection) but the trade keeps the standard geometry.
- **Grimes' pullback template:** impulse ≥ 3 ATR to a 20-bar high within ≤ 10 bars; pullback touching within
  1 ATR of the 20 EMA with the pullback's 3-bar momentum below the impulse's; entry LONG on the close above the
  pullback's high. Mirror SHORT. **The Anti:** 3/10 oscillator (EMA3 − EMA10) with a 16-bar signal; signal
  rising while the oscillator dips below it and crosses back up → LONG; mirror.
- **Streaks:** 3, 4 and 5 consecutive bars of the same colour with bodies ≥ the 10-bar average; trade WITH the
  streak (continuation claim) — the G5 three-soldiers lead under its own cell.
- **Three trades per LMW pattern:** the breakout (market at completion); the throwback retest (limit at the
  pattern's level — neckline or breakout line — within 10 bars, `entry_mode='limit'`); the busted pattern (if
  the breakout closes back through the level within 5 bars, market the other way). Timeframes 4H and daily.
- Predictions: LMW patterns 48–53% correct, excess R within ±0.05, head-and-shoulders no better than the rest;
  the flag positive but rare (+0.1R, n < 100); the pullback template +0.02 to +0.06R (Grimes' small positive);
  the Anti ≈ 0; up-streaks continue (+0.1 to +0.3R), down-streaks ≈ 0; zero SUPPORTED; WRC p > 0.1.

## G7 — calendar effects with real sample sizes

- **Events:** Deribit monthly / quarterly expiry (last Friday of the month, 08:00 UTC); CME BTC futures expiry
  (last Friday, 15:00 UTC); turn of month (the last calendar day and the first two); NYSE holidays 2020–2025.
  Day-of-week and sessions were tested in [[conditional-direction-search]] and are not repeated.
- **Statistics:** mean return and mean |return| of BTC and ETH on the event day (00:00 → 00:00 UTC, and 24h
  from the expiry hour) vs other days of the same weekday, ratio of |return| with a month-cluster CI; P(up) vs
  base; the 24 hours BEFORE expiry for the "max pain pin" claim (|return| ratio). Turn of month on all 24 coins.
- **Verdict:** a SIZE effect is SUPPORTED if the |return| ratio's CI excludes 1 by ≥ 20% either way; a DIRECTION
  effect if P(up) CI lower > 0.55 or upper < 0.45. Otherwise reported.
- Predictions: expiry-day |return| 1.0–1.2× (no pin, slight expansion), direction at chance; turn of month mean
  return positive by 0.1–0.3% with a CI across zero; NYSE holidays |return| 0.8–0.9×, direction at chance.

## G8 — the indicator and level leftovers, one battery

- **Entries (4H, both sides where the rule has one):** +DI/−DI cross with ADX > 20; Parabolic SAR flip (0.02,
  0.2); SuperTrend (10, 3) flip; Donchian 20 and 55 breaks; CCI(20) crossing ±100 outward (momentum) and back
  inward (fade); Williams %R(14) crossing −20 / −80 back inward; MFI(14) crossing 20 / 80 back inward; OBV
  crossing its 20-bar average; VSA effort-without-result (volume ≥ 2 × its 20-bar average with range ≤ 0.5 ×
  the 20-bar average → fade the bar's direction); inside-bar breakout; the swing-high breakout of
  [[channel-breakout]] split by **volume ≥ 1.5 × average vs below** (Dow's confirmation).
- **Levels:** floor-trader pivots PP, R1, S1 and the Central Pivot Range from the prior day, graded like the
  FVG: touch rate within 24h / 72h vs a level at the same distance on a momentum-matched bar.
- **Descriptive:** variance ratios (6/1, 18/6, 42/18 bars) and the Hurst exponent (R/S) per symbol — one number
  for "size predictable, side not"; an SADF explosiveness flag (Phillips–Shi–Yu, 90-bar minimum window) and
  the 30-day return after it.
- Predictions: every entry within ±3pp and ±0.05R; volume-confirmed breakouts within ±0.03R of unconfirmed;
  pivots touch at the random level's rate (±2pp); variance ratios 0.9–1.1 (H ≈ 0.5, slightly below on 4H);
  SADF flags ~5% of days with a negative but noisy 30-day return.

## G9 — cross-sectional structure: breadth, dominance, cross-venue premium

- **Breadth (77 coins, daily):** % above the 50-day SMA, alt advance/decline over 24h; BTC and alt-index
  P(up) at 24h / 72h / 7d by breadth quintile vs base; a **breadth thrust** (from < 30% to > 50% above the 50D
  within 10 days) as an event.
- **Dominance:** ETH/BTC 20-day slope sign and BTC's 30-day return minus the alt index's → alt-index 7d return.
- **Coinbase premium:** Coinbase BTC-USD hourly close vs Binance BTCUSDT, z-scored over 30 days (public candles
  API); **Kimchi premium:** Upbit KRW-BTC / KRW-USDT vs Binance (no FX needed). BTC P(up) at 1h / 4h / 24h by
  premium decile vs base; the top/bottom decile as events. If a public feed cannot be fetched the arm is
  reported as not run.
- Verdict as a direction state: SUPPORTED if P(up) CI lower > 0.55 (or upper < 0.45) and net mean and median
  > 0 in the claimed direction; NOT SUPPORTED if the CI is inside [0.45, 0.55]; else INCONCLUSIVE.
- Predictions: breadth quintiles within 3pp (regime descriptors, regimes are at chance); thrust n ≈ 10–20,
  reported only; dominance slope within 3pp; premium top decile +0.5 to +1.5pp at 24h, under the fee; Kimchi
  premium extremes coincide with tops in 2021 and nothing since.

## G10 — on-chain cycle indicators, descriptive only

Hash ribbons (30D vs 60D SMA of BTC hash rate; "buy" when the 30D recrosses above after a dip), MVRV < 1 and
> 3 episodes, from Coin Metrics' community API; signal dates and the 30 / 90 / 180-day BTC returns after each.
Counted, not judged: 6–12 signals is not a test. If the API is unavailable the arm is reported as not run.

## Amendments

(labelled, if any)

## Results

(to be written)
