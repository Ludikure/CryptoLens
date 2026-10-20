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
