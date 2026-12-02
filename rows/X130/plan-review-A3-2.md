# X130 Part A3 plan review 2 (rev A3-3)

**Verdict: amend, then implement.** Every finding of review 1 is fixed or acceptably answered.
Review 1's blocker (B1) is fixed: `U_n` takes P-qg's false alarms to 0 in 24 limit-based and
12 refit-based samples. The research's construction and `n = 4000` refits for P-mis and P-qg
reproduce: I checked that the engine matches the refits (correlation 0.92, equal means). The gates
are acceptable as decision rules, and I agree with keeping the stricter caps.

Three things should change before the pilot is declared:

- **M1.** The engine's "P-ok2" uses the true outcome surface as its outcome model. So its
  false-alarm rate says nothing about the real P-ok2, and the family figures that use it should go.
- **M2.** P-ok2 decides most of the risk and 60% of the cost, on 6 samples at `R = 100`. A staged
  run, with the budgeted entry simulations first plus 10 samples per cell, settles it for about
  5 CPU-h beyond the budget.
- **M3.** `passed = None` now means two things. The code renders it as "descriptive" or "no
  registered study licenses a verdict", which is wrong for a test whose readings carry verdicts.

Counts: **0 blockers, 3 majors, 4 minors, 1 nit.**

Reviewer: Opus independent statistical plan review, 2026-12-02. I read:

- `plan-A3.md` rev A3-3 (`638edfc`) in full, its changelog, and the A3-2 remediation table at the
  end of `plan-review-A3-1.md`;
- the binary research: `a3-binary/report.md`, `engine.py`, `run_engine.py`, `refit.py`,
  `frozen_mc.py`, `frozen_decomp.py`, `summarize.py` and `summ2.py`, the `rf_*_4000.jsonl` and
  `frozen_plan.jsonl` files, and `truth_L2.txt`;
- `a3-sketch/rev2/` (`rev2.py`, `pok2.jsonl`);
- in cleverly-tmle `d502d02d`: `RefutationTest.verdict` and `RefutationResult.passed`
  (`refute.py:553-760`), `_refute_summary.py`, and `_learner_assessment.py`'s `_opt_in_reading`.

My new run is P-ok2's direct simulation on the real law L1 at `n = 1000`, 600 draws, seeds from
8,100,000 (`/tmp/claude-0/a3-review2/pok2_direct.py`, `d_*.jsonl`). It took about 20 CPU-minutes,
with threads pinned to 1.

## Review 1's findings

| finding | fixed? | note |
| --- | --- | --- |
| B1 | yes, with m1 below | `U_n` is in all three readings; P-qg had 0 of 24 limit-based and 0 of 12 refit-based confident fails; T4 enumerates. The coverage jitter I proposed double-counts the realized frozen part (m1). |
| M1 | in substance; the evidence is thin (M2) | P-ok2 is declared with entry and caps. Its evidence is 3 + 3 samples at `R = 100`. |
| M2 | yes | Count corrected, stress arm printed, docs and scope claims narrowed. |
| M3 | yes, by another route | `passed` is never `True`, so an inside place can no longer read as a certification. The blind note is an acceptable replacement for withholding. The new tri-state needs wiring (M3 below). |
| M4 | in part, acceptably | The ratio is read against `sqrt(s^2 + U_n)`; P-qg's gap to the real law of 0.03 to 0.05 remains. S6 and the bootstrap route are the right answer. `U_n`'s overstatement now pushes the ratio low (m1). |
| M5 | yes | Pass probabilities per gate and for the family, S3 dropped, and controls (c1) and (c2) that can fail. The leak-control rebuttal is correct: under imputation the leak term is `kappa Cov(g0(1 - g0), taubar0)`, of no fixed sign, as section 7.2's readings of both signs show. |
| m1 to m7, N1 to N5 | yes | The m6 rebuttal is accepted: `RefusalReason` has no data-condition member. |

## Checks that hold

