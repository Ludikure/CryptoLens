# Verdict rule v2: direction judged against the base, Holm in the verdict, forward-purged control

Status: **RUN 2026-10-21** (pre-declared at `3e10369`; amendments A1–A10 logged before any number). **Calibration passed;
under v2 neither implementation has a SUPPORTED cell; NOT SUPPORTED grows from 2 to 5 (original) and 3 to 7 (clean room).** Implementation: `ml-training/verdict_v2.py` (to be written after this commit).
Motivated by two independent checks of [[stock-replication]]: [[planted-signal-test]] and [[cleanroom-stock-replication]].

## The defects (v1, used by every battery since 2026-10-17)

1. **Direction bar is absolute** (P(correct) CI vs 0.55). On stocks the 20-session base is ~0.58 LONG / ~0.42 SHORT, so the leg
   is free for LONG cells and blinds SHORT cells below ~+0.46R; NOT SUPPORTED is unreachable for a 20-session LONG cell.
2. **Holm is reported, never applied.** A SUPPORTED cell carries no per-arm multiplicity correction; only WRC protects the arm.
3. **The control pool contains the event's own aftermath.** The event bar and the bars after it sit in the matched cell, so a
   real edge is reported at ~78% (20 sessions) / ~88% (5 sessions) of its size. Conservative, never a false positive.

## The rule (v2)

Let δ = P(correct) − base (per event, base = symbol × half-year rate as before), exR as before.

- **SUPPORTED:** δ CI lower bound > +0.05 AND exR CI lower bound > 0 AND Holm-adjusted p < 0.05, where p is the one-sided
  week-bootstrap p for mean exR ≤ 0, seed-median over 20 seeds, Holm across the arm's judged cells.
- **NOT SUPPORTED:** δ CI upper bound < +0.05 AND exR CI upper bound < +0.02R.
- **INCONCLUSIVE** otherwise. Judged only with ≥ 50 events in ≥ 30 weeks (unchanged).
- +0.05 is v1's bar re-expressed (v1 was 0.55 against a ~0.50 crypto base); **not re-chosen**, so v2 = v1 wherever the base is 0.50.
- **Forward purge:** for each pattern × side × hold, remove from the take-all pool every bar of the same symbol in
  [t_e, t_e + H] for every event e of that cell. **Bars before an event are never removed** (standing rule, 2026-09-18: an
  exclusion window extending before an event selects on the future). The residual dilution from pre-event bars is measured, not fixed.
- **Every non-SUPPORTED cell reports its detection limit:** MDE80 = 2.80 × se(exR), se from the week bootstrap, divided by the
  measured bias ratio from the calibration below. The book cites "no edge larger than MDE80", never "no edge".

## Calibration before any real verdict (must pass, or v2 is not used)

Re-run [[planted-signal-test]]'s placebo, planted and 88-cell family modes under v2:
- placebo SUPPORTED rate ≤ 5% at every n, side, hold; WRC size 2.5–7.5%;
- report the v2 bias ratio (measured ÷ true) — expected between v1's 0.78 and 1.0;
- report the v2 detection table (80% MDE at n 100 / 300 / 800).

## Application

1. **Stock study, both implementations:** the original detectors (`stock_replication.py` events) AND the clean-room detectors
   (`ml-training/cleanroom_stock/`), each scored under v1 and v2 side by side, development only. Holdout rule unchanged.
2. Crypto batteries (G4, G5, weekly, cred, etc.) are affected by defects 2 and 3 only (base ≈ 0.50); re-scoring them is a
   separate step, declared after this one reports.

## Predictions, recorded before running

1. Calibration passes: placebo SUPPORTED ≤ 3%, bias ratio 0.85–0.95 (pre-event dilution remains).
2. **Zero SUPPORTED cells under v2 in either implementation.** The broadening bottom (original) fails the δ leg (+8.4pp with a
   CI lower bound under +5pp); the clean room's inverse H&S (δ +1.3pp) and triangles fail it too.
3. Grimes LONG on the original becomes NOT SUPPORTED (δ < 0, exR upper bound −0.13R).
4. More SHORT cells reach NOT SUPPORTED than under v1; no LONG pattern cell reaches NOT SUPPORTED (the group's +0.1R exR keeps the
   exR upper bound above +0.02R).
5. exR point estimates rise by 5–25% under the purge; no sign changes.

## Amendments

All recorded 2026-10-21 before any v2 number was computed. Each resolves an ambiguity in the most conservative way; no rule,
threshold or prediction above is changed.

- **A1 Base is not purged.** "base = symbol × half-year rate as before" is read literally: the forward purge applies to the
  take-all pool behind exR only. An unpurged base contains part of a real edge, which lowers δ, so this can only make SUPPORTED
  harder.
