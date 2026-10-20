# The Chart Says Nothing

## Six hundred thousand candles, fifty myths, zero that survived a control

*First draft 2026-10-18; verified and retitled 2026-10-20.*

---

### Notices

**Not financial advice.** This book reports research. Nothing in it is a recommendation to buy, sell or
hold any asset, or to use any trading strategy. The author is not a licensed financial adviser. Trading
cryptocurrencies and their derivatives can lose more than the money committed.

**Hypothetical results.** HYPOTHETICAL OR SIMULATED PERFORMANCE RESULTS HAVE CERTAIN LIMITATIONS. UNLIKE
AN ACTUAL PERFORMANCE RECORD, SIMULATED RESULTS DO NOT REPRESENT ACTUAL TRADING. ALSO, SINCE THE TRADES
HAVE NOT BEEN EXECUTED, THE RESULTS MAY HAVE UNDER- OR OVER-COMPENSATED FOR THE IMPACT, IF ANY, OF CERTAIN
MARKET FACTORS, SUCH AS LACK OF LIQUIDITY. SIMULATED TRADING PROGRAMS IN GENERAL ARE ALSO SUBJECT TO THE
FACT THAT THEY ARE DESIGNED WITH THE BENEFIT OF HINDSIGHT. NO REPRESENTATION IS BEING MADE THAT ANY ACCOUNT
WILL OR IS LIKELY TO ACHIEVE PROFIT OR LOSSES SIMILAR TO THOSE SHOWN.

Most results in this book are backtests and simulated (paper) trades.
Hypothetical results have inherent limitations: they are computed with hindsight, they do not reflect the
financial risk or the psychology of actual trading, and they depend on assumptions about fees, fills and
slippage that real markets may not honour. No representation is made that any account will or is likely to
achieve results similar to those shown. Past performance, simulated or real, does not predict future results.

**Data.** Market data was obtained from the public interfaces of the exchanges and data providers named in
Appendix A and used for statistical analysis only. No raw market data is reproduced; the tables and figures
show statistics computed by the author. All data remains the property of its providers.

**Names and trademarks.** Product, exchange and company names are trademarks of their owners and are used
only to identify them; no endorsement is implied. Books and authors are named to discuss and test their
published claims; summaries are the author's own and short quotations are used for commentary.

**Cover.** The cover artwork was generated with an AI image tool and edited by the author.

*© 2026 Bojan Mihovilovic. All rights reserved.*

---

### What this book is

Between 2020 and 2026 the cryptocurrency market produced a complete record of itself: every trade, every
hour, on dozens of coins, free to download. Over the same years the technical-analysis canon — Dow theory,
support and resistance, trendlines, candlesticks, chart patterns, moving averages, oscillators, gaps,
Fibonacci, volume rules — was taught to a new generation of traders as if it had been verified.

It had not. The standard of evidence in the field has never required a control group. A book will tell you
that price bounced at a level 85% of the time and never ask how often price bounces at a price that is not a
level. This book asks. For every claim the canon makes that can be stated as a rule, it reports what the rule
did on the real market against the right comparison, with the comparison chosen and written down before the
number was computed.

The answer, in one line: nothing on the chart tells you which way price goes next. What the chart does
tell you — how big the next move is likely to be, where other people's stops are, what the fee does to a
thin edge — is in Part VII, and it is less than the books promise and more than nothing.

### What this book is not

It is not a claim that markets are efficient, that trading is impossible, or that the authors it tests were
dishonest. Several of them did careful work by the standards of their time, and one of them (Aronson) wrote
the method this book uses. It is a measurement, and measurements have edges.

### Scope, stated once

- **Market:** cryptocurrency spot and perpetual futures, mainly Binance prices, 24 to 77 coins depending on
  the test, Bitcoin through the mid-cap alts of 2020.
- **Period:** January 2020 through June 2026 for most tests, with the last six to seven months (from 29 December 2025) held back and opened
  once. Six years is one bull market, two bear markets and a lot of chop. It is not a century.
- **Survivors only:** the coins in the dataset are the ones that were still trading in 2026. A coin that
  went to zero is not in the sample. This flatters every long-biased result and the book says so where it
  matters.
- **Costs:** 0.171% per round trip unless stated, which is roughly a retail perpetual-futures fee. Several
  edges that exist at 0.05% do not exist at 0.17%, and the book treats that as a fact about the trader, not
  about the market.
- **Where stocks appear**, the data is 159 US equities over the same period, and the chapter says so.

### How to read a number here

Every result is reported the same way: the claim, the rule as tested, the control it was compared against,
the number, a confidence interval that counts weeks rather than trades (because coins move together and a
thousand events in the same fortnight are not a thousand pieces of evidence), and a verdict against a bar
written down in advance. "Inconclusive" means the test could not tell; it does not mean "maybe it works".
"Not supported" means the data excludes an effect of the size the claim implies.

*R* is a unit of risk: a trade that risks one dollar and makes two made +2R. *ATR* is the average true range,
a measure of how far price typically moves in a bar; distances and stops are quoted in it so that Bitcoin
and a 20-cent alt can be compared. The glossary has the rest.

### The record

Each chapter's numbers trace to a research note and a script, and each test's design was committed to a
version-control log before the test ran; Appendix A lists them with their commit hashes. The research
notes and code are available from the author on request (the market data itself cannot be redistributed),
so a reader who distrusts a number can ask how it was made and re-run it on data they obtain themselves. That is the only credential the book claims.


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


# Chapter 2 — Write the bar down first

The control answers "compared with what". The second question is "how big would it have to be", and the
only honest time to answer it is before you know the result.

## Pre-registration, in a version-control log

Every test in this book followed the same sequence. A note was written stating the data, the exact rule,
the control, the statistic, the threshold for "supported" and for "not supported", a power estimate, and
the author's own predictions. The note was committed to a git repository, which stamps it with a hash and
a time. Then the script ran. Then the results were written under the pre-declaration, the predictions
were scored, and any change to the design made after seeing output was recorded as a labelled amendment,
with the original left in place.

This sounds like bureaucracy. It is the whole game. Here is what it bought in this project:

