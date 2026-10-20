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
- **Where stocks appear**, the data is 159 US equities over the same period, and the chapter says so. The
  exception is Chapters 13–15, which test Nison, Bulkowski and Grimes on their own market as well: daily bars
  of 63 US stocks from 2009 to 2025, and 68 more from 2019, all of them companies still listed today.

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
