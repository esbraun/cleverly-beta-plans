# Review of plan-f4-j4.md, rev 2

**Verdict: amend then implement.** Blocker 1, major 1, minor 2, nit 1.

Narrow repeat review. It checks the rev 2 fixes (`git -C /home/user/cleverly-beta-plans diff ea64b34 -- rows/X11/plan-f4-j4.md`)
and what they touch, and nothing else. Everything the rev 1 review verified stays accepted. Code is
cleverly-tmle 415fca9. Probes ran from the cleverly-tmle root with `PYTHONPATH=. .venv/bin/python`
on the `test_learned_rule_intermediate.py` fixtures (`cde_frame`, `fit_cde`). The scratch scripts
were deleted afterwards; each probe is described well enough to rerun.

## Previous findings

| # | rev 1 finding | status in rev 2 | evidence |
| --- | --- | --- | --- |
| 1 | major: `with_treatment(Z)` keeps A's declaration | resolved for the three defects named (three-arm A, A's labels, A's restriction). The build has a labelling gap, new finding 3 | `CausalData.from_arrays` (`causal_data.py:713-803`) takes `weights`, `weights_type`, `weights_estimated`, `id`, `strata`, `strata_names`, `family`, `treatment_name` and builds the treatment from the array with no A field. Probe: on a weighted stratified level fit (`strata=["W2"]`, `cv_evaluation=False`) and a weighted clustered one, `from_arrays(d.outcome, d.intermediate, d.covariates, covariate_names=..., weights=d.weights, id=d.cluster, strata=d.strata, strata_names=d.strata_names, treatment_name=d.intermediate_name, family=d.family)` gave `weights equal True strata equal True cluster eq True`, `treatment_levels (0, 1)`, preflight `None`, and the derived fit reported `ey[0]`, `ey[1]` and their stratum aliases. The only differing fields were `weights_name`, `weight_spec` (name, scale), `cluster_name` and `backend`, none of which moves a number |
| 2 | major: printed law claim for the `t` | partly resolved. The plan's own suffix and docs no longer state a law, but the shared prefix the level detail keeps still calls the reference an exact null. New finding 1 | plan 3.5 edits the suffix at `refute.py:6311-6315`; the plain part comes from `_placebo_detail` (`refute.py:6309`), see finding 1 |
| 3 | minor: docs list | resolved, no finding | plan section 7 now names `scope-and-refusals.md:116` and `:1054-1063`, the witness table, the docstring `:1855-1857`, the comment `:2002-2005` and `_capability_sweep_support.py:540` (the docstring is at `:536-541`) |
| 4 | minor: W-f4s3 gap range | resolved, no finding | the margin 0.01 is below half the smallest observed gap (0.023 / 2 = 0.0115), and the observed gaps are recorded |
| 5 | minor: R3 reachability | not resolved. The source rev 2 calls reachable does not fire, and the reachable failure is in neither source. New finding 2 | probe below |
| 6 | minor: public field | resolved, no finding | 3.3, 3.6 and 6.4 add the `Parameters` entry and list the field |
| 7 | minor: reading per alias | resolved, no finding | W-f4r8 (4.2) and W-f4c-read (4.5) check the note and `rule_replay` on comparator and contrast aliases, with a routing mutation |
| 8 | minor: fold weights | resolved, no finding | W-f4c-fold (4.5) and W-j4f8 (4.3) |
| 9 | nit: W-f4r5 floor | resolved, no finding | `abs=1e-12`, with a difference treated as a defect |

## New findings

### 1. blocker: the level placebo's printed detail still says "against the exact null"

Evidence. Plan 3.5 replaces only the learned-rule suffix (`refute.py:6311-6315`). The plain part of
the detail is built first, at `refute.py:6309`, by `_placebo_detail` (`refute.py:4608-4623`), which
prints

```text
{mean_kind} mean placebo estimate {mean:+.5g} against the exact null {null:g}; the t statistic of
the {R} draws is {t:+.4g} on {df} degrees of freedom
```

At a level, `null` is the estimated TMLE reference. So the printed detail would call an estimated
number an exact null and name the `t`'s degrees of freedom beside it, the law reading review 2 asked
to drop. W-p4's negative check explicitly exempts "the shipped `_placebo_detail` wording", which is
where this sentence lives, so the gate passes with the claim printed. The `expectation` change
("~ {ref:g} (estimated)") also needs `_placebo_record` (`refute.py:4653`) to branch, which 3.5 does
not name.

Remediation. At a level, build the plain part from a separate branch, as the computed-projection
branch does (`refute.py:6295-6306`): "mean placebo estimate {mean} beside the estimated reference
{ref}; the t statistic of the {R} draws is {t}", with no "exact null" and no degrees of freedom.
Name the `_placebo_record` change for `expectation`. Drop the exemption in W-p4's negative check, and
have it assert that the detail and the conditions contain neither "exact null" nor "degrees of
freedom".