| claim (rev A3-3) | data | holds |
| --- | --- | --- |
| Engine matches refits at `n = 4000`: correlation 0.92, equal means | P-mis: 0.92, means 1.00 / 0.99, `U/s^2` 0.046 / 0.045. P-qg: 0.92, -0.09 / -0.09, 0.044 / 0.045 (my join of `rf_*_4000` with `eng_L2_4000_*`, config `sel_plan`) | yes, for P-mis and P-qg. Not for P-ok2 (M1). |
| P-mis 20 of 20 with `U_n` at `n = 4000` | `withU` lower ends 0.28 to 0.88 | yes |
| P-qg 0 of 20 with `U_n`, 2 of 20 plain | plain fails at seeds 3003 and 3004 (-0.44, -0.40); `U_n` intervals all cross -0.2 | yes |
| P-qg's real-law readings | review 1's direct simulation | yes |
| Predictive figures 0.56 (G2, 0 of 3), 0.89 (G3, 0 of 18) | Jeffreys beta-binomial: 0.557, 0.894 | yes |
| CPU table | 12,000 × 1.9 s = 6.3 h and 12,000 × 2.5 s = 8.3 h for P-ok2; entry about 2.6 h | yes |
| `U_n` overstates the frozen SD (0.243 against 0.181 on L2) | `frozen_plan.jsonl`, 16 seeds; P-qg's between-sample SD of fresh readings is 0.19 (`n = 1000`, review 1) and 0.17 (`n = 4000` refits), against `sqrt(U_n/s^2)` about 0.21 | yes, in direction. See m2 for what "exact" means. |

## Findings

### M1 (major). The engine's P-ok2 is an oracle-outcome pipeline, so its false-alarm rate does not describe P-ok2

Location: section 6, the pass-probability table (B2's "engine expected rate 0.00", the binary row
"0.99 with the engine's false-alarm rate of about 0.01", and "both types ... 0.47"); section 7.3.

`engine.py` (`pipelines_on`) sets `Q = clip(M)` for both "P-ok" and "P-ok2". That is the generated
law's true outcome surface, so `mu - Q = 0` and the signal term of `Rem2_n` is zero by
construction. The real P-ok2 has P-ok's Super Learner (a degree-2 polynomial and extra trees),
which misses the threshold and the propensity-shaped residue. Its signal is
`delta (mu - Q)`, nonzero, with `rmse(g - e)` of 0.10 to 0.12 for P-ok2.

The data show the gap. On the three `n = 4000` seeds, the engine's P-ok2 has `U/s^2` 0.075,
against the refits' 0.044, and the per-sample correlation with the refits is 0.08.

Separately, the engine scores bias fails only (`summarize.det`). Coverage fails count in G2, B2,
B3 and B5, and the engine cannot see them.

Fix:

- Delete the engine-based false-alarm figures for P-ok2: "engine expected rate 0.00", "0.99" and
  the "(0.47 ...)" parenthetical.
- Keep the engine's P-qg figures, but label them bias-only.
- State in 7.3 that the engine's P-ok and P-ok2 are oracle-outcome stand-ins.

### M2 (major). P-ok2 is the decisive risk; settle it in a staged run before declaring the gated arms

Location: section 6 (entry, G2, B2, CPU table), section 11 open item 2.

P-ok2 is about 60% of the pilot's 26 CPU-h. If it fails entry, a whole cell stops. Its two
false-alarm gates carry the lowest predictive pass probabilities, 0.56 each.

What is known:

- **L1, real law (this review, 600 draws).** P-ok2 reads bias 0.081 (0.001, 0.161), SE ratio
  0.989 (0.934, 1.047) and coverage 0.937 (0.914, 0.955). At `R = 2000` the bias interval's
  half-width is about 0.044, so entry fails only if the true bias exceeds about 0.156. Given this
  estimate, that has probability about 0.04. With an SE ratio near 1 and coverage 0.94, the
  coverage false-alarm channel on L1 is weak.
- **L1, reassignment law.** The 3 samples read bias 0.06, 0.29 and 0.13 with `U_n` intervals near
  ±0.43, which fits the real-law 0.08. So cell C's P-ok2 risk is mainly ignorance, not a likely
  defect.
- **L2 at `n = 4000`, cell B.** This is the real unknown. There is no direct simulation. The 3
  refits at `R = 100` read SE ratios of 0.92, 0.95 and **0.83**, and plain coverage of 0.92, 0.94
  and **0.88**. A P-ok2 whose real-law SE runs about 10% short would sit near the coverage floor
  on the reassignment law. A confident coverage fail at `R = 400` needs a point near 0.848. With
  a between-sample SD of about 0.03 around 0.89 to 0.90, that is a few percent per sample, which
  is exactly the region where a cap of 2 of 30 is decided.

**Pre-pilot (stage 0).** Declare it now, together with the caps, so stage 0 cannot move them. It
has two parts:

1. **The budgeted entry simulations first.** These are P-ok2 on L1 at `n = 1000` and on L2 at
   `n = 4000`, `R = 2000` each, about 1.05 + 1.4 = 2.45 CPU-h. This moves cost; it adds none.
