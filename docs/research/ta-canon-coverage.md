# The technical-analysis canon mapped to the vault: what has been tested, what has not

**Status: inventory, 2026-10-18.** User: *"search for pdfs of technical analysis books and analyze them
to verify if there is anything else that we didn't test."* Every rule family in the canon is listed
below with its source, the vault's status and the pointer. The untested families are ranked at the end
by popularity × testability × prior, with a design sketch for each worth running. Nothing here is a
result; it is the queue.

Related: [[what-we-tried]] (start there for "has this been tested?"), [[rejected-hypotheses]],
[[cryptocred-rules-map]] (the same exercise for one modern practitioner's ~110 rules),
[[edge-methodology]].

## Sources read or inventoried

**Read in full text (public domain, archive.org):** Nelson, *The ABC of Stock Speculation* (1902 —
Dow's editorials: the three movements, double tops, cutting losses, swings within swings); Wyckoff,
*Studies in Tape Reading* (1910 — volume, dullness, stop orders, closing trades) and *How I Trade and
Invest* (1922); Selden, *Psychology of the Stock Market* (1912 — crowd psychology, contrary opinion);
Hamilton, *The Stock Market Barometer* (1922 — Dow theory: confirmation of the averages, "lines",
the averages discount everything); **Schabacker, *Stock Market Theory and Practice* (1930)**, the
first chart-pattern textbook: its "seven cardinal chart forecasting formations" (head and
shoulders, the common turn, the triangle or coil, ascending bottom / descending top, double bottom,
triple top and bottom, the complex and broadening formations), the three gap types (common,
break-away, exhaustion), shake-outs and false moves, recurrence of support points, intermediate trend
lines, volume indicating distribution, the importance of closing prices, the normal extent of the
intermediate reaction, cycles and the interest-rate lag. Nearly every rule in a 2020s book is in
this one under an older name.

**Inventoried by chapter and rule list (in copyright; not downloaded):** Murphy, *Technical Analysis
of the Financial Markets* (1999); Edwards & Magee, *Technical Analysis of Stock Trends*; Pring,
*Technical Analysis Explained*; Nison, *Japanese Candlestick Charting Techniques*; Wilder, *New
Concepts in Technical Trading Systems* (1978 — RSI, ATR, Parabolic SAR, DMI/ADX, the volatility
system); Appel (MACD); Bollinger, *Bollinger on Bollinger Bands*; Bulkowski, *Encyclopedia of Chart
Patterns* (3rd ed.) and *Encyclopedia of Candlestick Charts*; Elder, *Trading for a Living*; Brooks,
*Price Action* series; Grimes, *The Art and Science of Technical Analysis*; Dalton, *Mind over
Markets* (Market Profile); Carney, *Harmonic Trading*; the Ichimoku literature; the "ICT / Smart
Money Concepts" retail canon (order blocks, fair-value gaps, liquidity sweeps, market-structure
shifts, kill zones); Zerodha Varsity's Technical Analysis module (fetched: 22 chapters — candlestick
set, S/R, volume, SMA system, RSI, MACD, Bollinger, Fibonacci, Dow theory, ADX/DI, Central Pivot
Range); Wikipedia's chart-pattern and indicator inventories (fetched).

**Academic rule universes and crypto evidence (the actual test of the canon):** Brock, Lakonishok &
LeBaron (1992 — 26 rules: variable/fixed moving averages, trading-range breakout, on the DJIA);
Sullivan, Timmermann & White (1999 — 7,846 rules in five classes: filter, moving average,
support/resistance, channel breakout, on-balance volume; nothing survives data-snooping correction
out of sample); Park & Irwin (2007 — 95 modern studies, 56 positive, the field's results dominated
by snooping and cost assumptions); Lo, Mamaysky & Wang (2000 — objective pattern detection by kernel
regression; patterns carry some conditional information, not profits); Marshall, Young & Rose (2006
— candlesticks add no value on the DJIA); Caginalp & Laurent (1998 — eight 3-day candlestick
reversals predictive on S&P 500 1992–96); **Hudson & Urquhart (2021 — ~15,000 rules on five
cryptocurrencies: predictability in every class, break-even costs above typical fees, but *no
predictability for Bitcoin out of sample*)**; Gerritsen, Bouri, Ramezanifar & Roubaud (2020 —
trading-range breakout beats buy-and-hold on BTC 2010–2019, strongest in trends; MA rules do not);
Detzel, Liu, Strauss, Zhou & Zhu (2021 — price-to-MA ratios predict daily BTC returns 2011–2018 as a
*hold-or-cash* rule); Wei, Kyriakou, Sermpinis & Stasinakis (2024 — with multiple-testing
corrections only a short-term MA ratio and a hashrate index survive across 12 coins).

The academic picture and the vault's agree: trend rules "work" as **holding systems judged over
years** (they sidestep the long declines), and nothing works as a **bar-level direction call** once
costs and snooping are priced. The canon's rules are almost all tested here at the second horizon;
the first is where most of the gaps below sit.

## Coverage map

Status: **TESTED** (a pre-declared test with controls), **PARTIAL** (a neighbour or the feature, not
the rule as stated), **UNTESTED**. Pointer = the note that holds the numbers.

### Trend and Dow theory

