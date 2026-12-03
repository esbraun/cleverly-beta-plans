# X132 Part A, implementation review 1

Verdict: **merge after fixes** (no blocker; the majors are missing witnesses, one untested refusal
branch and one study-path gap, each fixable in this row without another full review).

Reviewed: `git diff 2c776213...ee73b3da` (e08c9b04..ee73b3da) in a detached worktree at
ee73b3da, against plan rev 7 and `progress.md`. Counts: **0 blocker, 3 major, 5 minor, 2 nit**.

## Verified, no finding

- **Plan conformance (Part A code).** Every sec. 3 file is built: `_weight_refusals.py`,
  `_weight_calibration.py`, the realised-arm accessors with NaN at an unmatched arm, the
  `_at_realised_treatment` fix and the intermediate report's recorded mask, `_family_size` read by
  the slope rule, the summary, `learners()` and the slope study's `read()`, `covariate_balance`
  bands (`_balance_bands.py`), summary, plot whiskers, exports, docs_map, roadmap. Additions outside
  the plan are justified: `without_roadmap` "Part X of IDnnn" (a summary leak) and the
  backend-route rows in `test_estimator_contract.py`. One small omission is listed as a minor finding.
- **Theory.** I checked these against plan secs. 2.2-2.10 and traced them on a binary
  cross-fitted fit and a K=3 ATT array law:
  - the moments `w(D/s-1)` with the diagonal `w^2(1-s)/s`;
  - the cluster cross term `S^T S - diag(own)`;
  - unclustered df equal to G, and the clustered eigen rank and PSD rule with `IW_NOT_PSD` kept
    tested;
  - eq. (1), `share*(M/mass)^2`, with its null `share*V_g/mass^2`, which reduces to
    `(1/n) sum V_g/n_g` with unit weights;
  - the label-free merge and tie rule (`searchsorted(side="left")`, right-closed);
  - the first draw, the unclipped score, the bound and share per member, declared versus
    in-sample versus selected roles, and the K-arm column reads.
- **Balance bands.** I checked:
  - the integer finding rule `40m(1+k) < B+1` and the band rank
    `ceil((B+1)/(40m)) - 1`. I re-derived that a row is a finding iff its SMD lies strictly
    outside the band, NaN draws included;
  - categorical draws from the unclipped score's cumulative row, with the clipped and tilted
    weights recomputed per draw;
  - the spread's exact derivative (re-derived);
  - the plug-in centre (exactly 0 without a clip for the ATE and the ATT);
  - the null-form se with the cluster products;
  - the work cap, where `n m^2 > 5e7` matches the docs, and the batch budget;
  - seeding through `resolve_assessment_seed` and `SeedSequence([seed, BALANCE_TAG])`. The normal
    references resolve no seed.
- **Tests.** `test_weight_calibration.py` and `test_covariate_balance_bands.py`: 93 passed.
  Mutations I ran, each on a hashed copy and restored: drop the contradiction p=0, finding on
  `<=`, null-form weights from the clipped score, no in-sample band omission, intermediate read at
  level 1, NaN draw in one tail only, NOT_PSD made untested, and a last short run kept as its own
  group. Each one fails a test. The three that survive are findings M1, m1 and m2 below.
- **Plots and assessment.** `test_sweep_coverage.py` and `test_plotting_result_matrix.py`: 1649
  passed. Neither file, `_capability_sweep_support.py` nor the matrix changed. No exemption was added.
- **Nuisances.** No grep hit for learner classes, `learner_family`, `nuisance_class`, `learners=`
  or `default_library` in the src and docs diff. No support key or label reads a learner. The docs
  say no check reports that a learner passed. The guide's four points are met.
- **Row checks.**
  - The shared-test edits are each needed. The slope-study `read()`, the battery,
    tutorial-semantics, `test_w9`/`test_w13` and learner_assessment move to `_family_size`, and
    learner_assessment adds a narrow-interval mutation control. The `test_plotting_weights`
    mutation target moved with the SMD evaluator. The `_SAFE` seeding site,
    `BUILTIN_ALLOWED` and the summary-fixture readers extend coverage and loosen no gate.
  - The cross-fitting finding is reported honestly. The semantic check recomputes the
    oracle-score test (arm 1 p 0.088, arm 0 p 0.178, both above 0.0125) and the tail comparison.
    No seed changed in any notebook diff.
