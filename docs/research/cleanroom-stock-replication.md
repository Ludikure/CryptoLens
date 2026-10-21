# Clean-room replication of the stock study

Status: **RUN 2026-10-20.** Code, DESIGN.md (definitions written before any result) and RESULTS.md: `ml-training/cleanroom_stock/`
(raw outputs, 158 MB, not kept). Checks [[stock-replication]] by rebuilding it from its pre-registration alone.

## How it was run

A separate agent received only the pre-registration as committed at `7581e54` (before the original ran), a supplement giving the
data location and the constants the pre-registration names by code (`SPEC_SUPPLEMENT.md`), and the read-only database. It was
forbidden to read `ml-training/`, `docs/` or git history, and implemented every detector from the published sources
(Lo–Mamaysky–Wang 2000, Bulkowski, Grimes, Nison / TA-Lib). **Not fully blind:** the project's CLAUDE.md, loaded into every
session, names the original headline numbers; the agent was told to ignore them and fixed its definitions first.

## Results against the original

| | original (`29cb8ec`) | clean room |
|---|---|---|
| Nison, 64 / 60 cells | 0 SUPPORTED; event-weighted P ≈ base | 0 SUPPORTED; P 0.5015 vs base 0.5030, exR +0.005 on 107,842 |
| gap patterns | no better than gapless | no better (P − base −1.8pp) |
| Bulkowski A1, pattern ÷ same-momentum day | 0.89–1.13 | 0.92–1.15 |
| Grimes template LONG / SHORT exR | −0.20 / −0.22R (n large) | −0.10 / −0.04R (n 104 / 68, stricter definition) |
| chart patterns SUPPORTED | broadening bottom LONG (+0.14R) | inverse H&S LONG (+0.14R), triangle upside break (+0.18R); broadening bottom INCONCLUSIVE (+0.13R [−0.02, +0.29]) |
| arm A WRC p | 0.41 | 0.0045 |

**What replicates:** candlesticks at chance; pattern moves equal to same-momentum days; Grimes below its control; LONG pattern
breakouts beating the momentum control by ~+0.1R as a group (clean room pooled LONG +0.11R [+0.05, +0.17]; a 40-session shift
of every event erases it, so the control is not biased). **What does not:** which pattern carries it. *The broadening-bottom
SUPPORTED verdict is definition-dependent and is withdrawn as a finding.* The group effect is a hypothesis (breakout continuation
beyond what the one-/six-day momentum match removes) for its own pre-declared test.

## Defects in the shared verdict rule (found independently here and in [[planted-signal-test]])

1. The 0.55 direction bar is absolute; on stocks the 20-session LONG base is 0.55–0.61, so the leg is free for LONG and
   near-unreachable for SHORT.
2. The written long-panel rule gives 62 symbols (AVGO starts 2009-08-06); the original's "63 from 2009-05-26" is imprecise.
