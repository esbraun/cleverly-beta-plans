# X130 plan review 5 (rev 5)

**Verdict: amend then implement.** Plan read at plans main `f09c60a2` (`rows/X130/plan.md`
rev 5), against rev 4 at `7f7bdca8`; code at cleverly-tmle `69f2ff1e`. Reviewer: Opus repeat plan
review, 2026-11-30. Narrow scope: review 4's findings, its remediation table, and what the rev 5
diff touched (including the new principles paragraph and the section 7 framing rule), read
against the sections it did not touch.

Counts: **0 blockers, 1 major, 4 minors, 4 nits.**

Rev 5's numbers recompute. The four-cell share reaches 0.10 below `2 h_Scott` on L1 at both `n`.
P-ok's `p_hat` SD at `R = 20000` is 0.016 to 0.049, and the budget totals 887,200 fits and
280 CPU-h. The bounds 0.74 and 0.15 are right to two decimals. All eight review 4 findings are
addressed. M1, M2's precision part, m1, m2, N1, N2 and N3 are resolved. The principles paragraph
agrees with the plan's out-of-scope list, the swaps and the generator warning. One new mechanism
fails on its own numbers:

- Cell 3 now reads observed flag shares against fixed bounds. In counts, the P-slow rule passes at
  161 or more of 200 and the P-ok rule at 19 or fewer, so each passes about half the time at
  exactly its floor or ceiling rate. All the margin has to come from tuning on 40 data sets. That
  margin is 0.85 for P-slow and is not stated for P-ok. Under a plausible sequential tuning, the
  positive control goes red about 39% of the time, and P-ok has no target at all (M1).

Scratch scripts are in `/tmp/claude-0/x130-review5/`.

## Verified rev 5 claims

