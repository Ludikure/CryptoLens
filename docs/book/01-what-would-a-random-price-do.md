# Chapter 1 — What would a random price do?

Every technical-analysis book contains sentences of this form: *price respected the level*, *the trendline
held*, *the pattern completed and price fell*. Each is a true description of a chart. None is evidence of
anything, and the reason is the same every time: the sentence has no second half. Respected the level
compared with what? Held compared with how often any line holds? Fell compared with how often price falls
after any five bars that look like something?

This chapter is about the second half, because once you have it the rest of the book is arithmetic.

## A claim the author of this book made, and retracted

In the spring of 2026 the system this book draws on measured something that looked like a real result.
Across 58,000 retests on both crypto and stocks, price "held" at a swing high or low — reversed before
closing through it — 4.3 percentage points more often than at a randomly placed line. The levels were
real, the write-up said; only the ways of ranking them were decoration. The finding stayed in the record
for three months and shaped how the trading prompt described levels.

It was a control artifact. The random lines had been drawn at a distance of half to three ATR from
price, and then — this is the part that matters — any random line that landed within about 0.6% of a
price the market had ever swung at was discarded, so that the "random" set would not accidentally contain
levels. On a crypto chart, where price has swung at almost every price, that filter threw away 98.4% of
the candidates. What survived were the prices the market had only ever passed through without pausing.
The comparison was therefore "a price the market lingered at" versus "a price the market never lingered
at", and of course price returns to the first more often. The hypothesis — that a *swing* is special —
had nothing to do with it.

Re-run against a random price at the same distance with no filter, the same events gave **−1.27
percentage points** on crypto and **−0.73** on stocks. Swing levels hold slightly *less* often than an
arbitrary price the same distance away. Every line the chart drew was then put through the corrected test:

| the chart's own lines (crypto, 391,000 events) | hold rate minus a same-distance random price | half-years positive |
|---|---|---|
| support/resistance clusters | −0.67pp | 2 of 14 |
| swing highs and lows | −0.80pp | 2 of 14 |
| value-area high / low | −1.16pp / +0.15pp | 2 / 9 of 14 |
| rolling 24-hour VWAP | +1.10pp | 12 of 14 |
| volume point of control | +1.44pp | 14 of 14 |

![Figure 1. Hold rate of each chart line minus a random price at the same distance, with 95% week-cluster intervals. Nothing clears the two-point bar; the most-watched lines sit below zero.](figures/f01_levels_vs_random.png)

The two positives are real and under two points, which is below the bar any of them would need to be
worth drawing. And the number that explains all of them: price "rejects" — bounces half an ATR before
closing half an ATR through — **about nine times in ten at any horizontal line**. That is what a volatile
24-hour market does to a line. A chartist watching a level hold is watching the base rate.

## The same mistake, three more times

**Trendlines.** A trendline fitted through two pivots and projected forward beats a random line by about
four points on both crypto (+4.09pp) and stocks (+4.23pp). Measured against nothing — which is how chart
technique is normally "verified" — that is a large, consistent, real-looking effect. Measured against the
right control, a *horizontal* line through the same anchor pivot, the sloped line loses: −1.12pp on crypto,
−1.75pp on stocks, worse in 19 of 20 half-year periods. And against a line through the same anchor with a
*random* slope, the fitted slope is indistinguishable (−0.21pp crypto, +0.03pp stocks). The anchor does
all the work. The skill the technique is sold on — drawing the line correctly — measures at zero.

**Fibonacci.** Retracement levels at 0.236, 0.382, 0.5 and 0.618 of a swing appeared to hold 6.7 points better than
a random line far from price — the retracted control again. Against random *ratios* in the same swing — 0.41, 0.57, whatever — they win by 0.1
points on 450,000 samples. A Fibonacci level is a line in the middle of a recent range, and lines in the
middle of recent ranges are where price is. The ratio is pareidolia.

**Liquidation heatmaps.** A forward map of where leveraged positions would be liquidated, built the way the
commercial heatmaps build it (open-interest changes attributed to the prevailing price, spread across
leverage tiers), scored 2.23 times more actual liquidation dollars per hour in its "hot" zones than its
"cold" ones over four weeks and ten coins — 39 of 40 symbol-weeks. Then the same map was pasted onto a
different coin. It scored 2.05 times. Where the two maps disagreed, the coin's own map was right 16 times
in 38. The map knows that positions are liquidated at a distance of one-over-leverage from recent price,
which is true of every coin; it knows nothing about where *this* coin's positions sit. A one-line rule —
"the last seven days' high and low" — scored 2.75 times and beat the whole model.

## The rule

A chart claim is a claim about a *difference*: this price, pattern or moment behaves differently from
others. To test it you need the others, and they have to differ from the claim in only the one respect the
claim is about. A level versus a random price *the same distance away*. A sloped line versus a flat line
*through the same pivot*. A pattern's breakout versus an *equally strong bar* with no pattern behind it. A
coin's heatmap versus *another coin's heatmap*.

When the control is chosen this way, almost everything in the canon that this book tested returns the
base rate. When the control is chosen loosely — a random line far away, a quiet bar, no control at all —
almost everything in the canon "works", which is the condition under which the canon was written.

## How the rest of this book uses it

Each chapter names its control before its number. Three controls recur so often they deserve names here:

- **The same-distance random price**, for anything that claims to be a level.
- **The momentum-matched bar**: for anything that claims a *bar* is special (a candlestick, a breakout, a
  squeeze), the comparison is other bars in the same coin, the same half-year, with the same one-bar and
  six-bar return in ATR units. A big green candle is compared with other big green candles that do not
  happen to complete a pattern. This control alone retired most of Part IV.
- **The shuffled or mismatched version of the signal itself**: the heatmap on the wrong coin, Bitcoin's
  returns permuted within the week, a random slope through the real pivot. If the signal with its
  information destroyed scores as well as the real one, the information was not doing the work.

One more, which is less a control than a habit: whenever a result is large, positive and holds on both
sides of a symmetric test — the bullish version and the bearish version both pay — assume a look-ahead until
shown otherwise. Chapter 13 has the example from this project, caught within an hour because every daily
candlestick pattern, bullish or bearish, suddenly made a full unit of risk.
