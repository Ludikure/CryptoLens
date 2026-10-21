# Clean-room replication — results

Built only from prereg.md + SPEC_SUPPLEMENT.md + published definitions; design frozen in DESIGN.md before any result.
Code: core.py (data, ATR, simulator, pool, bootstrap, Holm, WRC), detect.py (all detectors), run.py (events + pool),
analyze.py (cells/verdicts), a1.py, placebo.py (diagnostic), holdout.py. Raw outputs in out/.

Panels: long 62 symbols (rule gives 62, not the stated 63), wide 69. Development to 2025-12-28.
Simulator: vectorised == bar-by-bar reference on 11,955 random rows, max |Δ| = 0 (out/simcheck.txt).

## Verdict counts (long panel; n/j = fewer than 50 events or 30 weeks)

| arm | cells | SUPPORTED | NOT SUPPORTED | INCONCLUSIVE | n/j | WRC p (max cell exR) |
|---|---|---|---|---|---|---|
| A patterns | 15 | 3 (IHS_L, TTOP_L, TBOT_L) | 0 | 11 | 1 (FLAG_L, 7 events) | **0.0045** (max = BTOP_S +0.298R) |
| B Grimes/Anti/streaks | 10 (STREAK5_S: 0 events) | 0 | 0 | 6 | 3 + 1 empty | 0.856 |
| C candlesticks | 60 (ABANDBABY_BEAR ctx: 0 events) | 0 | 3 | 44 | 12 + 1 empty | 0.542 |

SUPPORTED cells (rule as written: P CI-lo > 0.55 and exR CI-lo > 0):

| cell | n / weeks | P [CI] | base | exR [CI] | Holm | 2009-19 / 2020-25 exR | wide panel exR [CI] | status |
|---|---|---|---|---|---|---|---|---|
| IHS_L | 654 / 416 | 0.612 [0.573, 0.652] | 0.599 | +0.143 [+0.046, +0.241] | 0.024 | +0.126 / +0.182 | +0.068 [−0.111, +0.240] (282) | SUPPORTED, replicated (sign) |
| TTOP_L (triangle, upside break) | 531 / 346 | 0.625 [0.576, 0.670] | 0.555 | +0.184 [+0.072, +0.297] | 0.013 | +0.120 / +0.294 | +0.139 [−0.041, +0.313] (258) | SUPPORTED, replicated (sign) |
| TBOT_L (triangle, upside break) | 247 / 200 | 0.628 [0.569, 0.686] | 0.608 | +0.171 [+0.010, +0.330] | 0.231 (fails Holm) | +0.086 / +0.287 | −0.019 [−0.256, +0.241] (119) | SUPPORTED-unreplicated, holdout shut |

Important qualifier: all three are LONG cells, where the base rate at 20 sessions is already 0.55–0.61 (survivor drift),
so the 0.55 P-bar is nearly free for any LONG cell; P − base is only +1.3pp (IHS_L), +7.0pp (TTOP_L), +2.0pp (TBOT_L).
Read relative to the base, only TTOP_L shows a directional lead; the "SUPPORTED" verdicts rest on the exR side.

Holdout (opened for IHS_L and TTOP_L only; 2025-12-29 → 2026-06-11, most symbols' data end 2026-05-04):
IHS_L 9 events detected, 4 judgeable with a ≥5-bar control cell: P 0.75, exR +0.65 [−0.26, +1.72];
TTOP_L 10 detected, 2 judgeable: exR −0.81. **Unjudgeable — far under 50 events / 30 weeks.**

Diagnostic (not pre-declared, labelled): arm A's exR is positive on BOTH sides (LONG pooled +0.112 [+0.051, +0.174],
SHORT +0.055 [−0.012, +0.123]); BTOP_S is +0.298 with P at base. Shifting every A event +40 sessions gives exR −0.013
(LONG) / −0.011 (SHORT), so the pool/control machinery is unbiased; I found no look-ahead in the detector (detection uses
only bars ≤ window end, extrema ≥ 3 sessions before it, breakout ≥ detection day, entry next open). The two-sided
positive exR looks like a breakout-continuation/path effect beyond the r1/r6 momentum match, not direction at 20 sessions.

## Arm B — Grimes

GRIMES_L exR −0.102 [−0.308, +0.133], n 104 (86 weeks), P20 0.596 vs base 0.620 (P5 0.471 vs 0.569, P10 0.490 vs 0.588).
GRIMES_S exR −0.044 [−0.279, +0.206], n 68 (62 weeks), P20 0.441 vs 0.499. Both INCONCLUSIVE (small n), both negative
point estimates; wide panel −0.095 / −0.095. Anti: L +0.020 [−0.029, +0.071], S +0.035 [−0.012, +0.086]. Streaks: STREAK3_L
−0.127 [−0.269, +0.009]; 4- and 5-bar streaks too rare under my strong-bar definition (35, 19, 3 events) to judge.

