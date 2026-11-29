# X94 S-a `torch-mlp-learners`: pre-queue design review 2

Declaration reviewed: head ecaa3d14a on `claude/project-thread-uaoq5d` (worktree /home/user/x94,
read only). Changes since review 1: 1177ff8a5 (oracle precondition, primary reading, smoke, seeds
test) and ecaa3d14a (1,600-draw MLP pilot, influence-curve diagnosis, ORACLE_REPLICATES 3,200).

Files: `tests/studies/_torch_mlp_law.py`, `tests/studies/torch_mlp_learners.py`,
`tests/studies/torch_mlp_learners_properties.py`, `tests/studies/torch_mlp_learners_pilot.py`
and `.csv`, and `tests/unit/test_torch_mlp_learners_design.py`. The design test passes
(34 tests, `-n 2`, 48 s). Probe scripts are in this session's scratchpad (`sizing2.py`,
`seeds.py`). No study draw was fitted for this review.

## Verdict

**Queue after fixes.** All five review-1 findings are fixed. The diagnosis of the conservative
`missing__mlp` SE is sound, and theory corroborates it. The declaration still cannot queue as it
stands, because of the open question (B1 below). As written, the declared reading has a designed
0.53 chance of calling `missing__mlp` a "defect suspect". The declaration's own diagnosis already
says that departure is not a defect, and the guide gives no exit from that state. Once the owner
decides, the decision must be in code (`mlp_reading`) and in the design test. Two should-fix
items remain:

- the oracle precondition has no finite-sample exit (S1), and raising the oracle count is
  almost free;
- the at-target sizing ignores the SE-ratio dispersion that the pilot measured (S2), which puts
  the family probability at 0.91 instead of 0.954.

Counts: 1 blocker (owner decision pending), 2 should-fix, 4 nits.

## 1. Review-1 findings

| finding | status | evidence |
| --- | --- | --- |
| B1 oracle gating | fixed | The oracle rows carry `DIAGNOSTIC_ROLE` (`torch_mlp_learners_properties.py:249`). `oracle_precondition` (`:341-366`) applies the band rule. `red_cell_readings` (`:390-402`) reads the oracle first. `test_the_oracle_is_a_precondition_and_not_a_gate` shows that a red oracle fails no gate and makes every `mlp` row unreadable. The oracle count is sized from a 4,000-draw pilot. The finite-sample exit review 1 asked for is still missing (S1). |
| B2 primary red reading | fixed | `primary_reading` (`:405-418`): red means defect suspect, and a red oracle means unreadable. I recomputed the bias-equivalence pass at R = 1,200 and b = −0.058 SD: half-width 2.576/√1200 = 0.074, so P(\|b̂\| < 0.176) ≈ 0.99998, which matches the pinned 0.9999. A defect-suspect reading without a finite-sample branch is acceptable at a 1e-4 designed chance. |
| S1 MLP pilot | fixed | 1,600 draws per law, on `"pilot"` streams. The extension from 400 was triggered by the guide's 0.90 rule. The first 400 draws read 1.094 ± 0.042 and the next 1,200 read 1.021 ± 0.021. They differ by 1.6 SE, so pooling them is fine. |
| S2 smoke | fixed, valid | `git log -- src/` shows that nothing in `src/` changed after 142443ccc. 03d9d0151 and both later commits touch only `tests/`. The smoke docstring (`:191-199`) names the code it ran on. The projection reproduces: learners 16.64 s × 2,400 plus oracle 0.10 s × 3,200 gives 11.18 CPU-h; the primary is 7.34 × 1,200 = 2.45 CPU-h. |
| N1 seeds | fixed | `test_the_streams_are_distinct...` (`test_torch_mlp_learners_design.py:71`) now checks the primary sample seeds. N1 below adds the remaining checks. |

## 2. Sizing, recomputed

These are independent of `repeated_sizing` except where noted.

- **Single cell at target, R = 2,400.** Spread 1/√4798 = 0.01444 and half-width 0.0372. The
  observed ratio must fall in [0.9672, 1.0328], which is ±2.27 SD: probability 0.977. The
  coverage half is about 1 (the accepted p̂ range is ±4 SD). The family is 0.977² ≈ 0.954, which
  matches `test_the_property_replicates_follow_the_rule`. At R = 2,000 a single cell reads 0.934,
  so 2,400 is the smallest multiple of 400 that clears 0.95.
- **Designed readings of `missing__mlp` at 1.038.** Green 0.324, finite-sample candidate 0.147,
  defect suspect 0.529. My grid computation gives the same values to 3 decimals.
