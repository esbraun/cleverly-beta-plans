# X355 independent plan review, repeat

# Verdict — revise before implementation

**1 blocker, 2 majors, 1 minor.** Finding 2 is closed. Findings 1, 3 and 7 are partly closed.

The most consequential remaining problem is the fitted multilevel tilt. I reproduced both a retained interval that fails the proposed sensitivity criterion and a withheld interval whose estimate does not move under the specified error.

| Original finding | Status | Remaining severity |
|---|---|---|
| 1. Policy population and survival | Partly closed | Major, minor |
| 2. Working-model coefficient | Closed | No finding |
| 3. Incremental interventions | Partly closed | Blocker |
| 7. Registered studies and stopping rule | Partly closed | Major |

## 3. Blocker — The fitted-tilt cancellation can give either wrong decision

**Plan §2.2, lines 131–150, code item 1, T5, `probes/proto3.py:22–25`. Confidence high.**

The revision gets the binary cancellation right. Its multilevel extension averages the treatment-model correction over the wrong distribution when the fitted proportions among the remaining levels differ from their observed proportions.

The plan itself gives the contribution of an empty level \(a\), conditional on observed treatment \(A\), as

\[
q_a(1-\delta_A/D).
\]

The proposed simplification replaces the observed mix of \(A\) with the fitted probabilities renormalized over nonempty levels. Those averages need not agree.

### Reproduced example

Two visits, 2,000 patients, binary first treatment, three second-treatment levels, an uncensored binary outcome and an intercept-only treatment learner. These are ordinary library inputs. The frequencies are constructed to illustrate cancellation exactly.

| First treatment | Second level 0 | Second level 1 | Second level 2 |
|---|---:|---:|---:|
| 0 | 750 | 250 | 0 |
| 1 | 50 | 150 | 800 |

The fitted second-treatment probabilities are \((.4,.2,.4)\). The first intervention is the natural course. I changed the outcome prediction by .10 exclusively at `(0,2)`.

| Second tilt factors | Proposed \(U\) | Proposed \(B\) | Actual move per unit error | Actual move in SEs for one SD | Proposed decision |
|---|---:|---:|---:|---:|---|
| (1, 4, 2) | 0 | 0 | .02500 | .984 | Show |
| (1, 4, 1.375) | .022449 | .844 | 0 | 0 | Withhold |

Actual fit output:

| Tilt | Original estimate | Perturbed estimate | Original plug-in SE |
|---|---:|---:|---:|
| (1, 4, 2) | .2965156905 | .2990156905 | .0116076119 |
| (1, 4, 1.375) | .2985402021 | .2985402021 | .0121722076 |

For the first tilt, \(D=2\), and the fitted and tilted missing probabilities both equal .4. The plan therefore gets zero. The observed mean tilt factor among patients with first treatment zero is 1.75. The actual sensitivity is

\[
.5(.4)(1-1.75/2)=.025.
\]

For the second tilt, \(D=1.75\). The actual average correction cancels exactly.

The first interval is bad **under the plan's own sensitivity criterion**. The second is unnecessarily withheld for the common perturbation tested here. Neither experiment establishes repeated-sample coverage.

### T5 also remains inconsistent

`plan.md:304` still requires zero for tilts at every visit and for a policy followed by a tilt. The revised table expressly reports .0272 and .0624 for examples of those cases.

The replacement test text appears in an extra set of columns at `plan.md:253`. Even that replacement proposes three levels with **two** missing. This leaves a single observed level and cannot expose the averaging error above.

**Smallest fix.** Derive the sensitivity using the observed treatment-model correction with the appropriate preceding weights. Specify the error model under which contributions may cancel before taking absolute values. Preserve the declared-probability branch. Replace T5 with the revised cases and add the three-level, **one-empty-level** example above, testing both directions of the decision.

The example deliberately uses an intercept-only learner. The plan acknowledges treatment-model misspecification in §2.6. That caveat does not establish the claimed cancellation of the fitted estimator, whose actual treatment-model correction is available.

## 1a. Major — The hazard prototype holds cells using the wrong population

**Plan §2.2, line 95, code item 2, `probes/proto3.py:49–59`, `longitudinal/hazard.py:2099–2110,2850–2875`. Confidence high.**

