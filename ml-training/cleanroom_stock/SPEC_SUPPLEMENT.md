# Supplement to prereg.md (details the pre-registration names by reference to code you may not read)

- Data: SQLite `/Volumes/External/CryptoLens/marketscope-worker/marketscope.db` (OPEN READ-ONLY: `file:...?mode=ro`, uri=True),
  table `candles` (symbol, interval, timestamp [ms], open, high, low, close, volume), interval '1d'. Daily timestamps are 13:30 UTC.
- Long panel: every non-ETF symbol whose first '1d' bar is on or before 2009-05-26 (expect 63). ETFs to exclude:
  SPY QQQ IWM XLE XLF XLK XLV GLD TLT DIA XLY XLP XLI XLU XLC HYG VXX (exclude any of these present).
  Wide panel: non-ETF symbols not in the long panel whose data starts on/before 2019-01-02; use bars from 2019-01-02.
- Development ends 2025-12-28. Do NOT look at bars after that until (and unless) a cell is SUPPORTED; then holdout = 2025-12-29 → 2026-06-11.
- r1 = (close_t − close_{t−1}) / ATR_t ; r6 = (close_t − close_{t−6}) / ATR_t ; ATR = Wilder 14.
- Momentum cell edges (applied to side·r1 and side·r6, side = +1 LONG / −1 SHORT):
  R1_EDGES = [-inf, 0, .5, 1, 1.5, 2, 3, inf]; R6_EDGES = [-inf, -2, 0, 2, 4, 6, inf]
- Matched control ("take-all pool"): the same trade (same side, same hold) simulated from EVERY valid bar of that symbol.
  Cell = symbol × half-year (YYYYH1/H2 by signal date) × r1-bin × r6-bin; cell needs ≥ 5 pool bars. excess R (exR) = event R − cell mean R.
- Direction: fwd_H = close_{t+H}/close_t − 1 from the SIGNAL close; correct = sign(fwd_H) == side.
  Base rate = within symbol × half-year, the fraction of all pool bars with sign(fwd_H) == side.
- Week cluster = calendar week of the signal (all stocks in a week = one cluster). Bootstrap = resample weeks with replacement.
- White's Reality Check across an arm's judged cells: statistic = max cell mean exR; resample weeks jointly, recentre each cell by
  its full-sample mean, p = share of resamples whose max ≥ observed max.
- Pattern definitions: implement from the PUBLISHED sources, not from this repo:
  chart patterns per Lo, Mamaysky & Wang (2000, J. Finance) kernel-regression extrema method (window and bandwidth your choice,
  stated up front); Bulkowski's high-and-tight flag (≥90% pole in ≤ 2 months, flag ≤ 20% retrace); Grimes template as described
  in prereg.md; candlesticks per standard TA-Lib / Nison definitions, plus the gap patterns described in prereg.md.