## Arm C — candlesticks

Event-weighted P(correct) at 5 sessions, raw cells: 0.5015 (base 0.5030, exR +0.005, n 107,842); 1 session 0.493,
10 sessions 0.500. Gap patterns raw: P 0.503 vs base 0.521 (P − base −1.8pp, exR −0.001) — no better than gapless
(P − base +0.1pp, exR +0.006). Context cells: gapless P − base +3.2pp, exR +0.039; gap −4.9pp, exR −0.072.
Judged-cell range: P 0.38–0.59, exR −0.122 to +0.091. NOT SUPPORTED: FALLING_WINDOW|ctx (−0.122), MARUBOZU_B|ctx (−0.100),
SHOOTSTAR|raw (−0.018). Best exR: DRAGONFLY|ctx +0.091 [+0.015, +0.166], INVHAMMER|ctx +0.075 [+0.020, +0.140],
TWEEZER_BOT|ctx +0.075, ENGULF_BULL|ctx +0.068 — each fails the P bar (CI-lo < 0.55) and Holm (≥ 0.33).

## A1 (descriptive)

Pattern ÷ same-momentum random day (mean ultimate move): **0.92–1.15** across the 14 patterns with n ≥ 194 (FLAG_L 0.96 on 7);
failure-rate ratio 0.82–1.16. Pattern ÷ pattern-free 20-session breakout: **1.06–1.41** (move), 0.54–1.04 (failure).
So patterns look like an average day in the same momentum state, and somewhat better than a bare 20-day breakout
(note the breakout control is not momentum-matched, only symbol × half-year).

## Per-cell tables

### Arm A (long panel; judged at 20 sessions)

| cell | n | weeks | P(correct) [95% CI] | base | exR [95% CI] | p | Holm | verdict | 2009-19 exR (n) | 2020-25 exR (n) | wide exR [CI] (n) |
|---|---|---|---|---|---|---|---|---|---|---|---|
| BBOT_L | 226 | 172 | 0.571 [0.508, 0.636] | 0.593 | 0.132 [-0.018, 0.291] | 0.044 | 0.440 | INCONCLUSIVE | 0.237 (149) | -0.071 (77) | 0.168 [-0.039, 0.361] (103) |
| BTOP_S | 176 | 147 | 0.511 [0.429, 0.590] | 0.467 | 0.298 [0.123, 0.491] | 0.000 | 0.000 | INCONCLUSIVE | 0.163 (123) | 0.611 (53) | 0.074 [-0.147, 0.300] (80) |
| DBOT_L | 361 | 262 | 0.582 [0.524, 0.638] | 0.631 | 0.052 [-0.075, 0.180] | 0.221 | 1.000 | INCONCLUSIVE | 0.104 (275) | -0.114 (86) | 0.210 [0.010, 0.423] (142) |
| DTOP_S | 193 | 148 | 0.482 [0.407, 0.555] | 0.507 | 0.108 [-0.054, 0.272] | 0.089 | 0.636 | INCONCLUSIVE | 0.050 (125) | 0.214 (68) | 0.241 [0.017, 0.467] (91) |
| FLAG_L | 7 | 7 | 0.714 [0.286, 1.000] | 0.645 | -0.129 [-0.718, 0.419] | 0.659 |  | n/j | -0.475 (4) | 0.332 (3) |  |
| HS_S | 552 | 360 | 0.406 [0.359, 0.452] | 0.455 | -0.016 [-0.116, 0.079] | 0.629 | 1.000 | INCONCLUSIVE | -0.005 (368) | -0.037 (184) |  |
| IHS_L | 654 | 416 | 0.612 [0.573, 0.652] | 0.599 | 0.143 [0.046, 0.241] | 0.002 | 0.024 | SUPPORTED | 0.126 (457) | 0.182 (197) | 0.068 [-0.111, 0.240] (282) |
| RBOT_L | 490 | 314 | 0.580 [0.534, 0.624] | 0.608 | 0.033 [-0.078, 0.139] | 0.278 | 1.000 | INCONCLUSIVE | 0.064 (367) | -0.059 (123) | -0.000 [-0.226, 0.212] (139) |
| RBOT_S | 349 | 235 | 0.487 [0.433, 0.543] | 0.473 | 0.089 [-0.038, 0.216] | 0.080 | 0.636 | INCONCLUSIVE | 0.013 (250) | 0.279 (99) | 0.101 [-0.123, 0.324] (92) |
| RTOP_L | 571 | 370 | 0.606 [0.566, 0.648] | 0.634 | 0.084 [-0.020, 0.185] | 0.050 | 0.446 | INCONCLUSIVE | 0.056 (444) | 0.181 (127) | -0.082 [-0.250, 0.076] (185) |
| RTOP_S | 452 | 303 | 0.462 [0.415, 0.511] | 0.446 | 0.080 [-0.027, 0.197] | 0.082 | 0.636 | INCONCLUSIVE | 0.079 (323) | 0.082 (129) | 0.051 [-0.174, 0.275] (111) |
| TBOT_L | 247 | 200 | 0.628 [0.569, 0.686] | 0.608 | 0.171 [0.010, 0.330] | 0.021 | 0.231 | SUPPORTED | 0.086 (143) | 0.287 (104) | -0.019 [-0.256, 0.241] (119) |
| TBOT_S | 520 | 348 | 0.415 [0.369, 0.461] | 0.415 | 0.026 [-0.078, 0.128] | 0.312 | 1.000 | INCONCLUSIVE | 0.126 (340) | -0.164 (180) | 0.166 [0.003, 0.340] (222) |
| TTOP_L | 531 | 346 | 0.625 [0.576, 0.670] | 0.555 | 0.184 [0.072, 0.297] | 0.001 | 0.013 | SUPPORTED | 0.120 (335) | 0.294 (196) | 0.139 [-0.041, 0.313] (258) |
| TTOP_S | 194 | 153 | 0.402 [0.332, 0.479] | 0.482 | -0.051 [-0.223, 0.142] | 0.721 | 1.000 | INCONCLUSIVE | -0.107 (117) | 0.034 (77) |  |

