amend then implement

X218 Rev 1 at plans fb681914f58a. Library b933d94135b. One blocker, two majors, one minor, zero nits.

| Claim | Verdict |
| --- | --- |
| 1. Locators and propagation | Checked all cited ranges with git show at e88577adc2a and 8c56abdf06c as marked, then checked the merged paths. Cache replacement after matching, separate grid metadata, actual diagnostics before the fixed-map return and per-estimate stamping are sound. Findings 1 and 4. |
| 2. Theory | No finding. The moved and held pieces overlap. The density change of variables yields the stated product drift, with no estimated-index swap in the linear-remainder audit. Difference IC subtraction and two-sided sign symmetry hold. Exact hazard masses do not imply an exact continuous ratio. Keep the 20-bin result explicitly conditional on the study's oracle nuisances and usual rate assumptions. |
| 3. Evidence | EFA-035 at 71154cb5136c:444 and e42b72ba6b8a _support.py:2254–2275 agree. The declarations, method evidence and committed summaries agree on five primary targets and one property contrast. No new paper claim. |
| 4. Scope | No finding on intact core, rule equivalence, collapse, unknown grid or preserving computation. The recorded study commit 09fe39c5a31 already uses _refine(a, _equal_mass_edges(...)) in learners/density.py (git show). No warrant for extrapolation. |
| 5. Witnesses | The guard mutation, mixed targets, cache order, tie and refinement controls are useful. Findings 1–3. |
| 6. Studies | No finding. No changed arrays, design, numerical estimator or registered criterion. No new sizing, rerun, recorded-before entry or control adjustment. Natural identity uses sample Y and supplies no population calibration. |
| 7. Plots and assessment | No finding. Only support metadata changes. No new engine, estimator, class, fitted method, option, family, estimand, support-key value or sweep. The plot and assessment inputs and capabilities remain identical. |
| 8. Docs | No finding on coverage. git grep for T21 and X218 across docs Markdown and tests Python confirms the four named pages, support fixtures and neighboring tutorial nearest-row check. No roadmap removal. |
| 9. Open questions | None. |
| 10. Nuisances | No finding. OracleShiftDensity, OracleShiftOutcome, QuadraticShiftOutcome and the wrong LinearRegression are study fixtures. PolynomialFeatures with LinearRegression and HistGradientBoostingClassifier belong to the learned study. The marked LogisticRegression is a test double. No new learner, learner-specific gate or certification. Known versus learned is an existing theory distinction. The grid belongs to the estimator. Retain analyst choice and validation links. |

## Findings

1. **Blocker. A replay can award the property exception to an unmeasured shift.** At b933d94135b, estimators/tmle.py:8500–8561 reclassifies from the receiving estimator but :10024 uses the cached policy arrays. _support.py:4616–4630 strips prior policy conditions, and :4721 onward skips fixed policies. interventions/policy.py:4436–4451 retains names but no exact fixed pair per arm. The probe below passed the saved conditions and changed only the receiving shift under identical names. Its contrast retained the old point estimate and gained support. Checking only density diagnostics and the receiving names/pairs leaves this hole at 20. Carry fit-time fixed policy roles and exact pairs with the nuisance, verify alignment on replay and fail closed on a mismatch or missing provenance. Test the same-name case including a measured +0.25 uncapped replayed as capped +0.5, which has no earlier policy failure to preserve. Preserve legitimate reference reversal and grid-only declaration changes.
2. **Major. The learned positive contradicts X216.** Section 4 holds +0.5 cap 3 fixed while expecting stacked learned 40 to pass. X216 _support_rows.py:3329–3333 and tests/studies/_point_shift_learned_density_law.py:71,86,111 measure cap 5. Require the cap 3 stacked fit to match its row but fail the map check for both outputs. Add a separate cap 5 positive at 40 and use that same measured pair at 20 and rule to isolate bin mismatches. Keep the in-sample cap 3 negatives.
3. **Major. The planned numerical fixture assertions fail on the specified sample.** The probe below found final counts 7, 31 and 320 for intact cores 3, 20 and 320. Correct the observations. Assert final counts against independently rebuilt oracle edges and explicitly require refinement on the 20-bin witness. A hard-coded final count of 20 would reject this valid property grid.
4. **Minor.** X216 _support.py:3622 assembles outcome text. Cite :3579 for nearest-row text. The property control construction starts at tests/studies/shift_policy_properties.py:331 and continues past :334.

## Reproduction

Run with .venv/Scripts/python.exe - from the library checkout. Only summary reads and one fixture fit plus retarget were used.

```python
import csv
from pathlib import Path
import numpy as np
from tests.studies import canonical_shift_policies as k
from cleverly.interventions import Shift

for stem in ("performance-tests", "properties"):
    with (Path("tests/canonical/lmtp_shift") / (stem + ".csv")).open() as stream:
        print([(r.get("estimand", r.get("cell")), r["coverage"], r["replicates"], r["passed"])
               for r in csv.DictReader(stream) if r.get("implementation") == "cleverly"
               or r.get("property") == "interval_calibration"])
d = k.shift_dgp(curvature=k.PRIMARY_CURVATURE)
f, _ = d.sample(1400, policies=k.POLICIES, seed=248899, backend="pandas")
def est(x):
    return k.TMLE(policies=[Shift(0, cap=None, name="n"), Shift(x, cap=3., name="a")],
                  outcome_learner=k.QuadraticShiftOutcome(),
                  treatment_learner=k.OracleShiftDensity(d, tuple(k.bin_edges(np.asarray(f.A), 20))),
                  density_bins=20, cross_fit=False, simultaneous=False)
print([len(k.bin_edges(np.asarray(f.A), b))-1 for b in (3, 20, 320)])
r = est(.49).fit(f, outcome="Y", treatment="A", covariates=list(d.covariate_names),
                 treatment_kind="continuous").single()
v, _ = est(.5).retarget(r.data, r.nuisance, estimands=r.config.estimands,
                        conditions=r.config.support_conditions)
print([(n, e.support.label, v[n].support.label, e.psi == v[n].psi)
       for n, e in r.estimates.items()])
```

Summary output in file order

- Primary differences +0.25 and capped +0.5 gave 0.94625 and 0.96625. Means +0.25, capped +0.5 and natural gave 0.95125, 0.95 and 0.95375. Each used 800 and passed.
- Correctly specified and shrunken control gave 0.949 and 0.82025. Both used 4000 and passed their respective criteria.
- Grid sizes [7, 31, 320].
- ey_policy[n], ey_policy[a] and ate_policy[a vs n] each returned experimental, supported, True.

## Rev 2 remediation

| Finding | Decision | Plan sections changed | Reason for rejection |
| --- | --- | --- | --- |
| 1 | Adopted | §§1, 3–4, 7–8. Verify fit-time maps on both grids and test replay substitutions and valid reversals. | — |
| 2 | Adopted | §4. Separate cap 3 map failures from cap 5 stacked grid checks. | — |
| 3 | Adopted | §4. Check oracle edge counts and require refinement at 20. | — |
| 4 | Adopted | §§0, 3. Correct control and nearest-row locators. | — |
