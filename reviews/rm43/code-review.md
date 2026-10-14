# RM43 code review (src and tests)

Branch `claude/project-thread-tfriq0` against `origin/main`, `git diff origin/main -- src tests`
(36 files). Ledger: `RM43-verdicts.md` sections 3 and 4, `RM43-plan.md` rev 2 section 3a.

Checks run:

- `.venv/bin/pytest -q -p no:cacheprovider` on all 22 changed test files: pass.
- The same on `test_inference_status_registry`, `test_red_cell_ledger`,
  `test_arm_indexed_stacked_mar`, the bootstrap-reading suites (`test_inference`,
  `test_few_cluster_reference`, `test_ctmle`, `test_causal_study`, `test_derived_scale_and_bootstrap`,
  `test_bootstrap_*`, `test_weighted_estimand`, `test_known_treatment_mechanism`,
  `test_selector_path_inference_reach`), `test_post_fit_assessment_battery` and
  `test_documentation_api`: 1161 passed.
- `ruff check` and `ruff format --check` on the 36 changed files: clean.
- Every `F`/`X` id cited in `src/` resolves to a `docs/roadmap.md` heading. The only unresolved
  tokens are pre-existing non-citations (`F1` policy plan, `P0`, `X20-bootstrap` owner key).
  No `F6`, `F8`, `F9`, `F10`, `F11`, `F17`, `F25` citation remains in `src/` or `tests/`.
  `LEARNED_RULE_SENSITIVITY_REFUSAL` has no remaining reference.

No BLOCKER. No refusal was lifted and no capability was implemented: every changed path still
raises `CapabilityError`/`ValueError`; the only new raises (`CTMLE._check_policies`) replace a
refusal that already fired for the wrong reason. The bootstrap change is the only behaviour change.

## HIGH

### H1. `estimated_weight_plugin` now names X50 for the per-arm C-TMLE fit, which X50 does not hold

`src/cleverly/_inference_status.py:236-262`. The status is shared by a guarded `DRTMLE` fit and a
per-arm outcome-adaptive `CTMLE` fit with `weights_estimated=True`
(`src/cleverly/estimators/ctmle.py:938-942`). Before RM43 both were owned by F5. Now
`reopened_by="X50"`, the reason says "X50 ... reopens this for DRTMLE", and the
`assessment_note` tells a C-TMLE user that "X50 in the roadmap is the condition that reopens it".
X50 is "Further DR-TMLE compositions" and its part (f) covers DR-TMLE only. F5 (`roadmap.md:1930`)
no longer lists the C-TMLE case, and no X51/X52 part names it. The per-arm C-TMLE estimated-weight
claim is orphaned, and the post-fit note cites a wrong row for that fit. The verdict ledger (C-review
D12, `hard-stop-review.md:103`) judged only the DR-TMLE half.

Fix: decide the C-TMLE half (the D12 argument, "the conditional reading does not use efficiency",
reads the same for the Theorem 1 curve of Benkeser, Cai and van der Laan 2020; if accepted, widen
X50 (f) or add an X51/X52 part; otherwise keep a kept-claim row in F5). Then make the reason name
both rows, e.g. "... X50 in docs/roadmap.md reopens this for DRTMLE, and <row> for the per-arm
CTMLE fit", and, because `assessment_note` is per-status, phrase it to name both rows. Add a
per-arm `CTMLE` case to `tests/unit/test_estimated_weight_status.py` that pins the C-TMLE row.
`inference.md:106` "declared by" also omits the C-TMLE fit (pre-existing; fix in the same edit).

## MEDIUM

### M1. A cross-fitted per-arm C-TMLE fit with a missing treatment now cites X53, which holds `TMLE` only

`src/cleverly/estimators/composite.py:503`: `open_row = "F21" if method == "drtmle" else "X53"`.
`method` is `"collaborative_tmle"` for a per-arm OAT `CTMLE` that reaches this branch
(`composite.py:480-491` lets `per_arm_oat` through). X53 (c) is "a cross-fitted `TMLE` with a
missing treatment" (`roadmap.md:1297`, `hard-stop-review.md:111`), and no verdict row covers the
per-arm C-TMLE. `tests/unit/test_outcome_adaptive_per_arm_extensions.py:1115` pins the X53 text for
that fit, so the misattribution is locked in.