### Arm B (long panel; judged at 20 sessions)

| cell | n | weeks | P(correct) [95% CI] | base | exR [95% CI] | p | Holm | verdict | 2009-19 exR (n) | 2020-25 exR (n) | wide exR [CI] (n) |
|---|---|---|---|---|---|---|---|---|---|---|---|
| ANTI_L | 6443 | 814 | 0.568 [0.545, 0.590] | 0.572 | 0.020 [-0.029, 0.071] | 0.222 | 1.000 | INCONCLUSIVE | 0.015 (4029) | 0.029 (2414) | 0.066 [-0.022, 0.153] (2922) |
| ANTI_S | 6894 | 815 | 0.428 [0.408, 0.449] | 0.414 | 0.035 [-0.012, 0.086] | 0.077 | 0.462 | INCONCLUSIVE | 0.043 (4418) | 0.021 (2476) | 0.057 [-0.015, 0.133] (3199) |
| GRIMES_L | 104 | 86 | 0.596 [0.505, 0.699] | 0.620 | -0.102 [-0.308, 0.133] | 0.808 | 1.000 | INCONCLUSIVE | -0.086 (79) | -0.154 (25) |  |
| GRIMES_S | 68 | 62 | 0.441 [0.319, 0.556] | 0.499 | -0.044 [-0.279, 0.206] | 0.649 | 1.000 | INCONCLUSIVE | 0.073 (42) | -0.233 (26) |  |
| STREAK3_L | 302 | 203 | 0.497 [0.431, 0.556] | 0.615 | -0.127 [-0.269, 0.009] | 0.961 | 1.000 | INCONCLUSIVE | -0.191 (197) | -0.008 (105) |  |
| STREAK3_S | 190 | 138 | 0.421 [0.335, 0.503] | 0.499 | -0.046 [-0.202, 0.128] | 0.721 | 1.000 | INCONCLUSIVE | -0.177 (129) | 0.229 (61) |  |
| STREAK4_L | 35 | 32 | 0.514 [0.351, 0.676] | 0.632 | -0.110 [-0.454, 0.248] | 0.727 |  | n/j | -0.128 (23) | -0.076 (12) |  |
| STREAK4_S | 19 | 18 | 0.421 [0.211, 0.632] | 0.530 | 0.081 [-0.290, 0.468] | 0.355 |  | n/j | 0.137 (8) | 0.041 (11) | -0.006 [-0.815, 0.864] (7) |
| STREAK5_L | 3 | 3 | 1.000 [1.000, 1.000] | 0.643 | -0.458 [-2.176, 0.421] | 0.702 |  | n/j | -0.897 (2) |  (1) |  |

