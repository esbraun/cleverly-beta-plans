# X143 part 4: implementation review 1

Branch `claude/x143-part4`, head `221d28a5`, off main `284e64dd`. Plan rev 3.1.

## Verdict: REVISE

0 blockers, 2 majors, 4 minors, 6 nits.

I found no wrong value. Every adversarial input agrees with the frozen path within the contract.
The two majors are a broken documentation table and a missing witness for the multi-block
production path. Neither needs a change to the engine.

## What I checked and found sound

* **Targeted suite.** The plug-in modules, `test_ctmle_logistic_plugin.py`,
  `test_plugin_stack_engine.py` and `test_plugin_stack_scale.py` give **704 passed**
  (`p4/rev_suite.out`). The 14 other modules that call `nu2_estimator="plugin"`, plus
  `test_marginal_sensitivity.py`, give 926 passed. That set includes the x26 readings,
  replicate weights, repeats and multi-arm.
* **ruff and mypy.** `ruff check .`, `ruff format --check .` and `MYPYPATH=src mypy src/cleverly/sensitivity`
  are all clean.
* **The frozen oracle is main's code.** I diffed both frozen modules against `284e64dd`; the
  modules are also identical at `5535a74b`. The only differences are the 9-line header and the
  absolute `cleverly.*` imports. The frozen modules have no other import, so they resolve
  nothing else from the shipped modules.
* **Values against main (frozen path), adversarial inputs** (`p4/rev/adv.py`). Each case compares
  the refusal record, the whole dataclass with key and text, and `nu2`, `nu2_correction`,
  `psi_nu2` and `psi_max_bias`. It also compares the `omitted_variable_bounds` repr.

  | input | worst relative deviation |
  | --- | --- |
  | weighted data (gamma weights), cross-fit unpenalized and in sample L2, ATE/ATT/ATC | 4.4e-15 |
  | weights with zero entries (negative weights refuse at fit time) | 7.3e-15 |
  | `StandardScaler` then L2, a covariate on a 50 + 20x scale; two scalers then unpenalized | 1.3e-14 |
  | three arms, L2, 5 folds, all six keys | 4.3e-14 |
  | three arms, unpenalized, 150 random clusters, five keys | 4.7e-14 |
  | three arms, unpenalized, deficient (W4 = W1 + W2), four keys | 8.8e-14 |
  | three arms in sample, clusters, weights, scaler, C = 2, six keys | 1.8e-14 |
  | clusters in sample L2; clusters with weights, cross-fit | 7.2e-15 |
  | interleaved clusters (`i % 37`), scaler, 3 folds | 5.9e-15 |
  | cell fits with bounds (0.3, 0.7), (0.05, 0.95), (0.2, 0.8): refused, corrected, refused | 3.6e-14, keys and texts equal |
  | wiring with `g_bounds=(0.05, 0.95)` | 2.9e-15 |
  | `repeats=2` | both refuse `inference_gap`; median bounds repr equal |
  | known mechanism, ATT and ATC cross-fit | 2.0e-15 |
  | known mechanism, ATE | correction -3.08e-18 against -3.05e-18 (in sample) and -1.1e-18 against -1.9e-18 (cross-fit), with nu2 near 5. Analytically zero, a rounding zero on both paths. Every other field is equal |

  I ran the same set again with `rows_per_block` patched to 7 and to 5 in both modules
  (`p4/rev/blocks.py`). That forces every pass into many blocks, including cluster-boundary
  blocks. Every case reads at most 1.2e-13 with equal keys and texts. The streamed code is
  correct today. See M2 for why nothing in the branch shows that.
* **Mutation seams (section 2.12).** I ran my own mutations in a detached scratch worktree, now
  removed, with `-x` over the seven modules above. 17 of 22 fail a test:

  | mutation | caught by |
  | --- | --- |
  | A `_row_blocks` drops the last row | limits W1/W3 |
  | D always reuse J_k (the identity check removed) | theta-edit control (R3-m2) |
  | E the term without its penalty shift | limits W1r/W3 |
  | F term rows read the `nu_theta` column | M8, scale invariance |
  | G truncation SE halved | `test_a_logit_near_a_bound_refuses` |
  | H QR rank tolerance `d` only | `test_the_qr_rank_is_matrix_rank` |
  | I Cholesky-route diagonal set to ones | `score_not_zero` text, M5 |
  | K the wrong null vectors | `test_the_rank_deficient_fit` |
  | M `C^{-1} C^{-T}` order | limits W1/W3 |
  | N GramSum without the cross block | limits W3 |
  | O the own-pass term unweighted | W5 jackknife, M0 |
  | P `ROUTE_LIMIT` = 1e300 | `test_singular` |
  | Q `ROUTE_LIMIT` = 0.5 | the Cholesky-route spy |
  | R zero `omega_p` | theta-edit, W12c |
  | S score without the penalty | limits W3 |
  | T nonzero known term | W9 known |
  | U mass dropped from the meat | W11 random design |

  Five mutations pass, described in M2, n2 and n3. The existing seams M2, M3, M7, M9, M10, M20,
  the `PluginStack.bias` patch and M13 to M19 all still act. The suite passes, and
  `TestTheWitnessHasTeeth` re-measures M13 to M19 at 0.326, 2.674, 2.000, 0.600, 0.652, 0.733
  and 0.326, each above its floor.
