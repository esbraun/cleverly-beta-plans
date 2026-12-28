# X344 independent plan review, repeat

## Blocker

No finding.

## Major

**1. The dose count is still wrong on the classifier-ratio route.** High confidence.

`plan.md:65,150–152,171`. The exclusion at line 65 correctly describes the registry, but the unconditional counting rule at line 150 describes only the density route. The shipped bound itself is available on both routes.

I fitted 2,000 observations, two independent binary covariates, a main-terms outcome model, a pairwise logistic mechanism and a +1 shift capped at 3. I intercepted the actual logistic regression designs.

| Atoms | Route | Mechanism design | Rank including intercept | Bound returned | Licensed |
|---:|---|---:|---:|---|---|
| 4 | Density | 2,000 × 3 | 4 | Yes | Yes |
| 4 | Default | 4,000 × 28 | 13 | Yes | No |
| 13 | Density | 2,000 × 3 | 4 | Yes | Yes |
| 13 | Default | 4,000 × 153 | 40 | Yes | No |

`estimators/_nuisance.py:3258–3310` dispatches the two routes differently. `interventions/policy.py:4776–4797` and `learners/density_ratio.py:218–232` construct the stacked binary classification design. `sensitivity/omitted_variable.py:577–593` accepts the atomic policy on either route. `validation/_interpretation.py:3070` independently excludes the classifier route from O5.

The proposed count of 3 therefore misrecords a fitted model. The existing route restriction prevents this error from granting a study label today.

**Smallest fix:** Restore the previous infinite count for a classifier ratio, using the resolved route. Restrict the new atomic classifier rule to density. Add the default-route version of the 13-atom witness to test 3 and assert infinity directly. Its unlicensed label alone cannot detect the error.

## Minor

**2. Test 3 needs explicit density settings to reproduce its mutation.** High confidence.

`plan.md:171`, `evidence-review/count.py:19`. The stated 25-column mutation uses `density_bins=13`. The witness omits that setting. The default route instead fits the stacked classifier above and already lacks the label before any mutation.

With the density route, the proposed mechanism count is 3, the main-terms outcome count is 2, and the cap is 9. The intended mutation changes \(3^2/2000=.0045\) to \(25^2/2000=.3125\), exceeding .0405. It will be caught with the intended fixture.

**Smallest fix:** Specify `density_bins=13` and the O5 settings for the label witness. Assert the recorded maximum equals 3 as well as checking the label.

**3. Test 12 leaves mixed control results underspecified.** Medium confidence.

`plan.md:131–139,180,199,204,227,244`. The table is per test, the ordinary gates are per curve, and there are four control readings across two tests. It never explicitly defines the aggregation of the two control readings into the table’s first column.

For example, give K1 survival 150/1,000 rejections and censoring 80/1,000, with every ordinary gate passing. Only survival clears a Wilson lower limit of .075. Applying the table independently would give survival .128 and censoring .0045. Applying the requirement that both controls over-reject gives both .0045 and stops the row.

**Smallest fix:** Define control success as both relevant readings passing, and plant each asymmetric failure in test 12. Also plant a failed control together with a failed ordinary gate and assert that the stop survives. Explicitly name the Wilson lower-limit criterion for K1 and K2.

## Remaining checks

- **Density and continuous doses — no finding.** The density mechanism fits one classifier on covariates when all doses are atoms. The pairwise outcome probes gave ranks including intercept of 13 and 40. Subtracting the atom blocks gives 9 and 27. The continuous-part refusal follows from `omitted_variable.py:628–643`.
- **Fallback caps — no finding.** The revised table removes the old return-to-main outcome. The committed survival and censoring power cells passed at .934/.943 and .879/.881 respectively. The longitudinal CF5d and CF5c cells passed at .948 and .967. The fallback caps are .0045, .01225 and .006125. They exclude 45 columns at the relevant sample sizes. I found no explicit outcome that retains the known defect or authorizes an unsupported wider cap.
- The probes exercised the shipped library. No proposed implementation or test suite was run.

## Commits read

- Library `0c2e4d0b10d18cfe5c62e57d4531848690a5d936`
- Plan `1c273c7ae8296ca62dedfaaf8b6bb4644bf5388b`
- Previous plan `c3090c63` for the requested diff.

## Probe scripts

First probe, abbreviated only for formatting.

