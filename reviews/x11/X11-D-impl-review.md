# X11 PR D implementation review: omitted-variable point bound of the learned-rule value (n)

Reviewed: `git -C /home/user/x11-pr-d diff 2d16cb6..HEAD` (e38b545 code and tests; d03dcdf docs),
against `X11-plan.md` section 2.4 (and sections 0, 1, 5 decision 5, 6 row 6, 7 R7), `CLAUDE.md`,
`docs/architecture-invariants.md`, and X82 part G's regime bound in
`src/cleverly/sensitivity/omitted_variable.py`. Reviewer: Opus, 2026-10-31.

## Verdict

APPROVE WITH CHANGES.

The construction matches section 2.4. `_combined_rule_regimes` builds
$g^\star(1\mid w) = V^{-1}\sum_v 1\{d_v(w) = 1\}$ from the stored $n\times V$ booleans with equal
$1/V$ weights, which is the weighting `_average_over_folds` uses for the estimate (unweighted
$1/V$ even at unequal folds, so also under `id=`). The regime submodel then gives
$\alpha = g^\star/g$ with the fit's truncated $g$, and $m(O,\alpha) = \sum_a g^\star\alpha$ as for a
declared stochastic regime. The bias argument
$V^{-1}\sum_v E[\Delta\bar Q\,\Delta\alpha_v] = E[\Delta\bar Q\,\Delta\alpha]$ is linearity and is
right. The matrix columns equal each fold's model on both plug-in paths, and the diagonal guard
catches a column permutation or an arm swap. The default plug-in fit is bit-identical to `2d16cb6`
on every configuration I ran. Limits are withheld with `INFERENCE_GAP`, the benchmark refuses,
`repeats > 1` and `FrozenLearnedRule` refuse, and the train-row reading of $\hat\nu^2$ is stated
in the refusal text, the summary note and the technical reference.

Two things should change before the PR opens. The rule-learner path's off-diagonal columns have no
witness: a mutation that fills only each fold's own rows passes all 20 tests (finding 1). And the
tutorial notebook still tells data scientists twice that `cleverly` has no such bound for a learned
rule, which is now false (finding 2). The rest are minor.

### The implementer's choices

| choice | judgment |
| --- | --- |
| `weights=`, `id=`, fold targeting admitted | **Agree.** Part G has no refusal for any of the three (`_FIT_WIDE_BOUND_RULES`, `resolve_parameter`). Weights: $g$ is fitted with the sample weights, so it estimates the tilted-law mechanism, and $g^\star/g$ is the tilted-law representer. Fold-local normalisation changes how each fold's estimate weights its rows, not the functional: each normalised fold mean estimates $E_w[\cdot]$, so fold $v$'s bias is $E_w[\Delta\bar Q\,\Delta\alpha_v]$ and the $1/V$ average is still $E_w[\Delta\bar Q\,\Delta\alpha]$. The global weighted mean in $\hat\nu^2$ estimates the same $E_w[\alpha^2]$. Fold targeting moves only $\bar Q^*$, so it reaches $\sigma^2$ through the residual and never reaches $\alpha$. W-n1 checks all four configurations against the known-rule regime bound. Blip and classification fits with weights and with clusters also run (probe below). |
| strata unreachable | Agree. The learned-rule refusal table and the X28 preflight refuse first. |
| `repeats > 1` refused | Agree that it refuses, per the plan. The reason code and text are questionable (finding 5). |
| `FrozenLearnedRule` refused | Agree. A replay stores one rule per row and no fold rule, so $g^\star$ is not defined. `INVALID_DECLARATION` with "run it on the source fit" is a fair remedy. |
| benchmark refused, (n2) opened, $\nu^2_{\rm diag}$ recorded | Agree. $\nu^2_{\rm diag} = E[\sum_a g^\star/g] \ge E[\sum_a g^{\star2}/g]$ because $g^\star \le 1$. The roadmap row states this correctly. |
| limits withheld via `MechanismRefusal` `INFERENCE_GAP` | Agree. It overrides the plug-in configuration refusal, `limit_reading` is `None`, and `psi_nu2` is cleared. M8 is caught. |
| diagonal check at bound time | Acceptable (NIT 7). |
| matrix via companion `rule@{arm}` in `fit_nuisances(fold_plug_in_rules=True)`, dropped from returned nuisances | Correct. The companion slab comes from the same model object as the production prediction, with the same clip, on the same design matrix. Test-row and full-matrix predictions agree on every learner I tried (probe below). Memory is finding 6. |
| `rule_learner_treat` / `learned_rule_treat` return a triple | Fine, but the off-diagonal is unwitnessed (finding 1). |
| no support label for point bounds | Agree. Same as the part G point-only rows. `_limit_reading` returns `None`, and no registry row is consulted. |
| Glivenko–Cantelli condition | Right direction, wrong logical form (finding 4). |
| W-n2's discriminating check is on $g^\star$ | **Correct.** $\bar Q_S = E[\bar Q_L \mid A, W]$, so $E[\Delta\bar Q\,f(A,W)] = 0$ for every $f$. The long-minus-short identity is then pure algebra on the law, and the code-facing checks are representer $= g^\star/g$ and $\hat\nu^2 = E[\alpha_S^2]$. Those catch M2 and M12. |