| rule family | canonical source | status | result / pointer |
|---|---|---|---|
| Trend continuation: trade with the primary trend (bias, EMA stacks, price vs 200D) | Dow, Hamilton, Murphy ch. 2–4, Pring | TESTED | per-bar direction at chance three times; S19–S22 within 2pp of base ([[conditional-direction-search]]); as a HOLDING rule [[regime-hold]] captured 2025–26, −82% maxDD |
| Golden / death cross (50/200) | Murphy ch. 9, every retail course | TESTED 2026-10-18 | at chance at 4h–72h leaning against the cross; drift at 30d ([[ma-cross-direction]]) |
| Price vs moving average as hold-or-cash (Detzel; BLL variable MA) | Detzel 2021, BLL 1992 | PARTIAL | only the 200D + slope version ([[regime-hold]]); the 5–100-day family never run as a system — **gap G3** |
| Trading-range / N-day-high breakout (Donchian, Turtle 20/55, BLL TRB) | Murphy ch. 15, Gerritsen 2020 | PARTIAL | swing-high break at 72h ≈ 0 ([[channel-breakout]]); the 50/150/200-day TRB as a holding system never run — **gap G3** |
| Filter rules (buy after an x% rise) | Alexander 1961, STW class 1 | PARTIAL | streak states (four up bars 54% → down) in [[conditional-direction-search]]; the x% filter as a system never — folds into G3 |
| Trendlines, channels, wedges as lines | Murphy ch. 4, E&M, Schabacker | TESTED | break ≈ 0 both sides, fade loses, slope worse than flat ([[channel-breakout]], [[channel-rail-fade]], [[level-trend-channels]]) |
| Hamilton's "line" / rectangle: breakout direction from a range | Hamilton, E&M | TESTED | range breakout = horizontal TRB ≈ 0; buying range lows / selling highs loses ([[cryptocred-battery]]) |
| Confirmation of the averages (BTC and ETH must confirm; Dow's two averages) | Dow, Hamilton | PARTIAL | `ethBtcRatio` is an ML feature; never a direction rule — **gap G2 / G9** |
| Volume must confirm the trend / the breakout | Dow, Wyckoff, Murphy ch. 7 | PARTIAL | volume as level strength rejected; volume in the ML; **breakout × volume never split — gap G8** |
| ADX trend filter, +DI/−DI cross | Wilder 1978 | PARTIAL | ADX in the regime label and the regime sweep; DI cross never — leftovers battery G8 |
| Parabolic SAR, SuperTrend, Keltner / chandelier trailing bands | Wilder; retail | UNTESTED as entries | as EXITS they are the ATR trail that survived ([[strategy-variance-harvest]]); as entries prior ≈ 0 — G8 |
| Ichimoku TK cross, Kumo breakout | Hosoda | TESTED | TK LONG +0.108R lead, under the bar; Kumo 0 ([[cryptocred-battery]]) |

### Oscillators and bands

| rule family | source | status | pointer |
|---|---|---|---|
| RSI 30/70, RSI 50 held, failure swings, RSI trendlines, divergence (regular / hidden) | Wilder, Cardwell, Murphy ch. 10 | TESTED | 0 of 10 cells; RSI-50-held LONG +0.057R lead ([[cryptocred-battery]]); divergence demoted ([[envelope-rules]]) |
| Stochastics, Stoch RSI cross | Lane | TESTED | the shipped primitive; at chance as a direction state |
| MACD cross, histogram turn, MACD divergence | Appel | TESTED (cross, hist) / PARTIAL (divergence) | regime sweep P4/P6 inconclusive; primitive sweep hMacdCross rejected |
| Bollinger: squeeze → expansion; %B extremes; band walk | Bollinger | TESTED | squeeze predicts SIZE not side ([[rally-precursors]]); fading %B extremes loses −0.052R; walking the band = continuation |
| CCI, Williams %R, MFI, ROC / momentum, TRIX, Aroon, Vortex, RVI | Lambert, Williams, Murphy ch. 10 | UNTESTED individually | monotone re-encodings of the same windows; one leftovers battery closes them — G8, prior ≈ 0 |

### Volume

| rule family | source | status | pointer |
|---|---|---|---|
| OBV / A-D line / Chaikin: volume leads price, OBV divergence | Granville, STW class 5 | PARTIAL | OBV and A/D are stock-only features; never a crypto rule — G8 |
| Selling climax / capitulation volume → bottom | Wyckoff, Murphy ch. 7 | PARTIAL | the crypto form is post-liquidation recovery: right sign in three disjoint periods, INCONCLUSIVE ([[flow-presample-h3-h4]]); blow-off top state 54.7% down |
| Volume at price: POC / value area; naked POC | Steidlmayer, Dalton | TESTED (POC, VA) | POC +1.4pp under the bar ([[level-chart-lines]]); initial balance / single prints untested, same class |
| VWAP; anchored VWAP | Shannon | TESTED (daily) / UNTESTED (anchored) | VWAP +1.1pp under the bar; anchored is the same object |
| Effort vs result (VSA: high volume, small range) | Williams VSA, Wyckoff | UNTESTED | a volume-divergence rule; cheap in G8 |

### Chart patterns (Schabacker → Edwards & Magee → Bulkowski)

| rule family | source | status | pointer |
|---|---|---|---|
| Head and shoulders, double / triple tops and bottoms, rounding turns | Schabacker 1930, E&M, Bulkowski | UNTESTED as pattern objects | double tops ≈ equal highs (liquidity; [[cryptocred-battery]] equilibrium swing); no pattern detector has ever run — **gap G4** |
| Triangles, flags, pennants, wedges, rectangles, broadening, cup and handle, measured move | same | UNTESTED | converging channels ≈ the line tests; the pattern-as-object with Bulkowski's breakout rules never — **G4** |
| Gaps: breakaway / runaway / exhaustion; "gaps get filled" | Schabacker, Murphy ch. 4 | UNTESTED | crypto spot has no gaps; the crypto forms are the **CME weekend gap** and the **fair-value gap** — **gap G1** |
| Island reversal, key reversal day, inside / outside bars | E&M, Brooks | PARTIAL | 3-ATR bar → down 57% (not tradeable); inside-bar breakout untested — G5 |
| Candlesticks: doji, hammer, engulfing, harami, stars, marubozu, tweezers, three soldiers / crows, piercing, dark cloud | Nison, Bulkowski | PARTIAL | engulfing / hammer / star AFTER a 3-ATR move: 0 ([[cryptocred-battery]] S11); the full set unconditionally never — **gap G5** |
| Harmonic patterns (Gartley, bat, butterfly, crab, AB=CD) | Gartley 1935, Carney | UNTESTED | built from Fibonacci ratios, which are a location artifact here ([[strategy-levels]] F5) — predicted null, low value |
| Elliott wave | Elliott, Prechter | not operationalizable | its testable kernel (impulse / correction alternation) is swing structure, at chance |
| Wyckoff spring / upthrust; accumulation schematics | Wyckoff | TESTED (spring = SFP) / not operationalizable (schematics) | SFP indistinguishable from an equally strong bar |
| Point & figure, Renko, Heikin Ashi | Murphy ch. 11, retail | re-encodings | their signals are breakouts and trend filters already tested |

### Levels and geometry

| rule family | source | status | pointer |
|---|---|---|---|
| Support / resistance: test count, flips, timeframe, age, first retest | E&M, Murphy ch. 4, every course | TESTED | none better than a same-distance random price; pivot lines WORSE ([[level-chart-lines]], [[cryptocred-battery]]) |
| Fibonacci retracements, golden pocket, extensions | Murphy ch. 4, Carney | TESTED | ratio is a location artifact ([[strategy-levels]] F5); extensions 0 ([[cryptocred-battery]]) |
| Round numbers | folklore | NOT TESTED as price levels (CryptoCred L2 is a rounded-vs-"micro" RETEST shape, not round-number prices; the only round-number datum is `liquidation-map`'s stop density at $1,000 marks) |
| Daily / weekly / monthly opens, highs, lows, closes | ICT, Brooks | TESTED | prior-day H/L and weekly opens hold WORSE than random; daily / monthly closes = any close ([[level-daily-close]], [[level-monthly-extremes]]) |
| Floor-trader pivots (PP, R1–R3, S1–S3), Central Pivot Range | Murphy ch. 15, Zerodha ch. 22 | UNTESTED | derived from the prior-day H/L/C that already fail; one afternoon in the level harness — G8 |
| Order blocks, fair-value gaps / imbalances, breaker blocks | ICT / SMC | UNTESTED | the FVG "gets filled" claim is G1's twin; order block = last opposing candle before a displacement — a level class for the harness, G1 |
| Liquidity sweeps, equal highs / lows, stop hunts | ICT, CryptoCred | TESTED | SFP = a strong bar; liquidation clusters are not magnets ([[liquidation-magnet]]); forced liquidations DO cluster 30–40× beyond 7-day extremes ([[liquidation-map]]) |
| Gann angles, squares of nine, fib time zones | Gann | not operationalizable | his one testable rule, the 50% retracement, is the fib-0.5 artifact |

### Time, cycles, calendar

| rule family | source | status | pointer |
|---|---|---|---|
| Day of week, weekend, sessions / kill zones, US open | Murphy ch. 14, ICT | TESTED | within 3pp of 50% ([[conditional-direction-search]]) |
| Month-of-year seasonality ("Uptober", September), 4-year halving cycle | folklore, Gann | untestable at power | 6 observations per month, 1.5 cycles in the sample |
| Turn-of-month, options-expiry day (Deribit last Friday, "max pain"), CME expiry, US holidays | folklore, Murphy ch. 14 | UNTESTED | ~72 monthly observations each — testable at the ±5pp level — **gap G7** |
| Hurst / spectral cycles | Hurst, Murphy ch. 14 | UNTESTED | literature finds none; a one-script spectral check, low value — G8 |

### Sentiment, contrary opinion, intermarket, "crypto on-chain TA"

| rule family | source | status | pointer |
|---|---|---|---|
| Fear & Greed, funding, OI, basis, long/short crowding | Selden, Murphy ch. 10 (contrary opinion), crypto canon | TESTED | within 3pp of 50% ([[conditional-direction-search]]); OI surge + price up → down 55% |
| Put/call ratio, 25-delta skew, implied vol (DVOL) | Murphy ch. 10 / 17 | UNTESTED on crypto | selling vol tested ([[five-hypotheses]] H5, fail); skew as direction never; DVOL history is public, skew history is not — medium cost, low prior |
| Intermarket: DXY, SPX, VIX, gold, yields → crypto | Murphy ch. 17 | PARTIAL | features and MACRO_CONTEXT; FOMC surprises measured ([[fomc-surprise-btc]]); SPX-open → BTC lead-lag never — G2 |
| BTC → alt lead-lag ("alts follow with a lag"), beta lag by hours | crypto folklore | UNTESTED | hourly data for 24 coins is on disk — **gap G2** |
| Breadth across coins (% above 50D, advance/decline), dominance / ETH-BTC regime → alts | Murphy ch. 18, crypto canon | UNTESTED as rules | 77 coins on disk; cheap — G9 |
| Coinbase premium, Kimchi premium (cross-venue basis as flow proxy) | crypto canon | UNTESTED | the flow category has failed three times ([[flow-positioning-direction]]); public data; low prior — G9 |
| Exchange flows, whale prints, liquidation heatmaps | crypto canon | TESTED | closed ([[exchange-flow-mechanism]], [[rejected-hypotheses]]) |
| MVRV, SOPR, NUPL, Puell, Pi Cycle, S2F, rainbow; hash ribbons | crypto canon; Wei 2024 (hashrate index survives) | UNTESTED | cycle-level, 8–12 signals in six years — descriptive only; hash ribbons the one with literature support — G10 |
| Google Trends / social volume | Kristoufek 2013 | UNTESTED | contemporaneous in the literature; low prior; free data — G9 |

### Management rules

| rule family | source | status | pointer |
|---|---|---|---|
| Stop placement, width, break-even, partials, time stops, trailing | Murphy ch. 16, Elder, CryptoCred | TESTED | [[stop-width]], [[stop-target-joint]], [[break-even-stop]], [[cryptocred-battery]] |
| Pyramiding into winners | Murphy ch. 16, Livermore | TESTED | +0.216R/signal, part of the convex structure ([[strategy-variance-harvest]]) |
| Fixed-fraction sizing, 2% rule | Elder, Vince | in use | `PositionSizer`; [[continuous-sizing]] |
| Cost-aware retention band | Bysik & Ślepaczuk 2026 | audited | an execution rule, not an edge ([[external-paper1-audit]]) |

## What is genuinely untested, ranked

Popularity × testability × prior. "Cheap" = one script on data already on disk through an existing
harness (`_payoff`, the level harness, the state machinery). Power is counted in clusters.

**G1 — "Gaps get filled": the CME weekend gap and the fair-value gap.** → **TESTED 2026-10-18, [[gap-fill-myths]]: weekend gaps are revisited sooner (+10pp at 72h), not more by a week, and the fade loses; FVGs are revisited exactly as often as a same-distance level (excess 0 / +1pp). Lead: the bullish-FVG limit +0.038R, +0.036R over its control → G4.** The most-repeated crypto TA
claim with no vault entry. CME gap = spot at Friday 21:00 UTC vs Sunday 22:00 UTC (CME's close and
reopen), ~340 weekends, graded on time-to-fill and fill rate against a same-size move on a random
weekday pair of hours; FVG = a three-candle imbalance on 4H, graded as a level against a
same-distance random price (the standard harness). Both are "price returns to a level" claims, both
cheap, both have a tested sibling (daily opens, prior-day extremes) that failed. Prior: the fill rate
will be high AND no higher than the control's, because any level near price gets revisited.

**G2 — BTC → alt lead-lag at 1–24h, and SPX-open → BTC.** → **TESTED 2026-10-18 (the BTC → alt half), [[btc-alt-lead-lag]]: NOT SUPPORTED; lag-1 ρ −0.019, the catch-up trade 45–47% correct, the own-move reversal below fees. SPX → BTC deferred (no hourly stock data on disk).** "Alts follow BTC with a lag" is a direct
tradeable claim if true. Cross-correlation of hourly returns at lags 1–24h on the 24 hourly symbols,
plus the trade: after a BTC hourly move of ≥ 2σ, LONG/SHORT the alt basket through `_payoff` at 4h
and 24h vs the momentum-matched control. Cheap. Prior: contemporaneous correlation 0.7–0.9, lag-1
correlation under 0.05 for liquid alts — the efficient-market answer — but the illiquid tail of the 77
may show something, and that is where the fee would eat it.

**G3 — The academic survivors as HOLDING systems on 2020–2026.** → **TESTED 2026-10-18, [[trend-systems-holding]]: the papers reproduce (28/33 beat B&H on BTC, all with smaller drawdowns) and White's Reality Check across the 33 says p 0.66–0.82 — NOT SUPPORTED on all four coins. Lead: Kaufman's ER gate, top rule on 3 of 5.** Detzel's price-vs-MA (5/10/20/50/100
d) hold-or-cash rules, BLL's variable-MA and TRB (50/150/200-day) rules, Alexander filters — the
~30-rule BLL universe — run as daily-rebalanced long/cash systems on BTC/ETH/SOL/XRP with White's
Reality Check / Hansen SPA across the universe, judged on Sharpe and drawdown vs buy-and-hold and vs
[[regime-hold]], with the 2025-12 holdout. This is the test the literature keeps passing and the vault
has only run in one configuration. Medium cost. Prior: beats B&H on drawdown, not on return; Hudson &
Urquhart's "no predictability for Bitcoin out of sample" is the likely verdict for BTC.

**G4 — Classic chart patterns as objects.** → **TESTED 2026-10-18, [[canon-remainder]]: 38 cells, 0 SUPPORTED; WRC p 0.014 carried by 5-bar streaks (+0.74R, n 80) and downside rectangle breaks (+0.5R, n 100–150) — leads for a forward look; Grimes' template, the Anti, flags, doubles at or below zero.** Lo–Mamaysky–Wang's kernel-regression detector for H&S,
inverse H&S, double/triple tops and bottoms, broadening and triangles (their ten definitions are
objective and published), plus flags/wedges by Bulkowski's rules, on daily and 4H; outcome = the
breakout traded through `_payoff` vs a same-pivot horizontal break (the control that killed
channels). Medium-high cost (the detector). Prior: LMW found conditional information, no profit;
every "line" object here has lost to its horizontal; expect ≈ 0 with triangles the least bad.

**G5 — The full candlestick set, unconditionally.** → **TESTED 2026-10-18, [[candlestick-battery]]: 111k events, 0 of 91 cells; P(correct) 0.5006 event-weighted; context adds nothing; WRC p 0.068 from two rare three-bar cells.** Nison's dozen most-used patterns on daily and 4H
(doji, hammer / hanging man, engulfing, harami, morning / evening star, marubozu, tweezers, three
soldiers / crows, piercing / dark cloud, inside-bar break) vs the momentum-matched control, Holm
across the set. Cheap — the S11 code already detects four of them. Prior: at chance; Marshall et al.
on equities; the vault's S11 result.

**G7 — Calendar effects with real sample sizes.** → **TESTED 2026-10-18: expiry eve and NYSE holidays ~25% quieter (CIs clear, under the 20% bar); nothing directional; day 1 of the month up 57% vs last day 43%, under the bar.** Options-expiry day (last Friday 08:00 UTC), the
first/last trading day of the month, CME futures expiry, US holidays: ~72 observations each over six
years, direction and |return| vs the same weekday in other weeks. Cheap. Prior: |return| elevated
around expiry, direction at chance; month-of-year is excluded on power and should not be run.

**G8 — The indicator and level leftovers, one battery.** → **TESTED 2026-10-18: 26 entries at chance (WRC p 0.59); pivots/CPR touched LESS than a same-distance random level; VR ≈ 1.** Floor pivots / CPR as levels; DI cross,
Parabolic SAR flip, SuperTrend flip, Donchian 20/55 break, CCI ±100, Williams %R, MFI, OBV-slope
and volume-divergence (VSA) rules as entries; breakout × relative-volume split. One pre-declared
battery through the existing harnesses, Holm across ~24 cells. Cheap. Prior ≈ 0 for all; its value is
closing the retail list the way [[cryptocred-battery]] did.

**G9 — Cross-sectional structure: breadth, dominance, cross-venue premium.** → **TESTED 2026-10-18: 118 cells, 0 past 55%; narrow breadth / down days lean up 4–7pp next day; premia 2–3pp at the extremes, under the fee.** % of the 77 above their
50D and the alt advance/decline as a BTC/alt-index direction state; ETH-BTC regime → alt returns;
Coinbase and Kimchi premium → 24h/72h BTC direction. Cheap to medium (Upbit history). Prior: low;
breadth is a regime descriptor and regimes are at chance; the flow category has failed three times.

**G10 — Hash ribbons and the on-chain valuation set.** → **DESCRIBED 2026-10-18: hash ribbons = ordinary days; MVRV < 1 marked every bottom in 8 episodes (three bears).** Descriptive only: 8–12 signals in the sample
is not a test. Worth one table because Wei et al. (2024) report a hashrate index among the two
survivors across 12 coins, and Coin Metrics' free tier carries hash rate.

**Not runnable as stated:** Elliott wave, Gann geometry, Wyckoff schematics beyond the spring,
harmonic patterns (fib-defined: a predicted null), month-of-year and the four-year cycle (n ≤ 6).

## Murphy (1999), chapter by chapter — read from the publisher preview in the user's browser, 2026-10-18

The user opened the Penguin preview of *Technical Analysis of the Financial Markets*; the full
contents (pp. vii–xix) were read page by page. Every section is mapped below. New items it adds to
the gap list are marked **NEW**; everything else was already in the map above.

| ch. | sections | status |
|---|---|---|
| 1 Philosophy | discounting, trends, history repeats; random walk | principles, not rules |
| 2 Dow Theory | basic tenets, closing prices, "lines", confirmation | TESTED (regime at chance; lines = TRB ≈ 0); confirmation of averages → G2/G9 |
| 3 Chart construction | bar/candle/P&F, log scale, volume, OI, weekly/monthly | no claims |
| 4 Trend | three directions / classifications; S/R; trendlines; **fan principle; number three; 45° steepness**; channel line; percentage retracements; **speed resistance lines; Gann & Fibonacci fan lines**; internal trendlines; **reversal days**; price gaps | S/R, trendlines, channels, retracements TESTED (artifact / worse than flat). Fan and speed lines are fib-ratio geometry — same class as harmonics, predicted null. **NEW: key-reversal and two-day-reversal days → add to the G5 battery** (the 3-ATR bar is the only cousin tested). Gaps → G1 |
| 5 Reversal patterns | H&S (+ volume, objective, inverse, complex), triple/double tops, saucers, spikes | G4; spikes ≈ 3-ATR bar (tested, not tradeable) |
| 6 Continuation patterns | triangles ×3, broadening, flags/pennants, wedge, rectangle, measured move, continuation H&S, confirmation/divergence | G4; rectangle = TRB (≈ 0) |
| 7 Volume & OI | volume confirms; **the four OI rules** (price↑ OI↑ strong, price↑ OI↓ weak, price↓ OI↑ weak, price↓ OI↓ bottoming); blowoffs / selling climaxes; COT; put/call; option OI | Volume confirmation → G8. **OI rules TESTED on perps: rule 1 leans the OTHER way** — OI surge with price up → down 55% at 4h ([[conditional-direction-search]] S11), under the tradeable bar; OI/positioning as direction REJECTED ([[flow-positioning-direction]]). Blowoff state 54.7% down; climax = post-flush recovery, INCONCLUSIVE. COT has no crypto analogue beyond top-trader positioning (tested as crowding, at chance). Put/call → untested on Deribit (map, sentiment) |
| 8 Long-term charts | weekly/monthly reversals, inflation adjustment, not for timing | monthly extremes TESTED as levels (worse than random); [[regime-hold]] |
| 9 Moving averages (preview omits the page) | SMA/EMA/weighted; single, **double (5/20) and triple (4-9-18) crossovers**; envelopes; Bollinger; **weekly rule (4-week Donchian)**; optimization | 50/200 TESTED today; **NEW: the 5/20 and 4-9-18 systems and the 4-week rule → G3 as holding systems, G8 as entries**; envelopes → G8 |
| 10 Oscillators & contrary opinion (omitted page) | momentum, ROC, CCI, RSI, Stoch, %R, MACD + histogram, weekly-daily combination, Bullish Consensus | RSI/Stoch/MACD TESTED; CCI/%R/ROC → G8; contrary opinion = Fear & Greed, at chance |
| 11 Point & figure | 3-box reversal, counts, P&F indicators | re-encoding |
| 12 Candlesticks | basic candles, pattern analysis, **filtered candle patterns** | G5; filtering by another indicator is the S11 design (after a 3-ATR move), 0 |
| 13 Elliott Wave | tenets, corrective waves, alternation, channeling, wave 4 support, Fibonacci ratios and **time targets** | not operationalizable; time targets → fib artifact class |
| 14 Time cycles | dominant cycles, **left/right translation**, seasonal, January barometer, presidential, MESA | month-of-year untestable (n = 6); translation untested, low; expiry / turn-of-month → G7 |
| 15 Computers & systems | Parabolic SAR, DMI/ADX; system pros and cons | SAR, DI cross → G8 |
| 16 Money management & tactics | reward:risk, trending vs trading units, **what to do after success and adversity**, order types, intraday **pivot points**, Market Profile | stops/targets/pyramiding TESTED; pivots → G8; POC TESTED. **NEW: streak-conditioned sizing (cut size after losses, raise after wins) — untested; testable on the backtest's trade sequence; prior ≈ 0 (trades are near-independent at 72h)** |
| 17 Intermarket | bonds/stocks/commodities/dollar, sector rotation, relative strength, top-down, deflation | features only; **SPX/DXY → BTC lead-lag → G2**; relative strength across coins = cross-sectional momentum, FAIL decisively ([[five-hypotheses]] H2) |
| 18 Stock market indicators (omitted page) | A/D line and divergence, McClellan oscillator / summation, new highs–lows, up/down volume, Arms index, TRIN/TICK, fund cash, put/call | crypto breadth → G9 |
| 19 + appendices | checklist; **DeMark TD Sequential**, Demand Index, Herrick Payoff, **STARC / Keltner**, Market Profile, system building | **NEW: TD Sequential (the 9/13 counts, a crypto-Twitter staple) → G8**; STARC/Keltner → G8; Demand Index / Herrick Payoff are volume-and-OI composites whose inputs are already features |

**Net effect on the queue:** Murphy adds no new family. It adds four items to existing batteries —
reversal days (G5); the 5/20, 4-9-18 and 4-week systems (G3/G8); TD Sequential and STARC/Keltner
(G8) — and one small management test (streak-conditioned sizing). Its one claim the vault already
contradicts is OI rule 1: on perpetuals, aggressive OI build-up with rising price leans down, not up.

## Bulkowski, *Encyclopedia of Chart Patterns*, 3rd ed. (2021) — contents read from the publisher preview, 2026-10-18

76 pattern chapters (pp. xxi–xxiii), each with his frequency, failure-rate, average-move, throwback/
pullback and "busted pattern" statistics on US stocks, 1991–2019. Mapped to the vault:

| his patterns | count | vault status |
|---|---:|---|
| Harmonics: AB=CD, Bat, Butterfly, Crab, Gartley (bull + bear), Wolfe Wave | 12 | **untested; predicted null** — Fibonacci-ratio geometry (the location artifact of [[strategy-levels]] F5) and 5-point channel geometry (the line class that lost to its horizontal) |
| Double tops/bottoms (Adam & Adam, Adam & Eve, Eve & Adam, Eve & Eve), Big M / Big W, Triple tops/bottoms, Three Falling Peaks / Three Rising Valleys | 14 | **G4** — equal highs/lows as liquidity (tested: a strong bar), the pattern-as-object never |
| Head-and-shoulders tops/bottoms, simple and complex | 4 | **G4** |
| Triangles (asc/desc/sym), Wedges (rising/falling), Broadening (tops, bottoms, right-angled ×2, wedges ×2), Diamonds ×2 | 13 | **G4**; converging/diverging lines ≈ the channel tests (break ≈ 0, slope worse than flat) |
| Flags, High-and-Tight Flags, Pennants, Rectangles ×2, Measured Move up/down | 7 | **G4**; rectangle break = TRB ≈ 0; measured-move TARGET is a target-placement claim ([[stop-target-joint]] found farther targets monotonically better, so a fixed projection is testable against the R:R gradient) |
| Cup with Handle (+ inverted), Rounding tops/bottoms, Scallops ×4, Bump-and-Run Reversal ×2, Cloudbanks, Diving Board, Roof ×2, Three Peaks and Domed House | 14 | **G4** for the curved/flat-top family; Bump-and-Run is a trendline-acceleration object (line class); Three Peaks and Domed House (Lindsay's 23-step model) is not operationalizable |
| Horn tops/bottoms, Pipe tops/bottoms, V-tops/bottoms (+ extended) | 8 | spike reversals — the 3-ATR bar is the tested cousin (direction 57%, NOT tradeable); the two-bar spike never |
| Gaps, Island Reversals | 2 | **G1** — crypto spot has no gaps; CME weekend gap and FVG are the forms |
| Ch. 1 How to Trade Chart Patterns; Statistics Summary | — | his method: breakout entry, throwback/pullback retest, "busted" patterns (fade the failed breakout), measured targets, performance ranking — **no control group anywhere**: a pattern's "average rise" is never compared with a same-size breakout from no pattern, which is exactly the comparison that retracted the vault's +4.3pp level claim ([[level-chart-lines]]) |

**What Bulkowski changes in G4's design (and nothing else):**
1. **Use his own ranking to pick the subset.** Pre-declare his top five patterns by average move and
   failure rate from the Statistics Summary as the test set. If his best performers do not beat a
   same-pivot horizontal breakout on crypto, the other 71 need not be run; power is spent where he
   says the edge is largest.
2. **Grade three trades per pattern, not one:** the breakout; the throwback/pullback retest entry
   (his preferred entry — the vault's "flip retest" limit scored 0 on plain levels); and the busted
   pattern (fade the failed break — the vault's SFP scored as an equally strong bar). Each against the
   same-pivot horizontal control that killed channels, through `_payoff`.
3. **Keep the Adam/Eve distinction** as a labelled split (narrow vs wide tops), since it is the one
   sub-classification he reports as changing performance; expect it to be noise here.
4. **The harmonics stay out.** They are fib geometry; running them would re-test a known artifact.

Net effect on the queue: no new family; G4 is now specified well enough to pre-declare.

## Grimes, *The Art and Science of Technical Analysis* (2012) — contents read from the publisher preview, 2026-10-18

The one canonical author who tests his own patterns against a baseline (random entry at the same
time, "excess return"), which is this vault's method. His book is organised around four trades, not
seventy-six patterns.

| part / chapter | content | vault status |
|---|---|---|
| 1 The Trader's Edge | defining and finding an edge; **the two forces: momentum vs mean reversion**; price action and market structure; indicators as derivatives of price | the two-forces claim is the vault's central finding seen from his side: SIZE is predictable, side is not; big single bars revert slightly (3-ATR bar → down 57%, not tradeable); per-bar trend continuation at chance |
| 2 Market Cycle and the Four Trades | Wyckoff's accumulation / markup / distribution / markdown; the four trades: trend continuation, trend termination, support/resistance holding, support/resistance failing | schematics not operationalizable; the four trades are each tested below |
| 3 On Trends | the fundamental pattern (impulse → retracement → impulse); trend structure; **pullbacks, "the quintessential trend trading pattern"**; trend analysis | pullback ENTRIES tested (direction-dependent, both LONG arms negative in absolute R, no rule in force — decision 2026-08-26); the flip-retest limit 0 ([[cryptocred-battery]]). **The full template — impulse of N ATR to a new high, pullback to the 20 EMA with weaker momentum, entry on the lower-timeframe resumption — has not been tested as a composite object → G4** |
| 4 On Trading Ranges | S/R; ranges as functional structures (accumulation vs distribution) | levels TESTED (no better than random); buying range lows / selling highs LOSES |
| 5 Interfaces between trends and ranges | breakout (range → trend); trend → range; trend reversal; failure of reversal | breakouts ≈ 0 ([[channel-breakout]]); structure shifts at chance ([[edge-direction-primitive]], CDC 0) |
| 6 Practical Trading Templates | **failure test** (spring / upthrust); pullback buying support; pullback entering a lower-TF breakout; complex pullbacks; **the Anti**; breakouts entered in the preceding base; breakouts entered on the first pullback; failed breakouts | failure test = SFP, TESTED (an equally strong bar). Base entry = buying the range low, loses. First-pullback-after-break = flip retest, 0. Failed breakout = SFP / shake-out. **The Anti (Raschke: after a momentum divergence on the 3/10 oscillator, trade the first pullback in the new direction) is untested → a composite for G4** |
| 7 Tools for Confirmation | the moving average as "the still center" (20 EMA); **Keltner channels as emotional extremes** (2.25 ATR); the 3/10 MACD oscillator; multiple-timeframe analysis | band extremes TESTED on Bollinger (fading loses −0.052R, continuation wins); Keltner / 3-10 variants → G8; multi-timeframe alignment is the app's core, at chance per bar |
| 8–9 Trade and Risk Management | initial stop, targets, active management (partials at 1R, trailing), portfolio, sizing | TESTED: stop width, joint stop × target, break-even / half-off immaterial, pyramiding +0.216R, trailing exits the surviving structure |
| 10 Trade Examples | trend continuation, termination, failure-test failures, **parabolic climaxes**, the Anti, trading at S/R | climaxes = blow-off state 54.7% down + post-flush recovery lead, under the bar |
| 11–12, appendices | psychology, process, **statistical analysis of trading results**; MA and MACD appendix | methodology; agrees with [[edge-methodology]] |

**Net effect on the queue:** no new family. Two composites join G4 — the full impulse-pullback-
resumption template and the Anti — with Grimes' own baseline (random entry at the same time, i.e. the
momentum-matched control) as the comparison. His published excess returns for pullbacks on US stocks
are small and positive at 5–20 days, the closest external prior the vault has for that template:
real but modest, and the one object in these three books where the author's own numbers are
baseline-corrected.

## Aronson, *Evidence-Based Technical Analysis* (2007) — contents read from the publisher preview, 2026-10-18

Not a rule book: the methodology text the field never adopted, and the closest published ancestor of
[[edge-methodology]]. Two parts: foundations (objective vs subjective rules, cognitive biases, the
scientific method, statistics, hypothesis tests, **data-mining bias**, theories of non-random price
motion) and a case study — **6,402 objective rules on the S&P 500, 1980–2005, judged with White's
Reality Check and Monte Carlo permutation: not one survives the data-mining correction.**

| his content | vault status |
|---|---|
| Objective vs subjective TA; a rule must be mechanical to be evaluable; traditional rules AND their inverses; benchmarks; look-ahead bias; costs | the vault's working rules: pre-declared, mechanical, both sides, momentum-matched control, leak audits ([[edge-leak-daily-candle]]), net of fees |
| Illusory validity of subjective TA: pattern-finding mind, confirmation bias, illusory correlation, representativeness | the reason the chart's own lines and every "visited price" claim were retracted ([[level-chart-lines]]) |
| Scientific method; hypothetico-deductive; "if TA adopted the scientific method"; objectifying a subjective rule | matches the pre-declare → commit → run → score-predictions loop |
| Statistical inference; sampling distribution by resampling; hypothesis tests; confidence intervals | week-cluster bootstrap CIs, seed-median p, Holm |
| **Data-mining bias**: the best of many rules looks good by selection; cures: WRC / Monte Carlo permutation across the WHOLE universe, out-of-sample data, theory first | **the one place his standard is stricter than the vault's.** Holm here is applied WITHIN a battery (10–308 cells); across the ~40 batteries run since May there is no global correction — the protection is pre-declaration, the frozen holdout opened once, and the standing rule that every result repeats on an unseen period before anything ships. G3 is already specified with WRC/SPA across its rule universe; the same should be stated for G4, G5 and G8 before they run |
| Theories of non-random price motion: EMH and its challengers, behavioural finance, "theory first" | the conditional-direction search was built mechanism-first ([[conditional-direction-search]]); the vault's remaining positive results (vol clustering, carry) are the ones with a mechanism |
| Case study: 40 input series (indices, NYSE breadth: advance/decline, up/down volume, new highs/lows; rate spreads; volume), three themes — **trends** (MA and channel operators), **extremes and transitions** (channel-normalised oscillators), **divergences** (price vs breadth / rates / volume) — average return as the statistic, no complex rules | **trends → G3**; **extremes → TESTED** (RSI/Stoch/BB extremes: fading loses, continuation wins); **divergences → G8 (price vs volume/OI) and G9 (price vs crypto breadth)** — his breadth-divergence rules are the only family here the vault has not touched, and his result on them was null |
| Results: zero of 6,402 significant after correction; the best rule's return is consistent with luck; critique and extensions; "the future of TA" | the strongest external prior for G3, G8 and G9: expect zero survivors |
| Appendix: detrending ≡ benchmarking on position bias | the base-rate correction used in [[ma-cross-direction]] (death cross 64% against a 60% base) is this result applied |

**Net effect on the queue:** no new family; one methodological addition. Before G4, G5 and G8 run,
each should declare a universe-wide correction (Reality Check or SPA) alongside Holm, as G3 already
does — Aronson's standard, and the one thing in four books the vault did not already do.

## Nison, *Japanese Candlestick Charting Techniques*, 2nd ed. (2001) — contents read from the publisher preview, 2026-10-18

The candlestick canon in full (pp. xiii–xvi). Three things stand out before the mapping: Nison's own
rule is that a candle signal needs CONFIRMATION and CONTEXT (trend, support/resistance, a Western
indicator) — Part 2 of the book is nothing else; a third of his patterns are built on **gaps
("windows")**, which do not exist on a 24/7 spot tape; and his "windows become support and
resistance" is the fair-value-gap claim twenty years early.

| chapter | patterns | vault status |
|---|---|---|
| 4 Reversal patterns | hammer, hanging man (umbrella lines); engulfing; dark-cloud cover; piercing | engulfing + hammer AFTER a 3-ATR move: 0 (S11, [[cryptocred-battery]]). Unconditional and at a level: **G5** |
| 5 Stars | morning / evening star, doji stars, shooting star, inverted hammer | star after a 3-ATR move: 0 (S11). Rest → **G5** |
| 6 More reversals | harami, harami cross; tweezers tops/bottoms; belt-hold; upside-gap two crows; three black crows; three advancing white soldiers; three mountains / three rivers; counterattack lines; dumpling tops / frypan bottoms; tower tops/bottoms | three soldiers / crows = a 3-bar streak: the four-up-bars state leans DOWN 54% ([[conditional-direction-search]] S30); three mountains / rivers = triple tops/bottoms → G4; dumpling / tower = rounding → G4; harami, tweezers, belt-hold, counterattack → **G5**; upside-gap two crows needs a gap |
| 7 Continuation | windows (gaps as S/R); tasuki; high- / low-price gapping plays; side-by-side white lines; rising / falling three methods; separating lines | **windows = the FVG claim → G1**; tasuki, gapping plays, side-by-side lines are gap patterns with no object on a gapless tape; three methods = a flag → G4/G5; separating lines → G5 |
| 8 The doji | northern doji, long-legged (rickshaw man), gravestone, dragonfly, tri-star | **G5** |
| 10–11 Convergence: clusters; candles with trend lines; **springs and upthrusts**; change of polarity | spring / upthrust = SFP, TESTED (an equally strong bar); polarity flip = flipped levels, TESTED (flat) |
| 12–14 Candles with retracements, moving averages, oscillators (RSI, MA oscillator, Stochastics, MACD) | the "filtered candle" design — S11 is one instance; retracements and oscillator extremes TESTED separately (artifact; fading loses) |
| 15–16 Candles with volume; measured moves: breakouts from boxes, swing targets, flags, pennants | box breakout = TRB ≈ 0; measured targets → G4; volume confirmation → G8 |
| 17 East and West: the power of convergence | the confluence claim — untested as such ([[cryptocred-rules-map]] noted the same gap); its parts are each at chance |

**What this sets for G5:** the full named set, unconditionally on daily and 4H — hammer, hanging man,
inverted hammer, shooting star, engulfing, dark-cloud / piercing, morning / evening star (and doji
variants), harami (and cross), tweezers, belt-hold, counterattack, three soldiers / crows, rising /
falling three methods, separating lines, the four doji forms and tri-star — each with two arms per
Nison's own rule: **raw**, and **in context** (after a trend leg of ≥ N ATR and within 1 ATR of a
swing level). Both against the momentum-matched control, Holm plus a universe-wide correction
(Aronson). Expected n: thousands per pattern across 77 coins; power is not the problem. Gap patterns
are excluded as objects that cannot occur; their one live descendant, the window as support, is G1.
Prior: at chance, per Marshall, Young & Rose (2006) and the vault's S11; Caginalp & Laurent (1998)
is the one positive result and it is on 1992–96 S&P daily data.

**Net effect on the queue:** no new family; G5 fully specified; one claim folded into G1.

## Kaufman, *Trading Systems and Methods*, 6th ed. (2019) — contents read from the publisher preview, 2026-10-18

The systems encyclopedia: 24 chapters, ~1,100 pages, every indicator and system in the field with
code. Chapters 1–21 read from the contents pages (pp. vii–xii); 22–24 (practical considerations, risk
control, diversification and allocation) are omitted from the preview and known.

| ch. | content | vault status |
|---|---|---|
| 1–2 | trading styles, random walk, **measuring noise** (his efficiency ratio), probability, supply/demand | noise is his organising idea: trend systems work where noise is low. Crypto noise is high and every per-bar trend test here is at chance; **the efficiency ratio as a FILTER on G3's trend systems is the one Kaufman-specific variant worth carrying** |
| 3–4 | Dow charting, formations, trendlines, one-day patterns, continuation patterns, accumulation/distribution, episodic patterns, price objectives, candlestick strategies; Dunnigan thrust, Nofri congestion-phase (fade N consecutive closes), outside/inside days, **pivot points**, action/reaction, channel breakout, moving channels, CCI, Wyckoff, complex patterns, **computer recognition of chart patterns** | lines, levels, breakouts TESTED; Nofri = the streak state (four up bars → down 54%); inside-day break → G5; pivots, CCI → G8; pattern recognition → G4 (LMW) |
| 5 | swing trading, point-and-figure, **the N-day breakout** | → G3 (Donchian / TRB as systems); swing filters = the swing-structure tests at chance |
| 6 | regression: linear regression slope and channels, ARIMA, measuring market strength | regression channels lose to horizontal ([[level-trend-channels]]); slope-as-trend = trend regime, at chance per bar |
| 7–8 | MA family (median, geometric, accumulative, exponential smoothing, lags and leads); trend systems: why they work, bands and channels, calculation period, **comparison of single-trend systems**, two-trendline techniques, three trends, MA sequences, early exits, projected crossovers | 50/200 TESTED; the system family → **G3** (run as holding systems with a snooping correction); his own comparative studies are the external prior: trend systems earn their keep over years by missing the long declines |
| 9 | momentum, volume-weighted momentum, divergence index, oscillators, double-smoothed momentum (TRIX/TSI), velocity/acceleration, hybrid momentum, momentum divergence | RSI/Stoch/MACD TESTED; the rest are re-encodings → G8; divergence partially tested |
| 10 | seasonality: seasonal index methods, weather, "seasonality never disappears", stock-market seasonality | month-of-year untestable on 6 years; G7 covers the calendar effects with real n |
| 11 | cycles: Fourier / maximum entropy, short-cycle indicator, phasing | spectral check → G8, low; literature finds none |
| 12 | volume, OI, breadth: 24-hour trading, volume indicators (OBV, A/D, Chaikin, MFI, VWMA…), breadth indicators, an integrated probability model, intraday volume patterns, filtering low volume, Market Facilitation Index | volume indicators → G8; breadth → G9; the OI rules TESTED (rule 1 inverted on perps); the intraday volume U-shape is descriptive |
| 13 | spreads and arbitrage: carrying charges, **the carry trade**, implied vs historic volatility, intermarket spreads | **the carry trade is the vault's one survivor** ([[funding-carry]], ~8% net covered); implied-vs-realised vol: selling volatility tested and failed on a mis-specified criterion ([[five-hypotheses]] H5) — the variance-risk-premium measurement itself is still open (map, sentiment row) |
| 14 | behavioural: measuring the news, event trading, COT, contrary opinion, Fibonacci, Elliott, Gann, astrology | news TESTED (clean null); FOMC TESTED (contemporaneous); contrary opinion = Fear & Greed, at chance; the rest artifact / not operationalizable |
| 15 | short-term patterns: projecting daily highs/lows, time of day, opening gaps, weekday / weekend / reversal patterns, computer pattern recognition, AI methods | sessions and weekday TESTED; projected H/L → G8; gaps → G1; reversal days → G5 |
| 16 | day trading: costs, slippage and liquidity, intraday breakout systems, HFT, intraday volume, price shocks | the fee-in-R rule ([[intraday-geometry-grid]]); the paper trader measures the slippage |
| 17 | adaptive techniques: **KAMA**, VIDYA, adaptive momentum, adaptive intraday breakout | adaptive MAs = MA variants whose speed follows noise → fold into G3 with the efficiency-ratio filter; prior ≈ the plain MA's |
| 18 | price distribution systems: distribution shape anticipating moves, Market Profile, inventory models | shape → size: the vault's volatility-clustering result ([[rally-precursors]]); POC TESTED |
| 19 | multiple time frames: Elder's triple screen, Krausz, Pring's KST | MTF alignment is the app's core, at chance per bar; KST → G8 |
| 20 | advanced: volatility, price-volatility relationship, trading volatility, liquidity, **trends and noise**, interest-rate carry, fuzzy logic, expert systems, game theory, **fractals, chaos, entropy (Hurst)**, genetic algorithms, neural nets, ML, hedge-fund replication | squeeze → size TESTED; ML is the shipped model; **a Hurst exponent / variance-ratio table per horizon would put one number on "size predictable, side not" — descriptive, one script → G8** |
| 21 | system testing: expectations, data, integrity, parameters, "too large to test everything", costs, valid results, retesting, **profiting from the worst results**, testing across markets, price shocks, optimisation, robustness | [[edge-methodology]]; both sides are always tested (his inverse rules) |
| 22–24 | execution, risk control (stops, sizing, Kelly, drawdown), diversification and allocation | TESTED: stops/targets/sizing; multi-asset trend portfolio FAIL ([[untested-four]] T1); rotation ties random ([[regime-rotation]]); a random allocation beat the mechanism portfolio ([[mechanism-portfolio]]) |

**Net effect on the queue:** no new family. Three refinements: the efficiency-ratio (noise) filter and
the adaptive MAs join G3 as variants; a Hurst / variance-ratio descriptive table joins G8; the
variance-risk-premium measurement is noted as still open behind the failed H5.

## Douglas, *Trading in the Zone* (2000) — contents read from the publisher preview, 2026-10-18

A psychology book, not a rule book: eleven chapters on attitude, responsibility, consistency,
perception, the market's uncertainty, thinking in probabilities, beliefs, and "thinking like a trader"
(the twenty-trade exercise). It contains no technical rule to test. What it does contain is a set of
claims about the TRADER that the vault has, unusually, measured:

| his claim | vault measurement |
|---|---|
| An edge is nothing more than a higher probability of one outcome over another; anything can happen; you don't need to know what will happen next to make money | the whole vault: direction at chance, size predictable, the only returns from structures that do not forecast (carry, convexity, trailing exits) |
| Consistency comes from executing a defined edge mechanically over a sample of at least twenty trades, without judging each trade | the paper trader runs the system's signal mechanically ([[live-validation]]); the LLM take/skip test showed judgment layers subtract ([[llm-selection-test]]); the journal's abstention vs selection attribution is built to measure exactly the per-trade judgment he says to remove ([[journal-attribution]]) |
| Random reinforcement: the market rewards errors often enough to teach them | the live record — 7 real stops in 2 clusters, then one bogus stop from a stale print — is a worked example of why n must be counted in clusters before anything is believed ([[edge-methodology]]) |
| The unwillingness to create rules; failure to take responsibility | the pre-declare-and-commit discipline, and the standing rule that a grade must be reproducible from the archive |
| Thinking in probabilities: five fundamental truths; the twenty-trade sample | the vault counts power in weeks, not trades; twenty trades of a 1-ATR / 5R structure cannot distinguish +0.22R from zero (se ≈ ±0.35R at ~10 trades a month — the November caveat in `forward-log-decision-2026-11`) |

**Net effect on the queue:** none. Worth one line in the map because the book's central prescription —
remove per-trade judgment and run the edge mechanically over a sample — is the one piece of the retail
canon the vault's own measurements support without qualification, and the sample size he names is an
order of magnitude too small for a convex structure.

## López de Prado, *Advances in Financial Machine Learning* (2018) — contents read from the publisher preview, 2026-10-18

Not technical analysis: the methodology of the ML layer that sits under the app. Twenty-two chapters
in five parts (data structures, modelling, backtesting, features, high-performance computing). Mapped
against the shipped pipeline (`calibrate_v14.py`, the excursion label, the heads, the harness):

| his chapter | vault status |
|---|---|
| 2 Financial data structures: tick / volume / **dollar bars**, imbalance and run bars, ETF trick, **sampling by CUSUM events** | the vault samples TIME bars (4H, daily-downsampled). Information-driven bars are untested here; they change the sampling, not the hypothesis — a methodological experiment, low prior for changing a direction result, moderate for the excursion model's calibration |
| 3 Labeling: fixed horizon, dynamic thresholds, **triple-barrier method**, learning side and size, **meta-labeling** | **the vault is already built this way.** `goodR` (≥1.5 ATR favourable excursion inside a bar window) is a triple-barrier label with the vertical barrier in bars; the architecture "direction primitive decides the side, ML decides whether to bet" is meta-labeling by his definition; H4 (ML_WIN as size) tested the bet-sizing half and found the binary gate better ([[five-hypotheses]]) |
| 4 Sample weights: overlapping outcomes, **average uniqueness of a label**, sequential bootstrap, time decay | time-decay weights are in the training script; **uniqueness weights are not** — overlapping 72h windows at 4h spacing (≈18 rows per outcome) are handled by week-cluster CIs and the purged gap, not by down-weighting. Adopting uniqueness weighting at the next retrain is the one concrete pipeline change this book suggests; prior: a small calibration gain, no AUC change |
| 5 Fractional differentiation (stationarity vs memory) | untested as a feature transform; the features are already ratios, z-scores and deltas, which is the ad-hoc version; prior ≈ 0 for direction |
| 6 Ensembles: bagging vs boosting in finance | LightGBM / XGBoost shipped; his preference for bagging over boosting on noisy labels is a retrain-time comparison never run (the model_comparison sweep compared depths and trees, not learners' variance behaviour) |
| 7 Cross-validation: why k-fold fails, **purged k-fold with embargo** | the walk-forward CV with a 48-bar purge and 14-day embargo is this |
| 8 Feature importance: MDI, **MDA**, SFI, substitution effects, synthetic-data experiments | `feature-pruning.md` used importance to prune and the pruned set failed the ship bar; MDA on the shipped model never run; `volScalarML` was dropped as an r = 1.000 duplicate, which is his substitution effect caught by hand |
| 9 Hyper-parameter tuning | done, under the +0.005 ship bar |
| 10 Bet sizing from predicted probabilities, averaging active bets, discretisation | H4 tested; `PositionSizer` is fixed-fraction; the crash overlay is a size cut |
| 11 The dangers of backtesting: "even if flawless, probably wrong", **strategy selection**; 12 combinatorial purged CV; 13 synthetic data; 14 backtest statistics (**deflated Sharpe, PBO**, runs, drawdown, implementation shortfall) | the pre-declare-and-holdout discipline is his chapter 11 in practice; **deflated Sharpe / probability of backtest overfitting across the vault's ~40 batteries is the same gap Aronson's universe-wide correction names** — recorded once, not twice |
| 15 Strategy risk: symmetric vs **asymmetric payouts**, probability of strategy failure | the convex structure's arithmetic ([[strategy-variance-harvest]]); the November caveat (se ±0.35R) is his "probability of failure" |
| 16 ML asset allocation: Markowitz's curse, **HRP** | the mechanism portfolio's permutation control inverted ([[mechanism-portfolio]]); HRP on four coins is not worth a test |
| 17 Structural breaks: CUSUM, **explosiveness (SADF) tests** | untested as named; the crash model and tail head are the vault's break detectors; an SADF "bubble" flag is a cheap descriptive add to G8 |
| 18 Entropy features; 19 microstructural features (Roll, Kyle's λ, Amihud, **VPIN**, order-flow imbalance) | entropy → G8 with Hurst; microstructure: the multi-venue flow and OI tests REJECTED ([[flow-positioning-direction]]); VPIN specifically untested and needs the tick infrastructure [[what-we-tried]] lists as absent |
| 20–22 HPC | n/a |

**Net effect on the queue:** no new rule family. Two pipeline notes for the next retrain: uniqueness
weights (ch. 4) and a bagging-vs-boosting comparison (ch. 6); one descriptive add to G8 (SADF). The
book's main value is confirmatory: the label, the gate architecture and the CV are already his.

## The one-line answer

**Update, end of 2026-10-18:** G1–G10 have all run (five notes, ten scripts, ~600k events). Zero SUPPORTED cells across the queue. Leads under the bar, in order: the bullish-FVG / pullback-into-impulse limit (+0.038R), five-bar strong streaks continuing (+0.74R, n 80), downside breaks of tight 4H rectangles (+0.5R), Kaufman's efficiency-ratio gate on trend holding rules (top on 3 of 5 assets), narrow-breadth next-day reversion (+4–7pp), the pre-expiry and holiday quiet (0.73–0.77× |ret|). None is a finding; each is a forward-look item.

The canon's bar-level rules are tested here in every family that can be stated objectively, and
all sit at chance or under their fee. What remains is (a) two popular "price returns to a level"
myths (G1), (b) one lead-lag claim (G2), (c) the academic trend-following survivors run honestly as
holding systems on this period (G3), (d) the pattern and candlestick object batteries (G4, G5), and
(e) calendar and leftovers batteries that close lists rather than find edges (G7–G9).