- A defensive-flat rule (hold a twelve-coin basket above a rising 200-day average, hold cash otherwise) removed the
  2025–26 crash almost entirely (−2.6% against buy-and-hold's −66.5%) at the cost of 29% of total return.
  The pre-declared bar allowed a 25% cost. It is recorded as a failure, and the note says the 25% was an
  arbitrary round number. Without the pre-declaration the tolerance would have become 30% and nobody
  would have known.
- A straddle-selling test required positive returns in five of seven calendar years. The data covered six.
  The bar was unachievable as written; it was recorded as malformed rather than quietly corrected, and the
  result (four of six) stands as a miss.
- The one-sided cascade test assumed long and short flushes would agree in sign. They did not (0.90× and
  1.29× baseline volatility). The design flaw is recorded; the bar was not re-interpreted to rescue it.

A reader of a traditional technical-analysis book has no way to know how many rules were tried before the
one on the page. A reader of a pre-registered test knows exactly one thing was tried, and what it was.

## Multiple comparisons: the problem the field pretends not to have

Test twenty rules at the 5% level and one will pass by chance. Test 7,846 and the best will look
spectacular. Sullivan, Timmermann and White showed in 1999 that the entire body of moving-average and
breakout results on the Dow was consistent with that: pick the best rule from a large universe and it
always looks good, in-sample. The correction is still rarely applied in the trading literature, which
goes on reporting the best rule.

This book uses two corrections, at two levels:

**Within a test**, Holm's step-down adjustment on the cells of a battery. Test 91 candlestick cells and
a raw p-value of 0.005 is adjusted to 0.45. The smallest adjusted p-value in the whole candlestick battery
was 0.27. In the 46-state conditional-direction search ten cells survived Holm, all of them the same
phenomenon.

**Across a universe**, White's Reality Check: resample the data, recompute every rule, record the best
rule's excess in each resample, and ask how often that best-of-the-universe beats the real best. Chapter 17
is the clearest case. Thirty-three trend rules were run as holding systems on Bitcoin. Twenty-eight beat
buy-and-hold on Sharpe ratio and all thirty-three had a smaller drawdown. Every trend-following book would
publish that table. The Reality Check p-value across the 33 was 0.72: on one six-year price path, the best
of 33 correlated rules is what the best of 33 looks like by luck. The claim is exactly reproduced and
exactly as weak as it was in 1999.

## Counting power in weeks, not events

Crypto coins move together. On a given week, when Bitcoin falls 10%, most of the 77 coins in the dataset
fall with it, and a signal that fires on all of them has fired once, not 77 times. A confidence interval
built from event counts will be two to three times too narrow.

Every interval in this book is a cluster bootstrap over calendar weeks (and, where it is wider, over
coins). The project learned this the expensive way: a regime test pre-declared a ±0.07R detectable effect
from 4,000 events and realised ±0.18R from the week count. It could never have returned its own
"not supported" verdict. The standing rule is now that the power statement is computed from the cluster
count the headline interval will use.

The consequence is sobering. A golden-cross test with 756 crosses has 119 and 123 independent weeks per
side. That is enough to exclude a 60% hit rate and not enough to exclude 53%. The pre-declaration says
so, and "inconclusive" is the honest verdict for a coin flip at that sample size. Chapter 6 reports it that
way.

## The frozen holdout, opened once

The most recent six to seven months of data (from 29 December 2025) were set aside before any test was designed and are opened only for a
result that passed on the development period, once, to report a single number. A result that fails on
development never touches the holdout. In the hundreds of cells reported in this book, the holdout was
opened for a handful: three intraday-geometry cells carried from development, all of which failed it; and
one conditional-direction state that passed development (57% down after a 3-ATR up bar), passed the
holdout (69%), and turned out to lose money anyway, which brings us to the next rule.

## Mean and median

A direction claim says price goes one way more often than the other. A trading claim says you make money.
On a fat-tailed variable these can disagree. After a 4H bar that closes three ATR up, the next 24 hours are
down 57% of the time — and up on average by 1.1%, because the 14% of squeezes that keep running are
enormous. A short that is right 57% of the time lost 1.3% per trade naked and 0.10R with a stop. Every
direction result in this book is reported with the hit rate, the mean, the median and the tail share, and
the economic bar (net of fees, positive) is applied on the development period, not only on the holdout,
because a holdout period that happens to lack the tail will pass a losing trade.

## The fingerprint of a look-ahead

Chapter 3 tells the story of the leak that produced a 94.7%-accurate direction model. The cheaper version
happened on the last day of this project's testing, in the candlestick battery: the hourly data had been
grouped into days from 01:00 to 01:00 instead of midnight to midnight, so that each daily pattern's
closing hour fell *after* the moment the simulated trade entered. Every daily cell — bullish patterns and
bearish patterns alike — read +0.5 to +1.6R against its control. A real signal does not pay both sides of a
symmetric test. Fixed, the daily cells read −0.02R and +0.02R.

The rule: a result that is large and positive on both sides of a symmetric test is a look-ahead until shown
otherwise. It is cheap to check and it has caught more than one leak in this project.

## What a battery-level rejection means

One more rule, learned on the final battery. Thirty-eight chart-pattern cells were tested; none reached
the per-cell bar (a 55% hit rate with the interval clear). The Reality Check across the battery
nonetheless rejected "all noise" at p = 0.014, carried by three cells of 80, 150 and 99 events. Both statements
are true. The universe test says there is something in the battery; the cell rule says nothing in it is
established. The resolution is not to split the difference: the cells that carry a battery maximum are,
by construction, selected, and the holdout is for cells that passed on their own. They go on a lead list
for a forward look on new data, and Chapter 28 is that list.


# Chapter 3 — Six ways a hypothesis dies

Several dozen hypotheses were tested for this book. Grouped by date they are a diary. Grouped by *how they
failed* they are a diagnostic: the six modes recur, and once you can name the mode a new idea belongs to,
you can usually predict its result before spending the compute.

## Mode 1 — The information is public, so it is already in the price

This is the dominant mode and it killed everything directional. A price is the summary of what every
participant concluded from the data they share. Anything computable from free candles has been computed
by millions of people and traded until it stopped paying. It would be *surprising* if a public indicator
predicted direction; that would mean the market had failed to notice freely available information.

What died here: all twelve direction primitives, both dedicated direction models, direction after a level
rejection, the golden cross, every candlestick, every chart pattern, cross-sectional momentum, trend
continuation per bar, and every way of ranking a level that was tried.

The diagnostic: if the signal is computable by anyone with a charting package, expect 50%.

## Mode 2 — Real signal, redundant with what you already have

Novel-feeling data is not novel information. Large trades, liquidations, volume and the average true
range are four views of the same thing: activity. A model that already carries volatility has already
priced it.

| tested as a new input | on its own | added to a model that already has volatility |
|---|---|---|
| whale-sized futures prints, two years, five coins | AUC 0.57, genuinely informative | no variant improved the model |
| daily liquidation totals and asymmetry | real | redundant; the model spent 4.6% of its splits on them and gained nothing |
| liquidation "fuel" near price → big moves | AUC 0.56 alone | volatility alone 0.82; adding fuel made it 0.81 |

The diagnostic: always measure the *incremental* value over what you already have. Standalone accuracy is
how enthusiasm gets manufactured.

## Mode 3 — Real effect, smaller than the fee

A round trip is a constant negative drift. A hundred trades a year at 0.25% costs a quarter of the account
before the market moves at all.

| tested | gross edge | at the trader's fee |
|---|---|---|
| tail-gated convex trade (1R stop, 5R target, 72h), 20,053 trades | +0.151R | −0.008R at the 0.25% first assumed; **+0.042R** at the trader's actual 0.171% — the fee tier decides the sign |
| level-rejection continuation | +0.005 to +0.059% per trade | needs a round trip under 0.06% |
| the catch-up trade after a Bitcoin shock (Chapter 19) | gross −0.02% to −0.20% | −0.19% to −0.37% |

The arithmetic that decides most intraday ideas: a stop of a quarter of an ATR on hourly bars is about
0.18% of price, so a 0.18% round trip is 0.78R per trade. No signal survives that. A 3-ATR stop on 4H bars
makes the same fee 0.03R. The fee does not change the odds; it changes what share of your risk unit is
spent before the trade starts. Any intraday idea must show a *gross* edge above its fee in R before
anything else is worth computing.

The diagnostic: compute the break-even cost first. Within about 20% of your actual fee, stop.

## Mode 4 — The result was never there

The dangerous mode, because artifacts produce the most exciting numbers.

| artifact | apparent result | corrected |
|---|---|---|
| the in-progress daily candle in the feature window | crypto direction **94.7%** correct at high confidence | **~50%** |
| event windows landing on weekends | Fed releases suppress volatility by **−10.8pp**, z = −10.4 | **−0.57pp** |
| a control that excluded bars *before* events | channel breakouts beat matched bars by **+0.14 to +0.20R** | **−0.02 / +0.02R** |
| a 01:00 day boundary in candlestick patterns | every daily pattern, both sides, **+0.5 to +1.6R** | **−0.02 / +0.02R** |
| a base rate taken from the same year that produced the state | weekly trend states *reverse*: above the average → **−2 to −7pp** fewer up weeks than the year | **±2pp**; a random walk with the same drift shows −2pp |

**The leak deserves the full story**, because it passed every test that was supposed to catch it. A
direction model trained on the project's features reported 80% accuracy at normal confidence and 94.7%
at high confidence, held through the 2022 bear market, and passed a leakage audit: the strongest
feature-to-label correlation was 0.27, accuracy decayed smoothly as the label was shifted later in time
(79.6 → 70.3 → 62.7 → 52.6 → 50.8%), and a shuffled-label control returned 50.1%. Three kill tests, all
clean. The result reached the live system before it was caught.

![Figure 2. The leaked model's accuracy decays smoothly as the label is shifted later, the fingerprint of a real signal reproduced by a leak. The clean model sits at 50% at every shift.](figures/f03_leak_decay.png)

The backtest sliced the daily candles "up to the evaluation time", which at a 4-hour bar in the middle of
the day *included the current, unfinished daily candle*. Daily RSI, daily stochastic, daily Bollinger
position — all computed on a close that was still hours in the future and overlapped the 24-hour label
they were predicting. The live system never had this data, because it dropped the in-progress bar. The
audit had examined the features' relationship to the label without asking how the feature slice itself was
constructed.

Three things gave it away. The live forward test of the "94.7%" model resolved 3 of 7 correct. The
identical recipe applied to stocks returned chance (62.4% in selection, 53.0% on the holdout), which had
been explained away as a structural market difference — "crypto is momentum-driven, stocks are not" — when
it was the signature of the bug: a 24-hour market's leaked daily close *is* the forward price, while an
overnight gap decorrelates the two for equities. And the edge appeared in every non-overlapping window
at 94–97% with almost no variation, which real edges never do. One line fixed it (slice to the *previous* day's
close) and the top feature-to-label correlation fell from 0.33 to zero.

**The last row is the subtle one**, and it was caught by a second control rather than by inspection. The
weekly battery of Chapters 16 and 17 compared each state's hit rate with the coin's own hit rate for the
same calendar year, to take the drift out. For a state that persists — price above a 40-week average is on
for months — that base is contaminated: the state switches on *after* the run of up weeks that lifted the
year's average, so its forward weeks are compared with a number those weeks helped produce. Simulating a
random walk with each year's real drift and volatility reproduces the "reversal" (−2.0pp for above the
average, +1.8pp for below) with no predictability in the data at all. The circular-shift control — the same
state, shifted a year or more along the series, so that its persistence survives and only its alignment
with the price path is broken — reads the trend states at chance and the "effect" vanishes. The rule that
came out of it: a base must be computed outside the window that produced the state, or the null must be
the state itself, displaced.

The diagnostic: a too-good number is a bug until proven otherwise. Then audit the data slice, not the
features.

## Mode 5 — A clean null

Sometimes the effect is simply not there, and a well-designed test says so with no artifact to blame.

| tested | pre-declared bar | result |
|---|---|---|
| being within 24h of one of 986 Fed releases raises the chance of a 1.5-ATR move | +3.0pp in 5 of 7 years | −0.8pp, 4 of 7 |
| longer horizons are more predictable than 24h | AUC +0.02 at 7d and 30d | −0.057 and −0.067, worse in every fold |
| position size proportional to model confidence beats a binary gate | better return per unit of capital and Sharpe | beat the gate in 0 of 3 folds |

The horizon result is the most important negative in the book and gets its own chapter (5). Everything
else in this mode is cheap: the test said no, and nothing about the test was wrong.

## Mode 6 — Right edge, wrong venue

An edge priced at a venue you cannot reach is not an edge.

| tested | works | but |
|---|---|---|
| cash-and-carry funding harvest, 12 coins, 2020–26 | 15.2% a year, −3% max drawdown | measured on Binance funding, which the trader is geoblocked from |
| the same at Coinbase, textbook form | 12.5% basis | retail spot fees of 0.4–0.6% per side consumed it; at the trader's actual 0.125% maker tier, ~9% net |
| the same, covered (sell a dated future against coins already held) | **~10–12% net** | caps the upside above the future's price |
| selling 30-day volatility with defined risk | +1.37% per trade on BTC, 4 of 6 years positive | no retail options access at the time |

This mode struck twice in one summer, and both times the fix was to check the venue and the fee tier
before measuring anything.

## Using the taxonomy

Given a new idea, the first question is which mode it belongs to. A new indicator built from price and
volume is Mode 1 with near certainty, and if it somehow is not, Mode 2 is waiting. A short-horizon pattern
is Mode 3 before it is anything else. A result that is too good is Mode 4. A result that is exactly as
good as the fee is Mode 3 again. The categories closed by Modes 1 through 3 account for essentially the
whole technical-analysis canon, which is why the remaining chapters of this book are mostly the
measurement of things that were, by the time they were run, expected to fail — and the few places they
did not.


# Chapter 4 — Direction is a coin flip

The central promise of technical analysis is that the chart tells you which way price goes next. This
chapter is the record of that promise being tested six different ways on the same six years of crypto
data and returning the same answer each time.

## Twelve primitives

The first sweep tested twelve indicator-derived direction signals the way a trading system would use them:
at each 4-hour bar, the signal says long, short or nothing, and the question is how often the next 24
hours agree. Daily and 4-hour trend alignment ("bias"), daily and 4-hour stochastic crossovers, daily and 4-hour
MACD crossovers, daily and 4-hour EMA crossovers, the daily EMA stack (20 over 50 over 200), RSI
divergence, a momentum union, and the union of bias and stochastic.

Measured cleanly once the leak of Chapter 3 was fixed, per-bar directional accuracy sat at chance for
every one of them. The union of two signals "won" the
sweep on total return captured — but by firing more often at the same per-trade expectancy, not by being
more often right. You can increase exposure. You cannot increase the hit rate.

## Two models

The second approach was to stop hand-picking and let a gradient-boosted model find direction in 111
features. The crypto version reported 94.7% accuracy at high confidence; Chapter 3 told that story and it
was a leak. Cleaned, the same model returned about 50% even at its most confident, and a first-passage
test — does price reach +1.5 ATR before −1 ATR more often when the model is confident? — stayed pinned at
the random-walk value (40% for that asymmetric barrier, by gambler's ruin) regardless of the score.

The stock version, same recipe on 159 equities, was 62.4% accurate on the data it was tuned on and 53.0%
on the holdout, flat across every regime and actively wrong at its highest confidence. It never shipped,
and in hindsight it was the control that should have exposed the crypto result months earlier.

A third model, built late in the project with the leak fixed and the explicit job of predicting direction
by confidence decile, scored an AUC of 0.50 to 0.55 across three walk-forward folds. Its top-confidence
decile was right 42% to 60% of the time depending on the fold. No decile cleared 55% in all three.

## Reactions at levels

Perhaps direction is unpredictable in general but predictable at a *location*: price pokes through a
major level and closes back, and the rejection is a visible event rather than a forecast. 740,000 such
events on crypto and 207,000 on stocks, with a strict-wick subset of 300,000 and 80,000.

| continuation after a confirmed rejection | hit rate |
|---|---|
| crypto, 3–4 bars ahead | 50.1% to 50.4% |
| stocks | 50.2% |
| crypto support → long | +1.8 points over the base rate, which is the market's upward drift |
| crypto resistance → short | −1.0 to −1.7 points, worse than the base rate |

Gross expectancy was +0.005% to +0.059% per trade, which breaks even at a 0.06% round trip. Walk-forward,
0 to 2 of 6 years were positive. "It's an observed event, not a prediction" did not rescue it.

## Analogs

The user's framing was that history must repeat: find the fifty most similar past moments across 77
coins and 30 features and see which way they went. At the highest agreement (at least 70% of the fifty
neighbours going the same way) the analogs were right 52.4% of the time at 24 hours and 53.4% at 72,
against 48% for shuffled labels. Never 55% in any block. And the agreement band covered 16–27% of all
rows, because the features are shared across coins on the same day: when the analogs agree, it is mostly
because every coin is in the same state that day.

## Why a 54% decline is invisible to all of this

Over 261 days from October 2025 Bitcoin fell from 125,986 to 58,248, a 53.8% decline.
Anyone who shorted and held made a fortune. Every direction test above would have called it a coin flip,
and been right to.

| the 2025–26 decline, measured per 4-hour bar | |
|---|---|
| average drift per bar | −0.0098% |
| typical noise per bar (standard deviation) | 0.701% |
| drift ÷ noise | 0.014 |
| share of bars that closed down | **50.6%** |

The move existed as a tiny bias compounded over 6,284 bars, not as a tendency of any bar to go down. A
direction test asks about the bar. The bear market lived in the sum.

This reconciles two facts that look contradictory and are both true: direction is a coin flip, *and* the
bear market was capturable. It was captured, in this project, by a rule that went short below a falling
200-day average (its cash-instead-of-short variant lost 2.6% while the market lost two thirds) — a
rule that made no per-bar prediction and was right about none of them. Chapter 5 is
about that distinction, because it is the only thing in the whole "direction" literature that survives.

## What the chapter establishes

Six methods, from a stochastic crossover to a 111-feature model to a nearest-neighbour search, on data
that spans a bull market, two bears and years of chop. The hit rate on the next bar's direction, at 4
hours, 24 hours or 72, from any public indicator: 50%, to within the width of a confidence interval that
counts weeks. The one exception the entire search produced — a state where direction is 57% predictable —
is Chapter 7, and it loses money.


# Chapter 5 — Trends exist and still don't help

"The trend is your friend" is the oldest sentence in the canon and it is not false. Crypto has trends:
A twelve-coin basket rose 561% over the test period (Bitcoin alone 571%), and Bitcoin fell 54% inside it. The claim this chapter tests is the one the
books actually make — that *knowing you are in a trend tells you which way the next bar goes* — and the
distinction it draws is the one that matters most in the whole book.

## Being in a trend is 50/50 per bar

Three different definitions of "in an uptrend", tested three times across the project:

| trend definition | next-bar / 24h / 72h direction |
|---|---|
| daily EMA20 above EMA50 above EMA200 (the stack) | at chance |
| price above / below the 200-day average | at chance |
| the app's own trend regime (bullish / bearish, from the 200-day EMA and its slope) | 49.3% – 50.4% right about its own side, within 2 points of the half-year base rate |

The last line is from a 46-state search on 870,000 bars and 77 coins. Regime continuation at 24 hours
was 0.493 to 0.504 across the four regime states, with an effective sample near 150 weeks. A downtrend
does not make the next bar a down bar. It makes the *sum* of the next thousand bars negative, which is a
different claim, and Chapter 4 showed the two coexist: the 2025–26 bear was 50.6% down bars.

## Longer horizons are less predictable, not more

If the next bar is a coin flip, perhaps the information lives further out. The project's volatility model
predicts whether a 1.5-ATR move happens within 24 hours with a walk-forward AUC of 0.67 in production (0.74 for the close-only variant used in this test). The same model
was retrained to predict the equivalent move at 7 and 30 days, with the threshold scaled by the square
root of time so the base rates stay comparable.

| horizon | threshold | base rate | AUC by fold | mean |
|---|---|---|---|---|
| 24h | 1.50 ATR | 39.7% | 0.734 / 0.743 / 0.749 | **0.742** |
| 7 days | 3.97 ATR | 52.1% | 0.677 / 0.689 / 0.685 | 0.684 |
| 30 days | 8.22 ATR | 59.4% | 0.616 / 0.713 / 0.690 | 0.673 |

Predictability falls with horizon, −0.06 at a week and −0.07 at a month, negative in every fold. The
intuition that "big moves are easier to see coming" is backwards. This is the most important negative
result in the book because of what it implies for the one trend result that *does* work.

## The rule that captured the bear without predicting it

Short below a falling 200-day EMA, long above a rising one, flat otherwise, on a twelve-coin basket, acting
on yesterday's close. The rule
was inherited from the app's existing regime flag, not tuned.

| 2020 → 2026, long and short | total return | CAGR | max drawdown | Sharpe |
|---|---|---|---|---|
| the regime rule, with funding costs | 325% | 27.9% | −81.8% | 0.70 |
| the regime rule, no funding | 497% | 35.4% | −78.0% | 0.78 |
| buy and hold | **561%** | 37.8% | −82.5% | **0.80** |

| bear markets | regime rule | buy and hold |
|---|---|---|
| 2025–26 (Oct → Jun) | **+74.7%** | −67.8% |
| 2022 | −9.7% | −80.3% |

The rule did exactly what trend-following promises in the two bear markets, and gave it all back in the
chop: from July 2022 to July 2024 it lost 37.9% while buy-and-hold made 102.2%. It never beat buy-and-hold
over the full period. Twelve crypto coins correlate 0.7–0.9 with Bitcoin, so this is one bet held twelve
times, which is why the drawdown is 82% and the variance between periods is enormous. Real trend-following
runs dozens of uncorrelated markets to smooth exactly this, and that diversification does not exist inside
crypto.

One prediction the author made in advance and got wrong is worth keeping: that a held short would *earn*
funding, since funding is usually positive and shorts receive it. Measured contribution of funding to the
rule: −34.6 percentage points. Funding is highest in bull runs, when the rule is long and paying it.

The defensive version — long or cash, never short — removed the crash: −2.6% in the 2025–26 bear against
buy-and-hold's −66.5%, with a maximum drawdown of −59.9% against −87.8%. It cost 29% of total return. The
pre-declared bar allowed 25%. It is the nearest miss in the book and the one result that deserves a re-run
with a tolerance someone can justify.

## Trend capture and trend prediction are different mechanisms

Put the three results together. Per-bar direction in a trend: 50%. Predictability at longer horizons:
falling. A 200-day holding rule in a bear: +142 points over buy-and-hold. The rule did not predict the
decline. It *cut losers and held winners*, a payoff structure that needs no forecast and is paid by the
existence of long moves, not by seeing them coming. Chapter 17 runs 33 such rules and shows that even this
is indistinguishable from luck once you correct for picking the best one; Chapter 25 is about the
structures that harvest trends without forecasting them. But the distinction stands and it is the
answer to the oldest sentence in the canon: the trend is your friend if you are *in* it, and tells you
nothing about *tomorrow*.


# Chapter 6 — The golden cross and the death cross

The 50-day average crossing above the 200-day is the most-reported technical event in financial media.
It had never been tested in this project as an *event* — the regime it defines had (Chapter 5), and a
price-versus-EMA count had — so it was run on 77 coins, 2020 through 2025, with the last six to seven months (from 29 December 2025) held
back. 360 golden crosses and 396 death crosses on development, in 119 and 123 independent weeks.

## The first bars lean against the cross

The question most traders ask is the short one: what does price do in the hours and days after the cross?

| after a cross (SMA50 / SMA200, daily close) | golden: P(up) | death: P(down) | base rate |
|---|---|---|---|
| 4 hours | **43.9%** [38.7, 49.7] | 46.0% | ~50% |
| 24 hours | 51.9% | 45.7% | ~50% |
| 72 hours | 48.1% | 50.0% | 49–52% |
| 7 days | **41.7%** [33.2, 49.8] | 53.8% | 51 / 54% |
| 30 days | **40.3%** [30.9, 50.2] | 63.8% | 47 / **60%** |

![Figure 3. Probability that price moves in the cross's direction, by horizon, against the same coin's base rate for the half-year (daily SMA 50/200, 77 coins).](figures/f06_cross_by_horizon.png)

At four hours, the market goes the *other* way more often than not after a golden cross: 44% up. The
difference from the base rate is 5.7 points with a raw p of 0.045 and a Holm-adjusted 0.41 across the ten
cells; nothing to trade, and the wrong sign for the folklore. The week after a golden cross is down 58% of
the time, median −2.6%, mean +1.5% — a few continuations carry the average, the usual fat-tail split.

## At a month, the cross carries the market's drift

The 30-day row is where the folklore lives, and the base rate explains it. Over 2020–2025 this universe of
77 coins was up in only 43% of 30-day windows (33% in 2022, 32% in 2025). A death cross's "64% down over
the next month" sits four points above a 60% base rate. A golden cross's 40% up sits seven points *below*
a 47% base. The cross adds the market's own bleed to one side and subtracts from the other, and neither
is significant.

## A control that measured the wrong thing

The pre-declared second control was "bars in the same regime more than 30 days after the latest cross",
to separate the moment of the cross from the regime it begins. It read +17 points in the cross's favour at
30 days, on both sides, which looked like "the cross beats the regime".

It was regime age. By days since the cross, the probability that the next 30 days go the regime's way:

| days into the regime | bull regime, P(up 30d) | bear regime, P(down 30d) |
|---|---|---|
| day 0 (the cross) | 0.403 | 0.638 |
| days 1–30 | 0.412 | 0.614 |
| days 31–90 | 0.356 | 0.569 |
| days 91–180 | 0.331 | **0.458** (mean 30d return **+9.0%**) |
| days 180+ | 0.420 | 0.596 |

The cross day is indistinguishable from the first month of its own regime. The "+17" came from months two
to six, when a trend regime decays — a three-to-six-month-old bear regime rallies 9% on average over the
following month. This is Chapter 2's rule in action: a control drawn from "the same state, later" measures
the state's lifecycle unless it is matched on age.

Note the inversion the table reveals. At a month, being *above* the 50/200 cross gives a 33–42% chance of
a rise at every age; being below gives 39–54%. In probability the daily 50/200 regime is anti-predictive on
this universe. In means it is not (the bull regime's mean 30-day return is +1 to +4%, the right tail), and
that disagreement between probability and mean is the signature of a fat-tailed market that this book
keeps finding.

## The user's four coins

Thirty days after each cross in the whole sample, descriptive only:

- **Bitcoin**, 11 crosses: golden crosses were followed by a positive month 3 times in 5 (+28%, −12%,
  +10%, +37%, −9%); death crosses by a negative month 4 times in 6.
- **Ether**, 11 crosses: death crosses were followed by an *up* month 4 times in 6 (+47% in August 2021).
- **Solana**, 11 crosses: death crosses were followed by an up month 5 times in 6 (+63%, +56%).
- **XRP**, 18 crosses: **every one of its 9 golden crosses was followed by a down month** (−1% to −31%),
  and 6 of its 9 death crosses by an up one (+87% in July 2021).

One coin, post hoc, eighteen events. Recorded because it is the exact opposite of the signal's reputation,
not because it is a finding.

## Verdicts

Five cells not supported, five inconclusive, none supported. The EMA version of the same test tells the
same story. The golden cross is a lagging description of a trend that has already happened; the bars after
it lean slightly against it; a month after it, you get whatever the market was going to give you anyway.


# Chapter 7 — "There must be some circumstance where it's predictable"

After six unconditional failures the natural objection is the one the user made: *the market cannot be
so unique; there must be times when things repeat.* Weather is predictable. Why not this?

So the question was asked conditionally: not "is direction predictable" but "in which *states*, if any,
does the probability of up sit far enough from 50% to pay the fee?" Forty-six states were pre-declared,
built around situations where someone is *forced* to act — liquidation cascades, funding extremes, open
interest surges, squeezes, crowding, basis, fear and greed, volatility regimes, Bollinger extremes,
divergences, streaks, sessions, the hours after a Fed decision — with the shipped indicator signals
included as controls expected at 50%. Three horizons (4h, 24h, 72h), 77 coins, 870,000 bars, Holm
across 138 cells, a frozen six-month holdout.

## What survived selection

Ten cells cleared the Holm correction, and all ten were the same phenomenon: **after aggressive buying,
the next bars lean down.**

| state | P(down) | horizon |
|---|---|---|
| a 4H bar closing ≥ 3 ATR up (a "squeeze") | **57.5% / 58.0%** | 24h / 72h |
| an open-interest surge with price up | 55.0% | 4h |
| four consecutive up bars | 54.1% | 4h |
| a blow-off bar (large range, close near the high) | 54.7% | 4h |
| aggressive taker buying | 51% | 4h |

Eight of the ten are under 55%. Everything else — fear and greed, funding, basis, crowding, regimes,
sessions, weekends, the post-FOMC window, and the shipped trend and stochastic signals — sat within three
points of 50%. One lead went the other way and failed Holm for the fourth time in the project's history:
after a liquidation cascade the next four hours are up 67–81% on 52 to 931 events, depending on how the
cascade is defined. Too few events, every time.

## The one that passed everything and lost money

The 3-ATR squeeze passed development and was the only direction cell in the book to open the holdout. On the six
unseen months it was down **68.8%** of the time (interval 62–79%, 173 events). By the pre-declared rule it
is PREDICTABLE. By any trading rule it is not:

| after a ≥ 3-ATR up bar, next 24 hours | |
|---|---|
| probability of down | 57.1% |
| **median** return | **−1.22%** |
| **mean** return | **+1.10%** |
| share of events that rise more than 10% | 13.8% |
| a naked short, per trade | −1.27% |
| a short with a 2-ATR stop, through the trade simulator | −0.10R [−0.26, +0.06], 3 of 8 half-years positive, 40% win rate |

Fourteen percent of squeezes keep running, and the ones that do are enormous. They dwarf the 57% that give
back a percent. Being right 57% of the time on a fat-tailed variable is not expectancy. The artifact
checks were clean (76 symbols, every year, normal volatility); the holdout's positive net was the first
half of 2026, a bear with half the usual runaway pumps.

The design had a hole, recorded rather than reworded: the economic bar (net of fees, positive) was to be
applied on the holdout only. On development both forms of the short lose. The standing rule since: a
direction claim carries its mean and its median, and the economic bar applies on development too.

## Analogs and a clean model

Two other arms took the user's framing literally. A nearest-neighbour search — the fifty most similar past
rows across all coins on 30 features, with a 14-day embargo — was right 52–53% of the time at its highest
agreement, four to five points above a shuffled control and never 55% in any period. A clean gradient-
boosted direction model, read by confidence decile, scored AUC 0.50–0.55 with a top decile between 42%
and 60% depending on the fold.

## What preceded big rallies

A related question: what conditions precede a 15% move in 72 hours? The answer was "the same conditions
that precede a 15% crash". Volatility, Bollinger width, volume, ADX and time since the last big move are
identical before rallies and before crashes. A model trained to detect rallies (AUC 0.66–0.73, and timely
— lagging its inputs 30 bars cost 0.15–0.20 of AUC) ranked crashes at 0.55–0.63 with the same score. The
one clear directional difference ran the other way: crashes follow *larger* run-ups and *larger* open-
interest build-ups than rallies. Through the trade simulator, buying the detector's top decile earned
+0.009R [−0.07, +0.09]. Size is predictable. Side is not. That sentence is Chapter 24.

## What the search establishes

The states where direction leans are the states after aggressive buying, the lean is small, and the one
case where it is large enough to pass a statistical bar is a case where the minority outcome is so much
bigger than the majority that the "predictable" trade loses. The weather analogy fails at exactly this
point: a 57% chance of rain is useful because rain is rain. A 57% chance of a one-percent dip, against a
14% chance of a thirty-percent pump, is not a forecast you can act on.


# Chapter 8 — Support and resistance versus a random price

Chapter 1 told the story of the retraction. This chapter is the full record of what was tested about
levels before and after it, because levels are the load-bearing concept of every book in the canon: Dow's
"lines", Schabacker's support points, Murphy's chapter 4, Nison's windows, the ICT order block. If levels
do nothing, most of the rest follows.

## Nine ways to rank a level, none of which works

Before the retraction the project had already shown that *which* level you pick does not matter. Six
strength metrics from the books, measured on 58,000 retests (the Fibonacci and volume metrics on their
own larger samples):

| the book's rule | measured | verdict |
|---|---|---|
| more tests make a level stronger (or weaker — the books disagree) | 3+-tested levels hold 88.7% vs fresh 89.1% | flat |
| a level that flipped from support to resistance is the strongest kind | flat or slightly backwards | flat |
| higher-timeframe levels are stronger (weekly > daily > 4H) | weekly highs +0.3pp over random on crypto | flat |
| Fibonacci ratios mark special levels | +0.1pp vs random ratios in the same swing | artifact |
| high volume at formation makes a level strong | ±1–2pp, non-monotone, inconsistent sign | flat |
| a high-volume price node is strong support | same | flat |

Then three more, each with a control matched on everything except the hypothesis:

**Daily closes.** The strongest level class in the original table, and the "one genuinely actionable
find", sat unimplemented for three months. Evaluating *every* 4H close as a level and splitting on whether
its bar was the last of the day matches visited-price, distance and time at once: daily closes 91.36%,
other 4H closes **91.62%**. An arbitrary 4H close beat the random control by more than the daily close did.
On stocks the day boundary showed +1.66pp in 10 of 10 periods — and it was the afternoon bar versus the
morning bar (+1.70pp by position in the session), an intraday effect with no analogue on a 24-hour tape.

**Monthly extremes.** Against the trailing-30-day high or low anchored on a *non*-month-end day — the same
object, differing only in whether the window ends on a calendar boundary — crypto monthly highs +1.68pp
[−0.03, +3.53], crypto monthly **lows −2.19pp [−3.67, −0.64]**, monthly closes −0.68. The monthly low holds
significantly *worse* than a matched non-calendar low. On a 24/7 tape a widely watched extreme is where
the stops are.

**Slope** (Chapter 9): a sloped line through a pivot holds worse than a flat one through the same pivot.

Nine ranking metrics, nine nulls or inversions. Level strength is unrankable.

## Then the level itself

The retraction (Chapter 1): against a random price the same distance away, swing levels hold −1.27pp on
crypto and −0.73pp on stocks; the chart's own lines range from −1.16 (value-area high) to +1.44 (point of
control), none above two points; price rejects at any horizontal line nine times in ten.

The CryptoCred battery added seven more level-quality claims from the modern retail canon, each against a
same-distance random price: the first retest holds best; a retest after a clean departure (six bars or more away) beats a "micro"
retest within three bars; older levels are stronger; a level born at a market-structure break is stronger;
levels whose prior touches were rejected violently; Fibonacci extensions; prior-day highs and lows together
with weekly opens. Zero of seven cleared the +2pp bar. The one lead: levels whose pre-break touches
were rejected *violently* hold +1.6pp [+0.7, +2.4] better, 12 of 14 half-years, Holm 0.001 — under the bar
and disclosed as corrected after a miscoded first run. And one inversion: **prior-day highs and lows and
the weekly open hold −0.5pp [−1.0, −0.1] worse than random**, positive in 1 of 14 half-years.

Facts that fell out of the same test, useful without being tradeable: a 1-hour close beyond a level is
undone by the 4-hour close 31% of the time and by the daily close 37%; 93% of breaks retest the level; a
break that lingers near the level fails 79% of the time against 53% for one that leaves.

## What trading at a level does

Chapter 9 has the full trade results, but the summary belongs here: resting a limit order at a level and
fading it loses 0.09–0.13R per trade net, 0.05–0.09R before the fee, in every half-year, at every scale; entering on the
break nets zero; entering on the retest after the break nets zero. The three ways the books say to trade
a level are, respectively, negative, zero and zero.

## What a level is

A price the market recently traded at. For most of this project the standing conclusion was that price
returns to such prices about seven points more often than to prices it has never traded at; the corrected
control of Chapter 1 retracted that number too — a visited price holds no better than an arbitrary price
the same distance away, and one the market passed through without turning holds worse. Which recently
traded price you choose has never mattered in any test here, and the visible ones (prior-day extremes, monthly lows, weekly opens, pivots) are where other
people's stops are, which is the one way a level is special and the wrong way.


# Chapter 9 — Trendlines and channels

The sloping line is the most-used piece of chart technique after the horizontal level, and until August
2026 this project had never measured it: zero hits in the research vault, the graveyard, the code or
the 110 features. It was tested three ways in three weeks — as a level, as a breakout entry, as a fade —
prompted by a hindsight-drawn Bitcoin falling channel and the sentence *"riding these channels could have
made thousands."*

## As a level: worse than a flat line

Does price respect a projected trendline? The decisive control is a horizontal line at the same anchor
pivot — the incumbent the app already drew.

| crypto and stocks, 2020–26 | crypto | stocks |
|---|---|---|
| sloped line vs horizontal through the same pivot | **−1.12pp** [−1.36, −0.86] | **−1.75pp** [−2.17, −1.33] |
| half-year periods in which the sloped line won | **0 of 10** | 1 of 10 |
| sloped line vs a *random* slope through the same pivot | −0.21pp [−0.48, +0.07] | +0.03pp [−0.40, +0.45] |
| sloped line vs a random line (how the books measure it; a control later retracted, Chapter 1) | **+4.09pp** | **+4.23pp** |

![Figure 4. The trendline trap: a sloped line beats a random line by four points and loses to a flat line through its own pivot, and its fitted slope does no better than a random one.](figures/f09_channel_trap.png)

The last row is the trap in its purest form: measured against nothing, the trendline is a large,
consistent effect, which is presumably why the technique is universally believed. Against the right
control it loses, in 19 of 20 periods on two markets. The fitted slope carries no information at all —
it is indistinguishable from a slope drawn at random through the same two points — and a projected line
is also 21–24% less often *reached* than the horizontal from the same anchor, so it is less actionable as
well as less reliable. Regression channels lose to horizontal too. The anchor pivot does all the work;
the slope subtracts.

## As a breakout: zero

Twenty-four coins, about 9,400 channel breaks per side, entered at the 4H close with a 2-ATR stop and a
3R target over 72 hours, net of a 0.171% round trip.

| | long | short |
|---|---|---|
| channel breakout, net R | −0.026 [−0.095, +0.047], 7 of 13 periods | +0.055 [−0.026, +0.134], 6 of 13 |
| minus a horizontal break at the same pivot | **−0.039** | −0.012 |
| minus a momentum-matched bar (an equally strong bar, no line) | −0.022 | +0.018 |
| the chart's case — a falling line broken upward | **−0.042**, the worst subset, 83% of all breaks | |

Long breaks grossed +0.010R and the fee is three times that. The channel is below the horizontal and below
a random slope in all 12 contrasts across the six side × geometry cells. Eighty-three percent of all breaks are the chart's
kind — a falling line broken upward — because a falling line is crossed by price going *sideways*. Time
breaks it, not strength.

This test also contained the project's own control error, worth recording because it is so easy to make:
the pre-declared matched control excluded bars within four bars on *either side* of an event. Excluding
bars *before* an event selects on the future (their forward window contains the breakout), which stripped
the control of its best outcomes and made the channel read +0.14 to +0.20R, "PASS". The tell was the
control's own mean: −0.20R against a take-everything mean of −0.04R. A control whose mean sits far from
the unconditional is a defect until shown otherwise.

## As a fade: it loses before fees

The user's instinct looking at the same chart — *"doesn't it make sense to long at the bottoms and short
at the tops?"* — is the other half. Resting limit at the rail once the second touch has defined it, first
fill per line, 2-ATR stop, 6-ATR target, 72 hours, 24 coins.

| | 10-pivot lines | 3-pivot lines |
|---|---|---|
| pooled rail fade, net R per filled trade | **−0.126** [−0.163, −0.090] | −0.086 [−0.110, −0.064] |
| half-years positive | **0 of 13** | 0 of 13 |
| gross, before fees | −0.088 | −0.049 |
| rail minus a depth-matched random limit (same distance, same momentum state) | **−0.082** [−0.125, −0.041] | −0.053 |
| long the bottom rail of a falling channel (the marked bottoms) | **−0.177**, the worst cell | −0.147 |

Not "no edge" — a negative one. A limit *on* a rail loses 0.05–0.08R more than a limit the same distance
away in the same momentum state, and the loss is monotone in how visible the level is: random slope
−0.053, matched price −0.044, horizontal pivot −0.104, fitted rail −0.126. Price returning to a level
everyone can see tends to go through it.

## The bracket

Taken together: the break nets about zero, the bounce loses, and the line itself holds worse than a flat
line through the same point. The app builds horizontal swing levels and has no channel concept, so
nothing changed; the value was preventive — a channel overlay is an obvious feature request, and this is
the measurement saying it would make the chart worse. The only version not tested is a stop-entry at the
rail in the break direction, which is not the mirror of the fade (the geometry is asymmetric and both
sides pay fees).


# Chapter 10 — Pivots, prior-day extremes, VWAP and the point of control

After swings, trendlines and Fibonacci, the canon has a second tier of levels that are computed rather
than drawn: the floor trader's pivot points, the prior day's high and low, the weekly open, round
numbers, the session VWAP, and the volume profile's point of control and value area. These are the
levels of the day-trading books and the ICT school. They share one property that makes them easy to test:
they are defined without judgment, so the control — a price the same distance away on an arbitrary bar —
is exact.

## The ones that measure *below* random

| level class | hold or touch rate vs a same-distance random price | periods |
|---|---|---|
| prior-day high and low, weekly open | **−0.5pp** [−1.0, −0.1] | 1 of 14 half-years positive |
| monthly low (vs a matched non-calendar 30-day low) | **−2.2pp** [−3.7, −0.6] | 3 of 9 |
| floor pivot R1 (touched within 24h, 198,000 bar-level pairs) | **−3.1pp** [−4.4, −1.8] | |
| floor pivot S1 | **−2.9pp** [−4.3, −1.5] | |
| central pivot range, bottom (BC) | −2.0pp [−3.1, −0.9] | |
| pivot point (PP), top of the CPR (TC) | −1.0 / −0.4pp | |
| swing highs and lows (Chapter 8) | −0.8pp | 2 of 14 |
| fitted trendline vs horizontal (Chapter 9) | −1.1pp | 0 of 10 |

Five level classes now measure *worse* than a random price at the same distance, with intervals clear of
zero. They have one thing in common: they are the most visible levels on a retail chart. The pivot test
above was run with 198,000 to 228,000 bar-level pairs per level, so the width of those intervals is not
the limitation. Price is pulled *away* from these levels slightly more often than it is pulled to them,
which is what you would expect if the orders resting there are stops rather than bids.

## The ones that measure slightly above

| level class | vs same-distance random | periods |
|---|---|---|
| volume point of control | **+1.44pp** [+0.89, +1.96] | 14 of 14 |
| session VWAP | **+1.10pp** [+0.63, +1.55] | 12 of 14 |
| value-area low | +0.15pp | 9 of 14 |
| a retest after a clean departure vs a "micro" retest | nothing | |
| levels whose prior touches were rejected violently | +1.6pp [+0.7, +2.4] | 12 of 14 |

The point of control and VWAP are real and consistent at a point and a half. The pre-declared bar for a
level class to be worth drawing was two points, chosen in advance because the whole measured level effect
over a random line was about four points and the daily close had claimed less than two over the swing level
already drawn; a class that cannot clear two points against a matched visited-price control is adding no
mechanism. Neither clears it. They are the only two members of the whole level family
that are on the right side of zero with any consistency, and the explanation is not mysterious: both are
summaries of where the day's volume traded — VWAP its average, the POC its mode — so they sit in the
middle of the day's range by construction,
and the middle of a range is where price spends its time.

## What a trade at these levels does

The direct trade tests are in Chapter 9 (rails) and Chapter 11 (the fair-value gap limit). The pattern
holds across them: a resting limit at a visible level loses to a resting limit at an arbitrary price the
same distance away in the same momentum state, by 0.05–0.08R. The single exception found in the whole
project is in the next chapter.

## The chapter's argument in one sentence

Among the computed levels, the ones everybody watches are touched *less* than a random price, the ones
that are volume-weighted averages are touched a point more, and no class in either group reaches the
two points that would make a limit order at it break even.


# Chapter 11 — "Gaps get filled"

Three generations have said it. Schabacker named the gap types in 1930; Nison wrote that
"windows become support and resistance"; the ICT school's fair-value gap is the same claim with a
three-candle definition; and crypto traders repeat that "95% of CME gaps fill", a figure for which this
book could find no published source. Both crypto forms were tested with the same question: does
price return to the gap more often than it returns to a level of the same size that nobody is watching?

## The CME weekend gap

Bitcoin futures on the CME stop trading on Friday afternoon and reopen Sunday evening (Chicago time).
Spot trades through the weekend, so the futures chart reopens on Sunday evening with a gap. The test used spot
prices at the CME close and reopen hours as the proxy (the futures gap is this plus a change in basis,
a few basis points), on BTC and ETH, 2020 through 2025, 213 and 245 weekends with a gap of at least
half a percent. The control: weekday moves over the same 49 hours (Monday 16:00 to Wednesday 17:00
Chicago, and so on), graded identically, matched to the weekend gaps by size.

| BTC, |gap| ≥ 0.5% | weekend gap revisited | same-size weekday move revisited | difference |
|---|---|---|---|---|
| within 24h | 48.8% | 26.6% | **+9.5pp** [+2.9, +15.9] |
| within 72h | 66.2% | 42.6% | **+10.3pp** [+4.3, +16.2] |
| **within 7 days** | 74.6% | 61.8% | **+1.7pp** [−4.1, +7.5] |
| within 30 days | 86.4% | 77.7% | +1.7pp |
| median time to the revisit | 17 hours | 39 hours | |

ETH is the same shape (+10.4 and +10.5 points at 24 and 72 hours, +7.1 at a week, +3.1 at a month). The
raw "95%" is not reached at 30 days on either coin; 86% is.

![Figure 5. Share of gaps revisited within each horizon: the CME weekend gap against a weekday move of the same size (BTC and ETH, gaps of at least 0.5%). The folklore's 95% is not reached in a month.](figures/f11_gap_fill.png)

So the folklore has a true half and a useless half. True: the first days of the week revisit the Friday
close about ten points more often than a weekday move of the same size — a thin weekend move has a
reverting component in its *path*. Useless: by a week the difference is two points on BTC and seven on
ETH, under the ten-point bar either would need; the close-to-close return over 72 hours is no different
from a weekday's (the mean actually runs *with* the gap, the median against it — the fat-tail split
again); and fading the gap at the reopen, with the fill as the target and a stop one gap-width beyond,
**loses −0.34R on BTC and −0.19R on ETH, with a median outcome of −1R**, because the stop is hit before
the fill in most of the cases that eventually do fill. The gap fills, and you are stopped out before it
does.

## The fair-value gap

A bullish fair-value gap is three 4-hour candles where the third's low is above the first's high — a
"displacement" bar in the middle has left an untraded zone. The ICT claim is that price returns to the
zone (to its midpoint, the "consequent encroachment") and that the zone acts as support. 39,551 such gaps
of at least a tenth of an ATR on 24 coins, 20,116 bullish and 19,435 bearish, 313 weeks. The control: a
level at the same relative distance from the close, on a bar with the same one- and six-bar displacement
and no gap in it.

| | bullish FVG midpoint touched | matched level touched | difference |
|---|---|---|---|
| within 24h | 63.7% | 63.2% | +0.4pp [−1.5, +2.3] |
| **within 72h** | 78.1% | 78.2% | **−0.0pp** [−1.8, +1.7] |
| within 7 days | 85.8% | 85.9% | 0.0 |
| within 30 days | 93.1% | 92.9% | +0.1 |

Bearish gaps: 75.3% vs 74.3% at 72 hours, +1.0pp [−1.0, +3.0]. "FVGs get filled" is numerically true —
three in four are revisited within three days, nine in ten within a month — and it is exactly as true of
a price the same distance from a bar with the same displacement that has no gap in it. The fair-value gap
is not a level. Bullish: not supported; bearish: inconclusive at a one-point excess.

## The one trade in the level family that did not lose to its control

The ICT entry is a resting limit at the gap's midpoint. Tested through the simulator — wait up to 72
hours for the fill, hold 72 hours, 2-ATR stop, 6-ATR target, net of fees, scored per *opportunity* so an
unfilled order counts as zero — against the same limit at the same depth on a matched bar:

| limit at the FVG midpoint | n | filled | net R per opportunity | half-years positive | vs matched random limit |
|---|---|---|---|---|---|
| **bullish, long** | 20,072 | 76% | **+0.038R** [−0.018, +0.094] | **8 of 12** | **+0.036R** [+0.006, +0.067] |
| bearish, short | 19,374 | 74% | −0.010R | 3 of 12 | +0.010R [−0.020, +0.041] |

Every other visible-level limit in this book either lost to its control (the channel rails, by 0.05–0.08R)
or matched it within noise (the flip retest, the pattern throwback). This one beats it, on
the long side, with an interval clear of zero, in eight of twelve half-years. Its absolute return still
includes zero and its bearish mirror is flat, so it is a lead under the bar, not a result. The reading
that makes sense of it is not about gaps: the midpoint of a bullish FVG is the middle of a strong up bar's
range, so a limit there is a mechanical pullback-into-an-impulse entry — the pattern Adam Grimes calls
the quintessential trend trade — and Chapter 15 tests it under that name.

## What the chapter settles

Weekend gaps are revisited sooner, not more, and not profitably. Fair-value gaps are revisited as often
as any price the same distance away. Nison's windows, twenty-five years later, are the same claim, and
it would have had the same answer.


# Chapter 12 — Liquidation levels

Crypto added one genuinely new object to the canon: the liquidation heatmap. Perpetual futures are
traded on leverage, leveraged positions are force-closed at known distances from their entry, and
services sell maps of where those forced closes would cluster. The claims are that price is *drawn* to
the clusters (they are magnets), that the maps predict where cascades will happen, and that a cascade,
once started, continues. This project had a feed of the actual forced liquidations on ten coins, so a map built the
same way could be graded against what really happened.

## Magnets: inconclusive, and nothing to trade

Does price reach a liquidation cluster more often than a comparable price it is not attracted to? 1,070
cluster events against 25,974 candidate price buckets.

| price reaches the cluster, vs a visited price… | gap | symbol-weeks positive |
|---|---|---|
| …unmatched | **+12.1pp** [+5.1, +18.7] | 33 of 40 — the illusion |
| …matched on distance and on how long price had dwelt there | **−0.16pp** [−3.7, +2.8] | 22 of 40 — the answer |
| shuffled labels, matched | −3.5pp | |

Clusters form where price lingers, and price returns to where it lingers. "Hot" clusters sat a median 2.25%
from price against 3.75% for "cold" ones and had been dwelt at for 4.4 hours against 1.4. Match those two
things and the magnet is gone. Projected clusters — the version with a mechanism, positions that would
liquidate ahead of price — were also tested: 71% of the hottest buckets sat at prices that had not traded in the prior week, and matched
they read +3.7pp [−5.4, +11.1]. A lead at best, on a 27-day feed.

## The forward heatmap: scores as well on the wrong coin

Chapter 1 told this one: a Coinglass-style forward map built from open-interest changes scored 2.23 times
more liquidation dollars per hour in its hot zones than its cold zones — and 2.05 times when pasted onto a
different coin. The model knows positions liquidate at one-over-leverage from recent price. It knows
nothing about this coin. A one-line rule, the prior seven days' high and low, scored 2.75 times and beat it.

![Figure 6. Skill of a forward liquidation heatmap: the coin's own map, another coin's map pasted onto it, and a one-line rule. Liquidation dollars per hour in the predicted buckets relative to the rest.](figures/f12_heatmap_skill.png)

## Cascades predict big moves: no — they *are* the move

Do liquidation clusters predict a big move either way, regardless of direction? On 25 coins over six
months, predicting a top-decile raw move (≥ 6.8% in 24 hours) on a frozen holdout: volatility alone, AUC
0.824; volatility plus liquidation fuel, 0.812 — *worse*; liquidation alone, 0.558. Controlling for
volatility, more fuel near price meant *fewer* big moves in both regimes. Liquidations are the effect
(the cascade *is* the move), not a leading indicator, and whatever positioning information exists is
already in open interest, funding and volatility.

Does a cascade continue? An extreme one-sided hour (99th percentile, at least 70% one side) was followed
by 0.90× baseline volatility after a long flush and 1.29× after a short squeeze — opposite directions,
neither reaching the bar (+25% or −20%). The post-cascade *direction* lead — up 67–81% in the next four hours —
appeared in the state search on up to 931 events, and with the same sign in three other looks on 9 to 27
events, and never had enough of them to survive a
correction. It is on the lead list.

## The one real thing: where the stops are

The same feed produced the project's single clearest structural result about levels. Forced liquidations
are not spread evenly around price. They concentrate **30 to 40 times** more densely just beyond the
previous seven days' high and low than elsewhere, replicated across 32 coins over the three months the feed has run (30–40× on the majors; a median of about
30× across the universe, with a range of 13–66×). Leveraged
traders put their stops where the books say to — beyond the recent extreme — and the forced closes pile
up there.

Pair that with Chapters 8 and 10: prior-day extremes, monthly lows, pivots and the visible levels are
touched *less* often than a random price. These are two views of the same fact. The crowd's stops cluster
beyond the obvious levels; price reaching those levels converts stops into market orders, which is why
the "level" does not hold and why the liquidations are there. The second result also shipped as a
warning in the trading prompt: on the short side, the crowded-short flag was followed the next day by an
18-point drop in the long share of liquidations, across 25 distinct episodes — enough to keep.

## What to do with a heatmap

Nothing predictive. The *observed* map — where liquidations actually occurred — is data and stays
useful as a picture of where leverage sits. The forward map draws confident bands that carry no
information about the coin under them, and the magnet claim dissolves under a two-variable match. The
heatmap's honest use is the one the stop-clustering result implies: do not put your stop where
everyone else's is.


# Chapter 13 — Candlesticks

Steve Nison's 1991 book introduced Japanese candlestick patterns to Western traders (second edition 2001). It describes some two dozen one-to-five-bar shapes —
hammers, engulfing patterns, stars, dojis, harami, three white soldiers — each a reversal or continuation
signal, each to be read in context. Nison's own rule is that a candle needs *confirmation*: a prior
trend to reverse, or a Western indicator to agree. This chapter tests the set he describes, raw and
with his context rule, on 4-hour and daily bars for 24 coins over six years.

## The battery

Twenty-two patterns, defined mechanically the way charting libraries define them (body sizes relative to
a ten-bar average, shadows relative to the body, dojis at a tenth of the range), each with its canonical
side. Two arms per pattern: every occurrence, and only those after a prior leg of at least two ATR
against a reversal pattern or with a continuation one. Two outcomes: the direction of price 72 hours
(4H) or three days (daily) later against the base rate for that coin and half-year, and a trade at the
pattern's close — 2-ATR stop, 6-ATR target, 72 hours, net of fees — against the momentum-matched control:
all other bars of that coin in that half-year with the same one- and six-bar displacement (the event bar
itself excluded). 111,314 pattern events. Holm across the cells and a Reality Check across the battery.

A third of Nison's patterns are built on gaps between candles — tasuki, gapping plays, side-by-side white
lines, upside-gap two crows — and gaps do not occur on a 24-hour market whose candles open where the
previous one closed. Those objects cannot exist here and were not tested. (His "windows become support"
is Chapter 11's fair-value gap, and had its answer there.)

## The result

| | |
|---|---|
| events | 111,314 (95,919 on 4H, 15,395 daily) |
| cells judged (≥ 50 events in ≥ 30 weeks) | 91 |
| **event-weighted probability the pattern was right at 72h / 3 days** | **50.06%** |
| cells within three points of their base rate | 63 of 91 |
| cells with at least 1,000 events: range of hit rates | 47.1% – 53.5% |
| cells with at least 1,000 events: excess return vs matched control | −0.09R to +0.07R |
| smallest Holm-adjusted p-value | 0.27 |
| Reality Check across the battery | p = 0.068 |
| raw arm vs Nison's in-context arm, mean hit rate | 50.3% vs 50.1% |
| verdicts | 90 inconclusive, 1 not supported, **0 supported** |

![Figure 7. Probability of the pattern's direction across the judged candlestick cells: a distribution centred on a coin flip, none past the 55% bar.](figures/f13_candles_hist.png)

The common patterns are at chance on tens of thousands of events each, on both timeframes, raw and in
context, by direction and through a stop:

| pattern (4H, raw) | n | right at 72h | vs base | excess R |
|---|---|---|---|---|
| bullish engulfing | 11,794 | 50.8% | +1.7pp | +0.02R |
| bearish engulfing | 12,609 | 50.9% | +1.0pp | −0.03R |
| hammer | 4,798 | 50.0% | +0.5pp | −0.04R |
| shooting star | 3,252 | 50.9% | +1.0pp | −0.01R |
| tweezers bottom / top | 10,544 / 11,510 | 48.7% / 51.6% | −0.4 / +1.8pp | +0.01 / 0.00R |
| doji after a down leg / up leg | 4,891 / 4,708 | 48.5% / 51.1% | −0.5 / +1.2pp | −0.01 / 0.00R |
| harami, bullish / bearish | 1,857 / 1,856 | 52.5% / 51.8% | +3.6 / +2.3pp | +0.05 / −0.02R |

Nison's context rule is central to his method. In this crypto sample, a mechanical version of it — a
prior leg of two ATR in the required direction — did not improve the hit rate: patterns with that context
were right 50.1% of the time, patterns anywhere 50.3%. A discretionary reader applying context by eye was
not tested and could do differently.

## The two cells that stand out, and what the battery says about them

| cell | n | right | vs base | excess R |
|---|---|---|---|---|
| three white soldiers, 4H | 170 | 60.6% [51.9, 68.6] | +9.3pp | **+0.44R** [+0.17, +0.70] |
| three black crows, 4H | 186 | 45.7% | −6.2pp | +0.09R |
| long-legged doji after a down leg, daily | 133 | 63.9% [52.9, 73.9] | +14.0pp | **+0.44R** [+0.15, +0.72] |

Two rare three-bar objects with excess returns whose intervals clear zero. Each has a Holm-adjusted
p-value of 1.0 on direction, and together they produce the battery's Reality Check of 0.068: the best of
91 cells is at the edge of what 91 cells of these sizes produce by chance. They are leads, not results,
and the soldiers-versus-crows pair has a shape worth remembering for Chapter 15: three strong up bars
*continue* and three strong down bars *reverse* in direction — though not in R, and the five-bar streaks of
Chapter 15 continue in both directions: the longer the streak, the more it continues.

## The leak this battery caught

The first run of this battery grouped the hourly data into days from 01:00 to 01:00 UTC rather than
midnight to midnight, and mapped each daily pattern to the 4-hour bar that closes at midnight. One hour
of the pattern's own confirmation therefore fell *after* the simulated entry. Every daily cell — bullish
belt-hold +1.55R, bearish belt-hold +1.38R, every other daily pattern between +0.5 and +1.6R — read
between half and one and a half units of risk in excess of its control. Both sides. The fix took a
line; the corrected daily side means are −0.02R and +0.02R. It is in this book as the clearest example of
Chapter 2's fingerprint rule: a signal that pays the bullish and the bearish version of a symmetric test
equally is telling you about your pipeline, not about the market.

## Reading candlesticks after this

A candlestick is a picture of one bar's open, high, low and close. On a market where the next bar's
direction is a coin flip, the shape of the last one carries no information about it, and the shape of the
last three carries a few points in rare configurations that a battery-wide correction does not confirm.
The patterns are real as descriptions — the shapes exist, in the frequencies the books say — and that is
all they are.


# Chapter 14 — Chart patterns as objects

Head and shoulders, double tops, triangles, rectangles, broadening formations. Schabacker named them in
1930, Edwards and Magee codified them in 1948, and Thomas Bulkowski's *Encyclopedia of Chart Patterns* —
76 of them in the third edition, each with failure rates, average moves and "busted pattern" statistics on
twenty-eight years of US stocks (1991–2019) — is the most statistical book in the canon. What its statistics do not include is a control group: a comparison with how a same-size breakout
from no pattern behaves. That comparison is what this chapter adds.

Testing patterns requires detecting them objectively. The method here is Lo, Mamaysky and Wang's (2000):
smooth the closes with a kernel regression over a rolling 35-bar window, find the local extrema of the
smoothed curve, and classify every run of five consecutive extrema by their published definitions — a
head-and-shoulders is three maxima with the middle highest and the outer two within 1.5% of each other,
separated by two minima within 1.5%; a rectangle is tops within 0.75%, bottoms within 0.75%; and so on.
Ten patterns, 24 coins, 4-hour and daily bars, plus three trades per pattern: the breakout at completion,
the throwback retest (a resting limit at the pattern's level, Bulkowski's preferred entry), and the busted
pattern (if the breakout closes back through the level within five bars, trade the other way — one
of his three methods).

## The breakout trade

| 4H, breakout at completion | n | right at 72h | vs base | net R | vs matched bar |
|---|---|---|---|---|---|
| head-and-shoulders, short | 1,149 | 52.6% | +2.7pp | +0.13 | +0.15 [−0.02, +0.32] |
| inverse head-and-shoulders, long | 1,109 | 50.1% | 0.0 | +0.03 | +0.06 |
| double top, short / double bottom, long | 938 / 929 | 51.7% / 45.9% | +2.1 / −3.3 | −0.11 / −0.11 | −0.08 / −0.06 |
| broadening top, short / bottom, long | 719 / 793 | 54.5% / 47.4% | +4.8 / −1.4 | +0.05 / −0.07 | +0.07 / −0.03 |
| triangle top, break down / up | 705 / 183 | 50.9% / 47.0% | 0.0 / −2.5 | +0.16 / −0.04 | +0.11 / −0.05 |
| triangle bottom, break up / down | 647 / 244 | 46.7% / 47.5% | −3.4 / −3.8 | +0.01 / +0.11 | 0.00 / +0.05 |
| **rectangle top, break down** | 150 | 60.0% [49.7, 69.8] | +10.8 | +0.46 | **+0.47 [+0.14, +0.80]** |
| **rectangle bottom, break down** | 99 | 61.6% [47.2, 73.8] | +12.5 | +0.47 | **+0.53 [+0.02, +1.06]** |
| rectangle top / bottom, break up | 88 / 152 | 46.6% / 55.9% | −5.0 / +4.8 | −0.03 / +0.19 | 0.00 / +0.19 |
| daily broadening bottom, long | 136 | 38.2% | −10.2 | −0.38 | **−0.33 [−0.51, −0.13]** → not supported |

Head-and-shoulders, the most famous pattern in the canon, leans +0.15R on 1,149 events with the interval
across zero and a 52.6% hit rate. Double tops and bottoms lose a little. Daily broadening bottoms lose
decisively. The only cells clear of zero are the downside breaks of tight 4-hour rectangles, on 150 and 99
events, at a 60–62% hit rate whose intervals reach down to 47–50%.

## The retest and the bust

Bulkowski's preferred entry is to wait for the throwback and buy the retest of the breakout level. 4,045
such opportunities with a resting limit at the level, wait 40 hours, hold 72, scored per opportunity:
**+0.04R [−0.02, +0.11]**, 78% filled; the head-and-shoulders neckline retest +0.09R, the inverse +0.02,
nothing clear of zero.

His favourite trade is the busted pattern — the breakout that fails and reverses. Seventeen cells: sixteen
inconclusive, one not supported (daily broadening top bust, −0.34R). The 4-hour double-bottom bust leaned
+0.16R [−0.00, +0.33]; the triangle-top bust the other way, −0.16R.

## What the battery-wide test said, and what it means

No cell met the pre-declared bar: a 55% hit rate with the interval clear, and a positive excess R with
its interval clear. Thirty-seven cells inconclusive, one not supported, zero supported. The smallest
Holm-adjusted p-value on direction was 0.061, for the *reversal* of three-bar down streaks (Chapter 15).

And yet the Reality Check across the 38 breakout cells rejected "all noise" at **p = 0.014**. Both facts are
true. The universe-wide test says the battery contains real positive excess somewhere; the cell rule says
nothing in it is established at its own bar. The cells that carry the maximum — five-bar streaks and
downside rectangle breaks — have 80 to 150 events in 34 to 82 weeks, and the resolution is not to split
the difference. A cell that carries a battery maximum is, by construction, a selected cell; the holdout
exists for cells that passed on their own, and these did not. They go to the lead list in Chapter 28 for
a forward look on new data, where they may well evaporate. That rule was written into the methodology on
the day this battery ran.

![Figure 8. Chart patterns as objects: net R per trade minus the momentum-matched control, with 95% intervals. Four of 38 intervals clear zero, which is what 38 cells produce by chance; none clears the correction.](figures/f14_patterns_forest.png)

## Bulkowski's method, reconsidered

Bulkowski computed, for each of 76 patterns, the average rise after an upward breakout, on US stocks. On
this book's crypto sample, with mechanically detected patterns, that statistic behaves like the average
rise after a strong bar. Whether the same holds on his equity data is a question for that data; this book
does not test it. The matched-bar control — an
equally displaced bar from the same coin in the same half-year, the take-all mean of its momentum cell — removes the
pattern's apparent edge in every case but four: the five-bar up streak, the downside rectangle break, and
two daily cells on a few dozen events each (a broadening top shorted, +0.32R [+0.01, +0.58]; a triangle
top broken down, +0.34R [+0.02, +0.66]). Four intervals clearing zero is what 38 cells produce by chance,
and none clears Holm. The patterns are real as shapes. Their breakouts behave like breakouts.


# Chapter 15 — Streaks, pullbacks, flags and the Anti

Three modern pattern claims, tested alongside the classics in the same battery. They matter because each
has a champion who, unusually for the field, tested his own work: Adam Grimes against a random-entry
baseline, Thomas Bulkowski with decades of pattern statistics, Linda Raschke with a long professional
trading record.

## Grimes' pullback template

*The Art and Science of Technical Analysis* (2012) calls the pullback "the quintessential trend trading
pattern": an impulse to a new high, a pullback that touches the 20-period average with weaker momentum
than the impulse had, an entry when price resumes. Grimes reports small positive excess returns for it on
US stocks at 5–20 days, baseline-corrected. Mechanically: impulse of at least 3 ATR to a 20-bar high
within 10 bars; pullback within 1 ATR of the EMA20 with three-bar momentum under a third of the impulse's;
entry on the first close above the pullback bar's high; mirror for shorts.

| | n | right at 72h | vs base | excess R vs matched bar |
|---|---|---|---|---|
| 4H, long | 1,695 | 48.0% | −2.3pp | −0.01 [−0.12, +0.09] |
| 4H, short | 1,464 | 46.3% | −5.1pp | −0.07 [−0.21, +0.09] |
| daily, long / short | 321 / 195 | 52.3% / 48.2% | +0.6 / −4.5pp | −0.10 / −0.06 |

Zero, or slightly below. His small positive on equities does not transfer to crypto, and the matched-bar
control — the take-all mean of the same momentum cell — does as well. The one
pullback-shaped object in this book that did beat its control is Chapter 11's limit at a bullish FVG
midpoint (+0.036R over a matched limit), which is a pullback entry at a *resting price inside the impulse
bar* rather than a breakout from the pullback. The difference between the two — buying the dip at a limit
versus buying the resumption at market — is the only version of "buy the pullback" that showed anything.

## The Anti

Raschke's pattern: a 3/10 oscillator (the difference between a 3- and a 10-period EMA) with a 16-period
signal line; when the signal is rising and the oscillator dips below it and crosses back up, go long. 7,283
long and 7,187 short events on 4H: 49.6% and 50.4% right, +0.02R and +0.03R over the matched bar. Daily,
+0.03 and +0.14R [−0.03, +0.31]. At zero, where the pre-declaration put it.

## Bulkowski's flag

The high-and-tight flag is among the patterns Bulkowski rates most highly: a rise of 90% or more in under two months,
then a short consolidation, then a breakout above it. On 4H crypto (threshold 25% over 40 bars, a 3–15
bar consolidation with range under a quarter of the pole): 105 events, 51.4% right, **−0.14R** [−0.39,
+0.12] against the matched bar. On daily bars with the 90% threshold there were eight. Negative on this market, where the
encyclopedia's stock statistics rank it near the top; a ranking without a control group need not carry
over to a different market.

## Streaks

Three white soldiers and three black crows, from Nison, generalized: three, four or five consecutive
bars of the same colour with bodies at least the ten-bar average, traded *with* the streak.

| 4H | n | right at 72h | vs base | excess R |
|---|---|---|---|---|
| 3 up | 1,841 | 52.5% | +2.4pp | +0.06 |
| **3 down** | 1,826 | **43.2%** | **−8.0pp** (Holm 0.06) | −0.05 |
| 4 up / down | 370 / 392 | 55.1% / 47.4% | +4.6 / −4.1 | +0.10 / −0.05 |
| **5 up** | 80 | 61.3% [48.7, 73.1] | +10.2 | **+0.74R** [+0.16, +1.27] |
| 5 down | 83 | 42.2% | −9.4 | +0.30 |

There is a shape here. Up-streaks continue and the continuation grows with length. Down-streaks *reverse*
in direction — three strong down bars are followed by an up move 57% of the time, close to the Holm bar for this
battery, though the state search of Chapter 7 had ten reversal rows past it — and yet the five-bar down-streak trade still
earns +0.30R, because when it does continue, it continues far. Both five-bar cells are on the lead list
on 80 and 83 events. Note also that this sits beside, and in apparent tension with, two earlier
findings: four consecutive up bars lean *down* 54% over the next four hours (Chapter 7), and the project's
"chase into an extended trend" guard, which is a finding about distance from the 200-day average. Different
horizons and different definitions; the tension is a thing to resolve on new data, not a result in either
direction.

## What this chapter adds to the pattern verdict

The modern, tested, baseline-corrected practitioners fare no better than the classics on this market:
Grimes' template at zero, Raschke's Anti at zero, Bulkowski's highly rated flag negative. The two things with
life in them — a resting bid inside a strong bar, and the continuation of a long streak of strong bars —
are both momentum-of-the-bar phenomena with no chart shape required, and both are too rare to be
established on six years.


# Chapter 16 — Oscillators and the rest

Wilder's RSI (1978), Lane's stochastics, Appel's MACD, Lambert's CCI, Williams' %R, the money-flow index,
on-balance volume, the directional movement system, the parabolic SAR, Ichimoku, Bollinger Bands. Murphy's
and Kaufman's indicator chapters catalogue them; every charting package ships them. They are all
transforms of the same price and volume windows, and this chapter is the record of the batteries that
tested them as *entries* — a crossover, a threshold, a flip — against the momentum-matched control.

## The shipped signals

The trading system this book comes from used two direction signals in production: multi-timeframe trend
alignment ("bias") and the daily stochastic crossover, in union. They were chosen from a twelve-signal
sweep on *total return captured*, which the union won by firing more often — not by being more accurate.
Per-bar directional accuracy was at chance for every one of them once measured cleanly (Chapter 4). In the 46-state search both
shipped signals were included as controls and landed where expected: within three points of 50%. The
system kept them as a way of choosing *when to look*, not as a forecast.

## The RSI family

The CryptoCred battery took the RSI rules as a practitioner states them, on 24 coins, against an equally
strong bar with a 3R target:

| rule | result |
|---|---|
| RSI crossing back from 30 / 70 (the textbook reversal) | at chance; the 70-short NOT SUPPORTED |
| RSI 50 held for three bars (trend confirmation), long | **+0.057R**, positive in 13 of 13 half-years, p 0.070 — the one lead |
| RSI failure swings | at chance |
| trendlines drawn on the RSI itself | at chance |
| RSI divergence (from the earlier primitive sweep, not this battery) | rejected as a direction primitive (−0.006R on stocks); the system removed divergence from its kill conditions |

The battery's Holm minimum was 1.000; RSI-50-held and the Ichimoku TK cross (+0.108R, p 0.055) were the
only two of 24 entry signals to lean at all.

## The leftovers battery

Everything else in Murphy's and Kaufman's indicator chapters that had not been run, in one battery:
243,373 events on 4H bars.

| entry | n | right at 72h | excess R vs matched bar |
|---|---|---|---|
| +DI/−DI cross with ADX > 20, long / short | 4,591 / 4,502 | 49.5% / 48.3% | +0.01 / −0.05 |
| Parabolic SAR flip, up / down | 11,331 / 11,326 | 49.9% / 49.8% | +0.03 / −0.01 |
| SuperTrend (10, 3) flip, up / down | 2,985 / 2,986 | 48.4% / 50.8% | +0.01 / +0.07 |
| Donchian 20 break, up / down | 14,044 / 10,863 | 50.9% / 47.7% | 0.00 / +0.01 |
| Donchian 55 break, up / down | 7,906 / 5,362 | 51.8% / 46.5% | −0.01 / −0.03 |
| CCI crossing +100 / −100 (momentum) | 12,701 / 12,544 | 48.8% / 49.8% | +0.02 / +0.05 |
| CCI back inside ±100 (fade) | 12,549 / 12,704 | 50.6% / 51.1% | +0.01 / −0.02 |
| Williams %R back through −80 / −20 | 17,717 / 18,918 | 50.3% / 50.7% | −0.01 / −0.03 |
| MFI back through 20 / 80 | 3,339 / 3,391 | 51.9% / 49.4% | 0.00 / **−0.08** (not supported) |
| OBV crossing its 20-bar average, up / down | 18,920 / 18,918 | 48.9% / 51.0% | +0.01 / +0.02 |
| inside-bar breakout, up / down | 13,395 / 12,219 | 48.7% / 48.9% | −0.01 / −0.02 |

Every hit rate between 46.5% and 52.7%; Reality Check across the 26 cells p = 0.59; the one "not supported"
is a cell that loses. The Donchian-55 downside break leaning to *reversal* (46.5%) is the only
direction lean worth a line, and it is Holm 0.62.

![Figure 9. The leftover indicator entries at 72 hours, with intervals; the shaded band is five points either side of chance.](figures/f16_leftovers.png)

## Bollinger Bands

The one indicator result with a clear sign, from earlier in the project: fading a touch of the outer band
(buying at the lower band, selling at the upper) **loses −0.052R** per trade. Band extremes are
continuation, not reversal, which is why the production prompt tells the model not to short an upper-band
touch. The squeeze (narrow bands) predicts a large move — and Chapter 24 shows it predicts a large move
in *either* direction equally, which is what a volatility measure does.

## Ichimoku

The TK cross (Tenkan over Kijun with price above the cloud) is the strongest lead in the indicator family
at +0.108R on the long side, p 0.055 before correction and 1.0 after. The Kumo breakout is at zero.

## Exhaustion

An early user request: gate entries on momentum exhaustion. On crypto, exhaustion was uncorrelated or
*positively* correlated with the subsequent move's size — fading exhaustion loses. No gate shipped.

## The weekly timeframe

The objection to everything above is that oscillators were meant to be read on weekly charts, where the
noise is smaller. So the same family was run on weekly bars — BTC, ETH and XRP back to 2011 and 2016 (748
development weeks) and the 24 coins since 2020 (311 weeks) — with every state scored on the direction of the
next week and the next four weeks against a null that keeps the state's own persistence and breaks only its
alignment with the price path (the circular shift of Chapter 3).

| weekly RSI(14) zone | next week up, BTC/ETH/XRP (vs null) | next week up, 24 coins (vs null) |
|---|---|---|
| 30–40 | 56% (53%) | 51% (47%) |
| 40–50 | 50% (52%) | 45% (48%) |
| 50–60 | 52% (53%) | 48% (49%) |
| 60–70 | 51% (55%) | 51% (49%) |
| above 70, "overbought" | **60% (54%)** | 50% (48%) |

![Figure 10. Weekly RSI zones: probability that the next week is up, against the shifted-state null, on both panels. Overbought continues rather than reverses.](figures/f16b_weekly_rsi.png)

Overbought continues; it does not reverse, on either panel or at either horizon. The MACD sign, the
stochastic RSI cross, Bollinger %B, one- and twelve-week momentum and every pairwise combination sit within
two points of their nulls at one week; a walk-forward model over sixteen weekly indicator values scores AUC
0.40–0.55 across folds. Of 168 cells, none passed.

Weekly RSI below 30 deserves its own paragraph, because it is the folklore's "generational bottom" and on
Bitcoin the folklore is so far right: eleven weeks in fourteen years, in four episodes (December 2011,
January 2015, December 2018, June–July 2022), every one of them up a month later, mean +29%. Four episodes
is the entire record — Chapter 2's problem in its purest form. On the 24 alts the same state was followed
by an up month 52% of the time with a median of +2%, and by a 64% loss over three months in the worst case,
in a panel that holds only coins which survived to 2026. Deep drawdowns have been good times to buy
Bitcoin. That is a statement about Bitcoin, not about the RSI.

One lead came out of the weekly battery, on the list in Chapter 28: a weekly RSI crossing down through 50
was followed by a down month 63–64% of the time on *both* panels (p 0.005 and 0.006 taken separately), and
fails the correction across the battery in each.

## What an oscillator is

A bounded function of the last N bars of price. On a market where the next bar is a coin flip, a function
of the last N bars is a function of noise with respect to the next one, and that is what 26 cells of the leftovers battery say.
The two leads — RSI holding above 50, and the Ichimoku TK cross — are both *trend-confirmation* rules
rather than reversal rules, both under 0.11R, both short of 0.05 even before correction (p 0.07 and 0.055). They are consistent
with the one thing about trends that this book did find (Chapter 5): being in one is weakly good and
calling the next bar from it is not possible.


# Chapter 17 — Trend-following as a holding system

The academic literature on technical analysis has one result that keeps reproducing: moving-average and
breakout rules, judged as *holding systems* over years, beat buy-and-hold on risk-adjusted terms, mostly
by missing the long declines. Brock, Lakonishok and LeBaron found it on the Dow in 1992; Gerritsen and
colleagues found it on Bitcoin to 2019; Detzel and colleagues found that simple price-versus-average
rules predicted Bitcoin's daily returns through 2018. Sullivan, Timmermann and White showed in 1999 what
happens when you correct for picking the best rule. This chapter runs the whole universe on 2020–2025
crypto, with the correction.

## The universe

Thirty-three rules per asset, declared in full before the run: price above a simple moving average of 5,
10, 20, 50, 100 or 200 days (Detzel's hold-or-cash set); eleven moving-average crossovers (the BLL
variable set — 1/50, 1/150, 5/150, 1/200, 2/200, 5/200 — plus 5/20, 4/18, 10/50, 20/100 and the golden
cross 50/200); two crossovers with a 1% band; six trading-range breakouts (long above the N-day high, flat
below the N-day low, N = 20, 50, 55, 100, 150, 200 — the BLL and Turtle rules); four percentage filters;
Kaufman's adaptive moving average; two rules gated by Kaufman's efficiency ratio (his measure of noise);
and the project's own 200-day-EMA-plus-slope regime rule as a benchmark. Long or cash on spot, a signal
on today's close acted on at tomorrow's close, 0.0855% per switch. Bitcoin, Ether, Solana, XRP and an
equal-weight basket of 24 coins. White's Reality Check across the 33: a stationary bootstrap of the daily
excess returns, statistic the best rule's mean excess over buy-and-hold.

## The result the literature predicts

| | buy-and-hold Sharpe / max drawdown | rules beating B&H on Sharpe | with a smaller drawdown | best rule | best Sharpe / drawdown |
|---|---|---|---|---|---|
| BTC | 0.66 / −77% | **28 of 33** | **33 of 33** | 50-day with 1% band | 1.17 / −59% |
| ETH | 0.62 / −79% | 19 | 33 | 20-day breakout | 0.95 / −59% |
| SOL | 0.60 / −96% | 25 | 33 | 50-day gated by noise | 1.48 / −42% |
| XRP | 0.35 / −83% | 10 | 21 | 50-day gated by noise | 0.89 / −49% |
| basket of 24 | 0.26 / −87% | 27 | 29 | 50-day gated by noise | 1.27 / −44% |

Every paper's claim is in that table. Most rules beat buy-and-hold on Sharpe. Every rule has a smaller
drawdown on three of the four coins, because a 50-day rule was flat for 2022. On Bitcoin the best rule
turned a −77% drawdown into −59% at a *higher* return (63.9% a year against 51.8%). A trend-following
book would print this and stop.

## The result the correction gives

| | Reality Check p across the 33 rules |
|---|---|
| BTC | **0.72** |
| ETH | 0.82 |
| SOL | 0.66 |
| XRP | 0.78 |
| basket | 0.43 |

On one six-year price path, the best of 33 correlated rules is what the best of 33 looks like by luck.
Nothing survives. Hudson and Urquhart's 2021 finding — "no predictability for Bitcoin out of sample" —
is this statement in a different vocabulary. The pre-declared verdict is *not supported* on all four
coins and inconclusive on the basket, and the holdout was not opened.

Two honest caveats cut in opposite directions. The drawdown reduction is nearly mechanical: a rule that
is flat part of the time can hardly have a larger drawdown than one that is never flat, so "all 33 have a
smaller drawdown" is weaker evidence than it sounds. And the Reality Check with 33 highly correlated rules
on six years is conservative; a real but modest edge would fail it. Both are reasons the verdict is a
statement about what six years can establish, not about what is true in the limit.

## The named rules

| Sharpe (Δ vs buy-and-hold), max drawdown | BTC | ETH | SOL | XRP | basket |
|---|---|---|---|---|---|
| price above the 50-day | 1.09 (+0.43) −60% | 0.76 (+0.15) −57% | 1.08 (+0.49) −71% | 0.31 (−0.04) −72% | 0.80 (+0.55) −69% |
| **the 50-day, only when the noise ratio is high** | 0.99 (+0.33) −44% | 0.57 (−0.05) −49% | **1.48 (+0.88) −42%** | **0.89 (+0.54) −49%** | **1.27 (+1.01) −44%** |
| the golden cross, 50/200 | 0.66 (0.00) −56% | 0.56 (−0.05) −65% | 0.45 (−0.15) −77% | 0.05 (−0.30) −92% | 0.14 (−0.12) −88% |
| price above the 200-day | 0.77 (+0.11) −55% | 0.81 (+0.19) −60% | 0.64 (+0.04) −71% | **−0.02 (−0.37) −94%** | 0.47 (+0.21) −66% |
| 55-day breakout (Turtle) | 0.88 (+0.22) −48% | 0.68 (+0.07) −68% | 0.78 (+0.18) −80% | 0.35 (0.00) −79% | 0.29 (+0.03) −84% |
| the 200-day EMA + slope regime rule | 0.62 (−0.04) −56% | 0.57 (−0.05) −63% | 1.08 (+0.48) −60% | 0.04 (−0.31) −89% | 0.35 (+0.10) −67% |

The golden cross is among the worst named rules on every asset, at or below buy-and-hold. The 200-day rule on XRP
has a *negative* return over six years with a 94% drawdown: on a coin that spends years below its 200-day
average and rallies through it in weeks, the slow rules buy every top. A long/short version of the best
rule, gross of funding, is below the long/cash version on every coin before funding is even charged.

![Figure 11. Sharpe ratio of 33 trend-following holding rules on each asset against buy-and-hold, with the Reality Check p-value across the 33. Most rules beat the line on Bitcoin; the best of 33 is not distinguishable from luck.](figures/f17_trend_rules.png)

## Kaufman's noise gate

The one consistent thing in the table: Perry Kaufman's efficiency ratio — the net move over ten days
divided by the sum of the ten daily moves, a measure of how much of the path was noise — used to switch
the 50-day rule off when the ratio is below its trailing-year median. It is the top rule on Solana, XRP
and the basket, at half the volatility (39–57% against 85–119%) and the smallest drawdowns in the table,
by being in the market about 40% of the time. It is one rule of 33 under a correction that says the best
of 33 proves nothing, and the three assets it tops are not independent paths. It is the only lead this
test produced and it is on the list in Chapter 28.

## The weekly timeframe

The holding rules above are daily. Run as weekly *states* — price above or below its 10-, 20-, 30- and
40-week averages, the 10/40 cross (the weekly cousin of the 50/200), the MACD sign, twelve-week momentum,
Donchian's four-week rule — and scored on the next week's and the next month's direction against a null
that keeps each state's persistence, every state sits within two points of chance at one week, on BTC/ETH/XRP
since 2011 and on 24 coins since 2020 alike. At four weeks the alt panel's uptrend states lean the other
way: with the 10-week average above the 40-week, the next month was up 41% of the time against a null of
47%. A weekly uptrend on an altcoin has been, if anything, a reason to expect a worse month — Chapter 5's
chase-extended-trend result at a longer scale. The one cell in the whole weekly battery whose interval
cleared the five-point bar was Murphy's four-week rule on the long panel: a close above the prior four
weeks' high was followed by an up week 66% of the time against 54% (209 weeks). It fails the correction
(Holm 0.08) and reads exactly chance on the 24 alts (51% against 51%). It is on the list in Chapter 28 for
that reason and no other.

## What the chapter settles

Trend-following holding rules reduce drawdowns on crypto and the papers were right to say so. Whether any
rule's return advantage is real cannot be established on six years of one market, and the universe-wide
test says no. The golden cross is the worst of the family. And none of it bears on the user's actual
question, because these rules are long when the trailing return is positive — a statement about variance
and persistence, not a forecast of direction, and Chapter 5 already said that the two are different
things.


# Chapter 18 — Volume

"Volume confirms the trend." Dow said it, Wyckoff built a method on it, Murphy's chapter 7 restates it,
and every breakout tutorial says to wait for volume. Volume is also the one input in the canon that is
not a transform of price, so if anything in the books carries independent information it should be this.

## Confirmation

The project's swing-high breakout — a 4H close at least half an ATR above the 20-bar high — split by
whether the breakout bar's volume was at least 1.5 times its 20-bar average, through the trade simulator,
high-volume breaks against low-volume ones:

| swing breakout | with volume ≥ 1.5× | without | difference |
|---|---|---|---|
| upward | +0.14R (n 4,519) | +0.08R (n 1,299) | **+0.06R** [−0.06, +0.18] |
| downward | +0.08R (n 3,662) | +0.08R (n 668) | **0.00R** [−0.17, +0.18] |

Dow's rule leans the right way on upside breaks by six hundredths of a unit of risk with an interval that
spans zero, and does nothing at all on downside breaks. Not nothing, not something.

## Volume as a level property

Two of the level-ranking metrics in Chapter 8 were volume: the volume on the bar that formed a
swing, and the volume traded at the level's price (the volume-profile node). Neither predicted whether
the level would hold, within ±1–2 points, non-monotone, inconsistent in sign across coins and stocks. The
"high-volume node is strong support" thesis has no support. The point of control — the single
highest-volume price of the last 30 four-hour bars — is the one level in the whole family that held +1.4 points above a
random price in every half-year (Chapter 10), and it is a point and a half.

## On-balance volume and the volume-spread school

OBV crossing its 20-bar average: 48.9% and 51.0% right, +0.01 and +0.02R. The volume-spread "effort
without result" bar — volume at least twice its average on a bar whose range is half its average, read as
a sign the move is failing and faded — fell under the battery's minimum of 50 events and 30 weeks on 4H bars and was not judged. The
money-flow index, which weights RSI by volume, was the one indicator in the leftovers battery with a
cell that *loses*: a short on MFI falling back through 80 is −0.08R, not supported.

## Where volume's information actually is

Two results from outside the technical canon explain why the volume rules are flat. Large-trade "whale"
prints (futures trades over $100,000, two years, five coins) were genuinely informative on their own —
AUC 0.57 against a target of a 1.5-ATR move — and added nothing to a model that already had volume ratio,
ATR percentile, ADX and the derivatives features. Daily liquidation totals were the same: real, and
redundant; the model spent 4.6% of its tree splits on them, more than on the entire derivatives group,
and gained nothing. Volume, whale prints, liquidations, volatility and range are five views of one
quantity — activity — and activity predicts the *size* of what comes next, which is Chapter 24, and
nothing about its direction, which is this chapter.

## The honest reading of "volume confirms"

Volume confirms that a move is happening. On a market where the size of moves is predictable and the
direction is not, confirmation that a move is under way is useful for exactly one thing — knowing that the
next few bars will be large — and that information is already in the bar's own range. As a direction
rule, "wait for volume" adds six hundredths of a unit of risk on one side and nothing on the other.


# Chapter 19 — "Alts follow BTC"

Dow's first principle for the averages was confirmation: the industrials and the rails must agree. The
crypto version is said weekly: Bitcoin moves first and the alts follow with a lag, so a Bitcoin move is a
signal to buy the alts that haven't moved yet. It is a directly tradeable claim and it had never been
measured here.

## The correlation table

Hourly log returns, Bitcoin and 23 alts, 2020 through 2025, standardized within each coin-month so that
volatility regimes do not drive the pooled number. The forward correlation is between the alt's return
at hour *t + k* and Bitcoin's at hour *t*; the shuffled control permutes Bitcoin's returns within each
week, which keeps weekly volatility and destroys timing.

| lag k (hours) | corr(alt at t+k, BTC at t) | 95% interval | liquid half | illiquid half | reverse: corr(BTC at t+k, alt at t) | shuffled |
|---|---|---|---|---|---|---|
| 0 | **+0.679** | [0.642, 0.719] | 0.699 | 0.657 | 0.679 | 0.003 |
| 1 | **−0.019** | [−0.029, −0.009] | −0.022 | −0.016 | −0.001 | 0.004 |
| 2 | −0.013 | [−0.022, −0.004] | −0.013 | −0.013 | −0.006 | 0.000 |
| 3 | −0.010 | [−0.018, −0.003] | | | | |
| 6 / 12 | +0.003 / −0.003 | | | | | |
| 24 | −0.031 | [−0.040, −0.022] | −0.030 | −0.032 | −0.018 | 0.003 |

![Figure 12. Correlation between Bitcoin's hourly return and an alt's return at each lag (symmetric log scale); the band is the within-week shuffle. Contemporaneous co-movement, then a slight reversal.](figures/f19_xcorr.png)

Just under half of an alt's hourly variance is Bitcoin's hour (a correlation of 0.68). The next hour is very slightly *anti*-correlated:
−0.019, interval clear of zero, and no single alt is positive at lag one (the highest is UNI at −0.004). The
illiquid half, where a lag would most plausibly hide, is no different. The lag-24 value is a daily-cycle
anti-correlation with an R² of a tenth of a percent.

## The catch-up trade

The folklore's trade: after a big Bitcoin hour, buy (or sell) the alt in Bitcoin's direction. Event:
Bitcoin's hourly return at least two standard deviations (2,784 development hours). Two versions — all
such hours, and the "laggard" version where the alt's own same-hour move was under half its own sigma,
i.e. it "hasn't moved yet". Compared with the base rate and with a matched control: hours with a *small*
Bitcoin move (a quarter to one sigma) and the same alt own-move.

| after a BTC 2σ hour, alt goes BTC's way | n | 1h | 4h | 24h |
|---|---|---|---|---|
| all shocks | 57,679 | **45.3%** [44.0, 46.6] | 46.8% | 47.4% |
| vs base rate | | −4.2pp (Holm 0.000) | −2.9pp | −2.5pp |
| vs matched small-move hours | | +0.6pp [−0.7, +1.9] | +0.2pp | −1.3pp |
| laggard only ("hasn't moved yet") | 6,123 | 47.0% | 48.1% | 45.7% |
| net return in BTC's direction, after fees | | −0.19% | −0.26% | −0.37% |

The alt goes *against* Bitcoin's shock 53–55% of the time over the next day — and so does an alt after a
*small* Bitcoin move once its own move is matched (+0.6 points, interval across zero). The reversal is the
alt's own hourly mean reversion, not a Bitcoin effect. The laggard filter, the version a trader would
actually use, is no better. The reverse — an alt-index shock predicting Bitcoin — is 45–47% at every
horizon. Net of fees, everything is negative. Not supported, and in the opposite direction from the
folklore.

## Breadth, dominance and the venue premia

The cross-sectional cousins of the same claim, 118 state-by-horizon cells, none past 55%:

| state | → | probability of up | vs base |
|---|---|---|---|
| fewest alts above their 50-day average (bottom quintile, 490 days) | BTC next day / 3 days / week | 55.5% [51.8, 59.3] / 57.3% / 56.9% | +4 to +5pp |
| same | alt index next day / 3d / week | 58.2% / 59.8% [53.9, 65.6] / 58.8% | +4 to +7pp |
| most alts fell today (bottom quintile) / most rose | BTC next day | 57.3% / **44.8%** | +6.3 / −6.3pp |
| ETH/BTC falling over 20 days / rising | alt index next week | 56.9% / 48.8% | +4.7 / −6.0pp |
| Coinbase premium, top decile of its 30-day z-score / bottom | BTC next 24h | 55.0% / 50.0% | +2.4 / −2.5pp |
| Kimchi premium, top / bottom decile (2024-06 → 2025-12 only) | BTC next 4h | 54.0% / 48.1% | +3.0 / −3.1pp |
| breadth thrust (under 30% to over 50% above the 50-day within 10 days), 34 events | alt index next week | 53%; mean −0.9%, median +0.9% | reported only |

Breadth at a day to a week is a mean-reversion descriptor: when few alts are above their average, or
most fell today, tomorrow leans up by four to seven points — the same own-move reversal, seen
cross-sectionally — and nothing reaches 55% or clears the fee as a mean. The venue premia (Coinbase over
Binance averaged +2.9 basis points over 52,000 hours; the Korean premium +0.04% in the nineteen months
a Korean USDT market has existed) carry two to three points at their extremes, monotone across deciles on Coinbase,
under the fee.

## What the chapter establishes

Alts and Bitcoin move together in the same hour. They do not move in sequence. The thing that looks like
a lag on a chart — the alt "catching up" over the following day — is the alt reverting its own excess
move, and it happens after small Bitcoin moves as much as after large ones. Dow's confirmation principle
is a statement about contemporaneous co-movement, and that part is true at a correlation of 0.68.


# Chapter 20 — Calendar

Options expire on the last Friday of the month. Futures expire. Months end. New York closes for holidays.
Each has a folklore: price "pins" to the strike with most open interest into expiry, the day after is
volatile, the first of the month brings inflows. Six years of data give 72 months, which is enough to
measure a size effect of 20% and a direction effect of five points, and not enough for a monthly
seasonality (six observations of "October").

## Expiry and the pin

| event, Bitcoin, vs the same weekday on other weeks | |return| ratio [interval] | P(up) [interval] / base |
|---|---|---|
| expiry Friday (Deribit 08:00 and CME, 72 of them) | 0.88 [0.68, 1.12] | 0.43 [0.32, 0.54] / 0.53 |
| quarterly expiry (24) | 0.86 [0.50, 1.30] | 0.42 / 0.53 |
| **the Thursday before expiry (the "pin")** | **0.73 [0.56, 0.92]** | 0.58 [0.47, 0.69] / 0.42 |
| the 24 hours from the Deribit expiry hour | 0.93 [0.68, 1.20]; the 24h before 0.83 [0.59, 1.16] | 0.56 [0.44, 0.67] |
| the 24 hours from the CME expiry hour | 1.00 [0.76, 1.29]; the 24h before 1.00 | 0.57 [0.46, 0.68] |

![Figure 13. Daily range on calendar days relative to ordinary days, BTC and ETH, with 95% intervals. Quieter before expiry and on US holidays, inside the size bar.](figures/f20_calendar.png)

Ether is the same shape (expiry day 0.81, the day before 0.74 [0.56, 0.94]). Expiry day itself and the
hours after it are ordinary. The day before is about a quarter quieter than other Thursdays on both coins
with intervals clear of 1 — a pin-like calm — and under the pre-declared bar of a 20% shift with the
interval clear of it. Nothing directional: every P(up) interval includes 50%.

## Holidays and the turn of the month

| | |return| ratio | direction |
|---|---|---|
| NYSE holiday falling on a weekday (58), BTC / ETH | **0.74 [0.56, 0.94] / 0.77 [0.58, 0.98]** | 0.52 / 0.55, at chance |
| turn of month (last day + first two), 24 coins pooled, 4,565 coin-days | 0.93 [0.84, 1.02] | 0.50 [0.45, 0.55]; mean +0.46% vs +0.17% (difference +0.30 [−0.26, +0.86]) |
| the last calendar day | | P(up) 0.43 |
| **the first day of the month** | | **P(up) 0.57, mean +0.93%** |
| the second | | 0.50 |

Crypto is a quarter quieter when New York is closed, which is a fact about where the volume comes from.
The turn of the month is not significant pooled, but hides a flip: the last day of the month is up 43% of
the time and the first day 57% across 24 coins, a month-boundary reversal with a mean of nearly a percent
on day one. Seventy-two clusters; under the bar; on the forward-look list.

## The weekday effect that manufactures findings

The sessions, the weekend and the Monday open were tested as direction states in Chapter 7 and sat within
three points of 50%. But as a
*size* state it is enormous, and it is the trap behind most crypto event studies. The probability of a
1.5-ATR move in 24 hours on Bitcoin runs 57.9% on Monday, 34.8% on Friday, 24.6% on Saturday and 59.1% on
Sunday — a 34-point swing across the week. Fed releases, earnings, regulatory news and every other
calendar cluster on weekdays, and a conservative end-of-day timestamp pushes the measurement window onto
Friday or Saturday. The project's first look at Fed catalysts said they *suppressed* volatility by 10.8
points with a z-score of ten; stratified by weekday the effect was −0.6 points. Chapter 21 has the rest.
Any event study on a 24-hour market must stratify by day of week before believing anything.

## What the chapter settles

The calendar moves the *size* of the day's range — quieter before expiry, quieter on US holidays, wildly
different by weekday — and nothing about its direction. The folklore's pin exists as a calm the day before,
not as a magnet on the day; expiry's aftermath is unremarkable; and the first of the month is the one
calendar cell with a directional lean worth a forward look.


# Chapter 21 — News and the Fed

"Interest rate decisions must have a huge impact." They do, and the chapter is about why that is not a
trading signal, and about the trap that produced a spectacular false one on the way.

## Catalysts: a clean null, after the trap

The first question was the general one: does being near a policy release change the chance of a
meaningful move? 986 Federal Reserve press releases from 2020 to 2026 were reconstructed from the Fed's
yearly archives (177 of them monetary), and the probability of a 1.5-ATR Bitcoin move in the 24 hours
after each was compared with the probability on days far from any release. The pre-declared bar was a
three-point lift in at least five of seven years.

The naive comparison said releases *suppressed* volatility: −10.8 points, z = −10.4, the kind of number
that gets written up as a discovery. It was entirely a day-of-week artifact. Releases are dated on
weekdays; a conservative end-of-day timestamp pushed the measurement window onto Friday or Saturday, the
two quietest days in a week whose move probability swings 34 points (Chapter 20); and the "far from any
release" baseline systematically excluded weekends. Event window and baseline sat at opposite ends of a
seasonal gradient. Stratified by weekday, the monetary releases read **−0.57 points** and all releases
−1.68, with +1.20 over the following 48 hours. Nothing near the bar in either direction, and the forward up and down
excursions were symmetric (+2.71% against +2.50%), consistent with direction being a coin flip around
news as everywhere else.

## Surprises: real, large, and over before you can act

The second question was sharper and needed better data. The San Francisco Fed publishes, for every FOMC
meeting, a *surprise* measured from how interest-rate futures moved in the hundred minutes around the
announcement. Fifty-three scheduled meetings, 2020 through September 2026, against Bitcoin's hourly
path.

| Bitcoin in the two hours from the statement | |
|---|---|
| range, relative to a normal day at the same hours | **2.77×** [2.45, 3.15] |
| bigger surprise → bigger range | correlation +0.44, p < 0.001 |
| hawkish surprise → Bitcoin down | **correlation −0.41, p 0.002** (−0.52 at four hours) |
| surprises over 2 basis points, hawkish (n 18) | −1.34% in 2h, −2.43% in 24h |
| dovish (n 12) | +0.70% / +1.29% |
| the S&P 500, as a positive control | −0.73 |
| Ether | −0.52 |

![Figure 14. FOMC policy surprises and Bitcoin's two-hour reaction, 52 scheduled meetings since 2020: hawkish down, dovish up, r −0.39.](figures/f21_fomc.png)

Every prediction the author made about the size of this effect was too timid; direction was expected to
be inconclusive at 53 events and it was not. This is the one place in the book where a macro variable
moves crypto in a measurable direction.

And it is not a signal, for a structural reason: the surprise is known only when the statement lands, and
the move is mostly complete within about four hours. Bitcoin's own first two-hour move predicts nothing
about what follows. What the result does is justify, for the first time with data, a rule the trading
system had kept on principle alone: stand aside through the announcement, because holding through FOMC
is a coin flip at 2.8 times the usual volatility. The week the result was computed, the third-largest
hawkish surprise since 2020 was followed by a rise (+0.4% in two hours, +1.2% in a day).

## The hours after

Were the hours after a Fed decision predictable in direction, once the surprise was known? They were two
of the 46 states in Chapter 7's search: within three points of 50% at a day (53% and 48%), and leaning
up over the first four hours after the statement (62% on an interval of 50–73%, Holm 1.0 — a lead, not a
result), after a unit bug in the
timestamps (microseconds read as nanoseconds, every statement landing in 1970) had put them all in the
wrong year on the first run. Fixed and re-run; the Fed rows filled in and nothing else moved.

## What the chapter settles

News does not change the odds of a move unless you are counting weekdays. A Fed surprise changes both
the size and the direction of the next few hours, by a lot, and tells you so only once it has happened.
The honest use of the macro calendar is the one the system makes of it: a reason to be flat for a few
hours, never a reason to be long or short.


# Chapter 22 — Flows, whales, funding and open interest

Crypto exposes data the equity canon never had: every aggressive trade tagged by side, open interest in
the perpetuals, funding rates every eight hours, forced liquidations, coins moving on and off exchanges.
The intuition that this must predict something is strong — "if we knew the inflows and outflows we could
predict what Bitcoin will do" — and it was one of the few categories the project's own synthesis still listed as
open until the autumn of 2026. This chapter is the record of it being tested and the one thing in it
that pays.

## Spot flow and positioning: nothing

A full specification, pre-registered with development verdicts committed before the holdout was opened:
five-minute aggressive buy and sell volume from Binance, Bybit and OKX spot (72%, 16% and 12% of the
pooled volume), Binance perpetual flow, open interest in coins, per-eight-hour funding. 31,584 hourly
predictions, fixed models, four purged folds, a year of holdout.

| | |
|---|---|
| flow and open interest, added to a price-and-volatility model | ±0.002 of out-of-sample log-loss — nothing |
| funding, added | made forecasts **worse** |
| "a rally supported by spot buying continues" | wrong sign in development (0 of 4 folds), flat in the holdout |
| "a leverage-driven rally is fragile" | untestable: the conjunction occurred 0 times in development, once in the holdout |
| "a persistent seller keeps selling" | untestable at any strict threshold (3 events) |
| the one predefined trading rule, after costs | −45% a year in the holdout (the baseline −59%); negative *before* costs |

The structural reason the positioning hypotheses could not be tested is the finding: price going up and
aggressive buying are nearly the same event. "A rally without buying" barely exists, so there is nothing
to condition on.

The one lead, which has now appeared four times in the project on 9 to 931 events and never had enough
of them: after a liquidation cascade, the next 4 to 72 hours lean up, in three disjoint periods including
unseen 2020–22 data (72h +0.51σ on 12 events, 49 events in all). Inconclusive each time — three failures of the plain correction and one of a Monte Carlo
correction. It is on the list.

## Exchange flows: zero

On-chain data vendors publish daily estimates of Bitcoin flowing onto and off exchanges; the test used a
free daily series from one of them.¹ The claim is that outflows mean accumulation and a rise. An exploratory
look (disclosed in the pre-registration) suggested the biggest outflow days were followed by a good week.
Tested properly — entry the morning after the value publishes, 2-ATR stop, 3R target, a week, against the
momentum-matched control — a long after large outflows earned what any long in the same price state earns:
zero excess, with an interval wide on both sides and positive in only half the half-years. The mirror trade,
buying after large inflows, lost clearly.

The claimed side does exactly what any long in the same state does. The other side looked like a lead:
large-inflow days follow 24-hour declines, and those declines fail to bounce. A follow-up the same day
tested the mechanism across *all* decline days — more inflow, less bounce? — and found no relation on
either Bitcoin or Ether, and the tail trade on Ether inside the shuffle band. Closed.

¹ Daily exchange-flow estimates from Coin Metrics' free community data, used for analysis only; no Coin
Metrics data is reproduced in this book, and the conclusions are the author's.

## Whales, liquidations, funding, open interest as states

- **Whale prints** (futures trades over $100,000, two years, five coins): AUC 0.57 standing alone, nothing
  added to a model with volume and volatility. Direction-flavoured whale features — buy share, imbalance
  — at or below 0.50 on their own. Whales do not predict direction either.
- **Daily liquidation totals and asymmetry** as model features: real, redundant (Chapter 18).
- **Funding extremes, basis extremes, crowding** (long/short ratio), fear and greed: direction states in
  Chapter 7's search, all within three points of 50%. The one derivatives state that leaned: an open-
  interest surge with price up is followed by *down* 55% of the time at four hours — the opposite of
  Murphy's rule that rising price on rising open interest is "technically strong".

## The one thing that pays: the carry

Every strategy in this book so far takes a direction at a short horizon with high turnover, and fails for
the same two reasons each time. The cash-and-carry does neither: long spot, short the perpetual (or a
dated future), and collect the funding or the basis. Delta-neutral, so the coin flip is irrelevant by
construction; held for months, so turnover is near zero.

| Binance funding, 12 coins, 2020-08 → 2026-06 | |
|---|---|
| annualized return on notional | **15.2%** |
| maximum drawdown | **−3.0%** |
| Sharpe | 6.0 |
| by year | 2020 +8.0, 2021 **+46.3**, 2022 **−2.1**, 2023 +6.3, 2024 +12.5, 2025 +3.3, 2026 +20.6 |

The Sharpe of 6 excludes the risks funding exists to pay for: the venue (FTX is the reference case; the
funding series shows nothing and the position went to zero), liquidation of the short leg if the two legs
are not cross-margined (a 29% rally at Coinbase's margin rate converts a hedged position into a realized
loss), and the fact that it earns least in bears, when longs stop paying up. Measured at the venue this
trader can actually use: Coinbase lists dated nano futures whose basis was 12.5% annualized on the day of
measurement; selling one against coins already held nets about 12%; buying the spot leg at the trader's
actual maker tier nets about 9%. Below roughly $50,000 of capital the operational burden is not worth
it. It is monitored, read-only, in the system.

## What the chapter settles

The order flow, the positioning and the on-chain flows carry no direction. Where they carry information
(activity), the volatility features already had it. The one thing in the derivatives market that pays
is the thing that requires no forecast: being paid to hold the hedge someone else wants. It is
underwriting, not trading, and it is the only strategy in the book with a positive sign after costs that
neither forecasts nor relies on the market drifting up.


# Chapter 23 — Cycle indicators

MVRV, SOPR, NUPL, the Puell multiple, hash ribbons, the Pi-cycle top, stock-to-flow, the rainbow chart.
Crypto's on-chain data produced a generation of "cycle indicators" that call market tops and bottoms on a
multi-year scale. This chapter is short and descriptive by design, because the honest statement about
all of them is in the sample size.

## Hash ribbons

Charles Edwards's indicator: when the 30-day average of Bitcoin's hash rate falls below the 60-day
average, miners are capitulating; when it recrosses above after at least five days below, the capitulation is over and it is time to
buy. The hash rate is arithmetic on the block headers (difficulty and blocks per day), and the daily
series derived from them gives 25 such "buy" signals since 2017.

| Bitcoin after a hash-ribbon buy | +30d | +90d | +180d | +365d |
|---|---|---|---|---|
| mean after a signal (n 25, fewer at long horizons) | +1.4% | +13.8% | +40.3% | +87.3% |
| mean on *all* days since 2017 | +6.3% | +21.9% | +50.7% | +107.9% |
| probability of a positive 180 days | 0.60 | | | all days: 0.58 |

The signal days are ordinary days. All five 2025 signals were followed by declines of 13–46% over the
following year; the two 2024 signals by gains of 61% and 81%; the 2026 signals have no year behind them yet.

## MVRV

Market value divided by realized value — the price relative to the average price at which coins last
moved. Below 1, the average holder is underwater; above 3, euphoric. Realized value was computed for this
chapter from the chain itself: every output ever created, valued at the exchange close of the day it was
created and removed on the day it was spent, through Google's public copy of the Bitcoin ledger (the
query is in the appendix's code). It agrees with the commercial vendors' figure to a correlation of 0.9999
and to the day on when MVRV sat below 1 — which is also the chapter's point: these indicators are a few
lines of arithmetic on public data, not proprietary insight.

| since 2017 | days | episodes | +90d | +180d | P(+180d > 0) | +365d |
|---|---|---|---|---|---|---|
| **MVRV < 1** | 319 | **3 bear markets** (5 runs) | +36.3% | **+91.7%** | **0.89** | +111% |
| MVRV > 3 | 203 | 8 runs | +18.6% | +54.4% | 0.46 | +16.4% |

![Figure 15. Bitcoin's price and MVRV from our own computation on the public ledger, shaded where MVRV is below 1.](figures/f23_mvrv.png)

MVRV below 1 has marked the bottom of every cycle in the sample. Three bear markets (the 319 days fall
into five runs separated by more than a month, but the independent events are three) is a description,
not a test. It is a holding-scale signal that fires for weeks every three or four years, and
nobody can run a test on three observations of anything. The same is true of every top indicator. The
Pi-cycle top and stock-to-flow are not tested here: a handful of cycles is not a sample.

## Why this chapter is one page

Everything else in this book was testable because the events were numerous: tens of thousands of
candles, hundreds of crosses, dozens of expiries. The cycle indicators have between three and twenty-five
events each in the entire history of the asset. The methods of Chapter 2 cannot be applied; a confidence
interval around three episodes is the width of the market. The indicators may well be right — MVRV below
1 *should* mark capitulation, for a mechanism everyone understands — and the book can say only that the
record so far is consistent with that and cannot distinguish it from three lucky bottoms. A reader who
acts on them is acting on a mechanism and a story, not a measurement, and should know which.


# Chapter 24 — Size is predictable

After twenty chapters of nulls, this is the first of five about what the data does contain. It is the
single positive regularity the project found, and it is the one that every indicator in the canon
was accidentally measuring while claiming to measure direction.

## Volatility clusters

Large moves follow large moves. This is the oldest stylized fact in finance (Mandelbrot, 1963) and on
crypto it is strong enough to model. The production system's model predicts whether a move of at least
1.5 ATR in the trade's favour occurs within the next 24 hours — a question about *size*, with the side
chosen separately — from 110 features. Out of sample:

| crypto, 145,045 daily bars, 77 coins | |
|---|---|
| walk-forward AUC | **0.674** (folds 0.672 / 0.670 / 0.678) |
| precision in the top decile | 76.6% against a 50.5% base |
| stocks, 252,215 bars, 159 symbols | AUC 0.686, top decile 78.3% |

| model says | crypto, realized | stocks, realized |
|---|---|---|
| 30–50% | 39.4% | 38.9% |
| 50–60% | 55.9% | 55.0% |
| 60–70% | 64.1% | 66.5% |
| **70–85%** | **75.9%** | **73.8%** |

![Figure 16. Calibration of the size model (v14 crypto, out of fold): predicted against realized probability of a 1.5-ATR move within 24 hours.](figures/f24_calibration.png)

The calibration is monotone and held up in live forward grading over its first quarter. This is a real, exploitable regularity.

## And it says nothing about the side

The first-passage test: when the model is confident, does price reach +1.5 ATR *before* −1 ATR more often?

| model score | P(reaches 1.5 ATR at all) | P(+1.5 before −1) | random-walk value |
|---|---|---|---|
| 0.0–0.5 | 51% | 38% | 40% |
| 0.7–1.0 | **64%** | 39% | 40% |

The probability of a meaningful move climbs 13 points with the score. Which barrier comes first stays
pinned at the random-walk value and does not move with the score — even when a directional filter (the
daily stochastic) picks the side. The move gets more likely. The way stays a coin flip.

The same thing appeared, independently, three times in the autumn of 2026. A model trained to detect
the start of a 15% *rally* within 72 hours (AUC 0.66–0.73, and timely: lagging its inputs by 30 bars
cost 0.15–0.20 of AUC) ranked 15% *crashes* at 0.55–0.63 with the same score — it is a volatility detector
with a longer horizon. The features that precede rallies — ATR, Bollinger width, volume, ADX, time since
the last big move — precede crashes identically; the one clear difference ran the wrong way (crashes
follow larger run-ups and larger open-interest build-ups). And the Bollinger squeeze, the canon's own
"big move coming" signal, predicts a big move in either direction equally.

## What a squeeze actually gives you

The 3-ATR up bar of Chapter 7 is the cleanest example of size without side. Over the 72 hours after one,
on 77 coins:

| after a ≥ 3-ATR up bar, 72h | |
|---|---|
| probability of down | 58% |
| median outcome | −2.1% |
| mean of all outcomes | +0.8% |
| probability of at least +10% | 17.5% |
| probability of at least +30% | about 4% (mean of that tail +60%, maximum +260%) |
| probability of at least −30% | under 1% (mean of that tail −40%) |

![Figure 17. Returns over the 72 hours after a four-hour close three ATR up: a negative median, a positive mean, and a long right tail.](figures/f07_s3_distribution.png)

The frequencies of big moves are not symmetric — the right tail is six times as common and half again as
large — and the *average* outcome is under one percent, because most squeezes are followed by a small
giveback. (The first four rows are the search's own numbers; the tails are from a reproduction of the
state on the same 77 coins, `tail_frequency_by_coin.py`.) You can know that a large move is coming. You cannot know its sign, and the sign is where
all the money is.

## How often, on the coins that matter

For a trader who holds Bitcoin, Ether, Solana and XRP, calendar weeks per year (Monday to Sunday) whose
return crossed each threshold, 2020 through 2025:

| weeks per year | BTC | ETH | SOL | XRP |
|---|---|---|---|---|
| ≥ +10% | 6.5 | 10.4 | 13.4 | 8.2 |
| ≥ +20% | 1.0 | 2.8 | 7.2 | 2.9 |
| ≥ +30% | **none** | 0.7 | 3.4 | 2.3 |
| ≥ +50% | **none** | none | 1.1 | 1.3 |
| ≤ −30%, for scale | 0.2 | 0.3 | 0.6 | 0.3 |
| best week in six years | +27% | +43% | +67% | +113% |

![Figure 18. Calendar weeks per year beyond each return threshold, 2020 through 2025. Bitcoin has had no 30% week.](figures/f27_big_weeks.png)

Bitcoin has not had a 30% week in six years; Solana and XRP have two or three a year and a 50% week about
once a year, at one and a half to two times Bitcoin's volatility (4-hour ATR 1.8% of price on Bitcoin,
2.4% on Ether, 3.6% on Solana, 2.9% on XRP). A 30% three-day move has happened zero times on Bitcoin, about
once every two years on Ether, and two to four times a year on Solana and XRP. The right tail that pays a
convex structure barely exists on Bitcoin.

## What this chapter is for

Everything in Part VII rests on it. If size is predictable and side is not, then the structures that make
money are the ones that profit from size without betting on side — and Chapter 25 is about those. And
the indicators of Part V turn out to have been doing something after all: an RSI at 90 or a Bollinger
squeeze does tell you the next bars will be large. It was the arrow the books painted on it that was
never there.


# Chapter 25 — Structures that don't forecast

If the size of the next move is predictable and its direction is not, the question becomes: is there a
way to be paid for a move whose direction you do not know? There are three, and this chapter measures
them, with the fee as the hinge in every case.

## The convex trade

Enter in either direction when the volatility model says a large move is likely; risk one unit; let the
winner run to five; give up after 72 hours. The arithmetic depends on fat tails: a 5-ATR excursion within
72 hours happens 17% of the time on an ordinary bar, and **29%** of the time on the bars the volatility
model ranks in its top decile, because big moves are more common than a Gaussian says — and the structure
then has to reach the 5R target before the 1R stop, which it does 11.8% of the time. On 20,053 such trades:

| tail-gated convex trade, 1R stop / 5R target / 72h | |
|---|---|
| gross expectancy | **+0.151R per trade** |
| 5R win rate | 11.8% (most trades lose their 1R) |
| break-even round-trip cost | **0.238%** |
| at the 0.25% round trip first assumed | −0.008R |
| at the trader's actual Coinbase tier, 0.161–0.171% | **+0.049 to +0.042R** |
| at Binance regular fees (~0.07–0.13%) | +0.07 to +0.11R |

The edge is real and a fee of a quarter of a percent eats exactly all of it. Any venue below about 0.20%
round trip is positive, and the trader this book was written for turned out, on checking the statement,
to be paying 0.17%: the first draft of this chapter had the sign wrong because it had the fee wrong.

Two refinements that are *not* forecasts beat the single-shot version:

| structure | net R per signal (Binance fees) |
|---|---|
| single trade, 1-ATR stop, 2-ATR trailing stop | +0.060 |
| **pyramiding into confirmed winners** (add every 1.5 ATR, max two adds) | **+0.216** |
| re-entering after a breakout resets | +0.157 |
| re-entering blindly after a stop | −0.03 to −0.06 — hurts |

Pyramiding is capital-efficient, not just leverage: normalized per unit of capital it earns 2.3 times the
single shot at an average of 1.6 units, and it beats a flat triple-size position. The difference between
pyramiding (works) and blind re-entry (fails) is start versus continuation: re-entry re-bets the random
*start* of a move; pyramiding presses an *established* one. A shuffle test confirms the edge lives in the
path and not in the fat tails alone — shuffling the order of each trade's bars, which preserves the
magnitudes and the endpoints, drives both versions negative.

Conditional drift explains which path structure: after a first half-ATR move up, price continues 53% of
the time and the drift fades; after a first half-ATR move down, it continues 57% and the drift *grows*
(+0.27 ATR at 24h, +0.37 ATR at 48h). Up-moves chop and you earn convexity; down-moves cascade and
you earn drift. Most of the expectancy is the short leg pyramiding into downside cascades, which carries
its own unmodelled risks (borrow spikes, squeezes, exchanges actively dampening cascades) and is more
decay-prone than a structural edge.

Two more honest numbers. The trailing-exit version wins 31% of its trades with a median outcome of −1R;
the expectancy comes entirely from the third that trail out at +2.3R on average. It is behaviourally
brutal, and the live paper-trading record (Chapter 27) shows what eight straight stops feel like. And the
widest "take-profit" levels in the sweeps — 8 or 12 ATR, 23% to 34% moves — were reached 7% and 2% of the
time; a wide target is a cap that almost never binds, not a level price goes to.

## The carry

Chapter 22 measured it: 15.2% a year on Binance funding with a 3% drawdown; about 12% net selling a dated
Coinbase future against coins already held, about 9% buying the spot leg at the trader's actual fee tier.
It is in this chapter because it is the purest case of the principle: a long spot position and a short
future *cannot* be hurt by direction, and the return is the price other people pay to be leveraged. It
earns least in bear markets, needs cross-margining or a cash cushion against a rally liquidating the
short leg, and is not worth running below roughly $50,000–100,000 of capital. It is the only strategy in the book with a
positive sign after costs that is not a lead.

## Stop width and the reward-to-risk lever

Two execution results that are structures, not forecasts. A wider stop on long trades — 4 ATR against the
canonical 2 — earned **+0.036R per trade**, positive in **10 of 10** half-year periods including both bear
markets, the single best-validated result in the project. It works because crypto's noise at a 2-ATR
distance stops out trades that would have paid, and it has nothing to do with knowing the direction.

And the reward-to-risk ratio turned out to be the *larger* lever: at a fixed 2-ATR long stop, moving the
target from 0.75R to 5R was worth +0.056R, more than the entire stop-width effect, monotone across every
cell of the grid. The shipped short geometry (2 ATR at 1.5R) sat in the worst region of its own grid;
moving it to 1 ATR at 5R gained +0.034R with the interval clear — and failed the pre-declared period test
at 5 of 10 half-years, so nothing shipped. Real in aggregate, not stable within the window: a regime
finding, not a geometry finding.

## The principle

A trade that needs to know which way price goes has, in this book, zero expectancy before fees. The
three things that made money — the convex trailing trade, pyramiding, the carry — share one property:
they are paid by the *existence* of large moves (or of leverage demand), not by foreseeing them. That is
not technical analysis. It is the arithmetic of fat tails, and it is the only arithmetic in the book that
came out positive.


# Chapter 26 — Management rules the books argue about

Entry signals are only half of a trading book. The other half is management: where to put the stop, when
to move it to break-even, whether to take partial profits, how to trail. These rules are easier to test
than entries because they can be measured *paired* — the same trades, with and without the rule — and this
chapter is what came back.

## Break-even stops

The most-argued rule in the retail canon. Move the stop to entry once the trade is +1R, so a winner cannot
become a loser. Critics say it creates a "graveyard" of trades stopped at break-even that then hit their
targets. The system this book comes from did exactly this — took half off and moved the stop to entry at
+1R on every trade — and had never measured it. Paired on 81,000 tradable bars at the system's own
geometry:

| | long | short |
|---|---|---|
| break-even stop minus holding the original stop | −0.001R [−0.004, +0.002] | +0.006R [−0.004, +0.015] |
| the live rule (half off + break-even) minus holding | −0.005R | +0.004R |

All 40 cells within ±0.02R. The critics' graveyard — stopped at break-even, then the target prints — is
3% to 13% of break-even exits; being saved from a full stop is two to ten times as common; the two cancel.
What the rule does is raise the win rate by one to seven points and cut the variance of outcomes by
6–20% at unchanged expectancy. It costs about 0.017R only at 3R targets, where half the position is
capped at 1R. The rule stays, and the win count it produces flatters the edge.

## Tight stops

"Risk 0.25 ATR to make 0.75." Tested on 300 cells across hourly, two-hour and four-hour scales, stops
from a quarter to three ATR, reward-to-risk from one to five, momentum and fade rules, on five coins'
five-minute paths. Net R was approximately minus the fee in R in every cell; gross within ±0.04R of
zero; the win rate was the zero-edge rate for the ratio. A quarter-ATR stop on hourly bars is 0.18% of
price, so a 0.18% round trip is 0.78R per trade. A tight stop never changes the odds. It changes what
share of your risk unit is spent before the trade starts.

## Trailing, time stops, close-only stops, the tighten rule

From the management battery, paired against holding the stop at the system's geometry:

| rule | long | short |
|---|---|---|
| trail the stop under swing lows, no target | **+0.030R**, 12 of 13 half-years (Holm 0.060) | +0.033R [−0.014, +0.084], 8 of 13 |
| stop triggered only on a 4H close, not a wick | +0.019R (under the 0.02 bar) | −0.012R |
| time stop | immaterial | |
| take profit at 90% of the target | immaterial | |
| the system's own 6-hour stop-tighten rule | −0.004R | +0.001R |

Zero of twelve material. The trailing stop is the one management idea with a lean, and it is the same
idea that drove Chapter 25's convex trade: let the winner run with no cap.

## Targets snapped to levels

The target-selection system snapped take-profit levels to nearby support and resistance. Measured
against a fixed ATR multiple, snapping *lowered* expectancy — a win-rate illusion, because the nearer
target is hit more often and pays less. Combined with Chapter 25's reward-to-risk result (farther is
monotonically better) and Chapter 8's (levels are not special), the three agree: put the target where the
arithmetic says, not where the chart does.

## Pyramiding and streaks

Pyramiding into established winners (+0.216R per signal against +0.060 single-shot) is Chapter 25's
result and the one management rule from the canon — Murphy's chapter 16, Livermore — that the data
strongly supports. Its cousin, "cut size after a losing streak, raise it after a winning one", was never
tested here; at 72-hour horizons trades are nearly independent and the prior is zero.

## What the chapter settles

Of the management rules the books argue about, one matters (let winners run; pyramid into them), one is
pure arithmetic (a tight stop only changes the fee's share), and the rest — break-even, partials, time
stops, close-only, snapping to levels — move the win rate and the variance without moving the
expectancy. The argument between the books about break-even stops has an answer, and the answer is that
both sides were describing the same zero from different ends.


# Chapter 27 — Buy and hold beat everything

In every head-to-head comparison this project ran, the best-performing strategy was buying and holding.

| strategy, 2020 → 2026 where comparable | result | what killed it |
|---|---|---|
| directional setups (the original design) | direction ~50% | already in the price |
| tail-gated convex perpetuals | +0.151R gross, **−0.008R** at retail fees | the fee |
| buying volatility (straddles) | −0.1 to −1.4% per trade at zero friction | the premium is positive |
| selling volatility, defined risk | +1.37% per trade on BTC, 4 of 6 years | no retail options access |
| the 200-day regime rule, long and short | 325%, −82% max drawdown | gave the bear gains back in the chop |
| defensive flat (long or cash) | 218%, **−60%** max drawdown | missed its return bar by 4 points |
| cross-sectional momentum (buy the strongest alts) | **−28%** net, Sharpe −0.06 | negative even gross |
| 33 trend-following holding rules | most beat B&H on Sharpe on BTC and SOL, fewer than half on ETH and XRP | indistinguishable from the best of 33 by luck |
| cash-and-carry, covered | ~8–12% net | needs ~$50k+ to be worth running |
| **buy and hold** | **561%** | **—** |

## What the live record says

The system's own paper trader — the scanner's signal run mechanically against the real Coinbase order
book, fills walked through the live asks, fees and slippage included — ran from late August 2026. Over
301 signal runs it opened nine positions, all short, none on Bitcoin, which never passed its entry gate.
Eight closed, all by stop, for −5.7% of a $25,000 paper account. One of the eight was a software defect
(a 26-hour-old print from the thin XRP contract triggered a stop six minutes after entry, at a price spot
never approached); the other seven were two bets, not seven — a cluster on 11 September and a cluster
around the 16 September Fed meeting, opened two hours after the statement, inside a window the system has
blocked since. Seven straight stops at that structure's hit rate is a one-in-two to one-in-three outcome
under the backtest's own numbers. The record cannot yet distinguish the claimed +0.22R per trade from
zero, and at ten trades a month it will not be able to in November either: the standard error at that
pace is ±0.35R. What it has already settled is that execution costs are not the problem — fees ran at
0.11R per trade and stops filled 0–21 basis points past the level, matching the model.

## By coin

For a trader who holds Bitcoin, Ether, Solana and XRP:

- **Bitcoin** is the worst of the four to trade actively and the best to hold. Its 4-hour ATR averages 1.8% of
  price against 2.4–3.6% on the others, so a 0.171% round trip costs about 0.047R at a 2-ATR stop — more
  than the system's best per-trade edges, which are a few hundredths of an R pooled across 24 coins. It has
  not had a 30% week in six years (its best was +27%), never a 50% one, and never a 30% three-day move. The right tail that pays a convex structure
  does not exist on it. What has paid on Bitcoin: holding it; the covered carry; and, as a near-miss worth
  re-running, the defensive-flat rule that removed the 2025–26 crash at a 29% cost.
- **Ether** sits between: about one 30% week every eighteen months, never a 50% one.
- **Solana and XRP** are the only two where tail events are frequent enough — two or three 30% weeks a
  year, a 50% week about once a year — for a convex structure to see a dozen chances a year, at double
  Bitcoin's volatility and stop distance. They are also where the trend-following rules were the most
  misleading (the 200-day rule had a negative six-year return on XRP) and where the alt-bleed is worst
  (the universe is up in 43% of 30-day windows).

## What the evidence supports

A summary of what the measurements in this book found, in the order of how firmly. It describes results
on past data; it is not a recommendation to any reader, whose circumstances the book does not know.

1. **Timing.** Every timing rule tested was at chance or under its fee. Over this period, holding the
   asset outperformed every timing rule tested, and the one holding rule that reduced buy-and-hold's
   drawdown gave up 29% of its return to do it.
2. **Carry.** The covered cash-and-carry was the one strategy measured positive after costs that does not
   depend on direction. It required cross-margining or a cash cushion, and above a certain account size
   for the operations to be worthwhile.
3. **Structures without direction.** The convex trailing structure with pyramiding was positive in the
   backtests only on venues under about 0.2% round trip and on coins with fat tails, with a win rate near
   31% and a median trade of −1R. In the project's own test, an AI judge choosing which signals to take
   added nothing: one judge matched taking every signal, the other did worse.
4. **FOMC.** The one macro event with a measured direction effect; the effect was largely over within
   hours and came with 2.8 times the usual volatility.
5. **Stops.** Forced liquidations clustered 20–45 times more densely (about 30 on the median coin) just
   beyond the previous week's high and low, and the most visible levels were touched less often than
   random prices the same distance away.
6. **Everything else on the chart** measured as decoration: no rule tested here predicted direction.

*The results summarized above are hypothetical or simulated; see the notice at the front of the book and
the limitations stated in each chapter.*

## The cheapest thing in this project

The expensive path would have been to trade the hypotheses. At 0.25% per round trip on a $28,000
account, a hundred trades a year is about $7,000 in fees before the coin flip does its work, and months of
it would have taught the same lesson far less clearly, because luck and strategy are indistinguishable
without the measurement that produced this book.


# Chapter 28 — The lead list

A book that tests fifty claims against controls will produce a handful of results that are positive and
not established, and the way it treats them is the test of whether it has learned anything from the
field it criticizes. These are the leads, with the number, the size of the sample, and the bar they did
not clear. None is a finding. Each is a candidate for a *forward* look — on data that did not exist when
it was found — because another backtest on the same six years can only re-find it.

| lead | where | number | sample | why it is under the bar |
|---|---|---|---|---|
| a resting long limit at the midpoint of a bullish fair-value gap | Ch. 11 | +0.038R per opportunity; **+0.036R [+0.006, +0.067] over a matched random limit**; 8 of 12 half-years | 20,072 | absolute interval includes zero; bearish mirror flat; the first visible-level limit not to lose to its control |
| five consecutive strong same-colour 4H bars continue | Ch. 15 | up **+0.74R [+0.16, +1.27]**, down +0.30R | 80 / 83 | carries a battery-wide Reality Check (p 0.014) with no cell passing its own bar; conflicts in sign with the chase guard |
| downside breaks of tight 4H rectangles continue | Ch. 14 | +0.47 [+0.14, +0.80] and +0.53R [+0.02, +1.06] | 150 / 99 | same battery; upside breaks ≈ 0 |
| Kaufman's efficiency-ratio gate on the 50-day holding rule | Ch. 17 | top rule on SOL, XRP and the basket at half the volatility; Sharpe +0.5 to +1.0 over buy-and-hold | 3 of 5 assets | one of 33 rules under a Reality Check that says the best of 33 proves nothing; the three assets co-move |
| next-day reversion after narrow breadth or a down day across alts | Ch. 19 | BTC up 55–57%, alts 58–60%, +4 to +7pp | 490 days | no interval past 55%; the own-move reversal seen cross-sectionally |
| the quiet before expiry and on US holidays | Ch. 20 | |return| 0.73–0.77× with intervals clear of 1 | 58–72 | under the 20% size bar; a size effect, no direction |
| three white soldiers continue; three black crows reverse | Ch. 13 | +0.44R [+0.17, +0.70]; 54% reversal | 170 / 186 | Holm 1.0; the five-bar version above is the sharper form |
| the first day of the month | Ch. 20 | up 57%, +0.9% mean; the last day up 43% | 1,522 coin-days, 72 months | pooled interval [0.45, 0.55] |
| post-liquidation-cascade recovery | Ch. 12, 22 | up 67–81% in the next 4h; right sign in three disjoint periods | 9 to 931 events, 49 in all | inconclusive in four looks; the one Monte Carlo seed-median correction took it from p 0.048 to 0.078 |
| a weekly RSI(14) crossing down through 50 → the next four weeks down | Ch. 16 | down 63% vs a 49% null on BTC/ETH/XRP (−14.5pp, p 0.005); down 64% vs 54% on 24 coins (−10.5pp, p 0.006) | 57 / 103 weeks | Holm 0.38 and 0.45 within each panel; the same cell with the same sign on two panels is why it is here |
| Murphy's four-week rule, a weekly close above the prior four weeks' high → next week up | Ch. 17 | 66% vs a 54% null, +12.4pp [+6.7, +18.2] | 209 weeks, BTC/ETH/XRP since 2011 | Holm 0.08; exactly chance on 24 coins since 2020 (51% vs 51%) |
| RSI holding above 50 for three bars, long; the Ichimoku TK cross, long | Ch. 16 | +0.057R, 13 of 13 half-years; +0.108R | 8,895 / 1,164 | p 0.07 and 0.055 before correction, 1.0 after |
| daily bearish crosses short better in a falling BTC regime | Ch. 5 | +0.115R vs +0.019R, 21 of 24 symbols | | p 0.29; post hoc |
| the defensive-flat holding rule | Ch. 5 | −2.6% in the 2025–26 bear vs −66.5%; 29% of return given up | one rule | missed a pre-declared 25% tolerance that was arbitrary |
| levels whose prior touches were rejected violently | Ch. 8 | +1.6pp [+0.7, +2.4] over a same-distance random price, 12 of 14 half-years, Holm 0.001 | | under the +2pp bar; its definition was corrected after one miscoded run |
| ETH's Monday after monthly expiry | Ch. 20 | +1.36% [+0.12, +2.71] | 71 | not pre-declared |
| the FOMC stand-aside | Ch. 21 | 2.8× volatility, direction set by the surprise | 53 | not a signal — a reason to be flat |

## How to treat a lead

1. **Pre-register the forward look before the data exists.** The rule, the horizon, the control, the bar,
   in a committed note. A lead found by selection and re-tested on the data that selected it is the
   definition of a backtest artifact.
2. **Count the sample in weeks.** Most of these need a year or more of new data to reach a verdict; the
   five-bar streak at 80 events over six years will need several.
3. **Compute the fee first.** Several of these are 0.05R leads on structures whose fee is 0.03–0.06R.
4. **Accept that most will evaporate.** That is what a lead list is for: the ones that survive a forward
   look are the only kind of result this book would print as a finding, and it has printed none.

## The honest summary

Eight books mapped, nine gap families run, about six hundred thousand events in the final batteries alone,
zero supported cells. Direction is not predictable from anything that can be stated as a rule. Size is.
The returns that exist come from holding through drift, from carry, and from convex structures that do not
forecast. The leads above are what remains, and the right next step for every one of them is a forward
log, not another backtest.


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
| weekly indicator states, combinations and model (Ch. 16, 17) | 84 cells × 2 horizons × 2 panels | 0 | 50 | 118 (24 under-powered) |

## C. Reading the eight books: a verdict each

- **Murphy, *Technical Analysis of the Financial Markets* (1999).** The encyclopedia of the chart canon.
  Every chapter maps to a tested result here and none of its signal rules survives on crypto; its risk chapter is
  fine; its open-interest rule 1 is contradicted on perpetuals. Read it to know what everyone else is
  looking at.
- **Bulkowski, *Encyclopedia of Chart Patterns* (3rd ed., 2021).** The most statistical book in the field.
  Its statistics have no control group, and on crypto its "average rise after a pattern" measures as the
  average rise after a strong bar.
  Chapter 14.
- **Nison, *Japanese Candlestick Charting Techniques* (2nd ed., 2001).** Twenty-two patterns at 50.06% on
  111,314 events; his context rule adds nothing; a third of his patterns need gaps a 24-hour market does
  not have. Chapter 13.
- **Kaufman, *Trading Systems and Methods* (6th ed., 2019).** The systems encyclopedia, with code. Its
  trend-system comparisons reproduce here and fail the correction; its efficiency-ratio noise gate is the
  one lead the trend chapter produced. Its testing chapters are good.
- **Grimes, *The Art and Science of Technical Analysis* (2012).** The one practitioner who tests against a
  baseline; his "two forces" framing is this book's central finding stated in 2012; his pullback template
  is at zero on crypto. Worth reading for the method, not the trades.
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