* **Shared-test edits.**
  * W10 on the frozen engine is necessary: the shipped engine no longer has `rows`, `jvp` or
    `second_directional`. W10b at 1e-11 ties the shipped engine to the closed forms that W10
    differentiates. This is transitive, not gamed.
  * `_parts` reading `(q @ e_nu)[nu]` is equivalent to the old read.
  * M16's new `_model_based` is the same mutation: V_kk = factor factor' = M_k, with V_kp and
    V_pp untouched.
  * The 0.541 to 0.600 change is honest. Under M16 the mutated V is indefinite. Main's eigen loop
    keeps only eigenvalues above 1e-13 lambda_max and so drops the negative directions, while the
    exact trace keeps them. Unmutated V = Q S Q' is PSD, so the difference cannot arise on real
    inputs. The floor stays at 0.5, and the M16 control (W12a in sample) reads 6.0e-5 against
    `LIMIT_RTOL` = 1e-3.
  * The new theta-edit test is the plan's R3-m2 control, and mutation D confirms it has teeth.
* **Removed methods.** Outside `tests/unit/_plugin_stack_frozen`, nothing in `src/`, `tests/`,
  `docs/` or `.claude/` calls `PluginStack.rows`, `jvp`, `second_directional`, `information()`,
  `root_variance`, `_q`, `_eigen` or `_EIGEN_CUTOFF`, nor `LogisticStack.score`. The remaining
  `stack.jvp` and `second_directional` calls are W10's, which runs on frozen stacks, and
  `old.root_variance()` in `test_plugin_stack_engine.py`, which is the frozen engine. The many
  `.rows(` hits in `src/` are unrelated classes.
* **docs_map and tiers.** I agree with deviation 9: `tests/unit/*` is outside `docs_map.IN_SCOPE`,
  so no entry is needed. Neither new unit module imports study code, so neither needs a tier entry.
  `tests/diagnostics/x143_plugin_replay/run.py` imports `tests.studies`, but it is a script that
  pytest does not collect. The two new modules run 178 tests in 2.7 s serially, far inside
  `tests/ci-budget.json`.

## Blockers

None.

## Majors

### M1. A table row in `validation-methods.md` is split by a literal newline

Line 2388 of `docs/technical-reference/validation-methods.md` reads
`... refusal keys, texts, $` + newline + `u^2$, correction and curves ...`. The `\n` of `$\nu^2$`
was written as a newline character (`cat -A` shows `$$` at the end of line 2388). The built page
(`docs/_build/html/technical-reference/validation-methods.html`) renders two rows:

* `test_plugin_stack_scale.py | ... texts, $`;
* a second row whose first cell is `u^2$, correction and curves ...` and whose second cell is
  empty.

`nox -s docs -W` and the docs tests pass with it, so no gate catches it.

**Fix:** write `$\nu^2$` on one line, then grep the branch's other edits for a bare newline from
the same cause. I found none in the method-evidence page.

### M2. No committed check runs the production path in more than one row block

`rows_per_block(r)` = max(256, 1,048,576 / r). At the sizes of every committed whole-path test
(n <= 1,000), every replay fit (n = 1,000) and every agreement pickle (n <= 20,000 with r <= 42,
so blocks of at least 24,966 rows), each of these is a single block:

* `_stacks`, through `_probabilities_and_score`, `LogisticStack.information` and `_row_blocks`;
* `_representer_gradient` at its default block;
* `_TermRows._own_pass`;
* the engine with shared probabilities, shared J_k and a `FoldDesign`.

Only the engine on bare arrays (W10b at block sizes 1 and 7) and `_design_rank` (block = 1024)
are tested in blocks. The streaming is the purpose of the change, and it first matters at about
50k rows. That is exactly where nothing compares the head with main.

Mutations that pass all 704 targeted tests:

* **C:** `_probabilities_and_score` keeps the score of the first block only. With
  `rows_per_block` = 64 on the 1,000-row weighted wiring fit, this mutation makes the head refuse
  `score_not_zero` ("largest Newton step is 0.0726 standard errors"), where main corrects. That
  is a silent wrong refusal at scale.