```python
import numpy as np, pandas as pd, sklearn
print(sklearn.__version__)
from sklearn.linear_model import LogisticRegression as L
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import PolynomialFeatures as P
from cleverly.estimators import TMLE
from cleverly.interventions import Shift
from cleverly.sensitivity.omitted_variable import omitted_variable_bounds as bound

old = L.fit
def spy(self, X, y, *a, **kw):
    print(X.shape, np.linalg.matrix_rank(
        np.c_[X, np.ones(len(X))]), len(set(y)))
    return old(self, X, y, *a, **kw)
L.fit = spy

g = np.random.default_rng(7)
def lr():
    return L(max_iter=2000)

for k in (4, 13):
    f = pd.DataFrame(g.integers(2, size=(2000, 3)),
                     columns=list("XYZ")).astype(float)
    atoms = np.linspace(0, 3, k)
    f["A"] = g.choice(atoms, 2000)
    for route in ("density", None):
        print(k, route)
        e = TMLE(
            outcome_learner=lr(),
            treatment_learner=make_pipeline(
                P(2, interaction_only=True, include_bias=False), lr()),
            cross_fit=False, simultaneous=False, g_bounds=(.01, .99),
            random_state=0, ratio=route,
            policies=[Shift(1., cap=3., name="+1")])
        r = e.fit(f, outcome="Y", treatment="A",
                  covariates=["X", "Z"],
                  dose_atoms=tuple(atoms)).single()
        b = bound(r, "ey_policy[+1]", cf_y=.3, cf_d=.2, level=.95)
        print(b.ci_lower, b.limit_reading.licensed)
```

Second probe used the same script with these substitutions.

```python
for route in ("density",):
    # In TMLE, replace ratio=route with density_bins=k
    # and replace outcome_learner=lr() with
    outcome_learner = make_pipeline(
        P(2, interaction_only=True, include_bias=False), lr())
```

## Commands and tools

One persistent Bash shell through `exec_command` and `write_stdin`, orchestrated by `functions.exec`. No app, connector, browser, `gh`, agent, test suite or study. The command list below uses `$p` for the plan directory and groups repeated display commands in short form. Repository URLs are abbreviated to omit account details.