## What I ran

- `tests/unit/test_learned_rule_bound.py`: 20 passed (4 s). `test_learned_rule_refusals.py`,
  `test_learned_rule_split_mean.py`, `test_sensitivity_summaries.py`,
  `test_learned_rule_learners.py`, `test_serialization.py`, `test_capability_row_predicates.py`,
  `test_documentation_api.py`, `test_study_provenance.py`: 949 passed.
  `test_capability_row_sweep.py -k learned_rule`: 11 passed. `test_documentation_prose.py` and
  `test_documentation_links.py`: 3,581 passed. `python -m tests.prose` runs against the committed
  ledger. Ruff check and format are clean, and mypy is clean on the three changed modules. The
  worktree is clean.
- Plug-in bit-identity: one script run on `git archive 2d16cb6` and on HEAD, at n = 1,000. Point and
  variance are equal to the last digit for: pooled, `outcome_by_arm`, `weights=`, `id=`, fold
  targeting, `repeats=2`, and `loss="blip"`.
- Matrix fidelity probe, n = 4,000, pooled and by-arm, with RandomForest, HistGradientBoosting,
  MLP, KNN(25), and a degree-3 polynomial logistic model. `fold_rules()` passes its diagonal guard
  in all ten fits, and the bound runs in all ten.
- Truncation probe: on the W-n2 law with `g_bounds=(0.42, 0.58)`, which binds at $W = 0$
  ($g_S = 0.35$), the representer equals $g^\star/\mathrm{clip}(g)$ and not $g^\star/g$.
- Rule learners: blip (`LinearRegression`) and weighted classification (`LogisticRegression`),
  each alone, with `weights=` and with `id=`. The bound runs in all six.
- Memory and time at n = 300,000, V = 10, plug-in: 3.43 s and 326 MB peak RSS on base, against
  3.98 s and 404 MB on HEAD.
- W-n2 numbers recomputed: $\nu^2 = 1.8232$, per-fold mean 2.2232 (gap 0.4000), diagonal
  $\nu^2 = 2.0782$, long minus short $= -0.02843$. They match the doc. The fit's
  $\hat\sigma^2 = 0.2354$, against the law's short residual variance 0.2080 (finding 3).
- Mutations, each in a scratch copy (`git archive HEAD`), run against the new test file (M15 also
  against `test_learned_rule_split_mean.py`):

  | id | mutation | caught by |
  | --- | --- | --- |
  | **M1** | **rule learner: `fold_rules[rows, fold] = rule.treat(covariates[rows])` (own rows only, off-diagonal left `False`)** | **nothing (20 pass)** |
  | M2 | $g^\star$ = fold 0's rule only | W-n2, W-n3, representer test (4 fail) |
  | M3 | plug-in matrix uses `>= 0` (tie rule) | nothing (expected: no test draw has an exact tie; both sides read one prediction) |
  | M8 | limits not withheld | limits test, summary test (2 fail) |
  | M12 | $g^\star$ weighted by fold sizes $n_v/n$ instead of $1/V$ | representer test, W-n2 (3 fail) |
  | M15 | `repeats > 1` refusal skipped | split-mean test (1 fail) |

## Findings

### 1. MAJOR: the rule learner's off-diagonal columns have no witness

Location: `interventions/_rule_learners.py` (`rule_learner_treat`, the
`fold_rules[:, fold] = rule.treat(covariates)` line).
`tests/unit/test_learned_rule_bound.py::TestTheStoredRules::test_a_rule_learner_stores_its_rules`.