There are two distinct populations in this calculation.

- Policy followers determine whether the history has support.
- All positive-weight, at-risk observations in the prefix determine whether the library holds its hazard at zero or one.

The prototype uses policy followers for both.

### Reproduced example

I used the challenge's two-visit design with 2,000 patients. Initial treatment probability was .998 in subgroup \(W=1\) and .30 otherwise. The policy treats everybody with \(W=0\), randomizes equally with \(W=1\), and starts 80% of the initially untreated \(W=1\) patients at visit two.

There was one initially untreated \(W=1\) patient. I assigned that patient an event at visit one. This is an intentionally selected rare realization of a plausible severe-positivity problem.

| Initial untreated group | Patients | First events |
|---|---:|---:|
| \(W=0\) | 700 | 35 |
| \(W=1\) | 1 | 1 |

The prototype sees one follower and one event. It forces survival to zero. The library's held-cell calculation sees 701 observations and 36 events, so the cell is free.

| Quantity | Result |
|---|---:|
| Prototype \(U\) | 0 |
| Prototype \(B\) | 0 |
| Fitted initial survival at \(W=1,A_1=0\), separate logistic calculation | .917488 |
| Corresponding path mass | .183498 |
| Original hazard estimate | .318944 |
| Estimate after .10 outcome-model perturbation | .328875 |
| Original plug-in SE | .016805 |
| Actual sensitivity in SEs for one SD | 2.75 |

The fit returned `influence_curve` inference. Following the prototype would keep that interval.

**The written code item is substantially better than the prototype.** It explicitly calls for the fit's `HazardInputs.empty` and `full`, which should avoid this error. The evidence and test requirements still need to distinguish these two populations.

**Smallest fix.** Use the actual held-cell arrays in the probe, or reconstruct them from `event_indicators(data)`, positive observation weights and observed prefix keys. Keep `masks.following(k)` exclusively for the support count. Add the example above to T2 and require agreement with the library's held-cell flags.

## 1b. Minor — The prototype does not undo ratio trimming

**Plan §2.2, line 91, code item 1, T2, `probes/proto3.py:17–21`, `longitudinal/sequential.py:490–547`. Confidence high.**

The plan correctly explains that `cumulative_unbounded` can already contain a trimmed mechanism. The prototype's `raw()` nevertheless uses that field exclusively.

On the challenge law with seed 0, 2,000 patients, `.98` initial selection, late probability `.4` in the affected subgroup and `ratio_trim=.95`, I obtained:

| Quantity | Value |
|---|---:|
| Prototype \(U\) | .006666 |
| Before-trim \(U\), using raw ratio entries | .099200 |
| Actual move per unit of prediction error | .100705 |
| Prototype \(B\) | .339 |
| Corrected \(B\), same SE | 5.05 |

The shipped status was `trimmed_ratio_plugin`. The library already prohibits displaying an interval for this fit. Consequently this discrepancy affects the diagnostic and the evidence for T2 without introducing another displayed interval.

**Smallest fix.** Implement the plan's proposed trim bypass in the prototype and assert the numerical mass under a binding trim. Test the existing inference precedence separately.

## 2. Closed — Working-model coefficient

**Plan §2.2, lines 105–109, code item 5, T8a, `longitudinal/msm.py:300–318,1436–1448`. Confidence high.**

**No finding.**

The revised expression uses

\[
\sigma_c E_w\left[
\left|(J^{-1}h_{ic}\varphi_{ic})_j\right|u_{ic}
\right].
\]

This matches the shipped numerator and Jacobian convention. Observation weights enter once, the loading and missing mass remain paired by unit, and the link derivative belongs in the Jacobian.

The original subgroup counterexample now gives

\[
.4(.1)(10)(.1)=.040,
\qquad B=.040/.03=1.333.
\]

The corrected decision is to withhold. The earlier calculation gave .267 and retained the interval.

The supplied independent check's identity and logit comparisons also agree with the revised formula to the precision expected of a local approximation. I verified the algebra and library implementation, without rerunning its eight-sample coefficient experiment.

