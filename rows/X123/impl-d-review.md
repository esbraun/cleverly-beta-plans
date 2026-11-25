# X123 part (d): implementation review

Reviewed `claude/x123-d` at `055242e` (base `95b494c8`) against plan rev 4 (`plan-d.md`) and
`plan-d-review.md`. The T58 study is declared and not run. That is by design, so it is not a
finding. The study code and `runner-brief-T58.md` were reviewed as a pre-run check.

**Verdict: merge after fixes.** Run the declared study only after M1 is fixed.

Counts: blocker 0, major 1, minor 4, nit 4.

## Verified

- **Tests run** (`-n 2`): the design test, `test_learned_rule_contrast_study`,
  `test_learned_rule_natural_course`, the Gateaux contrast test, `test_learned_rule_contrast(_design)`,
  `test_registry`, `test_band_scale`, `test_estimator_contract`, `test_simulated_confounding` and
  `test_learned_rule_arms_design` gave 748 passed and 4 skipped (the pilot tests). A second run
  covered `test_sweep_coverage`, `test_plotting_result_matrix`, `test_documentation_api`,
  `test_documentation_prose`, `test_documentation_links`, `test_study_provenance` and
  `test_learned_rule_optimal_compositions`: 6,845 passed. `python -m tests.prose` reports no
  finding in the touched pages. `nox -s docs` was not run because the machine was loaded.
- **Plan conformance.** Each code row of section 3 is built, with three exceptions (m2 below):
  - "Has a comparator" (`has_comparator`) is read by `learned_rule_estimands`,
    `learned_rule_retarget_refusal`, `_contrast_refusal` and `point_key` (R2-M2 and R3-m1).
  - The natural-course contrast takes its sign from `_natural_course_flip`, not from
    `_reference_learned`. So the natural-course-only fit reports the rule minus the natural course
    (R3-m1).
  - The `NaturalCourse` check comes first in `as_interventions`, `refuse_mixed_interventions` and
    the regimen readers, and a spy shows that no `Static(NaturalCourse())` is built (R2-m2).
  - Section 6's sweep kinds and the two `FAMILIES` with fresh `EXPECTED` pins exist. The MUTATIONS
    additions list where a mutation is detected, so they are not exemptions. **No new exemption.**
- **Correctness.** I traced the natural-only call `LearnedRuleContrast(against=(NaturalCourse(),))`
  (n = 400): it reports the value, `ey_natural_course` and the contrast. The point is
  `Σ_v (1/V) Ȳ_v` with curve `Y − Ȳ_{v(i)}`. The contrast curve is `D_L − D_N`. The key is
  `{known_regimes, natural_course}`. `RegimeMean(regimens=(NaturalCourse(),))` raises R-d8b, and
  `TMLE(learned_rule=..., interventions=NaturalCourse())` given as a bare value works.
- **Typed route versus engine route, bit for bit** (W-d1), for:
  - `(Static(0), offer)`;
  - `(offer, NC)`;
  - `(NC,)`;
  - the optimal contrast.
- **Mutations I ran** (each file copied first, then restored, with the sha256 checked and the tree
  clean):
  - The natural contrast curve without `D_N` fails W-d6 (both reports), the flip test and the
    natural Gateaux test.
  - The flipped natural sign fails W-d7 (both reports), W-d1 for the natural routes and the flip
    test.
  - A whitelist by class name in `stochastic_comparators` fails W-d9 `static_subclass` and its
    control.
- **The `simulated_confounding` rule `learned_rule_comparators` is outside the plan's "unchanged",
  and it is needed.** Without it the natural-only engine fit would reach the frozen-rule replay,
  which never rebuilds the natural course. A known-regime fit used to fail there with an
  "inconsistent metadata" error, and now gets an `implementation_gap` with a remedy. The new rule
  is documented in the composition table.