Fix: either `open_row = "X53" if method == "tmle" else "F21"` (keep the C-TMLE case under the
pre-RM43 owner) and change the test to `roadmap F21`, or add the per-arm C-TMLE to X53 (c) with
its own verdict row. Same question for `_LEARNED_RULE_REASON` (`composite.py:425-430`): the verdict
(`hard-stop-review.md:150`) chose X53 (c), but X53 (c) never mentions a learned rule; one clause
there ("including a learned-rule value") would make the citation checkable.

### M2. Changed refusal texts with no test that pins the new citation

Plan acceptance is "a pre-fit test for each refusal that changes". These pass only because their
tests match an unchanged prefix or read the constant itself:

| changed text | file:line | current test | add |
| --- | --- | --- | --- |
| incremental beside another axis, "X57 tracks the joint fit of several axes" | `tmle.py:989` | `test_ipsi_fit.py:106`, `test_shift_fit.py:171` match "cannot solve their score equations at once" | assert `"docs/roadmap.md X57 tracks the joint fit"` in the same pre-fit tests |
| MSM beside regimes/policies, "X57 tracks this stop" | `tmle.py:1018` | none found by text | a `NeverFit` pre-fit row in `test_refusals_before_the_nuisance_fit.py::MOVED` |
| C-TMLE clustered, X51 and F22 | `ctmle.py:1870-1872` | `test_fold_policy_rules.py:671` matches the prefix | match `"X51 tracks the point estimate with a cluster as the unit, and docs/roadmap.md F22"` |
| missing-outcome CV-TMLE `repeats`, X53 | `tmle.py:2115-2116` | `test_arm_indexed_stacked_mar.py:177` pins the remedy only | pin `"(X53 in docs/roadmap.md). Set repeats=1"` |
| missing-outcome fold targeting, X53 | `tmle.py:2120-2121` | `test_arm_indexed_stacked_mar.py:183` pins the remedy only | pin `"with missing outcomes (X53 in docs/roadmap.md)"` |
| plug-in OV limits, new `nu2_estimator='doubly_robust'` alternative | `omitted_variable.py:237-239` | constant self-equality; `test_documentation_links.py` pins ids only | assert the alternative sentence in `test_omitted_variable_refusals.py` near `:940` |
| E-value CDE, the per-arm factor reason | `evalue.py:104-109` | constant self-equality; ids pinned | assert `"one bounding factor per arm"` in `test_evalue_direct_effect_refusals.py` |
| `DRTMLE(incremental=)`, F5 | `drtmle.py:762` | `test_refusals_before_the_nuisance_fit.py:501-504` matches the prefix only | pin `"(docs/roadmap.md F5). Fit a plain TMLE"` as the `policies=` row does |

## LOW

### L1. The new bootstrap test hard-codes the flag value

`tests/unit/test_ltmle_bootstrap.py:362-399`. The in-sample half asserts `inferential is True` and
`"percentile CI"`. The flag's documented contract (`tmle.py:465-471`) is that a red
`boot_ate_point_tmle` cell sets `POINT_BOOTSTRAP_INFERENTIAL = False`; that edit would then break
this test for a reason unrelated to cross-fitting. Fix: assert
`in_sample["ate"].bootstrap.inferential is tmle_module.POINT_BOOTSTRAP_INFERENTIAL`, and add a
`monkeypatch.setattr(tmle_module, "POINT_BOOTSTRAP_INFERENTIAL", True)` before the cross-fitted fit,
so the cross-fitted half witnesses the `not self.cross_fit` term alone. Optionally add one
`DRTMLE(cross_fit=True)` fit, since DRTMLE inherits the hook. The test is otherwise meaningful:
reverting `tmle.py:790` makes `cross_fitted[...].inferential` `True` and the test fails.

### L2. The incremental-intermediate redirect names a call form the API does not take

`tmle.py:2838-2839`: "IPSI(regimens=[...]) on LongitudinalData with treatment=[A, Z]". `IPSI.fit`
takes a frame and the keyword `treatment=[A, Z]` (`longitudinal/estimator.py:3173-3178`); a user
does not build a `LongitudinalData` for it. Fix: "... fit on the frame with treatment=[A, Z]". The
`DynamicRegimen` plan form itself is valid (`tests/unit/test_ipsi_e2e.py:186`).

### L3. `CTMLE(incremental=)` still cites no roadmap row

`ctmle.py:1852-1858`. Its sibling `_POLICIES_REFUSAL` (`ctmle.py:499-505`) now cites F5 for the
same reason ("each candidate g defines a different parameter"). Fix: append "docs/roadmap.md F5
tracks this stop." and pin it.

### L4. Stale names after the re-cite