One implementation detail worth preserving is that the prototype's returned unit arrays already contain observation weights. The production implementation must respect code item 5's explicit instruction that those weights enter once.

## 7. Major — The study count still misses registered decisions

**Plan §5, lines 330–361, `probes/cluster5.py:31–39`, `tests/studies/few_cluster_longitudinal_designs.py:448–483,524–534,600–620`, `tests/studies/few_cluster_floor.py:548–574,748–753`. Confidence high.**

The inventory and stopping rule have improved. The six concrete routes identified in the previous review are represented. Sections 2a and 5 now agree on when to stop.

Two gaps remain.

### The preliminary clustered count omits composed contrasts

The study registers the stochastic regimen against both `never` and `always`. Its `fit_rows` function explicitly constructs missing contrasts through `compose()`.

`cluster5.py` iterates only over `res.estimates.items()`. It never invokes the study's composition function.

For a plausible correlated pair with a stochastic mean shift of .004, the following would pass its screen.

| Estimate | SE | \(B\) |
|---|---:|---:|
| Stochastic mean | .012 | .333 |
| Stochastic versus never | .010 | .400 |
| Stochastic versus always | .004 | 1.000 |

The registered third interval is withheld. The probe would count no loss in this example.

This establishes an omission in the count. I did not establish that a particular registered seed changes a floor.

### Counting every loss as a miss does not reproduce every gate

The few-cluster study computes both all-draw coverage and shown-only coverage. Its calibration rule requires the exact 99% interval for shown-only coverage to lie inside [.92, .98].

Consider 1,938 covered intervals in 2,000 draws. Suppose five currently uncovered intervals become withheld.

| Calculation | Exact 99% interval | Calibrated |
|---|---|---|
| Original 1,938 / 2,000 | [.957591, .978106] | Yes |
| Count five withheld as misses | [.957591, .978106] | Yes |
| Actual shown-only 1,938 / 1,995 | [.960381, .980152] | **No** |

This is a constructed gate example using the study's actual rule. The study also uses paired comparisons and interval lengths, which a coverage-miss count alone cannot reconstruct.

**Smallest fix.** Enumerate the study's declared estimands and use its own `compose()` route. Apply the proposed inference status to the registered rows, then recompute each affected gate with its actual denominator and pairing rules. Keep the single stopping criterion. Either enumerate all warning-sensitive registered calls or justify why the sampled warning count cannot change their decisions.

The revised manifest is a reasonable first implementation deliverable. The preliminary count cannot yet substantiate the conclusion that no floor or licensed cell moves.

---

## What I checked and found sound

- **Before-bound cumulative weight.** On the challenge law, seed 0 and `g_bounds=.1`, the revised prototype gave \(U=.198399\). The refitted estimate moved from .205715 to .225856 for a .10 perturbation, equivalent to .201410 per unit. No finding.
- **Per-unit survival on ordinary hazard paths.** The challenge-law probe gave \(U=.186937\), close to the policy-population value .19. No finding on the transport principle.
- **Follower and at-risk timing.** The library's prefix masks use the preceding event-free condition and the current treatment and censoring conditions consistently with the proposed step calculation.
- **Working-model weights and link derivative.** No finding.
- **Binary fitted tilt and natural course.** With only one remaining observed level, the conditional averaging simplification is exact. Equal tilt factors cancel the fitted-mechanism term.
- **Declared treatment probabilities.** `ipsi.py:417` omits the mechanism correction for known treatment nodes. Counting the full tilted missing probability is appropriate.
- **Study inventory and single stopping criterion.** The previously conflicting stopping instructions have been reconciled.

## What I could not check

- There is no production implementation to verify inference propagation, replay, projection or bitwise preservation.
- I did not run test suites, registered studies or coverage simulations.
- I did not independently establish the registered-seed effect on any verdict or floor.
- The hazard prototype uses a substitute survival regression. I compared it with the shipped held-cell construction and actual perturbed fits, without implementing the complete production hazard adapter.
- The requested plans branch was unavailable by name. Both exact commits were already accessible in the public clone, and I verified their full hashes.

## Commits read

