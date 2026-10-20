# Title: *The Chart Says Nothing* (working title until 2026-10-20: *Nothing on the Chart*)
## Every technical-analysis myth, measured on six years of crypto

**Status:** first draft begun 2026-10-18. Source: the MarketScope research vault (`docs/research/`), ~50
pre-declared tests, ~600,000 events across the 2026-10-18 batteries alone, 24–77 symbols, 2020–2026.
Every number in the book traces to a committed note and a script; the appendix maps them.

**Reader:** someone who has read Murphy, Nison or Bulkowski, trades crypto, and has never seen a control
group. The book does not assume statistics beyond "what would a coin flip do".

**Promise on the cover:** not "technical analysis doesn't work", which sells nothing and proves less, but
*how to find out whether any chart claim works, with the answers for the ones everybody uses*.

**Scope statement, page one:** crypto, 2020 through mid-2026, surviving coins, one period. Where a result
came from stocks it says so. Nothing here is about 1950s equities, and the book says why that matters.

---

## Part I — How to test a chart claim

1. **What would a random price do?** The question the canon never asks. The +4.3pp support/resistance
   claim that became −1.3pp when the control was allowed to be a random price. Channels that beat a
   random line by 4 points and lose to a flat line. A liquidation heatmap that scored as well on the wrong
   coin. The one rule: a chart claim is a claim about a difference, and you need the other half.
2. **Write the bar down first.** Pre-registration, in a git log. Why "missed by 4 points" stays a miss.
   Multiple comparisons: Holm within a test, White's Reality Check across a universe (how 28 of 33 trend
   rules beating buy-and-hold became "the best of 33 by luck"). Counting power in weeks, not events. The
   frozen holdout, opened once. Mean AND median. The both-sides-positive fingerprint of a look-ahead.
3. **Six ways a hypothesis dies.** Already in the price; real but redundant; real but smaller than the
   fee; a measurement artifact; a clean null; right edge, wrong venue. The in-progress-candle leak that
   produced a 94.7% direction model, how it passed three audits, and what finally caught it.

## Part II — Direction, the central myth

4. **Direction is a coin flip.** Twelve indicator primitives at ~50%. Two dedicated models. 740,000 level
   rejections at 50.1–50.4%. Nearest-neighbour analogs at 52–53%. A clean direction model at AUC 0.50–0.55.
   And why a 54% decline is invisible to every one of them: 50.6% down bars, drift one-seventieth of noise.
5. **Trends exist and still don't help.** Being in a trend regime is 50/50 per bar; longer horizons are
   LESS predictable (AUC 0.74 → 0.68 → 0.67 at 24h / 7d / 30d); the 2025–26 bear captured by a holding
   rule without a single correct per-bar call. Trend capture and trend prediction are different things.
6. **The golden cross and the death cross.** 756 crosses on 77 coins: 44% up in the first four hours after
   a golden cross; 58% down over the following week; at a month, the market's own drift. XRP: nine golden
   crosses, nine down months. The regime-age trap in the control.
7. **"There must be some circumstance where it's predictable."** 46 states × 3 horizons. One survivor —
   a 3-ATR up bar leans down 57%, confirmed at 69% on the holdout — and it loses money, because the 14%
   that keep running are enormous. Accuracy on a fat-tailed variable is not expectancy.

## Part III — Levels and lines

8. **Support and resistance versus a random price.** Nine ways to rank a level (test count, flips,
   timeframe, Fibonacci ratio, formation volume, volume-at-price, day boundary, month boundary, slope) and
   none works; the retraction; "price rejects nine times in ten at any horizontal line".
9. **Trendlines and channels.** A fitted line beats a random line by 4 points and loses to a flat line
   through the same pivot in 19 of 20 half-years; its slope carries no information; the break nets zero and
   the bounce loses before fees, worse the more visible the line.
10. **Pivots, prior-day extremes, VWAP, POC.** The level classes that measure BELOW random:
    prior-day highs and lows, weekly opens, monthly lows, floor pivots. Where the stops are.
11. **"Gaps get filled."** The CME weekend gap: revisited within 72 hours 10 points more than a same-size
    weekday move, no more by a week, and the fade loses. The fair-value gap: revisited 78% of the time,
    exactly as often as any price the same distance away. Nison's windows, 2001, same claim.
