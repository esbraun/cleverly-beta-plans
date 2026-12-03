# X130 Part B: registration and docs review B3

Independent review of the `learner-assessment-dose` registration and its docs before the
cleverly-tmle PR. Branch `claude/project-thread-vt4nh2-b` at `5cddf2d82`: the artifacts
`c10aa79f7` (run commit `484603983`, code `b70036526`), the registry `06c4f4a11`, the docs numbers
`864ebae73`, the clause bindings `e8c78620e`, and the merge of origin/main `5cddf2d82`. Reviewed
against plan-B rev B4, impl-review-B1 and B2, cleverly-tmle `CLAUDE.md`,
`docs/development/method-benchmarking.md`, `.claude/rules/documentation.md` and the standing
rules: no check prints that a learner is adequate, docs quote measured numbers only, no
threshold moves to pass, and a shared-test exemption must be needed, honest and pinned.

## Verdict

**Remediate first.** The artifacts are the run's. Every module and result hash in
`manifest.json` matches the tree, no threshold moved (`LEVEL_RANGE = (33, 69)`,
`SEPARATION_MIN = 172`), and every docs number I recomputed from `property-replicates.parquet`
matches. The registry entries are needed and pinned.

One blocking finding remains. The declared run dropped readings that plan-B declared would be
printed (B1). A probe shows that one of them, the tail-index warning's rate on learned ratios,
matters to users: the warning fires on most fits of the study's valid density-route pipeline.
It is cheap to measure, so "no study has measured that rate" is not enough. Four should-fix
items are docs wording that over-reads a flag or a non-flag, or reads the ladder's direction
wrongly.

Counts: **1 blocking, 5 should-fix, 6 nits.**

### What was run

- `OMP_NUM_THREADS=1 python3 -m pytest -q -n 2 tests/unit/test_method_evidence.py -k "learner_assessment_dose or learner-assessment-dose" tests/unit/test_learner_assessment_dose_design.py`:
  107 passed, 15 skipped.
- `... tests/unit/test_method_evidence.py tests/unit/test_learner_assessment.py -k "stream_seeded or reuse_a_law or dose"`:
  382 passed, 42 skipped.
- Recomputation of every docs number from `tests/canonical/learner_assessment_dose/*.parquet` and
  `*.csv`, the manifest hash check, and the ladder's rejections split by the side of `rho`, with
  mean `log rho` (table under N3).
- Reviewer probes. They are not registered and must not be quoted in docs. Scripts and outputs
  are in `rows/X130/b-review3/`. Both run at the head with `OMP_NUM_THREADS=1`, on fresh seeds
  (7,000,000+ and 8,000,000+) that the declared streams never draw.
  - `qok_n.py`: Q-ok's declared density (`laws.hazard_learner`) with a degree-2 polynomial
    outcome in place of the Super Learner. The density fit does not read the outcome. The probe
    runs `learners(checks=("density",))` at n = 1000, 4000 and 16000.
  - `tail.py`: the same substitution on Q-ok, Q-drop, Q-ratio-ok and Q-ratio-int, running
    `learners(checks=("ratio_balance",))` at n = 1000 and recording the tail index and warning.

## Docs numbers (a)

Every number in `learner-assessment-dose.md`, `validation-methods.md` (lines 3744-3821),
`nuisance-learners.md:357-364`, `methods-learners.md:586-594` and `roadmap.md` matches the
committed rows. The counts behind each rate:

- Oracle coverage 50 and 49 of 1,000. Oracle balance 44 and 58.
- C3 1,000, C5 146, C6 108.
- Q-drop coverage 200 of 200, C1 1, C2 22. Q-ok coverage 32 of 200, Q-ok balance 34, Q-drop
  balance 197.
- Q-ratio-mis 200, Q-ratio-ok 11, Q-ratio-int 2, C4 5.
- Ladder, upward and downward rejections at 0.7: Q-ins 106 and 1, Q-ok 3 and 38, Q-ins-C 107 and
  0, Q-ok-C 0 and 23, Q-ins-M 169 and 0, Q-ok-M 8 and 18.
- Direct simulations: coverage 0.9725, 0.8965, 0.9100, 0.8660, 0.9165, 0.7735. SE ratios 0.8886,
  0.8749, 0.8615.
- Drift -0.5061, -0.0303, -0.0017.

"SE about 11% short" is Q-ins's SE ratio 0.8886. The wording problems are listed below. None of
the numbers is wrong.

