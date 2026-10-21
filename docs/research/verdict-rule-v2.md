# Verdict rule v2: direction judged against the base, Holm in the verdict, forward-purged control

Status: **PRE-DECLARED 2026-10-21, not yet run.** Implementation: `ml-training/verdict_v2.py` (to be written after this commit).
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

(none)

## Results

(not run)
