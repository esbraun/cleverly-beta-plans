# X221 implementation review, Part B

**Verdict: merge after fixes.** The label code and the 91 declarations are right. One tutorial, its test and four
statements in the reference and the user guide still describe the labels from before this change.

Read: `origin/main...06d2800a`, against `plan-b.md` rev 2. Counts: **0 blockers, 3 majors, 5 minors, 0 nits.**

The changed tests of `test_ltmle_bootstrap.py`, `test_gformula_rule_support.py` and `test_longitudinal_score_label.py` were read, not run.

Method: a script listed every `cleverly*` primary and every property cell of the 41 cited studies, with its verdict, from
`performance-tests.csv` and `properties.csv`. That list was compared by eye with the declared targets. Study fits were
traced and mutated by monkeypatching. The inventory, target, bootstrap, policy-map, policy-variance and tier test
modules and the changed test of `test_longitudinal_repeats.py` ran at this commit: no failure. The fast suite did not run.

## Verified, no finding

- **Plan conformance.** Cases 1 to 11 are built. Nothing outside the plan changed, apart from the correction about 12 clusters.
- **Numbers.** The diff of `src/` changes labels, reasons and limits only. No estimate, SE, interval or band value is read
  from a label.
- **Inventory.** Compared for G01, G05.in_sample, G08.cross_fitted, G10.continuous, G10.categorical, G24.mtp.in_sample,
  G28.d2 and g, G29.g1, g2_g5 and g4, G33.cross_fitted, G39 tau2, tau3 and tau5, G40, G41 (all), G44.law_d and law_i, G46
  binary_k5, G56, G67 and RZ05. No declared target lacks a gated check, and no passed calibration target is undeclared.
  Each red target that is declared has its shortfall in the row.
- **Decision b.** The row licenses `point` alone and declares the level of always from its percentile cell. The point
  record of that level matches, and the difference and never do not.
- **Decision c.** `categorical_mtp` is the red cell, and its numbers match the limit to four digits. No cell of
  `G10.continuous` is red.
- **Decision d.** The tuner check reads the declared policy, and `STUDIED_TUNERS` equals the studies' own cells.
- **Decision e.** The exemption needs the exact set. A narrowed `CausalStudy` band stays experimental (`study.py:4432`, `:4486`).
- **Traces.** `G10.continuous` with `policy_weighted` keeps natural and the two-node policies and drops `scale at 2`.
  A trimmed fit with never added keeps the level of always alone. Both k5 bands stay supported.
- **Existing tests.** The rows patched to `targets=None` still test the marker, the combination and the status that
  their names state. The real labels of `G01` are asserted beside them.
- **`support_dispositions.py`.** One row id moves with the limit. Verdict, reading and numbers are unchanged.
- **The 12-cluster edit.** The page's fit reads `experimental`, "measured no fewer than 20". The same fit with 24 clusters
  reads `supported` on `G07`.
- Ruff check and format pass.

## Findings

### 1. Major: the model-based tutorial says `supported` where the fit now reads `experimental`

`docs/examples/model-based-over-time.ipynb`, cells 37, 42 (stored output) and 43;
`tests/unit/tutorial_semantics/model_based_over_time.py:283-285`.

Input: the page's own g-formula fit of `targeted` against `never`. Run at this commit, `ate_regimen[targeted vs never]`
reads `experimental` on `G29.g2_g5`: the study scored the level of a rule and no difference of one. The page says "The
g-formula's fits read `supported`, because its study checks a plan that reacts to a recorded covariate", and the test
asserts `supported`, so it will fail when the notebook is executed (the test itself was not run).

Fix: correct the two sentences, the output and the assertion. State that the study scored the rule's mean and not its
gain. Search result: no other stored output prints `supported` for an end-of-study target that is now undeclared
(`sequential-pricing` is already in hand).

### 2. Major: the docs still say that the G46 label does not check the quantity

- `docs/user-guide/inference.md:438`: "It does not check $n$, the learners or the quantity."
- `docs/technical-reference/longitudinal-tmle.md:2504`: "it does not check $n$, the learners or the quantity. A fit at
  another $n$ or on another quantity reads as the row".
- `docs/technical-reference/longitudinal-tmle.md`, "The two learned rows ... license the point estimate only" (long-horizon
  section, near line 5022). They now support nothing, as line 2338 of the same page says.

Input: `G46.tmle.categorical_k5`. The BCa record of `ate_regimen[respond vs low]` is experimental and that of
`ey_regimen[respond]` is supported. Plan section 5 asked for this sentence to change, and only the row's note did.

Fix: say that the label checks the quantity and its interval kind, but not $n$ or the learners, and link the targets
section. Say that the learned rows support no estimate.

### 3. Major: no test fails when the bootstrap band loses its exemption

`src/cleverly/longitudinal/estimator.py`, `band_support(..., kind="bootstrap_band", targets=...)`.

Input: drop `targets=` at that call. The bootstrap band of `G46.tmle.categorical_k5/k5__simultaneous_band` turns from
`supported` to `experimental`. All 62 band and long-horizon tests selected from `test_measured_targets.py`,
`test_long_horizon_support.py` and `test_bootstrap_intervals.py` still pass. `TestMeasuredBands` fits `G23.cross_fitted`
only, which reaches the other call site. For the two G46 rows it compares sets and reads no label.

Fix: fit that case with `n_bootstrap=5`, `bootstrap_interval="bca"` and `simultaneous=True`, assert that `bootstrap_band` is
supported, and add the dropped argument to `MUTATIONS`.