- `tests/unit/test_summary_and_message_accuracy.py:319`
  `test_a_cross_fitted_fit_with_delta_names_f21_and_the_in_sample_fit` now asserts X53. Rename to
  `..._names_x53_...`.
- `tests/unit/test_documentation_links.py:321` lowers the negative control from 6 to 5 distinct
  items without saying why. Add a comment: the seven constants now cite X47, X48, F12, F13, F15.

### L5. Scope: one docstring changes a method claim, not a citation

`tmle.py:569-571` rewrites the `targeting_scheme="fold"` description ("the fold-specific update of
Zheng and van der Laan (2010, Theorem 1)") and drops "retained for diagnostics and comparison". It
agrees with `docs/technical-reference/cv-tmle.md:178`, so it is correct, but it is outside "RM43
changes citations only". Record it in the PR body.

## Checked and correct

- **Bootstrap change** (`tmle.py:790`, `return POINT_BOOTSTRAP_INFERENTIAL and not self.cross_fit`).
  `self.cross_fit` is the constructor flag (default `True`, `tmle.py:822,872`) and the single source
  for `crossfit_plan`/`_folds` (`tmle.py:2949, 3865`), so it is exactly "a split was drawn".
  `DRTMLE` inherits it unchanged, and its reduced cross-fitting requires `cross_fit=True`
  (`drtmle.py:702-707`). `CTMLE._bootstrap_inferential` (`ctmle.py:948-968`) returns `False` for
  `"oat"` and otherwise calls `super()`, so selector strategies get the rule. No other subclass
  (`grep "class .*(TMLE|DRTMLE|CTMLE)"`). In-sample behaviour is unchanged (`False and ...` is never
  reached; `True and not False` is `True`). Labels flow through the existing
  `attach_bootstrap(..., inferential=)` and `bootstrap_is_diagnostic`/`bootstrap_column`, which the
  LTMLE path already uses; `derived_bootstrap` inherits `all(summary.inferential)`.
  Studies: `tests/studies/full_refit_bootstrap_properties.py:275` fits the point cell with
  `cross_fit=False`; `known_mechanism_properties.py` reads `result.bootstrap.summary()` directly
  and its fit default is `cross_fit=False` (`canonical_known_mechanism.py:174`). Nothing in
  `tests/studies` or `tests/canonical` reads `.inferential` or a cross-fitted point bootstrap label.
  Note (pre-existing, not RM43): an in-sample `DRTMLE` bootstrap stays inferential on a cell that
  measured `TMLE` only.
- **reopened_by**: `few_cluster_plugin` and `constant_node_plugin` to X54, `estimated_weight_plugin`
  to X50 match `inference.md:106-108`; `test_inference_status_registry.py:109-142` checks reason,
  note, heading and table link. The X54/F28/F31 split in the reasons matches `roadmap.md:1310-1331`.
- **Red-cell owners**: F18, F19, F27 headings exist (`roadmap.md:1662, 1752, 1949`) and match
  `_OWNER_ANCHORS` in `tests/studies/evidence/red_cells.py:70-75`; F28 stays a row of the Red-cell
  owners table (`roadmap.md:570`, with the note at `:532-535`), which `red-cells.md:100` links
  through `#red-cell-owners`.
- **Typo** (`drtmle.py:765-768`): "under a static treatment, and {keyword}= is a different score
  equation" is correct; the split X50 (interventions, msm) and F5 (policies, incremental) matches
  X50 (a), (b) and the F5 kept-claim table.
- **CTMLE Shift wrong-reason fix** (`ctmle.py:1879-1896`): `policies=` is asked before the dose
  check, so a shift on a binary column no longer meets `_DISCRETE_TREATMENT_REFUSAL`; a real dose
  with `msm=` still meets the dose refusal first. `interventions=` and `msm=` get named X51
  refusals. All three are pinned pre-fit with `NeverFit` learners
  (`test_refusals_before_the_nuisance_fit.py` `MOVED`, asserted with `NeverFit.calls == 0`).
- **Refusal content**: each changed message keeps its failed condition and its alternative, except
  where the pre-RM43 text had none (learned-rule bound, replay and E-value; unchanged in that
  respect). Simulated-confounding constants are pinned by text, by citation order
  (`test_each_missing_science_refusal_cites_its_rows`) and, for `_MISSING_TREATMENT_REFUSAL`, by a
  refusal-before-draw-or-refit test. Learned-rule rows are pinned per row with their X11 part.
- **numpydoc/ruff**: changed docstrings keep `name : type` form; ruff check and format are clean.