## Registry (b)

- **Rows, claims, verdicts.** `test_method_evidence.py:1477-1504` recomputes every gated dose row
  with the study's own `rule_verdicts`. `claims.py:_ladder_aggregates` counts `rejected & rho > 1`
  (or `< 1`) from the row file. That matches `properties._upward` and my count. The five
  valid-side rows (`read_sides`) are positive and publish `pass` (S4).
- **Clause bindings.** 13 witnesses, plus `unperturbed input` reasons for C1, C2 and C4 that name
  `control_witness_rows`, with a mutation control: the passing frame alone binds nothing
  (`test_learner_assessment_dose_design.py:509-522`). The 16 `NOT_ACCOUNTABLE_CLAUSES` are the 16
  gated clauses, each a count across cells, so this is honest.
- **Audit screens.** Both rows are present. The interval screen lists the six level cells as
  neutral, which is correct for counts against a null.
- **`EXEMPT_STUDIES`** (`_support_rows.py:8225-8231`). The reason is true: the readings give no
  verdict, and no support row reads a learner.
- **`TRUTH_BOUND_ELSEWHERE`** (`test_method_evidence.py:3365-3369`). Needed: the rows read a tool
  against its null, which no law integrates. It is pinned by
  `test_every_committed_property_truth_is_its_law_s_own`, which binds every committed row, and by
  `test_a_displaced_truth_is_found` (mutation).
- **`STREAM_SEEDED_STUDIES`** (`test_method_evidence.py:3523-3532`, `:3592`). Needed, and it does
  not game the shared test. `declared_cells` (`learner_assessment_dose_properties.py:455-485`)
  gives every cell `dgp=study.LAW` and `seed=study.SEED`, because one cell spans 200 to 2,000
  keys, each with its own `stream_seed`. The shared law-and-seed test would therefore report
  every gated family as colliding on `(D1, SEED)`, which is a false positive. The replacement
  test asserts that every key's `sample_seed` is distinct across all families and sets, which is
  stronger than the shared test. A test pins that it still exists. See N6 for a small gap.

## Findings

### B1 (blocking). The declared run dropped readings that plan-B says are printed, and one of them matters to users

**Where.**

- The plan: plan-B 5.3. Cell B1: "Printed: ... the local tests, Q-drop's PIT histogram". Cell
  B2: "Printed: the tail-index warning's rate on every fitted ratio of B1 and B2 (Q-ok, Q-drop,
  Q-ratio-ok, Q-ratio-mis, Q-ratio-int; no new fits)". Plan review B3 m2 added the B2 line,
  because a binned density's ratio can have a heavier tail than the truth.
- The code: `_learner_assessment_dose_cells.py:62-72` and `:111-126` compute `tail_warning`,
  `local` and `histogram` for each data set. The row builders,
  `learner_assessment_dose_properties.py:124-140` and `:162-170`, keep only the flag with `pvalue`
  or `max_abs_z`. The values were computed and then discarded.
- The docs: `learner-assessment-dose.md:155-157` and `:251`, and `validation-methods.md:3801-3803`
  and `:3820-3821`, now say the readings were not recorded.

**Failure.** The probe (`b-review3/tail.py`, 100 fresh data sets per pipeline, n = 1000) gives
these rates for the tail-index warning (`alpha_hat < 2.5`):

| pipeline | warning fired | balance flag | warning and flag | median tail index |
| --- | --- | --- | --- | --- |
| Q-ok, density-route ratio | **72 of 100** | 12 of 100 | 10 | 2.28 |
| Q-drop | 12 of 100 | 100 of 100 | 12 | 3.03 |
| Q-ratio-ok | 0 of 100 | 5 of 100 | 0 | 5.22 |
| Q-ratio-int | 0 of 100 | 5 of 100 | 0 | 5.14 |

So, on the study's valid density-route pipeline, the library prints on about 7 of 10 fits that
"the ratio's estimated tail index is ..., near or below 2, where its second moment would be
infinite ... and the fit's interval may be unreliable too" (`_learner_assessment.py:1396-1400`).
That pipeline's interval covered 0.9725 over 2,000 draws, and its true ratio has every moment.
This is the false-warning rate that review B3 m2 required the study to print. A user cannot
read the warning without it. The docs now say only that "no study has measured that rate", which
hides a measured-to-be-large effect behind an absence. The warning probably also explains part
of the Q-ok balance flag rate of 0.17: in the probe, 10 of 12 flags carried the warning.