### 4. Minor: the planned waiver for `longitudinal-estimators.md` is not true

The page says that the ratio-trim study "checks the capped point estimate, but only when every outcome model is a
`LinearRegression`". This change touches that estimate: `G56.*` now supports the mean of always alone, so never and the
difference read `experimental`, and the page does not name the target. The page's other labels (structural nested means,
blip projections, repeated fits, Markov order) hold.

Fix: add "for the mean under always treating" to the sentence, and drop the waiver or reword it for the rest.

### 5. Minor: the g-formula support table names no target for three rows

`docs/technical-reference/parametric-gformula.md:239-242`. `G29.g3` lists its targets. `G29.g1`, `G29.g2_g5` and `G29.g4`
read "point, Wald" for "static, rule, ... regimens", which also covers the difference of a rule. That is now
experimental, and it is the reading that finding 1 repeats.

Fix: name the levels and the one difference for each row, or link the targets section as `G29.g3` does.

### 6. Minor: two limits leave out a plan that was studied

`src/cleverly/_support_rows.py`, `_CAPPED_SHIFT` and `_BRANCHED`. The study also scored `up then history`, whose second node
shifts by an amount that depends on the earlier dose, and `p3`, a smooth nonlinear map. "The policies studied shift the
dose by 0.5 under a cap at both decisions, or keep the first dose and scale the second" is therefore incomplete on
`G10.continuous`, `G10.continuous_cross_fitted` and `G24.mtp.in_sample`. The other limit texts were compared with the study
definitions and hold.

Fix: add both plans.

### 7. Minor: the percentile paragraphs name the exception of `G11.nodes4` and not that of `G01`

`docs/technical-reference/inference.md:1743-1752` lists `G01` among the rows with a supported percentile interval, then
narrows `G11.nodes4` alone. `longitudinal-tmle.md:2503` does the same. On `G01` only the level of always and always against
never are supported now.

Fix: add `G01` to the sentence on scored targets.

### 8. Minor: "experimental at any other" delta is false at 1

`docs/user-guide/longitudinal-plans.md`, the `RiskRatioTilt` paragraph. `RiskRatioTilt(1.0)` is the natural course, whose
level the study scored: `ey_regimen[natural]` reads `supported` on `G10.rr_tilt`. `longitudinal-tmle.md:3756` has the same
wording.

Fix: "at any other except 1, which changes nothing".

## Repeat review

Read: `git show ed38f0f7`, the fixes only. **Verdict: merge after two one-sentence fixes.** Counts of open findings:
**0 blockers, 0 majors, 2 minors, 0 nits.** The three majors are closed.

| finding | fixed | note |
| --- | --- | --- |
| 1 | yes | cells 37, 42 and 43, the stored output and the assertion agree: both gains read `experimental`. |
| 2 | yes, with a new error | The two sentences on what the label checks are right. The sentence on the learned rows reaches the right label for a false reason, finding 9. |
| 3 | yes | `bootstrap_band_without_its_targets` ran. The band is `supported` without the mutation and `experimental` with it. |
| 4 | yes | `G56.*` declares the level of always, as a point. |
| 5 | yes for `G29.g1` and `G29.g2_g5` | `G29.g4` overstates, finding 10. |
| 6 | yes | See below. |
| 7 | yes | The `G01` percentile targets are always, and always against never. |
| 8 | yes | Both pages except a delta of 1. |

**Finding 6, checked.** `up then history` has a passing primary row for its level and its difference in `mtp_continuous`,
`mtp_continuous_crossfit` and `sdr_mtp`. `p3` has the same in `boundaries_ltmle` and `boundaries_sdr`. The cross-fitted row does
not name `p3`, which is right. The second dose of `up then history` moves by 0.5 where the intervened first dose is above 3
and the cap allows it, and by 0 elsewhere. `p3` is one strictly increasing smooth piece at both nodes. Both descriptions hold.

**Tests run, one worker.** All of `test_measured_targets.py` and `test_measured_target_inventory.py` (764 passed), the
documentation runtime tests of both notebooks with the slow refit cells (20 passed), and `test_documentation_links.py`
(7,702 passed). The fast suite, `nox -s docs` and `tests.prose` did not run.

### 9. Minor: the reason given for the learned `G46` rows is false

`docs/technical-reference/longitudinal-tmle.md`, near line 5022: "The two learned rows rest on a bias check of the third arm's
learned treatment. It scored no estimate the fit reports, so they support none".

The cell `third_arm__k5__binary_complement` scored the bias of the mean under the plan `mix`
(`tests/long_horizon_design.py:1127-1152`), and the fit reports that mean. The cell is a control: it replaces the third
arm's probability by a binary complement, and it passes only when the estimate is biased. Line 2338 of the same page says this
correctly.

Fix: "The two learned rows cite only a control cell, which is biased by design, so they support no estimate".

### 10. Minor: `G29.g4` does not support the mean of the natural course

`docs/technical-reference/parametric-gformula.md:242`: "for the mean of each regimen studied and the difference of the shift
from the natural course". The study's plans include the natural course (`canonical_parametric_gformula.py:227-235`), but its
interval cells are `shift`, `dose`, `rule_dose` and `contrast`. The declaration has no natural level, and
`test_measured_targets.py:167` pins the supported set without it. `ey_regimen[natural course]` reads `experimental`.

Fix: "for the means under the shift, the fixed dose and the dose rule, and the difference of the shift from the natural course".