### Arm C (long panel; judged at 5 sessions)

| cell | n | weeks | P(correct) [95% CI] | base | exR [95% CI] | p | Holm | verdict | 2009-19 exR (n) | 2020-25 exR (n) | wide exR [CI] (n) |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 3CROWS ctx | 3 | 3 | 0.000 [0.000, 0.000] | 0.443 | -0.549 [-1.226, -0.073] | 1.000 |  | n/j | -0.786 (2) |  (1) |  |
| 3CROWS raw | 13 | 11 | 0.538 [0.273, 0.769] | 0.501 | 0.074 [-0.290, 0.414] | 0.324 |  | n/j | -0.255 (6) | 0.355 (7) | 0.498 [-0.045, 0.834] (5) |
| 3SOLDIERS ctx | 2 | 2 | 0.000 [0.000, 0.000] | 0.490 | -0.346 [-0.495, -0.197] | 1.000 |  | n/j |  (1) |  (1) |  |
| 3SOLDIERS raw | 17 | 17 | 0.529 [0.294, 0.765] | 0.550 | -0.034 [-0.280, 0.216] | 0.610 |  | n/j | 0.104 (13) | -0.482 (4) |  |
| ABANDBABY_BEAR raw | 3 | 3 | 0.667 [0.000, 1.000] | 0.450 | -0.215 [-0.574, 0.045] | 0.963 |  | n/j | -0.035 (2) |  (1) |  |
| ABANDBABY_BULL ctx | 0 | 0 |  [, ] |  |  [, ] |  |  | n/j |  (0) |  (0) |  |
| ABANDBABY_BULL raw | 4 | 4 | 0.500 [0.000, 1.000] | 0.469 | 0.256 [-0.147, 0.927] | 0.310 |  | n/j | -0.072 (3) |  (1) | -0.124 [-0.709, 0.733] (3) |
| DARKCLOUD ctx | 165 | 125 | 0.382 [0.305, 0.463] | 0.409 | -0.017 [-0.115, 0.088] | 0.637 | 1.000 | INCONCLUSIVE | 0.014 (104) | -0.068 (61) |  |
| DARKCLOUD raw | 895 | 460 | 0.409 [0.367, 0.450] | 0.450 | -0.031 [-0.089, 0.029] | 0.845 | 1.000 | INCONCLUSIVE | -0.040 (561) | -0.017 (334) |  |
| DOWNTASUKI ctx | 32 | 29 | 0.438 [0.258, 0.613] | 0.462 | -0.080 [-0.329, 0.194] | 0.727 |  | n/j | -0.064 (15) | -0.095 (17) |  |
| DOWNTASUKI raw | 247 | 168 | 0.425 [0.351, 0.500] | 0.458 | -0.055 [-0.158, 0.060] | 0.838 | 1.000 | INCONCLUSIVE | -0.103 (133) | 0.002 (114) |  |
| DRAGONFLY ctx | 387 | 257 | 0.535 [0.478, 0.592] | 0.507 | 0.091 [0.015, 0.166] | 0.012 | 0.516 | INCONCLUSIVE | 0.102 (233) | 0.074 (154) | 0.003 [-0.102, 0.110] (193) |
| DRAGONFLY raw | 3236 | 772 | 0.546 [0.523, 0.568] | 0.549 | 0.007 [-0.025, 0.038] | 0.316 | 1.000 | INCONCLUSIVE | -0.001 (2102) | 0.023 (1134) | -0.008 [-0.054, 0.037] (1403) |
| ENGULF_BEAR ctx | 1730 | 608 | 0.460 [0.430, 0.490] | 0.427 | 0.040 [-0.005, 0.086] | 0.043 | 1.000 | INCONCLUSIVE | 0.042 (1136) | 0.034 (594) | 0.028 [-0.027, 0.080] (713) |
| ENGULF_BEAR raw | 8302 | 848 | 0.449 [0.430, 0.469] | 0.456 | -0.008 [-0.036, 0.021] | 0.711 | 1.000 | INCONCLUSIVE | -0.004 (5260) | -0.014 (3042) |  |
| ENGULF_BULL ctx | 854 | 411 | 0.567 [0.522, 0.611] | 0.508 | 0.068 [0.008, 0.127] | 0.014 | 0.588 | INCONCLUSIVE | 0.080 (525) | 0.049 (329) | 0.058 [-0.018, 0.138] (402) |
| ENGULF_BULL raw | 7414 | 846 | 0.558 [0.539, 0.577] | 0.550 | 0.008 [-0.020, 0.035] | 0.275 | 1.000 | INCONCLUSIVE | 0.003 (4774) | 0.018 (2640) | 0.011 [-0.030, 0.052] (3471) |
| EVESTAR_GAP ctx | 124 | 106 | 0.452 [0.358, 0.542] | 0.423 | -0.003 [-0.123, 0.120] | 0.512 | 1.000 | INCONCLUSIVE | -0.078 (75) | 0.112 (49) |  |
| EVESTAR_GAP raw | 693 | 418 | 0.462 [0.422, 0.503] | 0.455 | -0.013 [-0.070, 0.042] | 0.667 | 1.000 | INCONCLUSIVE | -0.011 (449) | -0.015 (244) |  |
| EVESTAR ctx | 998 | 456 | 0.465 [0.431, 0.504] | 0.432 | 0.046 [-0.002, 0.099] | 0.039 | 1.000 | INCONCLUSIVE | 0.039 (671) | 0.059 (327) | 0.050 [-0.031, 0.134] (389) |
| EVESTAR raw | 4891 | 823 | 0.459 [0.434, 0.482] | 0.456 | 0.011 [-0.025, 0.050] | 0.276 | 1.000 | INCONCLUSIVE | 0.014 (3171) | 0.006 (1720) | 0.011 [-0.040, 0.069] (2238) |
| FALLING3 ctx | 8 | 8 | 0.750 [0.375, 1.000] | 0.491 | 0.021 [-0.411, 0.424] | 0.452 |  | n/j | 0.045 (4) | -0.004 (4) |  [, ] (1) |
| FALLING3 raw | 51 | 45 | 0.529 [0.392, 0.673] | 0.461 | 0.025 [-0.199, 0.241] | 0.414 | 1.000 | INCONCLUSIVE | -0.016 (36) | 0.124 (15) | 0.174 [-0.234, 0.556] (14) |
| FALLING_WINDOW ctx | 485 | 233 | 0.431 [0.363, 0.503] | 0.507 | -0.122 [-0.194, -0.051] | 1.000 | 1.000 | NOT SUPPORTED | -0.116 (280) | -0.131 (205) |  |
| FALLING_WINDOW raw | 4128 | 732 | 0.446 [0.413, 0.476] | 0.474 | -0.018 [-0.063, 0.026] | 0.798 | 1.000 | INCONCLUSIVE | -0.004 (2442) | -0.039 (1686) |  |
| GRAVESTONE ctx | 530 | 325 | 0.434 [0.391, 0.477] | 0.424 | 0.007 [-0.056, 0.071] | 0.411 | 1.000 | INCONCLUSIVE | 0.009 (330) | 0.004 (200) | -0.003 [-0.086, 0.080] (263) |
| GRAVESTONE raw | 2707 | 762 | 0.441 [0.415, 0.468] | 0.453 | -0.008 [-0.048, 0.034] | 0.644 | 1.000 | INCONCLUSIVE | -0.012 (1747) | -0.000 (960) |  |
| HAMMER ctx | 1155 | 491 | 0.528 [0.487, 0.566] | 0.509 | 0.057 [-0.001, 0.112] | 0.026 | 1.000 | INCONCLUSIVE | 0.059 (668) | 0.054 (487) | 0.019 [-0.066, 0.102] (576) |
| HAMMER raw | 9186 | 851 | 0.541 [0.523, 0.558] | 0.549 | 0.004 [-0.021, 0.029] | 0.372 | 1.000 | INCONCLUSIVE | 0.005 (5890) | 0.003 (3296) | -0.004 [-0.044, 0.037] (4160) |
| HANGMAN ctx | 2087 | 608 | 0.469 [0.441, 0.496] | 0.424 | 0.021 [-0.017, 0.060] | 0.139 | 1.000 | INCONCLUSIVE | 0.005 (1426) | 0.057 (661) | 0.007 [-0.052, 0.072] (885) |
| HANGMAN raw | 9286 | 851 | 0.460 [0.441, 0.477] | 0.449 | 0.001 [-0.025, 0.027] | 0.473 | 1.000 | INCONCLUSIVE | -0.002 (5993) | 0.006 (3293) | 0.008 [-0.032, 0.050] (4229) |
| HARAMI_BEAR ctx | 930 | 474 | 0.446 [0.411, 0.485] | 0.419 | 0.059 [0.007, 0.112] | 0.010 | 0.440 | INCONCLUSIVE | 0.049 (629) | 0.080 (301) | 0.052 [-0.047, 0.164] (360) |
| HARAMI_BEAR raw | 4981 | 829 | 0.458 [0.435, 0.479] | 0.448 | 0.030 [-0.004, 0.065] | 0.041 | 1.000 | INCONCLUSIVE | 0.028 (3244) | 0.035 (1737) | 0.053 [0.002, 0.106] (2194) |
| HARAMI_BULL ctx | 629 | 331 | 0.552 [0.502, 0.601] | 0.502 | 0.064 [-0.019, 0.145] | 0.064 | 1.000 | INCONCLUSIVE | 0.096 (384) | 0.012 (245) | 0.138 [0.023, 0.244] (306) |
| HARAMI_BULL raw | 5587 | 832 | 0.553 [0.530, 0.574] | 0.541 | 0.022 [-0.012, 0.055] | 0.099 | 1.000 | INCONCLUSIVE | 0.027 (3539) | 0.013 (2048) | 0.009 [-0.039, 0.054] (2686) |
| INVHAMMER ctx | 1094 | 445 | 0.564 [0.523, 0.609] | 0.504 | 0.075 [0.020, 0.140] | 0.007 | 0.329 | INCONCLUSIVE | 0.090 (688) | 0.051 (406) | 0.059 [-0.017, 0.133] (493) |
| INVHAMMER raw | 7681 | 850 | 0.560 [0.540, 0.580] | 0.544 | 0.016 [-0.014, 0.045] | 0.139 | 1.000 | INCONCLUSIVE | 0.021 (4781) | 0.008 (2900) | 0.022 [-0.015, 0.061] (3498) |
| MARUBOZU_B ctx | 409 | 257 | 0.457 [0.403, 0.516] | 0.509 | -0.100 [-0.182, -0.015] | 0.989 | 1.000 | NOT SUPPORTED | -0.120 (252) | -0.067 (157) |  |
| MARUBOZU_B raw | 2977 | 753 | 0.458 [0.431, 0.485] | 0.472 | -0.005 [-0.041, 0.033] | 0.596 | 1.000 | INCONCLUSIVE | 0.003 (1841) | -0.017 (1136) |  |
| MARUBOZU_W ctx | 668 | 371 | 0.554 [0.511, 0.594] | 0.589 | -0.030 [-0.087, 0.028] | 0.844 | 1.000 | INCONCLUSIVE | -0.010 (459) | -0.075 (209) |  |
| MARUBOZU_W raw | 3495 | 787 | 0.563 [0.539, 0.584] | 0.555 | 0.041 [0.010, 0.071] | 0.008 | 0.368 | INCONCLUSIVE | 0.040 (2214) | 0.043 (1281) | -0.015 [-0.069, 0.034] (1684) |
| MORNSTAR_GAP ctx | 83 | 74 | 0.506 [0.383, 0.619] | 0.508 | 0.057 [-0.102, 0.209] | 0.252 | 1.000 | INCONCLUSIVE | 0.011 (54) | 0.143 (29) | 0.157 [-0.096, 0.434] (36) |
| MORNSTAR_GAP raw | 739 | 430 | 0.507 [0.462, 0.553] | 0.548 | -0.034 [-0.098, 0.032] | 0.845 | 1.000 | INCONCLUSIVE | -0.028 (479) | -0.045 (260) |  |
| MORNSTAR ctx | 761 | 360 | 0.566 [0.517, 0.613] | 0.506 | 0.069 [-0.001, 0.133] | 0.022 | 0.902 | INCONCLUSIVE | 0.057 (470) | 0.088 (291) | 0.065 [-0.049, 0.168] (349) |
| MORNSTAR raw | 5652 | 837 | 0.545 [0.522, 0.567] | 0.548 | 0.002 [-0.029, 0.032] | 0.443 | 1.000 | INCONCLUSIVE | 0.011 (3612) | -0.013 (2040) | -0.006 [-0.054, 0.043] (2727) |
| PIERCING ctx | 85 | 68 | 0.588 [0.469, 0.694] | 0.497 | 0.073 [-0.075, 0.212] | 0.164 | 1.000 | INCONCLUSIVE | 0.092 (53) | 0.040 (32) | 0.222 [0.010, 0.430] (39) |
| PIERCING raw | 716 | 387 | 0.536 [0.486, 0.583] | 0.541 | 0.002 [-0.062, 0.065] | 0.477 | 1.000 | INCONCLUSIVE | -0.005 (457) | 0.015 (259) | 0.044 [-0.047, 0.137] (325) |
| RISING3 ctx | 12 | 12 | 0.583 [0.333, 0.833] | 0.586 | 0.088 [-0.340, 0.566] | 0.377 |  | n/j | 0.083 (9) | 0.105 (3) | 0.084 [-0.189, 0.410] (3) |
| RISING3 raw | 45 | 44 | 0.533 [0.364, 0.681] | 0.566 | 0.059 [-0.174, 0.310] | 0.321 |  | n/j | 0.090 (34) | -0.037 (11) | -0.170 [-0.481, 0.111] (12) |
| RISING_WINDOW ctx | 944 | 390 | 0.533 [0.495, 0.572] | 0.582 | -0.069 [-0.118, -0.020] | 0.997 | 1.000 | INCONCLUSIVE | -0.117 (551) | -0.001 (393) |  |
| RISING_WINDOW raw | 6148 | 782 | 0.547 [0.524, 0.572] | 0.558 | 0.016 [-0.015, 0.047] | 0.150 | 1.000 | INCONCLUSIVE | 0.007 (3732) | 0.031 (2416) | 0.027 [-0.023, 0.074] (3013) |
| SHOOTSTAR ctx | 1561 | 582 | 0.443 [0.411, 0.475] | 0.426 | 0.017 [-0.026, 0.062] | 0.233 | 1.000 | INCONCLUSIVE | 0.026 (943) | 0.003 (618) | -0.011 [-0.066, 0.043] (723) |
| SHOOTSTAR raw | 7630 | 849 | 0.442 [0.423, 0.462] | 0.454 | -0.018 [-0.046, 0.014] | 0.872 | 1.000 | NOT SUPPORTED | -0.021 (4759) | -0.013 (2871) |  |
| TWEEZER_BOT ctx | 567 | 344 | 0.566 [0.518, 0.616] | 0.503 | 0.075 [0.015, 0.137] | 0.009 | 0.383 | INCONCLUSIVE | 0.099 (344) | 0.038 (223) | 0.122 [0.038, 0.209] (318) |
| TWEEZER_BOT raw | 5063 | 847 | 0.541 [0.522, 0.561] | 0.544 | 0.004 [-0.025, 0.030] | 0.402 | 1.000 | INCONCLUSIVE | 0.015 (3266) | -0.017 (1797) | 0.020 [-0.022, 0.063] (2398) |
| TWEEZER_TOP ctx | 1232 | 550 | 0.455 [0.423, 0.487] | 0.423 | 0.047 [-0.005, 0.099] | 0.033 | 1.000 | INCONCLUSIVE | 0.064 (846) | 0.009 (386) | 0.020 [-0.039, 0.085] (492) |
| TWEEZER_TOP raw | 5760 | 851 | 0.452 [0.431, 0.471] | 0.451 | 0.003 [-0.024, 0.031] | 0.408 | 1.000 | INCONCLUSIVE | 0.013 (3855) | -0.017 (1905) | 0.001 [-0.038, 0.041] (2491) |
| UPTASUKI ctx | 34 | 30 | 0.500 [0.333, 0.667] | 0.570 | -0.005 [-0.223, 0.230] | 0.520 |  | n/j | 0.105 (20) | -0.162 (14) |  |
| UPTASUKI raw | 295 | 208 | 0.549 [0.479, 0.615] | 0.550 | 0.018 [-0.089, 0.120] | 0.368 | 1.000 | INCONCLUSIVE | -0.019 (182) | 0.078 (113) | -0.074 [-0.216, 0.059] (146) |