| claim (plan section) | verdict |
| --- | --- |
| with the sibling sought within the cell, L1's four cells reach `epsilon = 0.10` below `2 h_Scott` at `n = 1000` and 4000 (2.1 "Bandwidth"; cell 1 "not expected on L1") | correct (`sib5.py`, three seeds, bisection on `[0, 2 h_Scott]`). `d_c = 4`, Gaussian: `h/h_Scott` 1.22-1.28 (equal cells) and 1.12-1.24 (cells 0.5/0.3/0.15/0.05) at `n = 1000`; 1.01-1.07 and 0.96-1.03 at 4000. Log-normal: 0.79-0.95 at 1000, 0.59-0.72 at 4000. No case capped. The plan's "about 1.3 to 1.5" is high (m2) |
| test 8's four-cell laws at `d_c = 2, 4, 8` | all reach `epsilon` (`d_c = 8`, four cells: 1.49-1.53 Gaussian, 1.28-1.39 log-normal at `n = 1000`), so no law in test 8 reaches the cap (m2) |
| predictive count rule: within two counts of the binomial point at `p_hat_ok`'s SD of 0.05 or less (cell 1) | three counts at SD 0.049-0.05 (at `p` 0.60 to 0.82); two at 0.038; zero or one at 0.016 (`pred.py`). Power at O = 80 then falls (m1) |
| cell 3: 0.74 = the binomial 95% lower bound at an observed 0.80 over 200; 0.15 the upper bound at 0.10 | correct to two decimals (Clopper-Pearson two-sided 0.7378 and 0.1502; Wilson 0.7391 and 0.1494). The counts at the edge fall on the failing side (N2) |
| P-ok's `p_hat` SD 0.016 to 0.049 at `R = 20000`, bias under 0.01 | correct (review 4 `pok_mc_n.py 20000`: SD 0.016 / 0.038 / 0.049, mean 0.816 / 0.727 / 0.611 against true 0.822 / 0.729 / 0.618) |
| budget: 112,000 direct-simulation fits (39 CPU-h), 39,200 for cell 3 (under 6), 96,000 for cell 2 (about 13), 640,000 for cell 1 (222); about 887,000 fits and 280 CPU-h | correct: `40,000 + 4 x 18,000`; `450 x 80 + 40 x 80`; 887,200 fits, 280.3 CPU-h. The tuning row counts one pass (M1) |
| sibling share 0.63 at `h = 0` | correct (carried from review 4) |
| principles paragraph against the rest of the plan | consistent: section 1 "Out of scope" (no learner verdict; the plasmode's verdict is on the pipeline on the generated laws), 2.5.3 (swap defaults are comparators, "does not say which learner is right"), the generator warning (information), section 5 ("the tools are validated, not the learners"), and `guide/decisions.md` 2026-11-30 (the tools are validated like estimators). The section 7 rule that applies it is m3 |
| rev 5 on plans main | correct (`f09c60a2`) |

## Findings

### M1 (major). Cell 3's rules have no margin at the floor and ceiling, and 40 tuning data sets cannot supply one

Location: section 5, P-slow bullet ("tunes it on 40 data sets until the tool flags at least 0.85
of them"); cell 3, P-slow and P-ok bullets; budget, cell 3 row; Q4.

In counts, the cell's rules are "at least 161 of 200 flagged" for P-slow and "at most 19 of 200"
for P-ok (N2). So at exactly the floor (0.80) or ceiling (0.10) rate, each passes with probability
0.47. The cell's power is set by how far the tuned rates sit from those values. Two data sets out
of 40 move the rate by 0.05, which is too coarse to put them there reliably (`cell3.py`,
`tune.py`):

```
P-slow true rate          0.78   0.80   0.82   0.85   0.88
P(cell passes)            0.22   0.47   0.74   0.97   1.00
P(>= 34/40 in tuning)     0.19   0.29   0.40   0.61   0.80

P-ok true rate            0.05   0.07   0.08   0.10   0.12
P(cell passes)            1.00   0.93   0.82   0.47   0.16
P(<= 4/40 in tuning)      0.95   0.86   0.79   0.63   0.47
```

Sequential tuning of P-slow raises its rate in steps of 0.03 from 0.62 and stops at the first
setting with at least 34 of 40 flagged. That stops at a median true rate of 0.83, and the cell
then goes red with probability 0.39. A tuning target of 37/40 brings this to 0.04. For P-ok the
plan states no tuning target. "With the floor above, the 40-data-set tuning fixes `tau`" constrains
P-ok's rate only through `tau`. Tuned the same way to at most 4 of 40, the P-ok cell goes red with
probability 0.88 in this model, and to 2 of 40, 0.50. A spurious red on either control fails the
study, or forces a retune after the run, which is what the floor declared "now" exists to prevent.

Two smaller gaps sit in the same place:
- The plan does not say whether the 40 tuning data sets are disjoint from the cell's 200. If they
  overlap, the cell reads data the tuning selected on.
- Retuning P-slow changes the pipeline. Its direct simulation (the bias-drop half of its status)
  and its 200 cell-3 data sets must then be rerun. The budget counts one tuning pass and one
  direct simulation.

Fix:
- Tune on a disjoint set, large enough to reach the margin. One option is 200 data sets each for
  P-slow and P-ok on L1 at `n = 1000`, which adds 32,000 fits and about 4.4 CPU-h. Use declared
  targets with margin: for example, at least 174 of 200 flagged for P-slow (red 0.02 in the
  sequential model) and at most 10 of 200 for P-ok (red 0.04). Alternatively, keep 40 data sets
  and require 37 of 40 and 0 of 40, with the computation shown.
- State the cell's pass counts (161 and 19), each control's probability of a spurious red at the
  tuned rates, and that the tuning sets are disjoint from the cell's.
- Have the budget count the tuning sets and one rerun of P-slow's direct simulation per retune,
  or say the pilot bounds the number of retunes.

### m1 (minor). Under the predictive rule, `O = 80`'s power figures are the binomial ones

Location: section 5, cell 1, first bullet.

At SD 0.05 the predictive 5% point is three counts below the binomial point, not two (`pred.py`).
The bullet still justifies `O = 80` with the binomial points (58 at 0.80, 49 at 0.70, with 0.10 and
0.16 at `p - 0.15`). With the rule's own point, the power against a 0.15 loss at `O = 80` is
(`pred.py`, `pok_adm.py`):

```
pipeline (bias, ratio)   p_ok    SD     5% lower bound   power at O = 80 / 100 / 120
0, 1.00                  0.823   0.019  0.79             0.87 / 0.94 / 0.97
0.02, 0.98               0.803   0.028  0.76             0.84 / 0.91 / 0.94
0.02, 1.00               0.791   0.023  0.75             0.84 / 0.91 / 0.95
0.03, 1.00               0.748   0.041  0.68 (fails the margin)  0.73 / 0.83 / 0.86
```

Inside the admitted region (lower bound at least 0.7), power at `O = 80` is about 0.84 or more
well inside the region and only just 0.80 at its edge (0.80 at `p_ok` 0.76, SD 0.035; 0.81 at
0.77). A pipeline with a larger SD at the same `p_ok` would fall short. "The declaration
recomputes `O` from the computed `p_ok`" covers this, so the study is not wrong. The text is. Fix: say "within three counts", replace the binomial power figures with the
predictive ones, and state that the declaration sets `O` for power 0.8 under the predictive point
at the computed `p_hat_ok` and SD (100 suffices for the rows above).

### m2 (minor). With a cap of `2 h_Scott` the cap almost never binds, so the docs statement is stale, and test 8 never reaches it

Location: section 2.1, "Bandwidth" ("This happens for many continuous covariates ... and the docs
say so"); section 4, test 8; section 7.

The shares the plan quotes (0.15 at `d_c = 8`, 0.22 at 12, 0.32 at 20) are shares at `h_Scott`.
The cap is now `2 h_Scott`, where the share is far below `epsilon` (`sib_cap.py`, Gaussian):

```
                 share at 2 h_Scott, n = 1000 (4000)       2 h_Scott at n = 1000
d_c    one cell        four cells
8      0.008 (0.010)   0.029 (0.028)                       1.12
12     0.016 (0.012)   0.052 (0.029)                       1.30
20     0.018 (0.011)   0.056 (0.027)                       1.50
30     0.020 (0.015)   0.050 (0.038)                       1.63
```

So the docs would warn about a cap that does not bind in these settings, and they would miss the
cost that does arise. With many continuous covariates or several cells, the chosen `h` approaches
or passes 1 (about 0.84 at `d_c = 8` with four cells at `n = 1000`). At `h = 1` the jitter
contributes as much within-cell variance as the data, which washes out the marginal shapes and
thresholds that the learners face on the real data. The realism check reads that, but no section
names it. Test 8 also has no law that reaches the cap (verified table), so the cap branch and its
report sentence are untested. A smaller fix in the same place: L1's four cells need 1.1 to 1.3
`h_Scott` at `n = 1000` and about 1.0 at 4000, not "1.3 to 1.5".

Fix: replace the quoted shares with the size of the chosen `h` in those regimes, and have the
docs say what an `h` near 1 means for realism and to read the two-sample test on `W` then. Keep
the cap sentence only for the case that does bind (many small cells). Add to test 8 one case that
reaches the cap, for example the same law with a declared `epsilon` set below the share at
`2 h_Scott`, so the branch and its sentence are pinned.

### m3 (minor). The section 7 framing rule repeats the principles verbatim on pages that do not describe learners, and conflicts with the X129 split

Location: section 7, first paragraph; section 7, `nuisance-learners.md` bullet; section 8,
"Dependencies".

"Every page below states the three principles ... in the same words" covers `references.md`,
`roadmap.md`, `object-index.rst`, the API pages, `scope-and-refusals.md`, `evidence.md` and
`run-time-and-memory.md`. Four problems follow:

- The decision this rule implements (`guide/decisions.md`, 2026-11-30) asks less: "a page that
  describes learners says that the user picks and validates them, and points to the tools."
- `.claude/rules/documentation.md` names repeated caveats as a machine-writing tell. It also asks
  a page to link the owning page rather than copy from it.
- The `nuisance-learners.md` bullet says X129's rewrite "owns its framing; this row adds the tool
  list only", but the new rule has this row write the framing there, and check that page first.
- Section 8 says the two rows' docs edits are to different sections. That stops being true if
  both rows frame `methods-learners.md` and `nuisance-learners.md`.

Fix: state the three principles once in full on one owning page. The candidate is
`methods-learners.md` "Choosing and checking learners", the section both rows name, with its
owner agreed with the X129 thread. Each other page that describes learners or the tools then
gives one sentence that the user picks and validates the learners, linked to the owner. Reference,
API, roadmap and references pages carry none. Keep the rule's real requirement: every tool page
leads with what the tool can and cannot show, and none presents a reading as a verdict on a
learner.

### m4 (minor). Part of P-slow's true status is read from the tool under test

Location: section 5, P-slow bullet ("a mean `Delta(1/2)` over the 200 cell-3 data sets of at least
0.2 SE").

`Delta_D` is conditional on the data set. It is measured only by the drift tool's own share draws,
so this half of the status is the tool's output on the same data sets the cell then scores. Take a
tool that inflates `Delta_hat`, for example a wrong scale or a share-1 refit that does not
reproduce the fit. It meets this status condition and flags P-slow. Only the P-ok ceiling would
catch it, and only when the inflation is large. The other half of the status is the bias drop
from `n = 1000` to 4000 in the direct simulation, which is independent. Fix: let the status rest
on the direct-simulation bias drop, and print the mean `Delta_hat` as a reading. If a mean-drift
condition is kept, compute it in study code that refits at share 1/2 without `_TrainingShare`,
and add a deliberate-mutation control (`Delta_hat` scaled by 2) to the drift unit tests, if there
is none.

### N1 (nit). P-ok's direct simulation is still described as 2000 draws in two places

Location: section 5, "Expected readings" ("resample `R = 400` of its 2000 `(psi, SE)` pairs") and
"True status" ("the three `EquivalenceBands` readings at `R = 2000`").

For P-ok both are now 20,000 (the bullet's own last sentence says "the 20000 pairs"). Fix: "of its
direct simulation's pairs (2000; 20,000 for P-ok)" in both places.

### N2 (nit). The cell 3 bounds fall on the failing side at the stated counts

Location: section 5, cell 3.

The two-sided Clopper-Pearson lower bound at 160/200 is 0.7378, below 0.74, so an observed 0.80
fails the P-slow rule and the pass needs 161. The upper bound at 20/200 is 0.1502, so an observed
0.10 fails the P-ok rule and the pass needs 19 or fewer. Fix: state the rule in counts (at least
161, at most 19) and name the interval (Clopper-Pearson, two-sided 95%).

### N3 (nit). Test 4 lists a case that cannot occur and omits the printed rates

Location: section 4, test 4; section 2.1, "Readings".

The SE ratio does not read the truth (2.1, "Readings and the truth variance"), so the truth's
ceiling can never drop all three readings. "With all three dropped for a generator, the test has no
verdict" cannot be built as a test. Review 4 m2 also asked test 4 to pin the ideal rate printed in
each case: 0.967 for SE ratio plus coverage, and the SE-ratio-only rate, which the plan does not
give. Fix: drop the unreachable case, or name what does produce it (fewer than `minimum_draws`
successful fits). List the two reachable cases with their printed rates.

### N4 (nit). The fail probabilities of P-mis and P-ins are not checked for Monte Carlo error

Location: section 5, "Expected readings"; review 4 M2, last bullet.

Review 4 asked for the same precision check on the fail probabilities at `R = 2000`. Rev 5 does
not mention it, though the remediation table marks M2 as fully adopted. The effect is small, since
both pipelines sit well outside the band. Fix: one sentence saying the margin of 0.95 is judged on
the fail probability's bootstrap lower bound, computed as for `p_hat_ok`.

## Review 4 findings: status

| finding | status in rev 5 |
| --- | --- |
| M1 bandwidth on L1's cells | resolved. `[0, 2 h_Scott]` reaches 0.10 on L1 at both `n` and both shapes. The red-cell branch for a share above `epsilon` is declared, and test 8 has four-cell laws. The new cap leaves the docs statement stale and the cap branch untested (m2) |
| M2 `p_ok` precision | resolved in precision (`R = 20000`, SD 0.016-0.049, bias under 0.01), and the predictive rule and lower-bound margin are adopted. The power figures are still binomial (m1), and the P-mis and P-ins part is not stated (N4) |
| m1 conditional flag probability | resolved: cell 3 reads the observed share of data sets flagged. The new bounds have no tuning margin (M1) |
| m2 test 4 | resolved for the cases that can occur (N3) |
| m3 cap binding at many covariates | adopted in text, but the quoted shares are at `h_Scott`, not at the new cap (m2) |
| N1 0.63 | resolved |
| N2 cell 2's CPU-h | resolved |
| N3 drift subset's law | resolved (L1) |

## Commands

```
git -C /home/user/cleverly-beta-plans diff 7f7bdca8 f09c60a2 -- rows/X130/plan.md

cd /home/user/cleverly-tmle
.venv/bin/python -I /tmp/claude-0/x130-review5/sib5.py              # rev 5 rule on L1-like cells; test 8 four-cell d_c = 8 (verified table, m2)
.venv/bin/python -I /tmp/claude-0/x130-review5/sib_cap.py           # share at h_Scott and 2 h_Scott, d_c 8-30, one and four cells (m2)
.venv/bin/python -I /tmp/claude-0/x130-review4/pok_mc_n.py 20000    # p_hat SD at R = 20000 (verified table)
.venv/bin/python -I /tmp/claude-0/x130-review5/pred.py              # predictive vs binomial point and power at O = 80 (m1; about 60 s)
.venv/bin/python -I /tmp/claude-0/x130-review5/pok_adm.py 20000     # admitted P-ok region: SD, lower bound, power at O = 80/100/120 (m1)
.venv/bin/python -I /tmp/claude-0/x130-review5/cell3.py             # cell 3 bounds, pass counts, pass probabilities, 40-set tuning (M1, N2)
.venv/bin/python -I /tmp/claude-0/x130-review5/tune.py              # sequential tuning: P(cell red) by tuning size and target (M1)
```

Every script ran in under 70 seconds.

## Remediation (plan rev 6, 2026-11-30)

Every finding was adopted; section numbers are those of `plan.md` rev 6.

| finding | outcome | where |
| --- | --- | --- |
| M1 | separate tuning sets of 200 per pipeline, disjoint from the cell's; targets 174/200 (P-slow) and 10/200 (P-ok); retunes rerun P-slow's direct simulation; budget updated (about 916,000 fits, 284 CPU-h) | 5 P-slow, cell 3, budget; Q4 |
| m1 | three counts; O = 80 justified under the predictive rule | 5 cell 1 |
| m2 | cap rarely binds, stated; the realism cost named; test 8 reaches the cap with a test-only `epsilon` | 2.1 "Bandwidth"; test 8 |
| m3 | principles stated once in `methods-learners.md`, linked elsewhere; X129 owns `nuisance-learners.md` | 7 |
| m4 | P-slow's status rests on the direct-simulation bias drop; mean `Delta(1/2)` a reading from study code without `_TrainingShare`; scaled-drift mutation in test 14 | 5 P-slow; test 14 |
| N1 | 20,000 for P-ok in both places | 5 |
| N2 | rules in counts, Clopper-Pearson named | 5 cell 3 |
| N3 | unreachable case removed; printed rates 0.967 and 0.963 | 2.1 "Readings"; test 4 |
| N4 | fail-probability margin on its bootstrap lower bound | 5 "Expected readings", "True status" |