12. **Liquidation levels.** Clusters that are not magnets once distance and dwell time are matched; a
    forward heatmap that scores 2.23× on its own coin and 2.05× on another's; cascades that are the move,
    not its predictor. The one real thing: forced liquidations cluster 30–40× beyond seven-day extremes —
    because the crowd puts its stops where the books say to.

## Part IV — Patterns and candles

13. **Candlesticks.** 22 patterns, 111,314 events, raw and in Nison's context: 50.06% correct. Context adds
    nothing. The two rare three-bar cells that stand out and what the battery-wide test says about them.
14. **Chart patterns as objects.** Head-and-shoulders, triangles, rectangles, broadening formations,
    double tops and bottoms detected by Lo–Mamaysky–Wang's method; breakout, retest and busted trades; the
    Reality Check that rejected "all noise" and pointed at five-bar streaks and downside rectangle breaks.
    Why a battery-level rejection is a lead list and not a result.
15. **Streaks, pullbacks, flags and the Anti.** Grimes' template at zero on crypto; Bulkowski's flag
    negative; three soldiers continue and three crows reverse; five strong bars continue.

## Part V — Indicators and systems

16. **Oscillators and the rest.** RSI (30/70, 50-hold, failure swings, divergence), Stochastics, MACD, CCI,
    Williams %R, MFI, DMI, Parabolic SAR, SuperTrend, Donchian, Ichimoku, Bollinger extremes: the
    batteries, the one lead (RSI holding 50, +0.057R), and fading band extremes losing.
17. **Trend-following as a holding system.** 33 rules on four coins and a basket: most beat buy-and-hold
    on Sharpe, all have smaller drawdowns, and the Reality Check says the best is the best of 33 by luck.
    The 200-day rule's negative six-year return on XRP. Kaufman's noise gate.
18. **Volume.** Confirmation adds +0.06R with a CI across zero on upside breaks and nothing on downside;
    OBV, VSA, volume-at-level, whale prints, liquidation volume: real activity, redundant with volatility.

## Part VI — Everything else people say

19. **"Alts follow BTC."** Contemporaneous correlation 0.68; lag-1 −0.019; after a BTC 2σ hour the alt
    goes BTC's way 45% of the time. Breadth, dominance, Coinbase and Kimchi premia: 2–7 points at the
    extremes, under the fee.
20. **Calendar.** Expiry days are ordinary; the day before is 27% quieter; NYSE holidays 25% quieter;
    weekday effects of 34 points in move probability that masquerade as news effects.
21. **News and the Fed.** 986 releases, a clean null after day-of-week stratification. FOMC surprises move
    BTC 2.8× and in the hawkish direction — and the move is over before you can act on it.
22. **Flows, whales, funding, open interest.** Three-exchange spot flow, perp flow, OI, funding: no direction.
    Exchange in/outflows at zero. Price-up and aggressive buying are the same event.
23. **Cycle indicators.** MVRV below 1 marked every bottom in eight episodes; hash ribbons are ordinary
    days; three bear markets are not a sample.

## Part VII — What survives, and what to do

24. **Size is predictable.** Volatility clustering; a model that forecasts a 1.5-ATR move with AUC 0.67 and
    cannot say which way; a rally detector that detects crashes equally well.
25. **Structures that don't forecast.** The convex trailing trade (+0.15R gross, −0.01R at retail fees);
    pyramiding into established moves; the cash-and-carry (~8–12% net, covered); fees as the binding
    constraint in everything.
26. **Management rules the books argue about.** Break-even stops: no material difference. Tight stops: only
    the fee changes. Wider stops and farther targets: the R:R lever is the larger one.
27. **Buy and hold beat everything.** 561% vs the best active 325%; defensive flat that removed the crash
    at a 29% cost; what a retail trader should do with this, by coin.
28. **The lead list.** Six things under the bar and the honest way to treat them: a forward log, not another
    backtest.

## Appendices

A. Data, code and the reproducibility record (every chapter's note and script, with commit hashes).
B. The battery tables in full.
C. Reading the eight books: a one-page verdict each.
D. Glossary (R, ATR, Holm, Reality Check, cluster, holdout, matched control).
