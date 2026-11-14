# Fix-15 plan, rev 2

Assessment rows and bounds that disagree with the fit, and the fit kinds the capability sweep
lacks. cleverly-tmle base: main `709e2207`. Evidence: `coverage-review.md` (this folder).

## Rev 2 changes

Review 1 (`plan-review.md`, amend then implement) adopted in full:

- B: one helper `marginal.default_estimand_candidates(result)` gives `("ate",)` when the fit
  reports the ATE, else the reported names the bounds take, else every name they take (a PAR or
  natural-course fit). The free function bounds the sole candidate and raises `ValueError` naming
  the candidates otherwise; the sensitivity facade defers on two or more through a
  `marginal_bounds` branch in `SensitivityFacade._estimand_candidates`. The predicate
  `_defaults_to_ambiguous_estimand` is left alone (`test_assessment_contract.py:752-785` pins its
  operation set).
- A: `df` is `cluster_reference_df` over the target's rows, never a stored `ClusterReference`
  (none is stored on the result, and a CV-TMLE fit's record gives `J - V`, while the bound uses
  the pooled cluster variance, so `J - 2` is right there too). The clustered limits stay
  descriptive; the `J - 2` reference is the fit's convention, not a new coverage claim. Witnesses
  read within-run identities, with a 40-cluster threshold witness.
- `test_marginal_sensitivity_compositions.py:112` is replaced by the deferral witness, and
  `marginal_bounds` joins `must_run` of every kind where it runs (the sweep-level witness of B).
- D is named explicitly: the gap list of Fix-14 (`tests/unit/test_sweep_coverage.py:UNSWEPT`,
  cleverly-tmle #648). Continuous-time survival goes to X101 (X6 builds its facades on branch
  `claude/x6-assess`).
- Delivery in two PRs, because Eric made this work high priority (2026-11-14 05:39Z) and in-flight
  rows declare their assessment rows against it: **PR 1** parts A, B, C and the kinds ATT, ATC,
  risk ratio, odds ratio, survival DR-TMLE and survival C-TMLE; **PR 2** the rest of `UNSWEPT`
  (methods, engines, target families, estimands, result classes, support keys).
- Fix-3 PR 3 (small-sample intervals) will add one helper in `cleverly.inference` giving per-side
  critical values under the fit's reference rule (skew-widened t, range-logit, MOVER) and rewire
  `marginal._reference_df` and `omitted_variable._one_sided_quantile` to it, with a Γ = 1 / cf = 0
  witness against `est.ci` (agreed with that thread 2026-11-14 05:41Z).

## 0. Sources read

| source | locator | gives |
| --- | --- | --- |
| Nugent et al. (2024), as cited in code | `inference/cluster.py:695-751` docstring | the `J - 2` t reference below the few-cluster threshold, already the fit's rule |
| Tan (2006), as implemented | `sensitivity/marginal.py:1097-1260` | the marginal sensitivity model bounds and their set interval `[lower - c se_l, upper + c se_u]`; this row changes `c` only |

No new theory: each part makes an existing instrument read the fit's own reference rule, estimand
or refusal.

## 1. Scope

| part | what ships | refused |
| --- | --- | --- |
| A | `marginal_sensitivity_bounds` builds its critical value from the fit's reference distribution, `reference_quantile(1 - level, df)` with `df` from the fit's `ClusterReference` rule over the rows the bounded target reads (the stratum rows for a stratum alias, all rows otherwise). On an unclustered fit, or at `J >= FEW_CLUSTER_THRESHOLD`, `df` is `None` and the limits are unchanged. `MarginalSensitivityBounds` records `reference_df` and its summary prints the reference as estimate summaries do (`inference/_summaries.py:65`) | none new; the few-cluster refusal (below 10 clusters) stays as it is |
| B | `estimand=None` resolves to the fit's reported parameter: `"ate"` when reported; else the one reported name the bounds can take (`_named_targets`); else `ValueError` naming the eligible reported names. The facade defers that last case and fills the sole candidate in the second, through the gate that already serves `"ate"` defaults (`assessment.py:2052`, `2376-2425`) | a bare call on a fit reporting two or more eligible parameters and no `"ate"` (a multi-arm fit, or `att` beside `atc`): `ValueError` in the free function, a deferral in the facade |
| C | `assessment_capabilities` marks `diagnostics.truncation_curve` unavailable on a `SurvivalDRTMLE` or `SurvivalCTMLE` result with the refusal its call raises, read from one helper that both the row and `longitudinal_truncation_curve` call | the existing X62 refusals, unchanged in text |
| D | new sweep kinds in `tests/unit/_capability_sweep_support.py:KINDS` for every gap in Fix-14's `UNSWEPT` map, plus ATT, ATC, risk ratio, odds ratio, survival DR-TMLE and survival C-TMLE. Each kind fixes its `must_run` snapshot. Each `UNSWEPT` entry is deleted in the same commit that covers it. Any row/call disagreement a new kind finds is fixed in this row (it is the same defect class), or, if the fix needs theory, the row is made to refuse with the call's own refusal | none |

B note: the multi-arm default today takes the first reported contrast (`marginal.py:812-817`),
an arbitrary choice made on the caller's behalf. It becomes the deferral; a fit that reports
`ey1`, `ey0` and `ate` resolves to `ate` by the first rule.

Out of scope: the continuous-time survival facades (X101); the plots and
`sensitivity/balance.py`'s early refusal (plots thread, Fix-13); the process meta-test and its
`UNSWEPT` module (Fix-14). X54 lowers cluster floors later; part A reads whatever rule X54 leaves.