- **Heterogeneity bound.** The observed statistic is 2 × 0.0216² = 9.3e-4. The 0.2 quantile of
  χ²₁ is 0.0642, so τ² + σ² = 0.0145 and τ = 0.119, as pinned. The arm-pooled rule therefore
  cannot size the family, and the fallback to sizing at target is the guide's.
- **Oracle precondition.** 0.956 at 3,200 and 0.853 at 2,400, as pinned.
- **Pilot 99% interval for `missing__mlp`.** 1.038 ± 2.576 × 0.0191 = 0.989 to 1.087, as stated.
- **Main-terms controls.** Unchanged since review 1 and still sound (4.45 and 4.51 SD). The
  derived controls of `missing__mlp` at 1.038 have true ratios of about 0.73 and 0.75, far below
  the band.

## 3. The diagnosis

**The rebuild matches.** `se_ic_ratio` 1.044 against `se_ratio` 1.038. I also checked the
inflation from first principles. The influence-curve variance at a fitted Qn exceeds the
efficient variance by about E[H²]·‖Qn − Q0‖², the mean inverse weight times the squared RMSE.

| law | efficient variance + inflation | predicted SE | reported mean SE |
| --- | --- | --- | --- |
| missing | 1.402642² + 6.03 × 0.260² = 2.375 | 0.03446 | 0.03461 |
| complete | 1.291762² + 4.83 × 0.241² = 1.949 | 0.03122 | 0.03122 |

So the reported SE is the textbook influence-curve SE at the fit's own nuisances, inflated by
the outcome network's error. The variance formula is not wrong.

**The swaps are the right counterfactuals** for one question: which nuisance inflates the plug-in
variance. The shares check out: q (1.044 − 0.9585)/0.1025 = 0.83, g 0.16, π 0.02. The swaps
alone do not explain why the empirical SD sits below that inflated SE on the missing law (0.0333
against 0.0346) while it matches on the complete law (0.03138 against 0.03122). Standard theory
explains it. When the mechanisms are estimated and the outcome regression carries error, the
estimator's variance is the influence-curve variance minus its projection on the mechanisms'
scores, so the plug-in variance is conservative. The missing law estimates two mechanisms, and
the residual term H·(Y − Qn) is correlated with both scores, so the shortfall is larger there.
The empirical excess over the efficient variance gives the same picture. On the complete law it
is 0.301, against an inflation of 0.281: almost none is removed. On the missing law it is 0.254,
against 0.408: about 38% is removed.

**"Not a defect" follows.** The conservativeness is a finite-sample property of the default
outcome network at n = 2,000. Its RMSE of 0.26 is about half the noise SD. That is a learner
fact, which the study exists to report. It is not a variance-code fact. Two small gaps are in N2
and N3.

## 4. Seeds and smoke

I enumerated every declared seed with `seeds.py`:

- property samples, folds and network seeds;
- the primary's samples, folds and all 3,600 network seeds;
- the pilot's 1,600 + 4,000 draws per law;
- the smoke's replicates 3,200 to 3,202.

All are pairwise disjoint (0 overlaps). The seeds are 32-bit (`generate_state(1)`), so
disjointness is a property of these values, not of the label scheme. The test is therefore the
right guard, and N1 completes it. The smoke is valid for the current `src/`. The smoke's seeds
sit just past the oracle stream (0 to 3,199), so S1's fix would move them inside it (see S1).

## Findings

### B1 (blocker, owner decision pending): the declared reading gives `missing__mlp` a 0.53 chance of "defect suspect" for a departure the declaration has already diagnosed as no defect

Evidence:

- `torch_mlp_learners_properties.py:62-67` and `:131-150` state that the cell reads defect
  suspect with probability 0.53, even after the diagnosis "finds no defect".
- `mlp_reading` (`:369-383`) has no branch for an interval wholly above 1.
- method-benchmarking.md "Red cells" sends a defect suspect to a fix and a rerun. There is
  nothing to fix, and guide/studies.md "Red cells" allows a rerun only when the diagnosis points
  at a code defect.

So with probability 0.53 the run would end in a state the declaration has no way out of. The
result would be unreadable by construction, not by chance. Do not queue until the owner chooses,
and then encode the choice in `mlp_reading` with tests on constructed rows for each branch.

**Assessment of the Fix-7 rule** (`rows/Fix-7/plan.md` table near line 230: an interval wholly
above 1 publishes as conservative when its lower end is at or below 1.07). Computed at R = 2,400
with the design test's approximation, giving the conservative branch a coverage-floor clause
(lower CP limit ≥ 0.92):