* **V:** `_row_blocks` drops the `lo` offset from the row indices of every block after the first.
* **W:** every block of `_probabilities_and_score` after the first reads the first block's design
  rows.

**Fix:** parametrize part of `TestTheWholePath` (wiring, three-arm, clustered, deficient, cell) and
`TestTheStacks` over `rows_per_block` patched to a small value, for example 7 and 64, in both
`_mechanism_stack` and `_second_order`. Assert agreement with the frozen path. Add C or W as a
paired mutation control with its floor. My patched-block runs show the current code passes at
<= 1.2e-13, so this is a test-only change.

## Minors

### m1. The replay witness's `nu2_correction` rule is looser than declared, for every scenario

`run.py` divides the correction's deviation by max(|correction|, nu2) on all eight scenarios. The
rationale (an analytically zero known-mechanism ATE correction near 1e-18) is correct. Applied to
every scenario, though, the rule loosens the declared 1e-10 by nu2/|correction|. I measured that
ratio at 35 to 203 on the fitted scenarios (`p4/rev/replay_own.py`, replicates 0 to 9). The rule
was also set after a smoke run had failed, which the testing strategy's "declare before fitting"
rule asks you to disclose.

It hides no difference. Relative to its own magnitude, the correction's worst deviation over 10
replicates of each fitted scenario is 1.05e-13 (`binary_unbalanced`). Only `binary_known` reads
7.1e-2 on its 1e-18 zeros.

**Fix:**

* apply the nu2 floor only where the correction is a rounding zero (the known-mechanism ATE, or
  |correction| below a few eps x nu2);
* add an own-magnitude column to `rows.csv`;
* list the change in the PR body as a departure from the plan's declaration.

The plan's contract wording ("relative 1e-10 of its own magnitude") cannot hold for an
analytically zero output. The method-evidence page and the PR body should say how such an output
is compared. `TestTheWholePath` has no known-mechanism ATE case, and under its own-magnitude
`_deviation` it would fail (0.43 relative on -1.1e-18 against -1.9e-18).

### m2. Three method-evidence sentences claim more than the evidence shows

In `omitted-variable-bound-plugin-standard-error.md`:

* "as every fit of this study does": the witness checked kappa on replicates 0 to 49 only, 400 of
  the study's 80,000 fits.
* "where both refuse `singular`" at kappa = 1e10: the refusal is for kappa above
  `CONDITION_LIMIT` = 1e10, not at it.
* "equal refusal keys and texts in all 1,200 rows": no row refused on either path (`run.out`,
  refused 0 in every scenario). The text comparison was therefore never exercised. Say so.

### m3. The draft PR body does not meet `docs/development/pull-requests.md`

The body needs to give:

* the file to read first;
* the checks run, with their counts;
* each registered study that evaluates the changed path: `omitted-variable-bound-plugin-se` and
  the x26 diagnostics `x26_crossfit_bias` and `x26_red_cells`, with why none is regenerated and
  the replay witness as evidence;
* the shared-test edits;
* the deviations from the plan: the M16 re-measurement, W10 moved to the oracle, the replay rule,
  and the docs_map decision;
* the template's sections ("What this changes", "Evidence", "Checks").

### m4. An exact-equality test depends on numpy's reduction order

`TestTheStacks.test_the_gradient_is_the_one_pass_sum` asserts `assert_array_equal`. It holds only
because numpy reduces axis 0 of a 3-D array sequentially rather than pairwise. CLAUDE.md asks
tests to tolerate rounding changes from library versions. An rtol of about 1e-14 keeps the intent.
The plan's "bit for bit" can stay as the description of the measured result.

## Nits

* **n1.** The frozen modules' header says "at 5535a74b", but the branch is cut from `284e64dd`.
  Both files are byte-identical at the two commits. Name both, or the base.
* **n2.** On the Cholesky route, `above` is always r: kappa <= 1e8 puts every eigenvalue above
  1e-12 lambda_max. Mutation J (`above = r`) is therefore equivalent. A comment saying so would
  stop a later reader from writing a control for it.
* **n3.** The gather branch of `_row_blocks` (indices that are not increasing) never runs in
  production, because fold indices increase. No test covers it with more than one block
  (mutation B, which keeps the first block only, passes). Remove it, or cover it in the M2
  parametrization.
* **n4.** The engine takes g from `stack.probabilities`, while main's engine recomputed
  `_softmax(design, theta)`. A seam edit that changes theta but not the probabilities would make
  the two diverge. No current mutation does this, and the theta-edit control recomputes the
  probabilities. A sentence in `_engine`'s comment would record the assumption.