| Repository | Commit |
|---|---|
| Library | `e5b8b2c150a38a60751e254287242d42d00a8319` |
| Earlier plan | `bfa2ff4dc408a5d03fcd12034c15c2124296594c` |
| Revised plan | `0b2e72706afd5e17f8f6f3abcdbc657ae6b6ecf3` |

The revised plan was filtered before reading to exclude section 14.

## Reproduction record

### Tools and commands

One persistent interactive Bash shell, using shell execution and session input only. No app, connector, browser, `gh`, push, post, test suite or study execution.

The following is the command list in short form. Repeated inspections and script edits are consolidated. Repository URLs are represented by the two public URLs in the question.

```bash
cd /dev/shm
bash --noprofile --norc -i
unset HISTFILE
export HOME=/dev/shm TMPDIR=/dev/shm
export PYTHONDONTWRITEBYTECODE=1 GIT_PAGER=cat
stty -echo

git clone -q --filter=blob:none --no-checkout "$LIBRARY_URL" tmle
cd tmle
git fetch -q origin main
git sparse-checkout init --no-cone
printf '/*\n!/tests/canonical/*/\n' > .git/info/sparse-checkout
git checkout -q e5b8b2c150a38a60751e254287242d42d00a8319

cd /dev/shm
git clone -q --filter=blob:none --no-checkout "$PLANS_URL" plans
cd plans
git fetch -q origin claude/project-thread-5p28g9
# The named remote ref was unavailable.

pwd
ls
df -h /dev/shm
r=rows/X355
a=bfa2ff4dc408
b=0b2e7270
git diff --stat "$a" "$b" -- "$r/probes"
git checkout -q "$b" -- "$r/scope.md" "$r/probes" \
  "$r/independent-plan-review.md" \
  "$r/independent-plan-review-check.md"
git show "$b:$r/plan.md" |
  sed '/^## 14\. /,$d' > "$r/plan.md"
git show "$a:$r/plan.md" > ../plan-before.md
git -C ../tmle rev-parse HEAD
git rev-parse "$a" "$b"
diff -u ../plan-before.md "$r/plan.md" > ../d
git diff "$a" "$b" -- "$r/probes" > ../p
grep -E '^@@|^\+##' ../d
grep -n '^diff' ../p
grep -nE '^#|T8a|T2 |T5 ' "$r/plan.md" | cut -c1-130
ls ../tmle

cd "$r"
P=$PWD
export PYTHONPATH=/dev/shm/tmle/src:$P/probes
export OPENBLAS_NUM_THREADS=1
python -V
python -c 'import numpy,pandas,scipy,sklearn'
python -c 'import sklearn;print(sklearn.__version__)'
python -c 'import sklearn,cloudpickle'
python -c 'import proto3'
python -m pip install --no-cache-dir --target /dev/shm/deps narwhals -q
export PYTHONPATH=/dev/shm/deps:$PYTHONPATH
python -m pip install --no-cache-dir --target /dev/shm/deps cloudpickle -q

nl -ba plan.md | sed -n \
  '70,160p;246,258p;277,284p;301p;303,305p;307p;326,361p'
grep -nE 'T2|held|surviv|tilt|stop|manifest' plan.md
grep -n '^#' independent-plan-review.md
sed -n '9,111p;203,235p' independent-plan-review.md
sed -n '1,55p' independent-plan-review-check.md
sed -n '1,66p;218,238p;261,425p;435,$p' /dev/shm/p
grep -nE 'tilt|T5|warning' /dev/shm/d
head -35 probes/late.py
nl -ba probes/cluster5.py | tail -12
grep -nE 'def raw|following|hold1|ow\*' probes/proto3.py

cd /dev/shm/tmle/src/cleverly
grep -A14 '^dependencies' ../../pyproject.toml
L=longitudinal
S=../../tests/studies
grep -nE 'tilt|correction|clever' "$L/ipsi.py"
sed -n '302,332p;405,442p;582,609p;645,695p' "$L/ipsi.py"
grep -nE 'jacobian|weighted_design' "$L/msm.py"
sed -n '300,320p;1430,1451p' "$L/msm.py"
grep -nE 'ratio_trim|cumulative_unbounded=' "$L/sequential.py"
sed -n '490,547p' "$L/sequential.py"
grep -nE 'ratio_trim|quantile' "$L/ratio_trim.py"
sed -n '136,184p' "$L/ratio_trim.py"
grep -nE 'ratio_trim:|ratio_trim=' "$L/estimator.py"
grep -nE 'def following|def at_risk|def masks' "$L/regimen.py"
sed -n '1062,1090p' "$L/regimen.py"
grep -nE 'class RegimenMasks|def at_risk|def following' "$L"/*.py
sed -n '4920,4965p' "$L/data.py"
grep -n 'def .*design' "$L/data.py"
grep -nE 'observed_cells|PathSlots|empty =|full =|following|def .*design|def .*hazard|def .*paths|one_step|onestep' "$L/hazard.py"
sed -n '1682,1882p;2050,2118p;2520,2559p;2625,2670p;2770,2812p;2850,2886p' "$L/hazard.py"
grep -n 'clever=' "$L"/{sdr,hazard_backward,sequential}.py
grep -nE 'def .*fit|def .*step|class ' "$L/hazard_backward.py"

sed -n '240,277p' "$S/categorical_incremental_common.py"
grep -nE 'unexpected_warning|unexpected warning' \
  "$S"/{long_horizon*,canonical_*incremental*,few_cluster_longitudinal*,*hazard*}.py
sed -n '1275,1305p' "$S/hazard_multinode_properties.py"
grep -nE 'warning|verdict' "$S/hazard_multinode_properties.py"
grep -nE 'coverage|floor|fail|standard_error|def estimands|def compose|stochastic|restricted|ratio' \
  "$S/few_cluster_longitudinal_designs.py"
sed -n '448,483p;524,548p;572,630p' \
  "$S/few_cluster_longitudinal_designs.py"
grep -nE 'PRIMARY_FAILURE_BOUND|trigger_of|reference_readings|arm_row|cover|failed|shown_|CALIBRATION_BAND|G1_FLOOR|calibrated|LEVEL:' \
  "$S/few_cluster_floor.py"
sed -n '90,111p;535,579p' "$S/few_cluster_floor.py"

# The scripts below were created with cat heredocs in /dev/shm.
# sed -i was used to adjust the probe variants.
python /dev/shm/x.py
python /dev/shm/x.py | head -18
python /dev/shm/y.py
python /dev/shm/h.py
python /dev/shm/j.py
sed '/^exec/d' /dev/shm/j.py | python
python - <<'PY'
# Exact-binomial calculation below
PY
history | grep -E 'grep|sed|nl|cat|cd|python|git|diff|pwd|export'
```