| true ratio | green | candidate | conservative | defect suspect |
| --- | --- | --- | --- | --- |
| 1.000 | 0.977 | 0.013 | 0.005 | 0.005 |
| 1.020 | 0.794 | 0.090 | 0.112 | 0.004 |
| **1.038 (pilot)** | **0.324** | **0.147** | **0.490** | **0.039** |
| 1.060 | 0.027 | 0.026 | 0.910 | 0.037 |
| 1.100 | 0 | 0 | 0.754 | 0.246 |
| 1.120 | 0 | 0 | 0.303 | 0.697 |
| 1.150 | 0 | 0 | 0.013 | 0.988 |

With the pilot-measured dispersion (S2), the pilot row reads 0.29 / 0.20 / 0.45 / 0.054. At the
pilot ratio, the cell therefore reads green, candidate or conservative with probability 0.96
(0.95 with the pilot dispersion), against 0.47 today.

On the merits:

- **Sound in direction.** A conservative SE keeps coverage at or above nominal, so treating the
  two directions differently is defensible. The anti-conservative side keeps the full band test.
  The rule is declared before the run, and it is backed by a diagnosis and by theory (section 3),
  not by the colour of the result. That separates it from "moving a margin".
- **The rule only fails to reject.** "Lower end ≤ 1.07" accepts any ratio the data cannot place
  above 1.07. It reads a true ratio of 1.10 as conservative 75% of the time and 1.12 30% of the
  time. So the reading must be published as "conservative, by up to about 10%", never as
  calibrated. It should register as a learner-named conservative-SE shortfall row with an owner,
  not as a green calibration row. Otherwise the grid would claim a calibration the band did not
  show.
- **Clauses it needs here** that the Fix-7 table does not state:
  - a coverage clause for the conservative branch: a floor only, since over-coverage is the
    expected symptom;
  - a decision on the candidate branch's two-sided "coverage consistent with 0.95" clause. That
    clause alone leaves about 0.039 of defect suspect from over-coverage at 1.038. A one-sided
    version for the conservative direction would remove most of it.
- **Scope.** Fix-7 used the table as a published label beside a separate truth gate. Here it
  would become a branch of a gated cell's red reading, which is a deviation from the guide's
  "any other red row is a defect suspect". It should be recorded as an owner-approved deviation,
  or as a guide change, and applied to both `mlp` cells alike (at 0.995 it almost never fires on
  `complete__mlp`).

**Assessment of the reporting alternative** (`missing__mlp` ungated, before the run):

- The gated family becomes `complete__mlp` plus the controls. R stays at 2,400, since one cell
  reads 0.934 at 2,000. The cost is unchanged.
- It drops the only gated evidence for the missingness slot. Plan 5.1 gates M-miss explicitly
  ("tests the missingness-mechanism slot"), so this is a plan deviation, and T26.continuous would
  rest on reported evidence only.
- A reporting cell has no failure consequence in either direction. An anti-conservative SE
  (for example a ratio of 0.88) would publish without blocking, unless a defect-suspect floor
  were declared for the reporting cell as well.
- method-benchmarking.md "Red cells" lists "relabelling a cell" as gaming. Doing it before the
  run with a stated reason is legal under guide step 1, but the motive (a pilot that predicts a
  red) is the case the rule describes. "Publish red under reporting with an owner row" is
  already the standard route for a diagnosed finite-sample red after a run.

Comparison: the Fix-7 branch keeps the anti-conservative gate and the gross-conservativeness
gate (about 1.10 and above), while reporting keeps neither. On the merits, the Fix-7 branch with
the clauses above is strictly more informative, provided its consequence is an honest
conservative-SE row. Either option is coherent. The current declaration is not. The owner
decides.

### S1 (should-fix): a red oracle has no finite-sample exit; the oracle count costs almost nothing to raise

Evidence:

- `torch_mlp_learners_properties.py:46-49`, `:387` and `:396-402` say that a red oracle makes
  every `mlp` row unreadable and "the study goes to diagnosis". No outcome of that diagnosis
  lets the rows be read again.
- At 3,200 the designed chance of that state is 0.044, or 0.056 with the pilot-measured
  dispersion.
- This is the gap review 1's B1 named ("no finite-sample clause"). It has shrunk, but it has not
  closed.

Fix, either of:

- (a) Raise `ORACLE_REPLICATES` to 4,800. The precondition then holds with probability 0.997
  (0.988 at 4,000). The cost is 0.13 CPU-h, against 0.09. Update `test_the_oracle_replicates_follow_the_rule`,
  which uses the 0.95 threshold, to the new target. Re-pin the smoke's seed claim, because
  replicates 3,200 to 3,202 then fall inside the oracle stream. That is harmless for the run,
  but `test_the_smoke_projection` (`test_torch_mlp_learners_design.py:704`) and the docstring at
  `:193-195` assert otherwise. Run any new smoke at a start of 4,800 or later.
- (b) Declare a finite-sample oracle clause. When the oracle's SE-ratio interval contains 1 and
  its coverage interval contains 0.95, run the oracle on a declared fresh-seed stream of the same
  size (0.09 CPU-h). If that is green, read the `mlp` rows.

(a) is simpler and needs no new branch.

### S2 (should-fix): the at-target sizing assumes normal estimates, but the pilot measures a 4% to 7% wider SE-ratio dispersion

Evidence:

- `calibration_pass` (`tests/studies/repeated_sizing.py:302`) treats the mean SE as exact and
  gives the ratio a relative SD of 1/√(2(R − 1)).
- The harness interval (`performance.se_ratio_interval`) is a joint bootstrap of
  (estimate, SE), so it carries the estimates' kurtosis and the SE's own spread.
- The pilot's delta-method SEs are wider than the approximation by these factors:

  | cell | factor |
  | --- | --- |
  | complete__mlp | 1.072 |
  | missing__mlp | 1.042 |
  | complete__oracle | 1.027 |
  | missing__oracle | 0.998 |

- With these factors, the at-target family probability is 0.912 at 2,400, 0.965 at 2,800 and
  0.987 at 3,200, against the pinned 0.954 at 2,400. The oracle precondition at 3,200 falls to
  0.944.

This is the house approximation, so the declaration follows the rule as written. The study has
the pilot to do better, though, and the difference crosses the 0.95 threshold.

Fix: size the family with the pilot's measured dispersion, scaling `spread` by the pilot factor
in a local variant of the design test's probability. That moves R to 2,800, about +1.9 CPU-h.
Alternatively, keep 2,400 and state the 0.91 figure in `PROPERTY_REPLICATES`'s comment
(`torch_mlp_learners_properties.py:112-121`) as the designed family chance. This changes a
declared constant or comment only. If the owner takes the Fix-7 branch in B1, recompute the B1
probabilities at the chosen R.

### N1 (nit): two seed checks are missing

The design test does not check:

- the primary's network seeds, against the property streams and the pilot;
- the pilot, against the primary's fold and network seeds.

`test_the_streams_are_distinct...` (`test_torch_mlp_learners_design.py:71-100`) and
`test_the_pilot_is_on_its_own_seeds...` (`:374-400`) both stop short of these. All of them are
in fact disjoint (my enumeration), but the seeds are 32-bit, so only a test keeps them that way.
Add both assertions.

### N2 (nit): the rebuild is compared on different draw sets

`se_ic_ratio` is the mean over the 1,200 diagnosed draws, and `se_ratio` is the mean over all
1,600 (`torch_mlp_learners_pilot.py:197-201` against `:214-215`). `test_the_diagnosis_names_the_outcome_network`
checks them to within 0.01, which is half the ratio's own SE. Add `mean_se` over the diagnosed
draws to `_diagnosis` and compare paired values. The per-draw pilot rows are not committed, so a
reviewer cannot redo this check. Committing them (about 11,200 rows) would make the diagnosis
reproducible.

### N3 (nit, optional): a direct counterfactual for the empirical SD

The swaps show what inflates the plug-in variance, but they do not show why the empirical SD is
lower than that variance (section 3). A cheap confirmation would be 400 pilot draws of the
missing law with the network outcome and the true g and π passed as fixed learners. With known
mechanisms there is no projection, so the SE ratio should move to about 1. That takes about
0.4 CPU-h. It is not needed for the declaration, but it would back the "not a defect" sentence
with a fit rather than an argument.

### N4 (nit): the pilot docstring overstates the delta-method formula

`torch_mlp_learners_pilot.py:216` says "with the SE's own spread and its correlation". The
formula (`:217-220`) has no covariance term between the mean SE and the SD. Either add the term
or drop the word.

## Cost

These figures follow from the smoke:

| item | CPU-h |
| --- | --- |
| properties, at 2,400 | 11.2 |
| oracle, at 3,200 | 0.09 |
| primary | 2.45 |
| S1 (a) | +0.04 |
| S2, at 2,800 | +1.9 |

The total stays under 16 CPU-h.