- **Project rules.** All changed .py files parse under Python 3.11. Compatibility: no aliases and
  no migration code. Exact laws compare at `1e-12`.
- **Docs impact** (`python -m tests.docs_impact --worktree`): it lists `cv-tmle.md`,
  `refutation.md`, `sensitivity.md` and `intermediate_at_realised_arm`. None is stale; all four
  need only a waiver:
  - `cv-tmle.md`: the accessor change moves no CV-TMLE output.
  - `refutation.md`: it does not describe the calibration check.
  - `sensitivity.md` line 150: "balance checks look for signs" is still true.
  - `intermediate_at_realised_arm`: a method of a private container.

## Findings

### M1 (major): no witness that an untested member can never be a finding

`src/cleverly/validation/_weight_calibration.py:866-879`.

- **Failing state.** I replaced `test.tested and test.omission is None` with
  `test.omission in (None, IW_SELECTED, IW_IN_SAMPLE)`. All 50 tests in
  `test_weight_calibration.py` still pass.
- **Why.** The guard implements the accepted "CTMLE collaborative mechanism: numbers only"
  decision and the in-sample omission. Every test that asserts `not t.finding` on such a member
  (`test_weight_calibration.py:751-786, 830-856`) uses a score whose p is large. The guard vanishes
  at the truth.
- **Smallest fix.** Through `members()` (the `_result`/`_nuisance` helpers), build an `IW_SELECTED`
  member and an `IW_IN_SAMPLE` member on a miscalibrated score whose p is below the cut. Assert that
  each has `finding is False`, that it is absent from `findings`, and that `passed is None`.

### M2 (major): the effect-modification refusal branch is untested on any point-family fit

`src/cleverly/validation/_weight_refusals.py:110-111`.

- **Failing state.** An EP fit, or a TMLE fit with `parameter_axis="effect_modification"`, has
  `assessment_family == "point"` (`estimators/base.py:640`), so only the `config.parameter_axis`
  branch refuses it. Deleting that branch leaves all 93 tests passing.
- **Why.** The refusal tests use stand-ins whose family is `"effect_modification"`
  (`test_weight_calibration.py:899-911`, where `_stand_in` sets `parameter_axis=None`). The roadmap's
  definition of done requires a test of every refused composition, and plan Q7 says EP refuses with
  `IMPLEMENTATION_GAP`.
- **Smallest fix.** Add a `"point"` stand-in with `config.parameter_axis="effect_modification"`,
  or a real EP fit from `_capability_sweep_support`, to `FAMILY_REFUSALS`. Assert the gap record
  and X132, and that `covariate_balance` carries it as `band_note`.

### M3 (major): B2N's fixed-bound cell cannot be reached as the plan specifies

Plan sec. 5.3 (B2N), together with `src/cleverly/data/known_mechanism.py:603-628` and
`src/cleverly/sensitivity/balance.py:946-950`.

- **Failing state.** The plan reaches B2N through "covariate_balance on a declared-mechanism fit",
  including `m = 4` with a fixed bound of 0.05 (4.3% clipped). A declared fit refuses any
  `g_bounds` that moves a declared value: I reproduced `CapabilityError` "treatment_probabilities
  has 25 values outside the truncation bounds". So that cell, its centred-at-0 control, and P0-h's
  fixed-bound arm have no shipped path.
- **Consistency.** The code agrees with the refusal: it sets the clip share to 0 for declared
  tables. The unit centre witness runs correctly on fitted fits.
- **Smallest fix.** Before P0, amend the plan: run the B2N fixed-bound cell and the P0-h
  fixed-bound arm on a cross-fitted fit whose treatment learner returns `pi_0` (an oracle learner,
  so the score stays fixed up to fold identity), or on the array path `compute_bands` with
  `reference == "normal_large"` asserted. State that a declared mechanism never clips.

### m1 (minor): the cluster products are not tested on the shipped path