### A1 (long panel, descriptive)

| cell | n | mean move | median | fail<5% | ÷ same-momentum day (move / fail) | ÷ pattern-free breakout (move / fail) |
|---|---|---|---|---|---|---|
| BBOT_L | 473 | 0.263 | 0.197 | 0.182 | 0.98 / 1.04 (n 228) | 1.16 / 0.90 (n 426) |
| BTOP_S | 440 | 0.124 | 0.080 | 0.357 | 1.15 / 0.95 (n 177) | 1.41 / 0.70 (n 308) |
| DBOT_L | 804 | 0.246 | 0.193 | 0.169 | 0.97 / 1.16 (n 365) | 1.09 / 0.87 (n 733) |
| DTOP_S | 628 | 0.111 | 0.076 | 0.368 | 1.01 / 0.96 (n 194) | 1.12 / 0.88 (n 479) |
| FLAG_L | 13 | 1.361 | 0.662 | 0.077 | 0.96 / 0.00 (n 7) | 1.63 / 0.34 (n 13) |
| HS_S | 943 | 0.108 | 0.076 | 0.384 | 0.99 / 1.05 (n 552) | 1.22 / 0.76 (n 671) |
| IHS_L | 1077 | 0.250 | 0.198 | 0.161 | 1.00 / 1.00 (n 655) | 1.13 / 0.73 (n 976) |
| RBOT_L | 780 | 0.215 | 0.173 | 0.169 | 0.98 / 0.99 (n 493) | 1.10 / 0.74 (n 708) |
| RBOT_S | 739 | 0.107 | 0.076 | 0.353 | 1.06 / 0.86 (n 349) | 1.28 / 0.62 (n 484) |
| RTOP_L | 968 | 0.226 | 0.178 | 0.174 | 0.98 / 1.14 (n 572) | 1.06 / 0.86 (n 889) |
| RTOP_S | 790 | 0.101 | 0.074 | 0.370 | 1.08 / 0.91 (n 454) | 1.33 / 0.66 (n 527) |
| TBOT_L | 334 | 0.283 | 0.218 | 0.177 | 1.00 / 0.91 (n 248) | 1.16 / 0.60 (n 298) |
| TBOT_S | 788 | 0.110 | 0.075 | 0.383 | 1.02 / 0.99 (n 521) | 1.29 / 0.70 (n 540) |
| TTOP_L | 738 | 0.288 | 0.207 | 0.165 | 1.12 / 0.81 (n 533) | 1.39 / 0.54 (n 633) |
| TTOP_S | 268 | 0.111 | 0.081 | 0.381 | 0.92 / 1.13 (n 194) | 1.07 / 1.04 (n 204) |