2. **Ten P-ok2 reassignment samples per gated cell at `R = 400`,** on a separate stream label
   (`a3-stage0`), printed and never reused. That is 10 × 400 × 1.9 s ≈ 2.1 CPU-h for cell C, and
   10 × 400 × 2.5 s ≈ 2.8 CPU-h for cell B.

Stage 0 costs about 4.9 CPU-h beyond the budget, about 1.5 to 2 hours of wall time on the shared
cores. If CPU is tight, cell B's 10 samples alone (2.8 CPU-h) cover the binding unknown.

What it buys:

- At 0 confident fails in 10 (13 in all), each P-ok2 gate's predictive pass probability rises from
  0.56 to 0.85.
- If 2 or more of 10 fail, or P-ok2 fails entry, the cell is stopped and diagnosed before about
  7 CPU-h of gated P-ok2 fits are spent.

The stop rule must be declared with stage 0: entry fails, or at least 2 of 10 confident fails,
means stop and go to the thread. Otherwise the pilot runs as declared on fresh blocks.

### M3 (major). `passed = None` now means both "no verdict licensed" and "verdicts carried, none failed", and the code renders it as the first

Location: sections 2.4 and 4 (API), and 10 (T8).

Today, `RefutationTest.verdict` returns `"descriptive"` when `passed is None` (`refute.py:582`).
The `None` path then flows through the summaries:

- `_refute_summary._evidence` uses the `withheld`, `studied` or `L0` wording;
- `_refute_summary._reading` reports "descriptive";
- `_learner_assessment._opt_in_reading` prints "No verdict: no registered study licenses a verdict
  for this draw count";
- `LearnerCheck.flagged` is `None`;
- `bool(report)` raises `TypeError` for any report that holds a reassignment test.

A reassignment test whose readings carry verdicts and showed no confident fail would therefore be
described as having no licensed verdict, or as descriptive. That is false, and it hides the fact
that the check could have failed.

The plan says each reading records whether it carries a verdict. It does not say how the
test-level state is distinguished, or what the summaries print.

Fix: add an explicit fail-only state. For example, `RefutationTest.fail_only: bool`, with
`verdict` returning `"no_confident_fail"` when `fail_only` is set and `passed is None`. Give it its
own `EVIDENCE_WORDS`, `REFUTATION_READINGS` and `_opt_in_reading` text: "No reading is confidently
outside its band. This check never reports a pass." `flagged` stays `None`; `False` would read as
"not flagged". State `bool(report)`'s behavior in the docs. Add to T8:

- the rendered text for fail-only `None`, against withheld `None`;
- the `learners()` reading;
- a report mixing a reassignment test with a passing generated test.

### m1 (minor). The coverage jitter double-counts the realized frozen part, and a reading that runs low points toward a false alarm

Location: 2.3 item 3 ("Its conservatism costs detection power, not false alarms") and item 4
(coverage).

This corrects my own review 1 fix. The frozen deviation `F_n` is already realized in
`psi_hat - psi_n` through `bbar`. The only part of the superpopulation error the conditional design
does not realize is `psi_n`'s own spread, `Delta_n` plus `2 Cov_n(taubar, b)/n`. Jittering by
`sqrt(U_n)` adds the `b`-spread a second time, and `U_n` already overstates the frozen SD.

Under a fail-only verdict, a coverage reading that runs low and an SE ratio that runs low both move
*toward* a confident fail, coverage below the band or the SE short. "Costs detection power, not
false alarms" is true only of the bias reading.

