# Chapter 12 — Liquidation levels

Crypto added one genuinely new object to the canon: the liquidation heatmap. Perpetual futures are
traded on leverage, leveraged positions are force-closed at known distances from their entry, and
services sell maps of where those forced closes would cluster. The claims are that price is *drawn* to
the clusters (they are magnets), that the maps predict where cascades will happen, and that a cascade,
once started, continues. This project had something the map vendors do not: a feed of the actual forced
liquidations on ten coins, so the maps could be graded against reality.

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