- **T58 law.**
  - The curve variance `E Σ_a g0 {c² Q(1−Q) + m²} − (E Σ g0 m)²` is correct for the rule
    (`c = 1{A=d}/g0`, `m = Q̄(d)`), a regime (`c = g*/g0`, `m = Σ g* Q̄`) and the natural course
    (`c = 1`, `m = Q̄(A, W)`).
  - The oracle SE is `√(Σ ω_v² Var/n_v)` under both reports.
  - The truths are recomputed by adaptive quadrature split at the offer's jump. `Ψ_coin =
    ½(Ψ_1 + Ψ_0)` holds to 1e-10.
  - The μ bound equals `√(μ0(1 − μ0))`, with `μ0(1 − μ0)` = 0.2493. Monte Carlo (N = 400,000)
    agrees for `natural`, `coin` and `contrast_natural` (R3-m3).
  - The predicted SE ratios are exact sums. The natural contrast is 0.9977, and its
    shared-g mutation exceeds 1.
- **Cells, gates, rows and seeds.**
  - Five families, and the cell names match `PROPERTY_CELLS`. `PROPERTY_RULES` reads four gated
    families, and the diagnostic family has no margin.
  - The rows' qualifier sets equal the package's keys for fit C, fit N and `[Static(0), coin,
    offer]`. Every tag is gated by a row.
  - `SEED`, `RESAMPLING_SEED`, the pilot and the smoke seeds collide with no study, and the sample
    seeds are distinct. `learned_rule_run.declared_sample_seeds()` includes T58.
  - Resume keys carry family, label, replicate, n, requested count and both seeds.
- **Implementer's deviations**, all accepted:
  - **11 primary, 16 calibration, 10 coverage and 20 covariance cells: correct.** Fit C reports
    four contrasts, not three; the plan's count missed `contrast_0`. Because "a row labels every
    estimate", `contrast_0` and `known_0` must be gated. `contrast_0` sits in a different
    regime set from T44's, coupled through the joint ε, so re-gating its calibration is right.
  - **Family false red 0.046 and 0.067: reproduce** (16 × 0.0029, plus the coverage legs at
    0.94 and 0.942).
  - **Necessity bias 2.6 SE: acceptable.** The review's "about 3" used another SE. At 1,200 draws
    the standardized-bias interval has half-width 0.074, against a margin of 0.25 SD and a
    displacement floor of 0.5 SD.
  - **The pilot is likely to raise R to 4,800: correct for the arm-pooled rule.** I reproduced
    `replicates_from_pilot([1.0]*16, 4000)` → R = 4,800 (14 cells also give 4,800). The plan's
    3,600 was never reachable under that rule. See M1.

## Findings

### M1 (major): two rules size the calibration count, and the second will almost surely fail at the first's R

**File:** `tests/unit/test_learned_rule_contrast_comparators_design.py:616-641`, with brief §3.

**What happens.**

- `test_the_calibration_count_meets_the_pilot_rule` sizes R by the arm-pooled rule. That rule
  shrinks the sixteen ratios to their pooled mean.
- `test_the_family_at_the_pilot_values` then asserts a family pass of at least 0.95 at that R. It
  treats each cell's **raw** pilot ratio as the truth.
- At 4,000 pilot draws each pilot ratio has an SD of about 0.012.

I simulated true ratios of 1 with pilot noise N(0, 0.012) over 16 cells:

| R | P(plug-in family test passes) |
| ---: | ---: |
| 3,600 | 0.00 |
| 4,800 | 0.16 |
| 5,600 | 0.53 |
| 6,400 | 0.75 |
| 8,000 | 0.92 |

**Failing input:** any realistic pilot.

**Effect on the brief.**

- In the first pass of §3, both tests fail at 3,600. The brief allows only the count test to fail,
  so the runner will STOP.
- After R is raised to 4,800, the family test still fails with probability about 0.84, and the
  runner will STOP again.

**Related point.** `mtp_study_tools.per_arm_replicates` says in its docstring that the arm-pooled
rule is for exchangeable arms of one estimator, and that distinct settings use the per-arm rule.
These sixteen cells are distinct parameters. The per-arm rule gives 6,400 at ideal ratios.

**Smallest fix:** declare one rule before the pilot.

- Either take R as the larger of the arm-pooled R and the smallest multiple of 400 at which the
  plug-in family reaches 0.95, assert at that R, and give the brief that number;
- or keep the arm-pooled R and make the plug-in family figure a reported value, not an assertion.

Then reorder brief §3: raise R first, re-run, and only then require the family test to pass. State
that the budget still holds at the larger R (about 3 CPU-h at R = 6,800).

### m1 (minor): the user guide says rows against fixed policies read supported, which is false for the optimal contrast

**File:** `docs/user-guide/estimands.md:425-428`.

**Failing input:** `OptimalRuleContrast(against=(Static(0),))`, fold-evaluated, with g estimated.
Every row reads `experimental`, with no row (I checked). The old text said "marked experimental".

**Smallest fix:** add a clause saying that the best-rule comparison reads supported only with the
treatment chances supplied, and link the optimal-value table.

### m2 (minor): two plan items are not built

1. **Plan section 6:** `score_equations` should list no score for the natural course and say why.
2. **Plan section 3:** the regime support report should name the natural course as having "no
   treatment weights".

**Evidence:** `grep -i "natural course"` finds nothing in `validation/score.py` or
`interventions/support.py`.

**Smallest fix:** add the one-line note to each, with a test, or record the descope in the plan.

### m3 (minor): a resumed pilot can lose a draw, and the brief's line count hides it

**File:** `tests/studies/learned_rule_contrast_comparators_pilot.py:176-181`.

**Failing input:** a stop in the middle of a write leaves a line with no newline. The first append
after a resume joins it, and `records()` drops both. `wc -l` still reads 4,000, but 3,999 draws
are valid, so `test_the_pilot_covers_every_label` fails and the runner STOPs.

**Smallest fix:** before appending, write `\n` when the file does not end in one. In the brief,
count valid records (`--summarize` replicates), not lines, and re-run the command until 4,000 are
valid.

### m4 (minor): the brief's "only this test fails" condition is unreachable as written

This is the brief side of M1, recorded on its own line. Brief §3 lists
`test_the_family_at_the_pilot_values` failing as a STOP, but at the un-raised count of 3,600 it
fails together with the count test.

**Fix:** as in M1.

### Nits

- **n1.** The R-d8b text differs from the plan's exact text: "the only comparator declared, on a
  fit without a learned rule" against "the only item of interventions=". R-d8a cites X11 (c4)
  rather than "an X123 follow-up row". Both are reasonable; record them in the plan.
- **n2.** The no-comparator refusal in `_contrast_refusal` (learned.py, the `not has_comparator`
  branch) still says "read a known regime declared beside the rule". It should mention the
  natural course as a comparator.
- **n3.** In `point-treatment-tmle.md`, the new composition rows link "[below](#learned-rules)",
  which is the parent heading above them. Link the new heading "Stochastic regimes and the natural
  course beside a learned rule" instead.
- **n4.** `offer_grid` uses the midpoint 0.25 at W1 = 0 inside terms quadratic in `g*`, an error of
  O(h) of about 1e-4 relative in the bounds. It sizes controls only, so it does not matter.

## Checks with no finding

- check 2 (correctness): no finding beyond the above;
- check 3 (witnesses and mutations): no finding;
- check 5 (no compatibility code, numpydoc forms, `EXAMPLE_TARGETS` doctests, `rtol` pins):
  no finding;
- check 6 (pattern search for M1 and m1 in sibling design tests and docs): no other instance found;
- check 7 (sweep, plot matrix, refusal text): no finding.