Why: M1 evaluates each fold's rule on its validation rows only and leaves the off-diagonal entries
`False`. All 20 tests pass. The diagonal guard cannot see it, and the test checks only shape,
dtype and that some columns differ, which M1's matrix still satisfies. The off-diagonal is the
whole content of $g^\star$ and of this PR. The validation-methods page says that "the fitted
learner for a rule learner" evaluates every row, which no test backs. Section 2.4 and R7 name
the rule learner's matrix explicitly. The by-arm plug-in path has the same weakness in a smaller
form: its off-diagonal entries are checked only for shape and difference, and only the pooled
path has the by-hand refit. A by-arm off-diagonal defect would, however, almost always also break
the diagonal.

Fix: in the rule-learner test, wrap `_rule_learners.fit_fold_rule` with a spy that records each
returned `FoldRule` in fold order. Assert
`rules[:, v] == recorded[v].treat(result.data.covariates)` for every `v`, and assert that some
off-diagonal entry is `True` and some is `False`, so that a zero-filled column cannot pass. Do the
same for `loss="weighted_classification"`. For the by-arm path, extend the by-hand refit test by
fitting `support.outcome_learner()` per arm on `train & (A == a)` and comparing each column.

### 2. MAJOR: the tutorial still says the package has no such bound

Location: `docs/examples/treatment-rules.ipynb`, cell 35 (the "Details: the limits of the bound"
dropdown: "`cleverly` has no such bound for the learned rule's value") and cell 36 ("Nothing on the
page bounds how far a missing confounder could move the rule's value, because `cleverly` has no
such bound for a learned rule").

Why: after this PR both sentences are false. The notebook's learned-rule fit is one split
(`CrossFitting(n_folds=10, fold_evaluation=True)`, no `repeats`), so it gets the point bound.
`CLAUDE.md` asks that every statistical claim on a data-scientist page stay accurate. The docs
commit updated the technical reference and missed this page.

Fix: rewrite both sentences in plain words. For example: the package can bound the rule's value
too, holding the ten learned versions fixed, but only as a point bound with no confidence limits,
and with no benchmark against a recorded variable. Point to
`validation-methods.md#the-point-bound-of-a-learned-rule-value` in the Details dropdown, or drop
the claim. If you add a cell that runs `sensitivity.robustness_value(estimand=...)` on the
learned fit, run `pytest -q tests/unit/test_documentation_runtime.py -k treatment-rules -m slow`.
Either way, run `python -m tests.prose` and refresh the ledger.

### 3. MINOR: "the bound at the law's own strengths reaches it exactly" uses the law's $\sigma^2$, not the fit's

Location: `docs/technical-reference/validation-methods.md` ("The point bound of a learned-rule
value", the third test bullet). The test is
`test_the_bias_is_the_product_of_the_two_differences_and_the_bound_reaches_it`.

Why: `reach()` multiplies the fit's $\hat\nu^2$ by `sigma2 = residual + dq2`, which is computed
from the law (0.2080). The fit's own $\hat\sigma^2$ is 0.2354, because `ParityRule` is not
$\bar Q_S$. The test docstring says this ("the fit's $\nu^2$ and the short residual variance").
The doc bullet reads as if the package's own bound reaches the bias. The doc also pins $-0.0284$,
2.078 and 1.823, which the test does not assert: it asserts only $> 0.02$ and a gap $> 0.1$.

Fix: say "with the fit's $\hat\nu^2$ and the law's short residual variance in place of
$\hat\sigma^2$". Then either assert the three quoted numbers in the test (`pytest.approx`, 1e-3),
or drop them from the doc.

### 4. MINOR: the Glivenko–Cantelli sentence states a sufficient condition as a necessary one

Location: `validation-methods.md` ("Two conditions are this bound's own ...") and
`hard-stop-review.md` (the X11 row of "The conditions each moved part inherits").

Why: the bound's target is $\nu^2(d_1,\dots,d_V)$ for the fixed rules. Then
$\hat\nu^2 - \nu^2 = (P_n - P)f_n$ plus the $g$-error term, with $f_n$ bounded through the
truncation. A Glivenko–Cantelli class for $f_n$ makes $(P_n - P)f_n \to 0$ on its own, with no
limiting rule. The text instead says that a consistent $\hat\nu^2$ "needs each rule's disagreement
with its limit to vanish on the rows it was learned on", which "holds when the rules lie in a
Glivenko–Cantelli class". That condition (C3 plus GC) is one sufficient route, not a requirement.
The text also omits that $\hat\nu^2$ needs a consistent $g$, as it does for every part G bound.

Fix: write "$\hat\nu^2$ is consistent for the fixed rules' $\nu^2$ when the rule class is
Glivenko–Cantelli (with $g$ consistent and truncated), because the empirical mean then converges
uniformly over the rules, including on the rows each rule was learned on." Keep the Donsker and
margin-rate sentences as they are.

### 5. MINOR: the `repeats > 1` refusal calls a well-posed composition a different estimand

Location: `sensitivity/omitted_variable.py::_refuse_learned_rule_bound`, and the
`scope-and-refusals.md` row that moves the bound into `different_estimand`.

Why: the reported target of an R-split fit is $R^{-1}\sum_r\theta_r$, which is itself linear in
$\bar Q$, with representer $\bar g^\star/g$ and $\bar g^\star = (RV)^{-1}\sum_{r,v}1\{a = d_{rv}\}$.
So the composition is well posed. Its missing parts are a choice of $g$ and $\sigma^2$ across
splits, plus storing $R$ matrices, which the fit already does. "The median over splits answers for
no defined parameter" is true of part G's median rule, but no request here asks for the median.
`CLAUDE.md` asks that a well-posed composition be refused as unsupported, with what is missing
named. The plan says only "the bound refuses $R > 1$", not why.

Fix: refuse with `IMPLEMENTATION_GAP`, `roadmap="X11"`. Text: "the bound of the mean over splits
reads the average of every split's fold rules, which is not built (X11 (n2))." Add a clause to the
(n2) roadmap row. Leave `learned_rule_splits_refusal` alone for the surfaces that truly read one
rule per row.

### 6. MINOR: every plug-in learned-rule fit pays two float64 $V\times n$ slabs, bound or not

Location: `estimators/_nuisance.py::fit_nuisances` (`companion_designs[_rule_key(arm)]`), and
`cross_fit_companion`, which returns full float64 slabs from every fold worker.

Why: at n = 300,000 and V = 10, peak RSS rises from 326 MB to 404 MB and time rises 16%. Under a
process pool, each worker also pickles $2n$ floats back. The stored cost is the one byte per row
and fold that the doc states, but the transient cost is $16Vn$ bytes, and the doc does not mention
it. Section 2.4 chose booleans "to bound memory". This is not a blocker at the package's study
sizes.

Fix (either): reduce inside the fold worker, by giving `cross_fit_companion` an optional per-name
reducer, so that the `rule@` pair returns `(Q1 - Q0) > 0` as `bool` per fold. Or state the
transient cost in the `fold_plug_in_rules` docstring and in validation-methods.md.

### 7. NIT: the diagonal guard runs only when the bound runs

Location: `interventions/learned.py::fold_rules`.

Why: a defect that broke the matrix would surface as a `RuntimeError` from
`omitted_variable_bounds`, or from a battery that catches only `CapabilityError`, long after the
fit. The check costs $O(n)$.

Fix: also call the same comparison in `TMLE._regimes` right after `learned_rule_treat`. Keep the
bound-time call, since a pickled result can be edited.

### 8. NIT: the module docstring still lists regime fits among the refused

Location: `sensitivity/omitted_variable.py`, the "Scope of the refusals" bullets: "A fit indexed
by a regime, a shift, or an MSM term is well posed ... and no implementation is registered".

Why: the bullet is stale since part G, and it was already stale on `2d16cb6`. This PR adds the
learned-rule paragraph directly above it, which makes the contradiction easy to read.

Fix: delete the bullet, or reduce it to the axes that still refuse.

### 9. NIT: subject of the weights sentence

Location: `validation-methods.md`, the table row `weights=, id=, targeting_scheme="fold"`.

Why: the row says "$\sigma^2$ and $\nu^2$ take the observation-weighted mean over every row, which
estimates the value of the fixed rules in the weighted population". $\sigma^2$ and $\nu^2$ do not
estimate the value.

Fix: write "... over every row, so the bound is of the fixed rules' value in the weighted
population".

### 10. NIT: `fold_rules` is absent on a frozen-rule fit

Location: `point-treatment-tmle.md` ("The regime set also holds `fold_rules` ...").

Why: a `FrozenLearnedRule` fit builds a plain `RegimeSet`, so the attribute does not exist. A
reader who follows the doc gets an `AttributeError`.

Fix: add "except on a `FrozenLearnedRule` replay, which holds one realized rule per row", or point
readers to `cleverly.interventions.learned.fold_rules`, which returns `None` there.