The size is modest. At `U_n/s^2 = 0.16` (P-qg's largest on L1) the jitter alone takes nominal
coverage to about `P(|Z| <= 1.96/sqrt(1.16)) = 0.931`. At P-ok2's 0.02 to 0.05 it costs about half
a point. But it sits in the gated counts.

Fix:

- Jitter coverage by `sqrt(max(0, Delta_n + 2 Cov_n/n))`. That is 0 for continuous unclipped
  outcomes and tiny on L2.
- Keep `U_n` in the SE-ratio denominator, and state that it reads low by `U_n`'s overstatement.
- Replace the sentence with "conservative for the bias reading; for coverage and the SE ratio the
  overstatement moves readings toward the lower edge".
- If the thread prefers one quantity, keep it, but state the direction honestly and have the pilot
  print coverage both ways.

### m2 (minor). The "exact" frozen-outcome bootstrap, and its detection gain, are oracle figures

Location: 2.3 item 3; 7.3; section 11 open item 3.

`frozen_mc.py` redraws `Y ~ Bern(mu_A(W))` from the *true* outcome law, and holds `e` and the
reference `(P0_hat, P1_hat)` fixed. A shipped bootstrap needs a *fitted* outcome law, which brings
back the smoothing problem of rev 27, and must rebuild selection and the reference on each redraw,
as the plan's own text says. The reference effect correlates with the reading at -0.55, so that
variation is not negligible.

So 0.181 is the frozen SD under an oracle law with the construction held fixed, and the lift from
0.17 to 0.28 is an upper bound.

Fix: say "exact under the true outcome law, with the construction held fixed", call the 0.28 an
oracle bound, and drop "exact alternative" from the docs claim.

### m3 (minor). The `n = 4000` refits are not the shipped readings in two respects

Location: 0's table; 7.3; B1's evidence row.

- `refit.py` uses `R = 200` (P-ok2 `R = 100`), not 400. The `U_n` half-widths dominate, so this
  barely matters for bias.
- Coverage is the plain count (`band_readings` without the jitter). "Coverage confidently below
  its band in 15 of 20" is therefore the plain reading, and no coverage false-alarm count with the
  shipped jitter exists for P-qg or P-ok2 at `n = 4000`.

Fix: label both, and have stage 0 (M2) and the pilot print coverage plain and as shipped.

### m4 (minor). B4's truth is already measured

Location: section 6, pipelines and entry; B4.

Phase 0 measured P-mis's bias on L2 at `n = 4000` by direct simulation: 1.19 SD at `R = 2000`
(`plan.md`, phase 0 results, review 20's check table). The plan quotes the population limit,
1.22, and budgets a new direct simulation. Either use phase 0's figure, which gives B4's threshold
0.40, or say why a rerun is needed, for example a different seed stream. The cost is small either
way.

### N1 (nit). Committed scripts import from `/tmp`

`a3-sketch/rev2/rev2.py` imports review 1's `ext.py` from `/tmp/claude-0/a3-review`.
`a3-binary/refit.py`, `run_engine.py`, `frozen_mc.py`, `frozen_decomp.py` and `truth_n.py` import
`engine` from `/tmp/claude-0/a3-binary`. Neither path is committed. Copy `ext.py` next to `rev2.py`
and point every `sys.path` at the committed folders, so the evidence reruns from the repository.

## Gates, caps and the family probability: acceptable for declaring?

- **The gates.** G1 to G4, B1 to B5 and S6 are well formed and computed correctly. G4 and B4 are
  near certain given G1 and B1. (c1) fails to fail with probability below 1e-14. (c2) in cell C
  fails to fail with probability 0.02, and leaving (c2) ungated in cell B is right.
- **The caps.** Agree with keeping 2 of 30 and 4 of 60. Under a fail-only verdict, false alarms are
  the harm. Raising the caps after seeing these numbers would look like tuning.
- **The family probability.** The per-type rows are the decision quantities, not "both types".
  The predictive 0.47 (C) and 0.46 (B) are honest but low, and both are driven by P-ok2's 0 of 3.
  That is ignorance, not evidence of a problem, and on L1 this review's direct simulation now
  points to a healthy witness. Declaring at these figures is acceptable only with M2's stage 0.
  Without it, each type has roughly an even chance of ending at a false-alarm gate that only a
  re-pilot can clear.

## Open items in section 11

| item | kind | view |
| --- | --- | --- |
| 1. False-alarm caps | design call with goal weight | Keep the stricter caps (agree). |
| 2. P-ok2's entry, no reserve witness | design call | Run entry first in stage 0 (M2). If P-ok2 fails entry on L2, a reserve witness can be declared then, under a fresh declaration, before any gated fit. |
| 3. Frozen-outcome bootstrap as a later row | goal and scope | For the thread. Note that its gain is an oracle bound (m2). |
| Q4 card, binary outcomes report fails | **changes the goal** | Eric's open card. The plan's switch is well specified, and its cost saving (about 5.5 CPU-h) is right. |
| M3 note | design call | Acceptable now that `passed` is never `True`; needs M3's wiring. |

## Remediation summary

| finding | fix before the pilot is declared |
| --- | --- |
| M1 | remove the oracle-engine P-ok2 figures; label the engine as bias-only |
| M2 | declare stage 0: entry simulations first, plus 10 P-ok2 reassignment samples per gated cell (at least cell B), with a stop rule; about 4.9 CPU-h extra |
| M3 | a fail-only state with its own text in the summaries and `learners()`; T8 pins it |
| m1 | coverage jitter by `Delta_n + 2 Cov_n/n` only, or state the direction and print both |
| m2 to m4, N1 | as stated |

## Remediation (rev A3-4, 2026-12-02)

Each finding is adopted in `plan-A3.md` rev A3-4. None is rebutted. The pilot code is in
`a3-pilot/`, and the runner brief is `runner-brief-A3-pilot.md` (plan section 6.1).

| finding | disposition | where in A3-4, and the evidence |
| --- | --- | --- |
| M1 | Adopted | Every engine-based P-ok2 figure is removed from section 6's evidence and pass probabilities. Section 6 and 7.3 state that the engine's P-ok and P-ok2 use the true outcome surface, so the engine says nothing about the real P-ok2, and that it scores bias fails only. Its P-qg figures are labelled bias-only. G2 and B2 now rest on the 3 L1 samples of 7.2 (0 of 3) and this review's L1 direct simulation. |
| M2 | Adopted | Stage 0 is declared and runs first (section 6). (1) The entry simulations: P-ok2 and P-qg on L1 at `n = 1000` and L2 at `n = 4000`, and P-qg on L2 at `n = 1000`, at `R = 2000`, in 100-draw chunks. (2) Ten P-ok2 reassignment samples per gated cell (C and B) at `R = 400`, on their own stream `a3-stage0`, printed and never reused. Stop rule per type: any of its witnesses fails entry, or P-ok2 has 2 or more confident fails in 10. `run.py decide` applies it mechanically, and `run.py pilot` runs only the GO types. P(stop on the count) is 0.035 at a rate of 0.03, 0.086 at 0.05, 0.26 at 0.10 and 0.31 predictive. Pass probabilities are recomputed: C 0.91 / 0.66 / 0.47 / 0.72 and B 0.85 / 0.54 / 0.46 / 0.70 (assumed, pessimistic, predictive before stage 0, predictive after a clean stage 0). After exactly 1 of 10, C is 0.42 and B 0.41. Cost: stage 0 is about 7.7 CPU-h, about 5.1 CPU-h more than A3-3, which already held the entry runs. The pilot is about 23.5. |
| M3 | Adopted | `RefutationTest.fail_only` (2.4, section 4). With no fail, `verdict` is `"no_confident_fail"`, the report and summary text is "No reading is confidently outside its band. This check never reports a pass.", `learners()` shows `flagged` as `True` or `None`, and `bool(report)` raises `TypeError` with fail-only text. `RefutationResult.passed` keeps its rule (`False` or `None`). T8 pins each of these (section 10). |
| m1 | Adopted | The coverage jitter is `sqrt(J_n)`, with `J_n = max(0, Delta_n + 2 Cov_n(taubar, b)/n)` (2.3, item 4; 2.4), which is 0 for a continuous unclipped fixture. 2.3 states that `U_n` overstates the frozen variance, which is conservative for bias and pulls the SE ratio toward its lower edge. The pilot prints coverage three ways: as shipped (`J_n`), with `sqrt(U_n)`, and plain. T8 has a `J_n` witness. |
| m2 | Adopted | The bootstrap's 0.181 and its 0.17 to 0.28 gain are labelled oracle bounds (2.3, item 3; section 11, item 3). "The exact alternative" is dropped from the docs claims (section 9). |
| m3 | Adopted | The `n = 4000` refits are labelled `R = 200` with plain coverage (section 0, 7.3). Stage 0 and the pilot run at `R = 400` with the shipped jitter, and print plain coverage beside it. |
| m4 | Adopted | B4 takes P-mis's truth from phase 0, 1.19 SD on L2 at `n = 4000`, and its threshold is a third of that, 0.40. The P-mis entry run on L2 is dropped (section 6; `design.py` `B4_MIN`). |
| N1 | Adopted | The 17 committed scripts in `a3-binary/` and `a3-sketch/` no longer import from `/tmp`: each finds its sibling modules from its own folder, and cleverly-tmle from `CLEVERLY_TMLE`. The pilot code needs `CLEVERLY_TMLE` and refuses any other cleverly-tmle commit than `d816db67`. |
| Caps, open items | As this review advised | The caps stay at 2 of 30 and 4 of 60 (section 11, item 1). P-ok2 is settled by stage 0, with a reserve witness declared fresh only if a type stops (item 2). The bootstrap stays a question for the thread (item 3). Under the Q4 switch, stage 0 is about 3.3 CPU-h and the pilot about 18. M3 stays a note. |