- **A2 Bootstrap machinery is each implementation's own.** Original: `wk_boot_mean`, 5,000 resamples, seed 0 for CIs and se;
  p = share of resampled means <= 0, seed-median over seeds 0–19. Clean room: `core.boot_means`, 2,000 resamples, seed 1 for
  CIs and se; p = `core.pval` (seeds 100–119, 1,000 resamples). Both p values are floored at 1/B (larger p = conservative).
- **A3 Bias ratio for MDE80.** Per hold (20 / 5 sessions): the lower of the LONG and SHORT pooled v2 ratios, pooled = sum of
  measured ÷ sum of true over the planted settings with a true edge >= +0.20R (where the ratio is not dominated by noise).
  The lower ratio gives the larger MDE.
- **A4 WRC size criterion** is applied to the 88-cell family WRC AND to each arm's WRC (A, B, C); all four must lie in
  2.5–7.5%. The number of placebo families is raised from 200 to **400** so the Monte Carlo error of a 5% rate (±1.1pp) is
  below the band's half-width. Decided before running.
- **A5 Purge window** in sessions (bar index): [i_e, i_e + H], H = the cell's hold (20 for arms A/B, 5 for C); a cell is
  pattern × side × context × hold; the window set is the union over the cell's events, per panel. Pool bars of every side are
  removed for those sessions (only the cell's side is used for its control).
- **A6 Event set fixed by v1.** n and the direction leg use the v1 event rows in both implementations; an event whose purged
  control cell falls below 5 bars keeps its direction row and loses only its exR (the original's convention; the clean room's
  own rule drops such events entirely, which would let the purge change n).
- **A7 "Candlesticks pooled"** = all raw-context arm-C events pooled, each with its own cell's purged control; MDE80 from the
  week bootstrap of the pooled mean.
- **A8 Calibration replications** as in [[planted-signal-test]]: placebo 200 per (n, side, hold); planted 200 (20 sessions) /
  100 (5 sessions) per setting, same seeds; families 400 (A4).
- **A9 Holdout:** development only in this step. For any v2 SUPPORTED cell the report states whether the unchanged holdout rule
  (wide-panel exR of the same sign, scored under v2) would open it; nothing after 2025-12-28 is read.
- **A10 Single-cell calibration:** the Holm family of a single placebo / planted cell is that cell (Holm p = p).

## Results

Run: `python3 ml-training/verdict_v2.py calibrate` then `apply`. Outputs `ml-training/flow_data/verdict_v2_{calibration,apply}.txt`,
`verdict_v2_{placebo,planted,family,original_cells}.csv`, `cleanroom_v2_cells.csv`. Parity before any verdict: with the purge
off, the v2 control tables reproduce `SR.attach`'s control mean and base exactly on all 155,221 + 69,305 original events, and the
v1 scoring reproduces both published runs verdict for verdict (original: A 1 SUPPORTED, B 1 / C 1 NOT SUPPORTED, WRC p
0.408 / 0.176 / 0.040; clean room: IHS_L, TTOP_L, TBOT_L SUPPORTED, 3 NOT SUPPORTED in C, WRC A 0.004).

### Calibration (original pipeline, long panel, the planted-signal draws) — PASS

| criterion | required | v2 | (v1 for reference) |
|---|---|---|---|
| placebo SUPPORTED, worst of 12 (n, side, hold) settings | <= 5% | **1.0%** (5s LONG n=100; 0% in 10 of 12) | 3.5% |
| WRC size, 400 families: 88-cell / A / B / C | 2.5–7.5% each | **3.75% / 4.25% / 3.75% / 6.0%** | 2.5 / 4.0 / 3.0 / 5.5% (200) |
| P(>= 1 SUPPORTED cell) in an 88-cell no-edge family | — | **0.7%** (arm A alone 0.5%) | 26.5% (12%) |
| placebo NOT SUPPORTED on a true-zero edge | — | 2–9% on every setting, LONG included | 0% on 20s LONG |
| bias ratio, measured ÷ true (sizes >= +0.20R) | — | 20s **0.91 / 0.92** (S / L); 5s **0.96 / 0.99** | 0.77 / 0.77; 0.88 / 0.90 |

MDE80 divisor (A3): 0.912 (20 sessions), 0.963 (5 sessions).

**Detection, whole v2 rule (smallest true edge SUPPORTED >= 80%), n = 100 / 300 / 800:**

| | v2 | v1 |
|---|---|---|
| 20 sessions LONG | 0.76 / 0.51 / **0.45R** | 0.57 / 0.30 / 0.19R |
| 20 sessions SHORT | 0.64 / 0.43 / **0.34R** | 0.71 / 0.61 / 0.46R |
| 5 sessions LONG | 0.42 / 0.28 / 0.19R | 0.29 / 0.18 / 0.10R |
| 5 sessions SHORT | 0.39 / 0.26 / 0.19R | 0.45 / 0.37 / 0.28R |

v2 is symmetric and its false-positive rate falls by an order of magnitude at the family level, at the price of LONG power: the
δ leg now binds on both sides. A planted drift worth +0.30R moves P(correct) only ~+8pp (LONG) / +10pp (SHORT) over 20 sessions,
so the δ CI must clear +5pp with a +8pp point estimate. The exR leg with Holm alone reaches 80% at about 0.30R / 0.20R
(n = 300 / 800) on 20 sessions.

### Application, development only

**Verdict counts, long panel (v1 → v2):**

| | arm | v1 | v2 | WRC p v1 → v2 |
|---|---|---|---|---|
| original | A patterns (14) | 1 SUPPORTED, 13 INC | 14 INC | 0.408 → 0.387 |
| original | B Grimes / Anti / streaks (10) | 1 NOT SUP, 9 INC | **3 NOT SUP**, 7 INC | 0.176 → 0.533 |
| original | C candlesticks (64) | 1 NOT SUP, 63 INC | **2 NOT SUP**, 62 INC | 0.040 → 0.090 |
| clean room | A patterns (14 judged) | 3 SUPPORTED, 11 INC | 14 INC | **0.004 → 0.047** |
| clean room | B (6 judged) | 6 INC | **1 NOT SUP**, 5 INC | 0.856 → 0.793 |
| clean room | C (47 judged) | 3 NOT SUP, 44 INC | **6 NOT SUP**, 41 INC | 0.542 → 0.554 |

No cell moved from v1 NOT SUPPORTED to anything else; every v1 SUPPORTED became INCONCLUSIVE. **No holdout opens** (A9).

**Every SUPPORTED / NOT SUPPORTED cell under either rule** (δ = P − base; exR under v2 is forward-purged):

| impl | cell | n | δ [CI] | exR v1 | exR v2 [CI] | Holm p | v1 | v2 |
|---|---|---|---|---|---|---|---|---|
| orig | broadening bottom LONG | 773 | +0.084 [+0.038, +0.128] | +0.142 | +0.243 [+0.084, +0.408] | 0.021 | SUPPORTED | INCONCLUSIVE (δ leg) |
| orig | Grimes SHORT | 1,812 | −0.098 [−0.138, −0.058] | −0.217 | −0.299 [−0.402, −0.192] | 1.00 | NOT SUP | NOT SUP |
| orig | Grimes LONG | 2,731 | −0.087 [−0.111, −0.061] | −0.195 | −0.319 [−0.406, −0.232] | 1.00 | INC | **NOT SUP** |
| orig | streak of 3 SHORT | 1,787 | −0.062 [−0.094, −0.030] | −0.038 | −0.138 [−0.246, −0.025] | 1.00 | INC | **NOT SUP** |
| orig | falling window SHORT, ctx | 1,787 | −0.084 [−0.134, −0.031] | −0.089 | −0.129 [−0.219, −0.037] | 1.00 | NOT SUP | NOT SUP |
| orig | falling window SHORT, raw | 9,514 | −0.025 [−0.051, +0.001] | −0.020 | −0.045 [−0.098, +0.011] | 1.00 | INC | **NOT SUP** |
| clean | IHS_L | 654 | +0.013 [−0.024, +0.050] | +0.143 | +0.128 [+0.003, +0.248] | 0.234 | SUPPORTED | INCONCLUSIVE (δ, Holm) |
| clean | TTOP_L | 531 | +0.070 [+0.026, +0.113] | +0.184 | +0.194 [+0.058, +0.327] | 0.042 | SUPPORTED | INCONCLUSIVE (δ leg) |
| clean | TBOT_L | 247 | +0.019 [−0.039, +0.079] | +0.171 | +0.153 [−0.061, +0.358] | 0.886 | SUPPORTED | INCONCLUSIVE (all legs) |
| clean | STREAK3_L | 302 | −0.119 [−0.180, −0.063] | −0.127 | −0.302 [−0.493, −0.104] | 1.00 | INC | **NOT SUP** |
| clean | ENGULF_BEAR raw | 8,302 | −0.006 [−0.025, +0.013] | −0.008 | −0.027 [−0.061, +0.008] | 1.00 | INC | **NOT SUP** |
| clean | FALLING_WINDOW ctx | 485 | −0.076 [−0.145, −0.003] | −0.122 | −0.188 [−0.272, −0.102] | 1.00 | NOT SUP | NOT SUP |
| clean | FALLING_WINDOW raw | 4,128 | −0.028 [−0.061, +0.003] | −0.018 | −0.047 [−0.098, +0.002] | 1.00 | INC | **NOT SUP** |
| clean | MARUBOZU_B ctx | 409 | −0.052 [−0.107, +0.005] | −0.100 | −0.134 [−0.240, −0.024] | 1.00 | NOT SUP | NOT SUP |
| clean | RISING_WINDOW ctx | 944 | −0.050 [−0.087, −0.011] | −0.069 | −0.097 [−0.166, −0.033] | 1.00 | INC | **NOT SUP** |
| clean | SHOOTSTAR raw | 7,630 | −0.012 [−0.031, +0.008] | −0.018 | −0.018 [−0.052, +0.016] | 1.00 | NOT SUP | NOT SUP |

**MDE80 (exR-leg detection limit = 2.80 se / ratio) for the headline cells:**

| cell | original: n, MDE80 | clean room: n, MDE80 |
|---|---|---|
| broadening bottom LONG | 773, **0.25R** | BBOT_L 226, 0.33R |
| inverse H&S LONG | 1,054, 0.19R | IHS_L 654, 0.19R |
| triangle bottom LONG / SHORT | 639, 0.24R / 147, 0.79R | TBOT_L 247, 0.33R / TBOT_S 520, 0.21R |
| triangle top LONG / SHORT | 158, 0.44R / 443, 0.33R | TTOP_L 531, 0.21R / TTOP_S 194, 0.33R |
| Grimes LONG / SHORT | 2,731, 0.14R / 1,812, 0.17R | 104, 0.43R / 68, 0.49R |
| candlesticks pooled (raw cells, 5 sessions) | 55,337, exR +0.033 [+0.021, +0.046], **0.019R** | 90,905, exR +0.003 [−0.004, +0.011], **0.011R** |

(MDE80 ranges by arm — original A 0.18–0.79R, B 0.13–1.60R, C 0.05–0.53R; clean room A 0.19–0.41R, B 0.11–0.49R, C 0.04–0.41R.)

**Read MDE80 as the exR leg's limit, not the rule's.** It is what the formula pre-declared here measures, and it is what
"no edge larger than MDE80" can honestly mean: an excess R of that size would have put the exR CI above zero 80% of the time.
The whole rule needs the δ leg too, and the calibration above shows its 80% limit on 20-session cells is 0.34–0.45R at
n = 800 and 0.43–0.51R at n = 300 — about twice the cell MDE80s. The book should cite the calibrated table when it says what
the *verdict* would have caught.

**Two things the purge does on real patterns that the planted test could not show:**
1. **It thins the exR leg.** Share of direction-judged events with a valid control cell: original A 0.75 → 0.63, B 0.62 → 0.34,
   C 0.70 → 0.58 (clean room A 0.80, B 0.54, C 0.85 of v1 rows keep an exR). Frequent cells (the Anti, windows) purge most of
   their own symbol's pool; events in sparse momentum bins drop below 5 control bars. The δ leg keeps every event (A6).
2. **It moves exR in both directions, not only up.** Median v2 ÷ v1 (cells with |v1| > 0.02R): original 1.29 (A 1.38, B 1.38,
   C 1.21); clean room 1.15 overall but **0.46 on arm A**. 11 of 88 original and 9 of 67 clean-room cells changed sign — every one
   with a CI spanning zero (largest: clean DBOT_L +0.052 → −0.105 [−0.275, +0.072]; original triangle top LONG +0.026 → −0.127).
   A real pattern's aftermath is not the random-bar aftermath the planted test removed; for breakout patterns the purged bars
   are themselves post-breakout bars.

### Predictions

1. **Half held.** Calibration passed with placebo SUPPORTED <= 1.0% (held, under 3%). Bias ratio 0.91–0.92 at 20 sessions (inside
   0.85–0.95) but **0.96–0.99 at 5 sessions (above it)**: on short holds almost no pre-event dilution remains.
2. **Held.** Zero SUPPORTED in either implementation. The broadening bottom fails the δ leg (+8.4pp, lower bound +3.8pp), as
   predicted, though its purged exR (+0.243) and Holm p (0.021) pass; IHS_L fails δ (+1.3pp) and Holm (0.234); TTOP_L fails δ
   (lower bound +2.6pp; Holm 0.042 passes); TBOT_L fails all three.
3. **Held.** Grimes LONG (original) is NOT SUPPORTED: δ −8.7pp [−11.1, −6.1], exR upper bound −0.232R.
4. **Held for chart patterns, with a qualification.** SHORT NOT SUPPORTED cells: original 2 → 4, clean room 3 → 5. No arm-A
   pattern cell reached NOT SUPPORTED in either implementation. LONG non-pattern cells did (Grimes LONG, STREAK3_L, rising window
   in context) — reachable now, unreachable under v1.
5. **Failed.** exR rose 29% at the median in the original (above 5–25%), 15% in the clean room but fell by half on its arm A, and
   20 cells changed sign (all with CIs spanning zero).