### 2. major: R3 misses the reachable failure, and the source rev 2 calls reachable does not fire

Evidence. Rev 2 says the build of the derived design is "a second, reachable source of R3", with
W-p6's example "a stratum with no row at Z = z that the level fit still admits". Probe:
`cde_frame(800, 0)` with `Z` set to 0 on every `W2 == 1` row, fit with `strata=["W2"]`:

```text
cv True level fit refused CapabilityError cv_evaluation=True with baseline strata reports ...
cv False level fit admitted [0.0, 1.0] {... 'ey_learned_rule[learned rule][W2=1.0]', ...}
  build ok
  preflight None
  derived fit raised DataError baseline stratum W2=0 contains no positive-weight observations
  from treatment arm(s) [1]; its empirical targeting score is unidentified
```

`from_arrays` checks only what the level fit's own data already passed (row count, a binary Z,
stratum weight mass; `causal_data.py:843-960`), so it does not refuse here, and it is unlikely to
refuse anything a valid fit carries. The preflight `_refit_configuration_refusal` returns `None`.
The derived fit then raises a raw `DataError` from the stratum targeting step
(`tmle.py:7099-7112`, `absent_arm_error` in `_strata.py:113-153`). That step runs after the
nuisance fits, so it is in neither R3 source. Under plan 3.5 the call raises an unhandled
`DataError` from `level_reference` while the capability row says the placebo is admitted. The two
disagree, which is what R3's "decided before any permutation ... so the capability row and the call
agree" is meant to prevent.

Remediation. Add a data-only check to `level_reference_refusal`: on a stratified fit, every stratum
must hold positive weight at both levels of Z, computed as the targeting step computes it
(`arm_share` per stratum code). Wrap it as R3. Use that case for W-p6's reachable source, with the
probe above as its fixture. Mark the build source defensive unless a probe finds a design that
`from_arrays` refuses, and test it by patching, as rev 2 already plans for the preflight. Separately,
tell the coordinator that the shipped level fit at `Z = 1` admits a stratum with no `Z = 1` row
under the stacked report. That is outside this plan, but it is the reason the case is reachable.

### 3. minor: the from-scratch build drops the strata labels and Z's labels, so labels must not be used to match

Evidence. `from_arrays` passes `strata_levels=()` to `_build` (`causal_data.py:792`) and re-encodes
the given values in first-appearance order (`_codes_for_rows`, `:2598-2615`). Passing the fit's
codes keeps the codes but turns the labels into the codes. In the finding 2 probe the first row has
`W2 = 1`, so code 0 is the fit's `W2=1.0`, and the derived data printed it as `W2=0`. The R3
condition embeds the inner condition, so that wrong label would reach the user. Z's own labels are
not available at all: `_build` keeps only the 0/1 code (`z, _ = encode_binary(...)`, `:919`), so a Z
coded `"no"`/`"yes"` gives the same `intermediate` and the derived `treatment_levels` are `(0, 1)`,
with aliases `ey[0]`, `ey[1]` against the fit's key `1.0`. The plan's "Z under its own name, levels
and codes" and "by Z's level label" promise more than the data holds.

Remediation. Pass strata as label rows, `np.array([d.strata_levels[c] for c in d.strata])`, with
`strata_names=d.strata_names`. The probe gives labels `['W2=0.0', 'W2=1.0']` and `codes equal True`
that way. Read the derived `ey` alias by code: the derived alias of code `intermediate_value`, and
the stratum alias of the fit's stratum code through the derived `stratum_label(code)`. Reword 3.5
and 2.3 to "Z's name and its 0/1 codes". Add to W-p2 a stratified fixture whose first row is in the
second stratum, so that a label read fails.

### 4. minor: the printed p-value of the `t` is not addressed

Evidence. Every placebo record sets `statistic_pvalue=reading.pvalue` (`refute.py:4665`), documented
as the "probability of `statistic` under its stated reference law, printed for the reader"
(`:526-528`). At a level that law is the one rev 2 declines to claim. Rev 2 says "nothing printed or
documented states its null law" (section 5) and does not mention the p-value.

Remediation. At a level, set `statistic_pvalue=None`, or state in section 5 why a printed p-value
under $t_{R-1}$ is admissible when the reading prints no law. Make W-p4 assert the choice.

### 5. nit: build arguments the plan names that `from_arrays` does not take, or that it omits

`from_arrays` has no bounds argument. Bounds are estimator settings, which `level_reference_estimator`
already keeps, so "Y with its family and bounds" should read "Y with its family". The build should
also pass `weights_type` and `weights_estimated` from `result.data.weight_spec`. They move no number,
but they keep the derived spec the same.