**Is "no study has measured that rate" adequate?** No, for three reasons:

- Plan-B governs. It declared these readings as outputs of this study, and they need no new fit.
- `guide/science.md` ("Defects found along the way") says to fix issues within the row and not
  defer them. A row builder that drops declared outputs is a study-code defect.
- The cost is small.

**Fix.**

1. Make a declared, audited rerun of only the 1,000 B1 and B2 keys (`dose_coverage` Q-ok and
   Q-drop, `dose_balance` Q-ratio-ok, Q-ratio-mis and Q-ratio-int) on their committed seeds
   (`sample_seed` and `tool_seed`). Follow the `band_rerun.py` pattern: refit the selected keys
   with their committed seeds, then replay every committed row of those keys. The flags must
   match exactly, and the p-value and `max |z|` must match within tolerance. A miss means the run
   is not the same and needs a full rerun.
2. Write a declared property artifact, through `property_artifacts` and
   `generate_property_artifacts`. Per data set it holds each ratio's tail index and warning, the
   three Bonferroni-adjusted local p-values, and the 10-bin PIT histogram. Record it in the
   manifest.
3. Quote the measured warning rates on the evidence page and in `validation-methods.md`,
   together with the Q-ok direct-simulation coverage, so that a warning is not read as a broken
   interval. Print Q-drop's pooled PIT histogram and a summary of the local tests.

**Cost**, from the run's own rates. The run took 30,756 wall-seconds on 4 cores, about 34
CPU-hours, against the design test's 33. The coverage, balance, oracle and primary families
together are `MEASURED_OTHER_HOURS = 0.7` CPU-hours. The 1,000 B1 and B2 fits run about 0.75 s
each (Q-ok's ladder key is 180 s for 241 fits) plus three refit-free `learners()` calls. That is
about 0.3 CPU-hours, roughly 5 to 10 minutes of wall time on a 4-core runner plus setup.

If the harness cannot add an artifact without the full driver, the full regenerate with the
readings as a property artifact costs about 34 CPU-hours (about 9 h on 4 cores). That is still
in scope for this row.

Do not change `BALANCE_TAIL_INDEX = 2.5` after seeing these rates. Doing so would tune a declared
constant on the study's data. A wording change to the warning is S5.

### S1 (should-fix). The 16% coverage flag on Q-ok is real misfit, and the docs both under-read and over-read it

**Surprise 2: is Q-ok's density correct?** No. The hazard design (`laws.hazard_learner`,
`PairwiseCovariates`) is `logit h_k(W) = alpha_k + beta' [W, W_i W_j]`: free bin intercepts and
`W` effects shared across bins. A Gaussian location family `A | W ~ N(mu(W), 1)` does not have a
logit hazard that is additive in the bin and `mu`, because the slope in `mu` varies across bins.
The model therefore misfits by a fixed amount at every n. Plan-B 5.2 already says "density close
but not exact".

The probe confirms this (`b-review3/qok_n.py`, fresh seeds):

- n = 1000: 39 of 200 flagged (0.195, mean p 0.28), consistent with the study's 32 of 200.
- n = 4000: **34 of 34 flagged** (every p-value at its floor of 0.005).
- n = 16000: 3 of 3 flagged.

If a correct parametric density erred only through estimation noise, its rejection rate would
stay roughly flat in n, because both the miscalibration and the test's resolution scale as
`n^-1/2`. A rate that goes from 0.2 to 1 shows bias. The test's size is exact where its null
holds: the oracle gives 50 and 49 of 1,000. So the 16% is power against real misfit, not a size
failure of the test.

**Failures in the docs.**

- `learner-assessment-dose.md:144-145`: "a learned density close to the truth ... as the test's
  null of exact calibration predicts". "Close to the truth" is not measured, and the null
  predicts no 16%.
- `learner-assessment-dose.md:247`: "the rate grows with n" is not measured by any registered
  study.
- `methods-learners.md:591-593` and `nuisance-learners.md:363`: "a learned density that works".
  This mixes up the estimator's validity with the density's correctness, and suggests that the
  flag was false.
- `validation-methods.md:3737`: "On a learned binned density the test is conservative" is stated
  as general, and `:3744-3746` contradicts it.

**Fix: what the user docs must say.**

1. A flag means the fitted density is miscalibrated given the covariates by more than n can hide.
   Q-ok's hazard cannot represent the Gaussian dose exactly, and its estimate still covered
   0.9725. So a flag is about the density. Whether the estimate moves is for drift and the swaps.
