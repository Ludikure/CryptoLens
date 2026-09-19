# CryptoCred's Technical Analysis Series — every testable rule, mapped to the vault

**Status: MAP (2026-09-19). Every B and C item has since been tested; see [[break-even-stop]] and
[[cryptocred-battery]].** Source: the user's PDF of CryptoCred lesson links. 12 of 14
YouTube lessons were read in full from auto-captions (lessons 3 and 11 are no longer available; the 8
Medium articles block automated access). ~110 concrete rules extracted by six parallel readers;
grouped here by what this vault already knows. Nothing below was measured today.

Related: [[what-we-tried]], [[rejected-hypotheses]], [[strategy-levels]], [[level-chart-lines]],
[[channel-rail-fade]], [[channel-breakout]], [[intraday-geometry-grid]], [[liquidation-map]].

## What he says about his own evidence

No statistics, win rates or sample sizes in any lesson. In his words: examples are "deliberately
cherry-picked"; market structure is "a tool to provide context more so than a mechanical trading
system"; "I haven't got these stats at hand for this, or at all"; on CDC variants "I could use a
couple hundred trades to get a more empirical answer"; all fib examples are "hindsight… go and back
test them for yourself". He tells the viewer to establish positive expectancy by testing and gives
none. That is an honest teacher, and it means every rule here is a hypothesis, not a finding.

## A. Already tested here — and the result

| his rule (lessons) | vault result |
|---|---|
| More same-side tests weaken a level; "beaten-up" levels (L4, L14) | test count does NOT predict hold vs break — flat ([[strategy-levels]]) |
| Broken support becomes resistance; flipped levels are the best levels (L4, L5, L6) | flip role flat; levels of every kind hold no better than a same-distance random price ([[level-chart-lines]]) |
| Higher-timeframe levels are stronger / give bigger moves (L4, L6, L14) | timeframe flat; weekly highs ≈ random; daily closes = any other close ([[level-daily-close]]) |
| Buy support / sell resistance; sell range highs, buy range lows (L4, L7, L14) | resting limits at levels lose −0.09 to −0.13R, 0/13 half-years ([[channel-rail-fade]]); ranges as a regime not isolated |
| Buy the break / chase breakouts with the trend (L6, L7) | breaks of pivots and lines net ≈ 0 ([[channel-breakout]]); the with-HTF-trend split untested |
| Fibonacci retracements 0.382 / 0.5 / 0.618 as support, golden pocket (L8, L5) | location artifact — no better than random ratios in the same leg ([[strategy-levels]] Finding 5) |
| Fib + horizontal S/R confluence (L8) | the S/R half is itself not special; confluence as such untested |
| RSI divergences, regular and hidden (L9) | `dDivergence` rejected; divergence removed from kill conditions ([[envelope-rules]]) |
| Market structure (HH/HL) sets direction; trade with the HTF trend (L1, L5, L6) | structure / stack / bias primitives all ~50% per bar ([[edge-direction-primitive]]); structure alignment no lift |
| Rejection at a level predicts the next bars (implicit throughout) | coin flip, below fees ([[rejected-hypotheses]] 2026-07-14) |
| Trendline break ≈ structure break (L5) | sloped lines worse than flat ones ([[level-trend-channels]]) |
| Limit at the level vs entering on the confirming close (L5, L7, L12, L14) | entry discipline is direction-dependent and both arms lose; no rule in force (decision log 2026-08-26) |
| Targets at the next level, never a fixed R (L2, L14) | snapping targets to levels LOWERS EV; R:R gradient monotone — farther is better ([[stop-target-joint]]) |
| "Never less than 2R" is nonsense; required R depends on win rate (L2) | agrees — break-even win rate arithmetic; [[intraday-geometry-grid]] |
| Closer invalidation for counter-trend trades (L5) | tighter stop = larger fee in R; net ≈ −fee everywhere ([[intraday-geometry-grid]]) |
| Trail the stop under swing lows in trends (L13) | trailing exits are the structure that survived, at Binance fees only ([[strategy-variance-harvest]]) |
| RSI can stay overbought in a trend; don't fade it (L6, L9) | agrees — fading band extremes loses −0.052R (`BB_EXTREME`) |
| Don't put the stop at an obvious level / prior day's high (L12) | agrees — forced liquidations concentrate 30-40× beyond 7-day extremes ([[liquidation-map]]) |
| Risk % × equity ÷ stop distance sizing (L2) | already `PositionSizer` |

## B. Not tested — worth a pre-declared test (ranked by relevance to the live system)

1. **Do NOT auto-move the stop to break-even (L2, L13, L14).** He argues it stops you out while right:
   HTF levels are "very often" retested before the real move (his "swing trade graveyard"). **The
   box's tracker moves to break-even at +1R on every setup, and that rule has never been measured
   against holding the stop or moving it to new structure.** Directly testable; changes live
   behaviour if it matters.
   **→ TESTED 2026-09-19 ([[break-even-stop]]): no material difference in expectancy (every cell
   inside ±0.02R); his "graveyard" is 3-13% of break-even exits, the saves 2-10× as common. The
   live rule stays — it lifts win rate and cuts variance at no cost.**
**→ Items 2-5 and all of section C TESTED 2026-09-19 in three pre-declared batteries
([[cryptocred-battery]]): 0/24 entry signals SUPPORTED (SFP and CDC indistinguishable from an
equally strong bar), 0/12 management rules material (the tracker's 6h tighten rule included), 0/7
level classes REAL. Leads below their bars: TK cross LONG, RSI-50 held LONG, trail-under-swings
LONG, "violent" levels (+1.6pp). Facts: an LTF close beyond a level is undone by the HTF close 31%
(4H) / 37% (daily) of the time; breaks that stall near the level fail 79% vs 53%.**

2. **Time stops (L7, L13).** "Real breaks move away fast"; a trade that stalls at the level for N
   bars is failing. A management rule, not a direction call — measurable as expectancy by bars
   spent near entry.
3. **Trapped-trader reversals: SFP and CDC (L2, L12, L5 setup 3).** A wick through a prior swing
   that closes back (SFP); a close through a level then a close back with no retest between (CDC /
   reclaim). Never tested. It is the mirror of [[channel-rail-fade]]'s finding that visible levels get
   run through — the question is whether the FAILED run-through then pays. Prior: null (public OHLCV
   direction), but it is the one structure here the vault has no measurement on.
4. **Same-timeframe close vs lower-timeframe close as "the break" (L6, L7, L13).** P(daily close
   beyond | 1H close beyond) — a factual claim, cheap to measure, about noise rather than edge.
5. **Evolving / dynamic R management (L2, L13)** and **interim-level break → move stop (L14)**.

## C. Not tested — closed category (indicator-derived direction, Mode 1)

Ichimoku (TK cross, Kumo breakout, edge-to-edge, Kijun bounce; L10) · RSI 70/30 crosses, 50-line
bias, failure swings, RSI trendlines (L9) · fib extensions, negative-level targets, the −1
"equilibrium swing" (L8) · candlestick reversal patterns after a trend (L1) · first-retest /
rounded-vs-micro retest, pre-break duration, touch "violence", MSB-origin levels (L4, L5, L7) — all
level-quality rankings, the question that has returned flat nine times.

## D. Not rules

Psychology, journaling, "clear levels only", "if you have to ask it isn't there" — discretionary
filters with no definition to test.
