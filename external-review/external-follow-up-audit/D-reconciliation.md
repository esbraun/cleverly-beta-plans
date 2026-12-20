# D · Which study cells match a support label?

Workstream D, 2026-12-19, pinned `e42b72ba6b8aea7dde178f4c02ab8eb85654a62e`. This supplement preserves the original keys in D.md and narrows the interpretation of its sample sizes. The evidence worker ran in Linux 6.1.0-58-cloud-amd64 with Python 3.13.18, cleverly 0.2.11, NumPy 2.5.4, pandas 3.1.1, SciPy 1.18.1 and scikit-learn 1.9.1. The scripts inspect existing records or individual fits. No registered study was regenerated.

## Findings

### D-003: The shift label checks the type of map but omits the measured dose changes and density resolution

- **Severity:** S1 under the evidence-scope rule, pending review
- **Confidence:** confirmed for the label
- **Lens:** validity
- **Area:** SUPPORT
- **Component:** In-sample point TMLE, continuous shift, known treatment density, T21
- **Location:** `src/cleverly/_support_rows.py:695–705,3270–3288,3318–3323` (`"ratio": "density", "density_learner_family": "known"`), `src/cleverly/_support.py:2256–2275,4294–4328` (`return "shift"`). The in-sample key reads the density's class. Only the out-of-fold branch adds `density_bins` here.

**What is wrong.** At the same n and on the study's own dose law, increasing the capped shift from +0.5 to +2 leaves T21 supported. Independently, reducing the core bin count from 320 to 4 at +0.5 does too. Its limit says that any cap keeps the label and distinguishes other types of map. It gives neither the shifts nor the resolutions measured. Both departures are possible without an extrapolation warning.