### Probe A — Multilevel fitted tilt

Short form of `x.py`. The exploratory version printed the design and established that the three-level treatment uses two indicator columns.

```python
from tr import *
from cleverly.longitudinal import IPSI
from cleverly.interventions import Incremental
from sklearn.dummy import DummyClassifier

class Q(Bump):
    def predict_proba(self, x):
        p = self.m.predict_proba(x)[:, 1]
        x = np.asarray(x)
        if x.shape[1] == 4:
            p += self.d * ((x[:, 1] == 0) & (x[:, 3] == 1))
        return np.c_[1-p, p]

g = np.random.default_rng(2)
df = pd.DataFrame(dict(
    W=g.normal(size=2000),
    A1=np.repeat([0, 1], 1000),
    A2=np.repeat([0, 1, 0, 1, 2], [750, 250, 50, 150, 800]),
    Y=g.binomial(1, .3, 2000)))

for t in (2., 1.375):
    for d in (0., .1):
        p = DynamicRegimen("x", (
            Incremental(1.),
            Incremental({0: 1., 1: 4., 2: t})))
        r = IPSI(
            {"x": p}, outcome_learner=Q(d),
            pseudo_learner=LinearRegression(),
            treatment_learner=DummyClassifier(),
            n_folds=1, random_state=0, simultaneous=False
        ).fit(df, outcome="Y", treatment=["A1", "A2"],
              baseline=["W"], time_varying=[[], []])
        e = next(iter(r.estimates.values()))
        print(z.read(r), e.psi, e.plugin_std_error, e.ci)
```

### Probe B — Bound, trim and ordinary hazard paths