## Ambiguities and how I resolved them

1. **Long panel count**: the written rule yields 62 symbols (63 expected); the nearest candidate AVGO starts 2009-08-06.
   Followed the rule; AVGO is in the wide panel (69 instead of 68).
2. **Verdict P-bar is absolute 0.55**, while A2 says "vs the base rate". Applied literally; this makes LONG cells pass the
   P-bar on drift alone. P − base reported beside every cell. Under a base-relative reading none of the three
   SUPPORTED cells except possibly TTOP_L (+7pp) would carry a direction claim.
3. **What p Holm uses** is unspecified: I used the one-sided week-bootstrap p for exR ≤ 0 (seed-median of 20×1,000).
   Holm is reported, not folded into the verdict (TBOT_L would fail it).
4. **Events without a ≥5-bar control cell are dropped** from both direction and R (the supplement's cell needs ≥5 pool
   bars). Symbol × half-year × 7 × 6 bins is thin; breakout days sit in extreme bins, so ~40% of arm-A events are lost
   (e.g. IHS_L 1,077 detected → 654 judged). A1 uses all events.
5. **LMW bandwidth**: CV chose the grid floor (h* = 1), so 0.3·h* < 1 and my pre-stated floor set h = 1.0 sessions. The
   original LMW CV numbers cannot be reproduced on daily single stocks this way; a different bandwidth would change counts.