* **n5.** `_TermRows.values` reads `self.engine.term_rows`. A test that patches `_engine` to return
  any object other than a `PluginStack` gets an `AttributeError`, where main accepted any object
  with `bias()`. `getattr(..., "term_rows", None)` costs nothing.
* **n6.** `FoldDesign.__array__` ignores `copy`. `_FoldStack` gained a docstring that leaves its
  fields undocumented (it is private, so numpydoc does not check it).

## Not reviewed

The section 5 gate (A1 to A5, B1, C, D) was not run, per instructions. The plan closes only when
it passes.

## Remediation (implementer)

Branch `claude/x143-part4`, head `6cd7bfbf`. Targeted run after the fixes: the four plug-in
modules, `test_ctmle_logistic_plugin.py`, both new modules, `test_docs_map`,
`test_documentation_prose`, `test_test_tiers`, `test_study_provenance` and
`test_documentation_links` give 8,482 passed (`-n 4`). `ruff check .`, `ruff format --check .`,
mypy, `tests.prose` (no new gated finding), `docs_impact` (PASS with the one waiver) and
`nox -s docs` are clean.

| finding | fix | commit |
| --- | --- | --- |
| M1 split table row | `$\nu^2$` rejoined; the branch's doc diff scanned for control characters and for table rows with the wrong cell count: none | 766b98b2 |
| M2 no multi-block witness | `TestTheWholePath` runs every case under a `block` fixture of `None`, 7 and 64 rows, patching `rows_per_block` in both modules; so do the L2-rank, Cholesky-route and pseudo-inverse-route tests of `TestTheStacks`. New `TestTheMultiBlockControl`: the first-block-only score (mutation C) passes at the default block, then refuses `score_not_zero` at 64 rows where frozen corrects. Your `mutate.py` on `test_plugin_stack_scale.py`: **B** fails (`test_the_information_reads_any_row_order[block-7]`), **C**, **V** and **W** each fail 4 tests (`test_the_wiring_fits[block-7-*]`, `test_the_cell_fits[block-64-(0.3, 0.7)]`, ...). Output in `rev/mutate_part4fix.out` | 81bebec0 |
| m1 replay zero rule | the `nu2` floor applies only where the frozen correction is below 16 eps x nu2 (then the head's must be too); `rows.csv` gains `rounding_zero` and `correction_own`; the docstring records the departure from the first declaration and why. Rerun at one worker, one thread: 1,200 rows pass, 50 rounding zeros (all binary_known ATE), worst 3.7e-13 (binary_unbalanced, own magnitude), largest kappa 4.67. `TestTheWholePath` gains a known-mechanism case (ATE, ATT, ATC) under the same rule, and asserts the ATE correction is a rounding zero and the others are not. The method-evidence page and the validation-methods row state the rule | 4a89a75c (replay), 81bebec0 (known case), 6cd7bfbf (docs) |
| m2 overclaims | "400 of the study's 80,000 fits"; "no fit refuses on either path, so the witness does not exercise the refusal texts"; "near kappa = 10^10, above which both refuse `singular`". The note is now two paragraphs (prose limit) | 6cd7bfbf |
| m3 PR body | `p4/impl/draft-body.md`: attribution lines, the template's sections, the file to read first, the contract, "study moved: none" with each study on the path (the study, `x26_crossfit_bias`, `x26_red_cells`, the asymmetric-refit records) and why none is regenerated, the tests added, the shared-test edits, the deviations (M16, W10 on the oracle, the replay rule, docs_map), the waiver line and the checks with counts. `docs_impact` passes on it | (scratch) |
| m4 exact gradient | `assert_allclose` with atol 1e-13 x max: allows another summation order; a lost row moves it by about 1e-3. The new any-order information test uses the same tolerance | 81bebec0 |
| n1 | the frozen headers say "at 5535a74b, byte-identical at 284e64dd, the base of X143 part 4" | 81bebec0 |
| n2 | comment at the Cholesky route: `above` is r there, counted as `_pseudo_inverse` counts it | 81bebec0 |
| n3 | kept the gather branch (a caller may pass rows in any order or with repeats) and covered it: `test_the_information_reads_any_row_order` at blocks None, 7 and 64 against the frozen dense information; mutation B now fails it | 81bebec0 |
| n4 | comment in `_engine`: the engine reads g from `stack.probabilities`, so an edit of theta must replace them too | 81bebec0 |
| n5 | `_TermRows.values` reads `getattr(self.engine, "term_rows", None)` | 81bebec0 |
| n6 | `FoldDesign.__array__` comments its copy semantics (each call builds a new array) and casts with `copy=False`; `_FoldStack` documents every field | 81bebec0 |