2. No flag is not a pass. The same misspecified density went unflagged on 168 of 200 data sets
   (84%).
3. Drop "grows with n", or measure it: a Q-ok n = 4000 coverage cell adds about 0.3 CPU-hours to
   B1's rerun. Alternatively state it as theory ("a fixed miscalibration is flagged more often as
   n grows") without attributing it to Q-ok.
4. Narrow `:3737` to "on a law the hazard learner represents".

### S2 (should-fix). The user guide reports half of each reading

**Where.** `methods-learners.md:586-594`.

- The guide quotes the density check's 16% on Q-ok, but not the balance check's 17% on the same
  pipeline's density-route ratio, nor Q-ratio-ok's 5.5%.
- "Both flagged every data set when the treatment model left out a covariate" holds only
  pipeline by pipeline: density on Q-drop 200 of 200, balance on Q-ratio-mis 200 of 200. The
  balance check on Q-drop's own ratio flagged 197 of 200.
- The guide gives the ladder's power (about half) but not that the valid dose pipeline was
  rejected on 41 of 200 data sets at 0.7, 38 of them with `rho < 1`.

**Fix.** Add one sentence each. Phrase the "every data set" claim per check.

### S3 (should-fix). A downward ladder rejection is a true reading, and nothing tells the user its direction

**Surprise 3: what the user sees.** The ladder gives no verdict: `flagged=None`
(`refute.py:4906-4916`, `_learner_assessment.py:2114`). The reading prints each rung's `rho` with
its 95% interval and p-value (`_learner_assessment.py:1871-1895`), then two direction-neutral
texts:

- "a small p-value is a reason to look further, not proof that the standard error is wrong"
  (`refute.py:4976-4985`);
- `would_show`: "A scatter ratio whose interval excludes 1 is a reason to look further at the
  reported SE" (`_learner_assessment.py:1916-1920`).

So a downward rejection is shown as a reason to look further, not as a problem verdict.

**It is not a false alarm.** Q-ok's SE is long. The direct-simulation SE ratio is 1.0980, and
the primary row's is 1.0858 (99% interval 1.028 to 1.148). Q-ok's mean `log rho` is -0.079, and
Q-ok-C's SE ratio is 1.0741. A two-sided test then rejects downward far above 2.5%. The ladder is
reading a conservative SE correctly.

**Failure.** Nothing says which side is which. A user with `rho = 0.85, p = 0.01` sees a reason to
look further at the SE, with no hint that this is the direction where the interval is wider than
needed.

**Fix.**

- Docs: say what `rho < 1` and `rho > 1` mean, in `methods-learners.md` near line 521 or 593 and
  in `nuisance-learners.md`. Below 1, refits scatter less than the reported SE predicts: the SE
  may be longer than needed, or the variance may not scale as `1/m`. This is not the short-SE
  direction.
- Library: add the same sentence to `_opt_in_reading` for a rung whose interval lies below 1.
  This is text only. No study row reads it, so nothing is regenerated.
- Both changes are within the row. They print no pass.

### S4 (should-fix). Valid-side rows publish "pass" on the evidence page

**Where.** `learner-assessment-dose.md:68`, `:74`, `:84`, `:88`, `:91`, generated from
`descriptions.py:16008`, `:16035` and `:16095`.

**Failure.** For example: "Q-ok ... whether the coverage test's global p-value is at most 0.05 |
the valid side of G2's detection rule | rejection rate 0.1600 | **pass**". A reader takes this as
Q-ok's density passing the coverage test, which the standing rule forbids in spirit. Part A
published its valid side, `P-ok__top`, as diagnostic and "reported".

**Fix.** Keep the role, since changing it would rewrite artifacts. Reword the "what must hold"
text, for example: "read by G2's detection rule; the verdict is G2's, not one on this pipeline's
density". Docs only, no rerun.

### S5 (should-fix). The tail warning's text and docs need the B1 rate

**Where.** `_learner_assessment.py:1396-1400` and `validation-methods.md:3801-3803`.

**Failure.** See B1: the warning ties a fired warning to "the fit's interval may be unreliable
too" on a ratio built from a binned density, where it fires on most valid fits.

**Fix.** Once B1 measures the rate, quote it beside the warning in the docs. Consider adding a
clause to the reading on the density route, saying that the estimated ratio's tail follows the
fitted bins and can be heavier than the truth's. Keep the threshold.