```bash
HISTFILE=/dev/null bash --norc -i
cd /dev/shm
export HOME=/dev/shm TMPDIR=/dev/shm PYTHONDONTWRITEBYTECODE=1 GIT_TERMINAL_PROMPT=0
git clone -q --filter=blob:none --no-checkout <library-url> tmle
cd tmle
git fetch -q origin main
git sparse-checkout init --no-cone
printf '/*\n!/tests/canonical/*/\n' > .git/info/sparse-checkout
git checkout -q 0c2e4d0b10d18cfe5c62e57d4531848690a5d936
cd /dev/shm
git clone -q --filter=blob:none --no-checkout <plan-url> plans
cd plans
git checkout -q 1c273c7ae8296ca62dedfaaf8b6bb4644bf5388b -- rows/X344/{plan.md,scope.md,evidence,independent-plan-review.md,independent-plan-review-check.md,evidence-review}
pwd
git diff -U0 c3090c63 1c273c7a -- rows/X344/plan.md | grep '^@@'
export GIT_PAGER=cat
ls
cd /dev/shm/plans/rows/X344
grep -nEi '^#|classifier|control|stop|red cell|committed' plan.md
p=$PWD
cd /dev/shm/tmle
ls
find . -iname '*dose*.py' | head -60
nl -ba $p/plan.md | sed -n '45,52p;66,68p;128,139p;149,155p;171p;193,209p;219,223p;241,246p'
cd src/cleverly
grep -rlE 'ovb_limit|class .*Density' --include='*.py'
grep -nEi 'atom|dose|shift|ratio_route|density' sensitivity/omitted_variable.py
grep -nE 'atom|classifier' learners/density.py | tail -50
grep -nE 'ovb_limit|_SG_DESIGNS|shift' validation/_interpretation.py | tail -45
sed -n '176p;210,218p;224,226p' $p/plan.md
sed -n '3064,3076p;3090,3128p' validation/_interpretation.py
grep -nEi 'dose|model_columns|atom|width' $p/evidence-review/fix.patch | head -65
grep -rn 'atom_probabilities=' --include='*.py'
sed -n '53,64p;156,162p;228,237p' $p/plan.md
grep -nE 'mechanism|treatment|continuous' _design_width.py | tail -45
grep -rnE 'MixedDensity\(|Atom.*Density\(|fit_.*atom|atom_.*fit' --include='*.py' | head -50
sed -n '2928,2942p' validation/_interpretation.py
grep -nE 'K1|K2|ceiling|\.0[6789]' $p/plan.md | tail -16
sed -n '2880,2978p' estimators/_nuisance.py
sed -n '486,567p' _design_width.py
grep -nE 'ratio_route|density_bins|atom' estimators/_nuisance.py | tail -55
sed -n '185,192p;225,228p' $p/plan.md
sed -n '3236,3314p' estimators/_nuisance.py
grep -nE 'ratio_route|ratio ==|ratio=' estimators/tmle.py | tail -30
grep -nE 'committed|control|mechanism' $p/independent-plan-review-check.md | cut -c1-280 | tail -22
grep -nE 'CTn|CT.*main|CT.*interact|cox' ../../tests/studies/longitudinal_calibration.py | head -35
grep -nE 'evaluate_by_classifier|ratio_design|classifier_ratio|covariates' interventions/policy.py | tail -32
sed -n '552,602p' sensitivity/omitted_variable.py
sed -n '53,61p' $p/independent-plan-review-check.md
grep -nE 'ratio|atom|classifier' $p/evidence-review/routes.py
grep -nE 'control|over.reject|\.075' ../../tests/studies/{survival_calibration_continuous,longitudinal_calibration}.py | head -30
grep -n 'ratio_route' validation/_interpretation.py | head -22
sed -n '4767,4797p' interventions/policy.py
grep -nE 'design|stack' learners/density_ratio.py | head -26
grep -nE '91|92|Wilson|gate|threshold' $p/plan.md | cut -c1-280
sed -n '30,59p' $p/evidence-review/routes.py
python -c 'import sklearn,pandas,numpy'
cd ../..
git ls-tree -r --name-only HEAD tests/canonical | grep 'calibration.*/gates.csv'
head -18 $p/evidence-review/routes.py
grep -nE 'requires-python|scikit|numpy|pandas' pyproject.toml
python -V
grep -nE 'MUTATION_FLOOR|CONTROL_CEILING' tests/studies/{longitudinal_calibration,survival_calibration_continuous}.py | head
export PYTHONPATH=src:. OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
cat >/dev/shm/probe.py <<'PY'
# First probe printed above
PY
python /dev/shm/probe.py
for i in longitudinal_calibration survival_calibration_continuous; do
  git show HEAD:tests/canonical/$i/gates.csv 2>/dev/null | head -3
done
sed -n '32,42p' pyproject.toml
export PYTHONPATH=src:.:/dev/shm/deps
python -m pip install -q --no-cache-dir --disable-pip-version-check -t /dev/shm/deps narwhals
python /dev/shm/probe.py
git show HEAD:tests/canonical/longitudinal_calibration/gates.csv | grep '^CF.*global'
git show HEAD:tests/canonical/survival_calibration_continuous/gates.csv | grep '^F.*power'
sed -n '144,148p;264,282p' $p/plan.md
git -C "$p" diff -U0 c3090c63 1c273c7a -- plan.md | awk '/^@@/{a=$3~/^\+(131|150|171|180|244)/}a'
python -m pip install -q --no-cache-dir --disable-pip-version-check -t /dev/shm/deps cloudpickle
python /dev/shm/probe.py
git show HEAD:tests/canonical/survival_calibration_continuous/gates.csv | grep ',power,'
grep -nE 'default_density_bins|return .*ceil' src/cleverly/learners/density.py | head
sed -n '20p;31p;32p' $p/plan.md
grep -n 'MUTATION_FLOOR' tests/studies/survival_calibration_continuous.py
sed -n '24,40p' $p/independent-plan-review-check.md
grep -nE 'bins|13' $p/evidence-review/count.py
sed -n '42,45p;169,171p' $p/plan.md
grep -nE 'default|CoxHazard' tests/studies/longitudinal_calibration.py | head -15
history | cut -c1-60 | tail -45
sed -e "s/(4,13)/(4,13)/" \
    -e "s/('density',None)/('density',)/" \
    -e 's/ratio=route/density_bins=k/' \
    -e 's/outcome_learner=lr()/outcome_learner=make_pipeline(P(2,interaction_only=True,include_bias=False),lr())/' \
    /dev/shm/probe.py | python -
exit
```