6. **"Pattern's own side" for triangles/rectangles** (no named direction): both breakouts as separate cells. Broadening
   tops/bottoms taken on their named side only (BTOP SHORT below E4, BBOT LONG above E4). BBOT_L: +0.132 [−0.018, +0.291],
   P 0.571 vs base 0.593 → INCONCLUSIVE (2009-19 +0.237, 2020-25 −0.071; wide +0.168).
7. **Breakout timing**: first close beyond the level within 20 sessions of the last extremum; discarded if it happened
   before the pattern was detectable (detection day = first window that sees all extrema ≥3 sessions old).
8. **Grimes template** is underspecified (pullback length, how "a third of the momentum" is measured, trigger window).
   My choices (DESIGN.md) are strict and produce only 104 / 68 events, so Grimes is under-powered here.
9. **Strong-body streak** threshold not specified; mine (body ≥ 60% of range and ≥ 0.5 ATR) leaves 4- and 5-bar streaks
   almost empty. **High-and-tight flag**: 7 judgeable events (13 detected) — not judgeable.
10. **22-pattern G5 list** not given; I chose 22 TA-Lib/Nison patterns (DESIGN.md). Three white soldiers / crows, rising/
   falling three methods and abandoned babies are near-empty under TA-Lib's very-short-shadow and gap rules on daily bars.
11. **Ultimate move** truncated at the development cut (and at 250 sessions); pool bars near the cut are biased short
   equally for events and controls.
12. Cost charged as 0.05% of entry notional in R; gaps through the target fill at the target (as specified).

## Not implemented / limitations
- Wide panel is reported for positive cells and used for the sign check; sub-periods computed for every cell.
- No bandwidth sensitivity, no alternative Grimes/streak definitions (by design: not tuned).
- Holdout: two cells opened, both unjudgeable on size.
