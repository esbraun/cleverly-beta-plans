# X99 implementation review 2b: re-review of the review-2 remediation

**Verdict: merge.** The remediation is real and complete. Each of the four majors, six minors
and five nits is fixed as its row says, and the two behavioural changes are correct.

Counts: blocker 0, major 0, minor 0, nit 3.

Scope: `git diff fd71bfaa..df989d8a` (4 commits, 11 files), against the findings and the
"## Remediation" table of `impl-review-2.md`, plan rev 6.3. Narrow: items 1 to 3 of the request.

## What I ran

Every run used `PYTHONPATH=src` (or a scratch copy of `src`) and `.venv/bin/python` with `-n 2`
at most. The `cleverly-tmle` working tree was not edited, and `git status` is clean at df989d8a.

- `test_blip_projection_prefix.py`, `test_blip_projection_stack.py`,
  `test_blip_projection_refusals.py`: **75 passed** (50 s).
- `tests/e2e/test_blip_projection.py`, `test_blip_projection_exact.py`,
  `test_capability_row_sweep.py`, `test_sweep_coverage.py`, `test_assessment_contract.py`,
  `test_blip_projection_record.py`, `test_docs_map.py`, filtered with `-k "blip or docs_map or area"`:
  **92 passed**. `test_documentation_examples.py -k blip` (the page's new censored example):
  **1 passed**.
- Mutations. Each was a scratch copy of `src` with one anchored edit, put first on `PYTHONPATH`:

| mutation | target test | result |
| --- | --- | --- |
| `_prefix.py` at fd71bfaa (pooled-range fold regressions) | both new lasso B13 tests | **both fail**: by 0.1833 (uniform-weight leg) and 1.9008 (held-out extreme). The implementer reported 0.18 and 1.90. The GLM B13 test and the other stage tests still pass, which shows that only the lasso tests see the scale |
| stage-B loss weight without the retention (`weights / retention.through(node)` to `weights`) | `test_b11_with_all_wrong_..._closed_form_remainder` | **fails**: 9/9 means off, by up to 2.8e-3 |
| stage A without κ in the working-model weight (`weight * kappa` to `weight`, `blip.py:969`, the M14 mutation) | the same all-wrong test | **fails**: 3/9 off (the $b$ block), by up to 3.3e-3. So $\mathcal R_\times$ is checked, not only $\mathcal R_{pre}$ |
| stage B started from the untargeted fold-0 value (`carried = full(fold_targets[0])`) | the same all-wrong test | passes (see n3). M14's exact test and the pooled-score test fail, so the fault is covered |
| the `check_projection_rank` call removed from `_read_node` | `test_a_singular_pre_node_gram_is_refused_and_names_the_node` | **fails**: `LinAlgError: Singular matrix` instead of the refusal |
| the M1 controls (residual on `initial[node - 1]`, first term on `initial[0]`) | built into the parametrized test | pass as controls on the shipped code. Without the mutation, B11 (ii) asserts a mean under 1e-10 |

- In sample against out of sample, old against new `_prefix.py`. This used `make_longitudinal(n=600, seed=3, censoring=True)`
  with binomial GLMs, `pseudo_learner` unset (it falls back to the binomial outcome GLM).
  - `n_folds=1`: the A1 estimate is identical. The A2 intercept moves 0.1516664 to 0.1516736, and L2
    moves -0.0119144 to -0.0119162.
  - `n_folds=3`: the A2 intercept moves 0.15053 to 0.15035.

## Item 1: each finding's remediation

- **M1, done.** B11 (ii) now asserts all of the following:
  - a stage-B ε above 1e-3;
  - every stage-B fluctuation converged, with every score under `tol` (`_stage_b_solved`);
  - `max |P_n IC| < 1e-10`.

  The M14 exact test asserts the last two as well. The parametrized control covers both
  mutations of review 2 and pushes the mean above `FLOOR`.
- **M2, done without overclaiming.** The new paragraph (`blip-projections.md:213-222`) does four
  things:
  - It states $\mathcal R_{pre}$ and $\mathcal R_\times$ as products, in the form the test checks.
  - It requires both to be $o_P(n^{-1/2})$.
  - It gives the parametric-retention caveat correctly: with a stage-B library that misses $R_0$,
    the remainder is $O_P(n^{-1/2})$ and the curve omits the $\hat\pi$ term.
  - It says that `markov_order` windows only the retention.

  The coverage sentence keeps "no validation study has measured their coverage yet". Step 1 of
  the censoring section adds the Markov statement.
- **M3, done.**
  - Row (aw)'s missing column no longer lists censoring.
  - The chain-rule step is added.
  - Conditions row (aw) adds ignorable censoring before the node, positive retention, and the
    rate condition before and after the node.
  - `docs_map` lists the page in the blip area's `see`.
- **M4, done.**
  - Each `pre_node` record carries `retention_learners` and `regression_learners`.
  - `_blip_item` adds a `"<node> pre-node"` candidate to each row:
    - support warns at the `g_bounds` floor, with a relative 1e-12 tolerance;
    - the nuisance row warns on a failed candidate or a non-finite ensemble risk.
  - `test_the_assessment_reads_the_pre_node_stage` exercises all three outcomes, and the
    assessment table on the page is updated.
- **m1, done.** The all-wrong test is real. The mutation table shows that it fails when the
  retention leaves the stage-B loss, and when κ leaves stage A (that is, $\mathcal R_\times$).
  - The β identity $M_n^{-1}(\Delta b - \Delta M\beta_0)$ is algebra once the means identity
    holds. It is still a useful check that the reported β is $M_n^{-1}b_n$.
  - The halving ratios are asserted for both β and the means, with floors of 1e-4.
- **m2.** See item 2.
- **m3.** See item 2.
- **m4, done.** The uniform-weight leg uses `make_longitudinal` with a lasso, and
  changes fold $k$'s outcomes and its node-1 censoring. It asserts that the change reaches ψ.
- **m5, done.** The sentence is on the page and in the `reference_projection` field doc.
- **m6, done.** The `nuisance-learners.md` row matches `resolve_learner(..., fallback=self.outcome_learner)` (`blip.py:1199-1205`).
- **n1 to n5, done** as the table says. For n3, the old long line is wrapped, but the M2 edit adds a new one (n1 below).

## Item 2: the two behavioural changes

### (a) m2: fold-own scale in `_fold_regressions` (`_prefix.py:304-364`)

The change is correct, and no held-out information reaches a fold's fit.

- **What sets the scale.** `own = target[train & rows]`. The range, `fixed` and the constant
  `own[0]` therefore read only fold $k$'s training rows at risk.
- **What the regressions read.** The regression target is `np.where(fitted, current[:, j], _FILLER)`
  with `fitted = train & _observed_after(node)`. Held-out values of `current` never enter a fit.
- **The carry-down.** The prediction carried down is clipped to [0, 1] in the fold scale. The
  stored prediction is unscaled and unclipped (`lower + span * scaled`), as before.
- **The targeting.** It rescales by the pooled range.
- **Containment.** The fold's padded range is contained in the pooled padded range: $\min_{own}
  \ge \min_{pool}$ and $w_{own} \le w_{pool}$. So a binomial learner's prediction maps inside the
  targeting scale, and only an extrapolating learner is clipped there, as the docstring says.
- **Constant components.** A component constant over a fold's training rows (`fixed`) is held at
  that constant. This is a legitimate training-only initial fit, and targeting still fluctuates
  it when it is active in the pool.
- **The empty-fold fallback.** A fold with no training rows at risk falls back to zeros, which is
  harmless.
- **The witnesses.** The two lasso tests fail on the old code by the reported amounts and pass now.

**In sample the path is not byte-for-byte unchanged** (n2). The law module is unchanged,
because its stage A is exact and so $F_n = F^{(0)}$. In a real in-sample fit, though, the
regressions now scale by the range of the untargeted $F^{(0)}$ alone, where before they used
$F_n \cup F^{(0)}$. For a learner that is not affine-equivariant, such as the binomial-GLM
fallback, the in-sample estimates move slightly (7e-6 above). This is not a correctness issue:
any fixed scale built from the training rows is a valid initial fit. The remediation note's
"`prefix_stage` is unchanged" is true only of the law module.

### (b) m3: rank refusal on the pre-node Gram (`blip.py:540-552`)

- **The check.** `check_projection_rank` runs on the matrix actually inverted, before both
  `solve` calls. It re-raises as `_invalid` (`invalid_declaration`) naming the node and time,
  with an alternative.
- **The refusal row.** The row and the module docstring of `test_blip_projection_refusals.py` say
  that this refusal fires after the fits start.
- **The test.** It sets $m_{22} = m_{12}^2/m_{11}$, which makes $M$ rank one. It fails without the
  check (`LinAlgError`).
- **One limit.** The rule is a reciprocal condition number from the SVD. It refuses a singular
  or near-singular $M_n$, but not an indefinite, well-conditioned one (n3 below).

## Findings

### Nit

- **n1.** `docs/technical-reference/blip-projections.md:12` is 111 columns. The M2 reflow of
  "the rate conditions after and before the node" left `before the node in [The influence
  curve](#the-influence-curve); no validation study has measured their coverage` on one line.
  This is the same kind of line that n3 of review 2 asked to wrap. Fix: rewrap lines 11-13.
- **n2.** The m2 row of the remediation table, and any plan 2.6 amendment drawn from it, says that
  in sample "`prefix_stage` is unchanged". That holds for the law module. The shipped in-sample
  fit does change, because its fold scale now omits $F_n$ (7e-6 on the A2 intercept above, with
  the binomial fallback). Fix: word the progress note and the plan 2.6 amendment as "the law
  module is unchanged; a shipped fit's initial regressions now scale by the training range of
  $F^{(k)}$ alone, in sample too". No code change is needed.
- **n3.** The m3 rank rule (`blip.py:543`) is the SVD condition number. A separately targeted
  `vech` estimate $M_n$ could in principle be indefinite yet well conditioned, and then pass.
  This is implausible at a consistent $M_n$, because $M_0$ is positive definite. Optionally also
  refuse when `np.linalg.eigvalsh(gram).min() <= 0`, with the same message.
  - A related observation, not a defect: the all-wrong m1 test does not see stage B started from
    the untargeted stage-A value. Its stage-A node-2 regression is saturated, so its fluctuation is
    zero and $F^{(0)} = F_n$. M14's exact test and the pooled-score test catch that fault, so no
    action is needed.

## Remediation

| finding | action |
| --- | --- |
| n1 | Rewrapped in PR 3's first commit (the line is in a page PR 3 edits anyway). |
| n2 | Plan rev 6.3's 2.6 wording does not claim the in-sample path is unchanged; progress.md notes the in-sample stage-B scale now omits $F_n$ (7e-6 on `make_longitudinal(n=600)`). |
| n3 | Declined: a well-conditioned Gram that is not positive definite cannot occur at a weighted Gram of real features with positive weights; the condition-number rule stays. |