`src/cleverly/sensitivity/_balance_bands.py:935`.

- **Failing state.** Replacing `null_form(lay, treatment, cluster)` with
  `null_form(lay, treatment, None)` in `compute_bands` leaves all 43 balance tests passing.
- **Why.** The cross term is witnessed only at the `null_form` level (test 24). The fit-level
  clustered tests (`:397-410`, `:1084-1097`) check that `high = centre + z*se` against the table's
  own se, and `_clustered_fit` has no within-cluster treatment dependence.
- **Smallest fix.** In `test_a_clustered_fit_uses_the_normal_reference_around_the_plug_in_centre`,
  assert that each row's `smd_weighted_se` equals `bb.null_form(lay, arm, cluster).se`, rebuilt from
  the fit. Use a fit whose treatment is constant within teams, where it must differ from the
  unclustered se. B2C would catch this later, but the unit layer should.

### m2 (minor): nothing checks that the shipped draws use the tagged stream

`src/cleverly/sensitivity/_balance_bands.py:980`.

- **Failing state.** Replacing `balance_stream(seed)` with `np.random.default_rng(seed)` leaves
  every test passing.
- **Why.** Test (j) checks the helper only. The validation-methods witness table (`:280`) claims
  "the seed rule and the stream tag; each with a deliberate-mutation control".
- **Smallest fix.** Assert that `covariate_balance(fit, random_state=s)` gives the band of
  `bb.band(bb._smd_null_draws(lay, B, bb.balance_stream(s)), rank)`.

### m3 (minor): the user-guide example numbers have no recorded generator

`docs/user-guide/assessment.md:334-339, 383-392`: "slope 0.46, 98.8% interval 0.29 to 0.64,
AUC 0.585 ...", "chi-square 65.2 on 10 df ... 66.3 ...".

- **Why.** `progress.md` says these come from a doubled-logit fit (`make_linear_ate` n=2000
  seed 7, binary Y). No script or test in either repo regenerates or checks them, so the numbers
  are not backed by code or a test.
- **Smallest fix.** Commit the generating snippet: a doc test, or a hidden cell checked by
  `test_documentation_*`. Or cite where it lives and pin the printed numbers in a test.

### m4 (minor): the user guide misstates the null band

`docs/user-guide/assessment.md:296-298`.

- **What it says.** "The band is the range of gaps that weights built from the true treatment
  chances would leave".
- **What the code does.** The band is the range under the null that the *predicted* chances are
  the true ones, drawn from the predicted chances, and the sentence's own second half says so.
- **Also.** "On a cross-fitted fit ... the table adds two columns" omits CTMLE working mechanisms,
  non-TMLE fits and fewer than 40 clusters.
- **Smallest fix.** "the range of gaps the weights would leave if the predicted chances were the
  true ones", and "on a cross-fitted TMLE fit (see the reference for the exceptions)".

### m5 (minor): `nuisance_models` docstring not updated

`src/cleverly/assessment.py:4161`. Plan sec. 3 says "its docstring names the new reading". The
docstring does not mention `weight_calibration` or the inverse-weight findings, although
`run_all` now counts them. Smallest fix: add one sentence.

### n1 (nit): contradictions with no group formed

`_weight_calibration.py:556-560, 623-624`. A member whose rows are contradictions at 0 or 1 but
form no group is `IW_TOO_FEW` with p 0 and no finding, while plan sec. 2.2 says one contradicting
row is a finding. The impact is negligible, because some group forms on any realistic n. Either
let a contradiction make the member tested, or say so in the docs.

### n2 (nit): "a tag apart from every other stream the package seeds"

`validation-methods.md` seed row. The test checks the named tags only. Write "apart from every
named seed tag".

## Plan remediation (rev 8)