**Why it is wrong.** [Read the support label](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/docs/user-guide/reading-output.md#read-the-support-label) describes a check of coverage for the question being asked. The [primary results](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/docs/technical-reference/method-evidence/continuous-modified-treatment-policies.md#L17-L26) cover a zero shift, +0.25 uncapped and +0.5 capped at 3. The capped contrast covered 0.96625 at n=2,000 in 800 replicates, reported Monte Carlo SE 0.00638 (`tests/canonical/lmtp_shift/summary.csv:3`). The primary fit uses 320 bins. The property adapter uses 20 or 320, with the same policy list and a cap-removal control (`tests/studies/canonical_shift_policies.py:32–52,133–137,221–235` and `tests/studies/shift_policy_properties.py:60,86–115,126–128`). The [study limits](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/docs/technical-reference/method-evidence/continuous-modified-treatment-policies.md#limits) do disclose bin counts. The [technical reference](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/docs/technical-reference/point-treatment-tmle.md#L3144-L3159) explicitly warns that discretization error enters the density ratio. The concern is the unqualified coverage label at use, including on the same law and scale as the original study. No universal cut-off in raw dose units is implied.

**Reproduction.** `python -B probes/D/resolve_options.py LIB`, where LIB is the pinned library root. See `runs/evidence/options.jsonl`. Short form with LIB on PYTHONPATH follows.

~~~python
from tests.studies import canonical_shift_policies as s
d = s.shift_dgp(curvature=s.PRIMARY_CURVATURE)
f,_ = d.sample(2000, policies=s.POLICIES, seed=712, backend="pandas")
for delta,bins in ((.5,320),(1.,320),(2.,320),(.5,20),(.5,4)):
    edges = tuple(map(float,s.bin_edges(f.A.to_numpy(),bins)))
    r = s.TMLE(policies=(s.Shift(0.,cap=None,name="natural course"),
               s.Shift(delta,cap=3.,name="rule")),
        outcome_learner=s.QuadraticShiftOutcome(),
        treatment_learner=s.OracleShiftDensity(d,edges),density_bins=bins,
        cross_fit=False,simultaneous=False,max_iter=100,tol=1e-10,
        n_jobs=1,random_state=712).fit(f,outcome="Y",treatment="A",
            covariates=list(d.covariate_names)).single()
    e = r["ate_policy[rule vs natural course]"]
    print(e.psi,e.ci,e.support)
~~~

| Shift | Bins | Contrast | 95% interval | Observed |
| --- | --- | --- | --- | --- |
| +0.5 | 320 | 0.33436 | [0.31178, 0.35674] | supported |
| +1 | 320 | 0.49012 | [0.45429, 0.52589] | supported |
| +2 | 320 | 0.38473 | [0.34301, 0.42723] | supported |
| +0.5 | 20 | 0.33431 | [0.31172, 0.35668] | supported |
| +0.5 | 4 | 0.33440 | [0.31126, 0.35734] | supported |

Expected an explicit limit or experimental label outside the grid. Each shift fit gave no warning. Replacing the second map by `Scale(1.1, cap=None, name="rule")` correctly gave experimental with a map-specific reason. A change in the shift changes the estimand. The estimates above establish no error in its calculation, and the small numerical bin effect here does not measure coverage.

**Impact.** A user comparing larger dose changes or reducing bins for memory can mistake evidence for a particular policy and numerical approximation for evidence about the one they ran.

**Suggested fix.** State the tested shifts, units, caps and bin settings on T21 at use and condition support on the measured configuration or a validated scale-aware extension.

**Related.** X156-F8. The non-shift restriction works. The separate learned-density row already names its measured shifts and 40 bins in its limits. Do not count the learned-density shift variants as another defect. The sentence `neither the outcome learner nor the policy kind` at `docs/technical-reference/point-treatment-tmle.md:3210–3212` is stale about policy kind, as the map rule earlier at lines 3062–3070 and `docs/technical-reference/method-evidence/point-shift-learned-density.md:263` make clear.

---

### D-004: The unweighted survival label quotes the weighted calibration failure

- **Severity:** S3
- **Confidence:** confirmed
- **Lens:** seam
- **Area:** SUPPORT
- **Component:** Held baseline treatment, five visits, iterated-mean survival, G14.survival and G15
- **Location:** `src/cleverly/_support_rows.py:2980–2986,5545–5555,5590–5599` (`"G14.survival"` receives `X13-finite-sample`), `tests/studies/evidence/support_dispositions.py:584–593` (`"interval_calibration/weighted_t5__correctly_specified"` mapped to `"G14.survival"`).

**What is wrong.** The unweighted row carries the weighted study's failed standard-error calibration numbers. The fixed-weight row only says “The fixed-weight cell reads a finite-sample shortfall.”

**Why it is wrong.** The [study](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/docs/technical-reference/method-evidence/point-treatment-survival.md#L187-L196) attributes the shortfall to the distribution tilted by 1 + W1 / 2. The treatment and time structure agree, but the estimands and evidence differ. The registered rules use [support limits](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/docs/user-guide/reading-output.md#where-the-label-appears) as the place to read such caveats.

**Reproduction.** `python -B probes/D/reconcile.py LIB` reads the row inventory and matching artifact directly. Minimal deterministic form from the library root follows.

~~~python
import csv, random
from cleverly._support import registered_rows
random.seed(712)
for r in registered_rows():
    if r.id in ("G14.survival","G15"):
        print(r.id, r.key.weighting, r.limits)
with open("tests/canonical/point_survival/properties.csv") as f:
    for v in csv.DictReader(f):
        if v["cell"] in ("survival_t5__correctly_specified","weighted_t5__correctly_specified"):
            print(v["cell"],v["se_ratio_ci_lower"],v["se_ratio_ci_upper"],v["passed"])
~~~

Expected the weighted qualification only on G15. Observed G14.survival with weighting `none` and a stated SE ratio interval of 0.9807 to 1.0762, the weighted result at n=2,000 in 1,600 draws (failed, line 26). The unweighted interval at n=2,000 in 9,600 draws was 0.9774 to 1.0144 (passed, line 20). Both coverage limits and both efficiency-ratio limits also trace to line 26. See `runs/D/grid_rows.jsonl` and `tests/canonical/point_survival/properties.csv:20,26`.

**Impact.** Readers get precise limits for the wrong population in the unweighted report and only a vague warning on the fit affected. The issue is attribution. The evidence page correctly discloses the original failure.

**Suggested fix.** Assign the disposition and numeric limits to G15, then pin the match against cell identity and weighting.

**Related.** X182-F2 concerned names that did not resolve. Here the name resolves and the disposition points to the wrong row.

---

### D-006: The binary cross-fitted survival row quotes the three-arm efficiency failure

- **Severity:** S3
- **Confidence:** confirmed
- **Lens:** seam
- **Area:** SUPPORT
- **Component:** Cross-fitted survival with a held treatment, G17.survival and G17.three_arm
- **Location:** `tests/studies/evidence/support_dispositions.py:595–603` assigns `"interval_calibration/three_arm_t3__correctly_specified"` to `"G17.survival"`. At `src/cleverly/_support_rows.py:2987–2993,5611–5631` this row uses two arms over five visits and carries the limit “empirical efficiency ratio 1.0101 to 1.1085”.

**What is wrong.** The numerical caveat belongs to a different treatment design and time horizon. G17.three_arm carries only the generic shortfall note.

**Why it is wrong.** [Cross-fitted point-treatment survival, Theory properties and Limitations](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/docs/technical-reference/method-evidence/cross-fitted-point-treatment-survival.md#theory-properties) attributes the failed empirical efficiency criterion to the three-arm case. [Reading output](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/docs/user-guide/reading-output.md#where-the-label-appears) directs readers to the fit's support limitations.

**Reproduction.** From the audit directory run the following deterministic comparison with SRC set to the library root. It reads the [recorded support inventory](runs/D/grid_rows.jsonl) and two committed positive cells, without refitting.

~~~python
import csv, json, os, random
from pathlib import Path
random.seed(712)
for line in Path("runs/D/grid_rows.jsonl").read_text(encoding="utf8").splitlines():
    key, row = json.loads(line)
    if key in ("G17.survival", "G17.three_arm"):
        print(key, row["cells"], row["limits"])
with (Path(os.environ["SRC"]) / "tests/canonical/point_survival_crossfit/properties.csv").open() as f:
    for row in csv.DictReader(f):
        if row["cell"] in ("three_arm_t3__correctly_specified", "survival_t5__correctly_specified"):
            print(row["cell"], row["efficiency_empirical_ci_lower"],
                  row["efficiency_empirical_ci_upper"], row["passed"])
~~~

Expected the failed interval only on the three-arm row. The inventory at lines 280–281 attaches it to the binary row. At n = 2,000, line 6 of the CSV reports [0.98157, 1.02073] over 9,600 draws for the binary case, passing. Line 9 reports [1.01012, 1.10849] over 1,600 draws for the three-arm case, failing. These are the study's recorded uncertainty limits. The mapping check has no sampling error.

**Impact.** Readers evaluating a binary comparison may discount it for a failure observed only in a three-arm analysis. The failure concerns efficiency and does not establish undercoverage.

**Suggested fix.** Move the cross-fitted disposition and numeric limits to G17.three_arm and check agreement with both treatment arity and target visit.

**Related.** D-004 affects a separate entry and the weighting dimension. Both belong to the existing X13 finite-sample investigation for the underlying statistical results. The misattributions are new.

## Coordinator decision on learned shifts

The [independent challenge](reviews/R-learned-density-scope.md) and
[second review](reviews/R-learned-shift-adjudication.md) supersede the
earlier recommendation to treat this as background. The listed positive
shifts omit the numeric cap and the shared rule accepts any cap.
Include both rows under EFA-033 and X216. Keep the 40-bin controls
separate from EFA-035. No coverage conclusion follows.
