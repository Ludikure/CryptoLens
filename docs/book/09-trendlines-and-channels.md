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