### Surprise 4. Q-ratio-ok balance at 11 of 200 against the pilot's 3 of 400

This is consistent with nominal. P(X >= 11 | Bin(200, 0.05)) is 0.42, and 0.21 at the oracle's
measured level of 0.0415; the Clopper-Pearson 95% interval is 0.028 to 0.096. It is not
consistent with the pilot (Fisher p = 0.0006). But the pilot was not the library: plan-B 5.5
re-implemented the estimator on stacked logistic fits, and its 0.0075 sat below even the true
ratio's level. The pilot is the outlier, there is no defect signal, and G4's margin is wide.

**Nit fix.** `validation-methods.md:3779` sets the two side by side as if they measured one
estimator. Label the pilot as a re-implementation, or drop it, and quote 11 of 200.

### Nits

- **N1.** `learner-assessment-dose.md:136-138` says the ladder "caught Q-ins's SE shortfall ... on
  0.5350 of data sets in either direction". One of those 107 rejections was downward. Catching
  the shortfall is 106 of 200 (0.53).
- **N2.** `learner-assessment-dose.md:138-139`, "its standard error is, if anything, long": cite
  the direct-simulation SE ratios 1.0980 and 1.0741, which the page already carries.
- **N3.** Plan-B 5.3 B3 lists "rejection rates in both directions ... the mean `log rho` and its
  spread, the small rung" as printed. The page prints only the top-rung directions and mean `rho`.
  All of these come from committed rows with no rerun. A `claims.py` quantity or the measured
  column could print them:

  | cell | mean `log rho` (SD) | up / down |
  | --- | --- | --- |
  | Q-ok top | -0.079 (0.133) | 3 / 38 |
  | Q-ok small | -0.033 (0.132) | 10 / 24 |
  | Q-ins top | 0.125 (0.075) | 106 / 1 |
  | Q-ins small | 0.114 (0.075) | 96 / 1 |
  | Q-ok-C top | -0.049 (0.070) | 0 / 23 |
  | Q-ins-C top | 0.127 (0.067) | 107 / 0 |
  | Q-ok-M top | -0.018 (0.079) | 8 / 18 |
  | Q-ok-M small | 0.003 (0.091) | 14 / 12 |
  | Q-ins-M top | 0.205 (0.130) | 169 / 0 |
  | Q-ins-M small | 0.185 (0.075) | 164 / 0 |

- **N4.** `methods-learners.md:589-590`, "Both held their 5% error rate": balance on D1-C read
  0.058, within G8 but above 5%. Say "rejected 4.4% to 5.8% of data sets".
- **N5.** The generated measured column of the separation rows (`learner-assessment-dose.md:79`,
  `:81`, `:83`) prints the two-sided rate beside a rule on upward rejections. Add the upward count
  in `document.py`.
- **N6.** `test_seeds_are_distinct_across_families_and_sets` checks the seed function and not that
  `_draw` seeds each key with it. A one-line assertion on one key of each family would bind the
  two. Optionally, `refute.py:4988-4992` (`_LADDER_PLAIN`) also quotes Part A's "43% to 50%" on a
  dose fit, where the dose study measured 0.205, 0.115 and 0.13 two-sided at 0.7.

## Recommendations on the registrar's surprises

1. **Measure, do not waive.** Rerun the 1,000 B1 and B2 keys on their committed seeds, replaying
   the committed rows, and write the declared readings as a property artifact: about 0.3
   CPU-hours, 5 to 10 minutes on 4 cores. The tail warning fires on about 72% of the valid
   density-route fits in the probe, so its rate belongs in the docs before users see it (B1, S5).
2. **Real misfit, not a size failure.** The oracle size is exact, and Q-ok's additive logit hazard
   cannot represent the Gaussian dose (probe: 0.2 at n = 1000, 1.0 at n = 4000). The docs must
   say that a flag is about the density and not the estimate, that no flag is not a pass (84%
   unflagged), and drop or measure "grows with n" (S1, S2).
3. **The library shows a reading, not a problem.** The ladder gives no verdict, and the
   downward rejections read a genuinely long SE (SE ratio 1.098), so they are not false alarms.
   Add a direction sentence to the docs and to the ladder reading (S3). Text only, no
   regeneration.
4. **Consistent with nominal.** 11 of 200 against 5% gives p = 0.42. The pilot's 3 of 400 was a
   re-implementation outside the library. Relabel or drop the pilot number.
