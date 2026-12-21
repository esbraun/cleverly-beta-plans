amend then implement

Reviewed X207 rev 1 at plans `7aa84dc11e34825cd420afd339c11d31471e8ba7` against code
`fbfcb13694e7ea7b97a41133b30e1a111b7b2ddd` and scope.md. Retain the original verdict.

Blocker 0 · major 2 · minor 2 · nit 0

| Claim checked | Verdict |
| --- | --- |
| §0 audit and project rules | No finding. Checked the cited review, probe, roadmap, invariants, development and plans guide spans. The probe tests the label only. |
| §2 identification, curve, remainder and quantiles | No finding. The signed arm product follows by conditioning the residual on treatment and covariates. No estimated-index substitution under the linear-remainder audit. Rank arithmetic matches the finite linear quantiles. No new theorem or broader interval claim. |
| §§1,3 attachment and narrowing | No finding on entry points, provisional family and status checks, alpha source, finite estimates versus SEs, failure handling or study narrowing. Exception for target discovery in finding 1. Keep continuous survival, BCa and bands separate as proposed. |
| §§3–4 derived and reporting | Count aligned finite transformations, retain weaker inputs and carry true global failures as planned. See finding 2 for reason attribution. The cited summary, vocabulary and export sites match. For rendered notes use plain_support_reason or additional_support_reason with separate outcome notes per contributing.md. |
| §4 controls | No finding on count, level, family, kind mutation, persistence or analytic invariance. Include test_ltmle_bootstrap.py:257,291–327 when moving canonical_boot to the measured setting, including its literal small-count title assertion. |
| §5 evidence and sizing | Checked each registry, declaration and measurement span and the committed margins and property summaries. Actual attached levels follow the estimator defaults (estimators/tmle.py:1839 and longitudinal/estimator.py:6547), while known_mechanism_properties.py:188 supplies the margin explicitly. Pin both actual pathways. Complete success is a conservative eligibility restriction. Aggregate failure shares measure failed fits, cannot certify finite counts per target and give no coverage conditional on complete success. See finding 3. |
| §5 rerun decision | No finding for label and reporting changes. The cited readers consume numerical intervals, spreads, draws and global failure counts independently of labels. Preserve all verdicts, controls and red readings. No study, sizing, power or comparator work follows. Revisit only if a change can move study inputs or measurements. |
| §6 plots and assessment | No finding. The attached plot reads the summary and strips internals from reasons. Diagnostic plots use a separate branch. Bare draws remain descriptive. No new class, method, engine, option, target, family, support key, sweep, matrix entry or altered assessment eligibility. |
| §7 docs | Checked cited pages and searched docs and tests for X207, EFA-024 and bootstrap support in either order. See finding 4. |
| §§8–9 scope and questions | No finding. Keep exact measured request and level with representation tolerance, require full usability, preserve other refusals and return qualified experimental limits when computable. No open decision. |
| Nuisance standard | No finding on all four points. CellMeans for outcome and treatment reproduces the test law. LogisticRegression in test_support_review_fixes.py:253–283 isolates the existing in-sample theory condition. No learner ships, enters the new rule, acquires certification or needs a new recommendation. Retain the user validation guidance in reading-output.md. |

## Findings

1. **Major — missing keys depend on refit order.** §3.2 assumes a missing entry becomes NaN.
   inference/bootstrap.py:911–920 takes names only from the first success. If that success
   omits a target, inference/results.py:2046–2055 skips its summary entirely even if every
   later estimate is finite. No count, qualification or derived interval survives. Exercise
   first and later omissions through collection and attachment. Use an ordered union of
   successful keys with aligned NaN padding, or the fitted target inventory at attachment.
   Define the all-absent case separately from all fits throwing. Preserve the resample
   stream and check that study refits have fixed keys before relying on result neutrality.

2. **Major — inherited counts can describe the wrong estimate.** §1 proposes “This estimate
   has …” and §3.3 retains experimental reasons. _support.py:381–404 merges distinct
   experimental reasons without input names and can discard the row. At
   inference/results.py:1734–1774 parents missing different indices can each have the
   same usable count while their contrast has fewer. A finalizer that returns early on
   experimental support or appends those unqualified sentences misstates the result.
   Separate the derived count, level and losses from explicitly named parent restrictions.
   Keep prior evidence and assumptions. Assert the reason itself on the object, report and
   export for disjoint losses and for an additional transformation loss. Never infer a
   license from a missing combined row.

3. **Minor — control attributed to the wrong cell.** §5 assigns a shrunken control to
   T01.binary. tests/studies/canonical_full_refit_bootstrap.py:81–91 disables it for
   boot_ate_point_tmle and enables it for the end-of-study cells. The conditional loop
   in full_refit_bootstrap_properties.py:246–250 and committed properties agree. Correct
   the attribution only. Keep the original evidence and verdict.

4. **Minor — projection guidance omitted.** docs/user-guide/conditional-effects.md:425–430,
   448–451 and docs/technical-reference/conditional-effects.md:658–673,959–976 also
   describe in-sample bootstrap support. Qualify those claims for both projection rows,
   including partial failures. Extend the inference guide edit through lines 91–100
   where the binary ATE example actually states its support rule.

## Reproducible checks

From the pinned library root with `.venv/Scripts/python.exe -B` on standard input.

```python
from cleverly._support import registered_rows
from cleverly.inference.bootstrap import _run_draws
from types import SimpleNamespace
print(sorted(r.id for r in registered_rows() if 'bootstrap' in r.kinds))
for i in [0,1]:
    b=_run_draws(SimpleNamespace(draws=range(3),resampling='iid'),lambda j:{'a':(j,1)} if i==j else {'a':(j,1),'b':(j,1)},3,1)
    print(i,sorted(b.draws))
```

```text
['G01', 'G11.nodes4', 'T01.binary', 'T31', 'T49.in_sample', 'T50.in_sample']
0 ['a']
1 ['a', 'b']
```

Artifact check, grouped output below. None denotes an absent fraction field.

```python
import csv,json,pathlib
for d in ('full_refit_bootstrap','projection_compositions','known_mechanism'):
    p=pathlib.Path('tests/canonical')/d
    print(d,json.loads((p/'manifest.json').read_text())['configuration']['margins']['alpha'])
    for r in csv.DictReader((p/'properties.csv').open()):
        if r['cell'].startswith(('boot_ate_point','boot_risk','boot_rmst','insample','ate__known_g__q_wrong__percentile')) or 'end_of_study' in r['cell']:
            if 'boot' in r['cell'] or 'percentile' in r['cell']:
                print(r['cell'],r['role'],r.get('bootstrap_failed_fraction'))
```

All margins gave 0.05. Point ATE positive only, 0.0. End-of-study ATE and mean each
positive and shrunken control, 7.5e-06. Survival risks and RMST positive,
0.0025162500000000003. Both in-sample projection groups positive across all terms,
0.0. Known-mechanism percentile positive, None.

## Remediation

| Finding | Decision | Plan sections changed |
| --- | --- | --- |
| 1 | Adopted | §§3.2, 4, 5. Collect fitted keys from the first draw onward, distinguish absence from failure and verify study inventories before ruling out reruns. |
| 2 | Adopted | §§1, 3.1, 3.3, 3.5, 4. Attribute input restrictions separately and check derived counts and loss reasons across all reporting surfaces. |
| 3 | Adopted | §5. Attribute the shrunken controls to the two G01 end-of-study cells only. |
| 4 | Adopted | §7. Cover both projection rows and the binary ATE example. |