## 2. Theory

Part A. The bound endpoints are asymptotically linear with the curves the code already forms
(`marginal.py:1219-1221`), and the fit's interval for the same rows studentizes with the
`ClusterReference` rule. Using `t_{J-2}` for the endpoint limits applies the same small-cluster
correction to the same kind of clustered mean of influence curves. At `Γ = 1` the endpoints equal
the cross-fitted AIPW estimate, so the set interval then matches the width of a t interval on that
estimate. The registered SH limit rows (`continuous`, `binary`) are unclustered at `n >= 8000`, so
`df` is `None` on every registered cell: no registered study result can move. Linear-remainder
form: not applicable (no estimator changes).

Parts B and C change which parameter is reported or whether a row runs, no numbers. Part D adds
tests.

## 3. Code

- `sensitivity/marginal.py:1186`: `z = reference_quantile(1.0 - level, _reference_df(result, target))`.
  `_reference_df` builds the rows mask from `target.stratum` and calls
  `cluster_reference_df(data.cluster, data.weights, rows=...)` when `data.cluster` is set, else
  returns `None`. If the fit carries a `ClusterReference` record, read it instead, so a later
  change to the fit's rule (X54, Fix-3 PR 3) flows through one place. Add the field to
  `MarginalSensitivityRow` or `MarginalSensitivityBounds` (Parameters entry, numpydoc), the frame
  column, the summary line, and `_marginal_item` (`assessment.py:4345`).
- `sensitivity/marginal.py:803-817`: the default rule of part B, and the docstring at 1115-1121.
- `assessment.py:2052`: `_defaults_to_ambiguous_estimand` returns true also for a `None` default
  on a routed function whose module declares that `None` means "the reported parameter"
  (a module constant `REPORTED_ESTIMAND_DEFAULT = True` next to the function, read by name), so
  `evalue` (which rebuilds its own row, `assessment.py:5185-5195`) is untouched.
  `_default_estimand_candidates` takes `_named_targets(result)` as the eligible set for this route.
- `longitudinal/estimator.py:9829-9843`: move the selection/drift/gcomp/gformula refusals into
  `longitudinal_truncation_refusal(result) -> Refusal | None`; the call raises it, and
  `assessment_capabilities` (`assessment.py:899`) applies it to the longitudinal
  `truncation_curve` row (the existing gcomp/gformula branch at 974-994 folds into it).
- `tests/unit/_capability_sweep_support.py`: builders and kinds (part D), each in sample with
  explicit linear learners and the smallest law that reaches the target, and the `must_run`
  snapshot. Kinds that refit slowly use one replicate (as `sweep_arguments` already does).

## 4. Tests

- A1 exact: on a 12-cluster law, the Γ = 1 limits equal `psi ± t_{10, 0.975} se` of the
  cross-fitted AIPW curve to 1e-10, and the half-width ratio to the normal limits is
  `t_{10,0.975} / z_{0.975}`. Mutation control: forcing `df=None` fails it.
- A2 strata: a stratum alias on a clustered stratified fit reads the stratum's cluster count;
  mutation reads all rows and fails (choose a law where the counts give different df).
- A3 unclustered: limits unchanged to 1e-12 against a stored value from main.
- B1: on ATT, ATC, risk-ratio and odds-ratio fits, `marginal_bounds()` reports the fit's estimand
  and the free function's `estimand` is that name; nonzero witness: the ATT bound at Γ = 1 differs
  from the ATE bound on the probe law (0.168 vs 0.155). B2: multi-arm fit defers in the facade and
  raises `ValueError` naming the choices in the free function. B3: `assess()` on an ATT fit prints
  an `att` marginal item.
- C1: the `truncation_curve` row of each survival DR-TMLE and C-TMLE fit is unavailable with the
  same `Refusal` object the call raises; witness: a hazard LTMLE fit's row stays available and its
  call runs (`test_survival_drtmle.py:771` pattern).
- D: `test_capability_row_sweep.py` runs on every new kind; the existing mutation table keeps its
  `fails_on` sets exact (extend a set only where a new kind exercises that seam, and say so).
  Fix-14's pin test deletes each covered `UNSWEPT` entry.

## 5. Studies

None. No registered cell is clustered below the threshold (part A), and B to D change no
reported number. `docs/development/method-benchmarking.md` classifies this as result-neutral for
every registered study; the PR says so.

## 6. Docs

- `docs/technical-reference/validation-methods.md#marginal-sensitivity-model-bounds`: the
  critical value reads the fit's reference distribution; the default estimand rule.
- `docs/user-guide/results-assessment.md` only if it states the ATE default (check).
- Docstrings of `marginal_sensitivity_bounds` and the result class; prose ledger per
  `docs/development/contributing.md#write-documentation`.
- No roadmap item closes (Fix rows live in the plans repo).

## 7. Order and dependencies

One PR: A, B, C, then D. D is the largest part; if a new kind uncovers a defect that needs more
than a row or refusal change, it is fixed here (project rule: fix within the row). Coordinate
with Fix-14 (process thread): it ships `UNSWEPT` in its own module; whichever PR merges second
rebases its edits of that map. No study runner.

## 8. Open questions

1. Should part A also apply to the omitted-variable bound's limits on a stratum alias? It reads
   `estimate.reference_df` of the reported estimate (`omitted_variable.py:2698`), which already
   follows the stratum rule. Recommended: no change, add a witness only.
2. Should an unreported target on a clustered fit (for example the ATE asked of an ATT fit) take
   the all-rows count? Recommended: yes; it reads all rows.