Short form of `y.py`, consolidating its successive variants.

```python
from tr import *

for kw, late in [
    (dict(g_bounds=.1, pseudo_learner=Sat()), .8),
    (dict(ratio_trim=.95, pseudo_learner=Sat()), .8),
    (dict(survival_model="hazard", targeting="one_step"), .8),
    (dict(ratio_trim=.95, pseudo_learner=Sat()), .4)
]:
    d = law(0, 2000, .98)
    def q(h):
        p = np.where(np.asarray(h["A1"]) == 0,
                     late*np.asarray(h["W"]), .5)
        return np.c_[1-p, p]
    plan = DynamicRegimen("x", (
        reg.plan[0], Stochastic(q, "b", density_kind="known")))
    for D in (0., .1):
        r = LTMLE(
            {"x": plan}, horizons=[2],
            outcome_learner=Bump(D), treatment_learner=SatC(),
            n_folds=1, random_state=0, simultaneous=False, **kw
        ).fit(d, outcome=["Y1", "Y2"],
              treatment=["A1", "A2"], baseline=["W"])
        f = next(iter(r.fits.values()))
        e = next(iter(r.estimates.values()))
        print(kw, z.read(r, d[["W"]].values), f.psi_scaled)
        if f.ratio_trim is not None:
            raw = f.ratio_trim.entries[:, 0]
            print(e.inference, (late*(d.W == 1)*(d.A1 == 0)
                                *(d.Y1 == 0)*raw).mean())
```

An initial hazard call with `pseudo_learner` was refused as expected. A diagnostic read of `.ci` on the trimmed fit also raised the expected refusal. Both were corrected in the subsequent calls.

### Probe C — Hazard held cells and policy followers

Short form of `h.py` and `j.py`. The first variant checks an event-free missing-follower cell. The second produces finding 1a.

```python
from tr import *

for variant in ("empty", "full"):
    d = law(0, 2000, .98 if variant == "empty" else .998)
    plan = reg
    if variant == "empty":
        i = d.index[(d.W == 0) & (d.A1 == 0) & (d.Y1 == 0)][:12]
        d.loc[i, ["A2", "Y2"]] = [1, 0]
    else:
        i = d.index[(d.W == 1) & (d.A1 == 0)]
        d.loc[i, ["Y1", "Y2", "A2"]] = [1, 1, np.nan]
        def a(h):
            p = 1-.5*np.asarray(h["W"])
            return np.c_[1-p, p]
        plan = DynamicRegimen("x", (
            Stochastic(a, "a", density_kind="known"), reg.plan[1]))

    for D in (0., .1):
        r = LTMLE(
            {"x": plan}, horizons=[2],
            outcome_learner=Bump(D), treatment_learner=SatC(),
            survival_model="hazard", targeting="one_step",
            n_folds=1, random_state=0, simultaneous=False
        ).fit(d, outcome=["Y1", "Y2"],
              treatment=["A1", "A2"], baseline=["W"])
        e = next(iter(r.estimates.values()))
        print(z.read(r, d[["W"]].values),
              e.psi, e.inference, e.plugin_std_error)

m = LogisticRegression(C=np.inf, max_iter=1000)
m.fit(d[["W", "A1"]].values, d.Y1)
print(m.predict_proba([[1, 0]]))
print(d.groupby(["W", "A1"]).Y1.agg(["size", "sum"]))
```

The first variant additionally returned \(U=.186937\) and an unchanged estimate of .173880 under the perturbation. This illustrates why a held hazard and an unsupported treatment history require separate interpretation.

### Probe D — Exact coverage gate

```python
from scipy.stats import beta

for n in (2000, 1995, 1990, 1980):
    for h in range(1900, 1960):
        if beta.ppf(.995, h+1, n-h) > .98:
            print(n, h, beta.ppf(.995, h+1, n-h))
            break

for n in (2000, 1995):
    print(n, beta.ppf(.005, 1938, n-1937),
          beta.ppf(.995, 1939, n-1938))
```

**Recommendation:** resolve the multilevel tilt calculation before implementation. Keep the revised coefficient formula and the written before-bound and hazard-input designs. Correct the prototypes and registered-study accounting before treating their numerical results as verification.