- M3: adopted. B2N's three cells and P0-h's fallback arms now run on a cross-fitted `TMLE` whose treatment learner is the oracle (it returns `pi_0(W)`, so the score is fixed). They reach the fallback through the shipped `covariate_balance` path with `_WORK_CAP` patched and assert `reference == "normal_large"`. All three cells use this one path, because a declared fit refuses the fixed bound, and at `n = 10^5` even the automatic bound could move a rare declared value. 2.7 now states that a declared mechanism never clips. The CPU budget is updated (B2N about 4 CPU-hours, P0 about 3, total budget 19). Plan sections changed: 2.7 ("The clip"), 5.2 (P0-h), 5.3 (B2N row, CPU budget). No other cell in section 5 assumes a declared fit with clipping: the S cells and B2C use oracle learners, and P0-h's redraw arms are statistic-only.
- m5: implementation-side. Section 3's `assessment.py` row already says the `nuisance_models` docstring names the new reading, so the plan needs no change; the code must add the sentence.

## Remediation (implementation side)

Commit 45a5f41b on cleverly-tmle `claude/project-thread-nzzhpp`. Every witness was proved by running the reviewer's mutation on a copy kept outside the repo with its sha256, confirming the new test fails, then restoring the file and checking the hash.

| finding | outcome | commit | reason / evidence |
| --- | --- | --- | --- |
| M1 | fixed | 45a5f41b | `test_an_untested_member_is_never_a_finding[selected, in_sample]` builds the member through `members()` on a miscalibrated score (p < 1e-6). It asserts no finding, `tested == ()` and `passed is None`, and that the same score as a tested member gives `passed is False`. Reviewer's mutation (`test.omission in (None, IW_SELECTED, IW_IN_SAMPLE)`) fails both cases. |
| M2 | fixed | 45a5f41b | A `"point"` stand-in with `parameter_axis="effect_modification"` is added to `FAMILY_REFUSALS` (gap record, X132, Part C text). `test_a_projection_fit_is_refused_by_its_parameter_axis` refuses a real `fit_projection()`, whose family is point. Deleting the axis branch fails both. `covariate_balance` refuses such a fit before any band is built (it has no arm-weighted estimand), so no `band_note` exists to assert. |
| M3 | no code | (plan rev 8) | Handled in the plan; nothing to implement. |
| m1 | fixed | 45a5f41b | `test_a_clustered_fit_passes_its_clusters_to_the_null_form` uses a fit with team-constant treatment and spies on `null_form`. It asserts that the clusters reach it, that the table se equals the clustered se of the fit's own layout (rtol 1e-12), and that this differs from the independent-row se by more than 2%. Mutation `null_form(lay, treatment, None)` fails it. |
| m2 | fixed | 45a5f41b | `test_the_shipped_draws_use_the_tagged_stream` recomputes the band from `_smd_null_draws(lay, B, balance_stream(seed))` on the layout captured from the shipped call, and checks that `default_rng(seed)` gives a different band. Mutation `np.random.default_rng(seed)` in `compute_bands` fails it. |
| m3 | fixed | 45a5f41b | New `tests/unit/test_assessment_guide_findings.py` (ONCE tier, since its subject is a document) refits the example: `make_linear_ate` n=2000 seed 7 with Y split at its median, logistic outcome model, and a doubled-logit treatment learner with `random_state=7`. Each quoted line must match the printed finding word for word, and each number within 2% (20% for p-values below 1e-6). Changing 65.2 to 61.2 in the guide fails it. |
| m4 | fixed | 45a5f41b | Now reads "the range of gaps the weights would leave if the predicted chances were the true ones", and "a cross-fitted TMLE fit", with a link to the reference for the fits that get no band. |
| m5 | fixed | 45a5f41b | The `nuisance_models` docstring now names `weight_calibration` and the joined Bonferroni family. |
| n1 | fixed (docs) | 45a5f41b | `validation-methods.md` now says that a member whose other rows form no group is untested (too few rows), keeps p = 0 and gets no finding. The code is unchanged: the plan's one-row rule needs a group to test against. |
| n2 | fixed | 45a5f41b | Now "a tag apart from every named seed tag of the package". |

Checks: `test_weight_calibration`, `test_covariate_balance_bands`, `test_assessment_guide_findings`, `test_test_tiers`, `test_documentation_api` and `test_documentation_links` (7,307 passed). Ruff and mypy are clean, `python -m tests.prose` is clean with no ledger diff, and `nox -s docs` (-W) built.
