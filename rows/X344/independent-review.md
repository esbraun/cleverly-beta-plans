# X344 independent review

# Verdict — Request changes before the study runs

**2 blockers · 1 major · 2 minors**

The study needs a check that its fitted models actually support the proposed caps. I also reproduced two cases where an over-cap model receives a licensed reading. Neither requires extreme scaling.

## Findings

### 1. Major — The study can pass with the wrong fitted width

`tests/studies/calibration_columns.py:895–920`, `tests/studies/calibration_columns_properties.py:184–205`, `tests/unit/test_calibration_columns_design.py:41–70`

**Input.** Suppose S5 fits main terms instead of interactions at its declared 8,000 rows. This is a plausible library-selection or configuration regression. I planted 3,000 records with ten main-terms models per curve, 16 columns instead of 32, and 150 rejections per curve.

**Result.** Both curves passed.

| Reading | Required width | Recorded width | Wilson upper | Verdict |
|---|---:|---:|---:|---|
| S5 survival | 32 | 16 | 0.058391 | pass |
| S5 censoring | 32 | 16 | 0.058391 | pass |

The property summary also returned `passed=True`. With the other readings green, `final_outcome` awards the new caps.

The study publishes the width but never makes the validity of the evidence depend on it. The design test checks one smoke fit per cell at **800 rows**, including S5. It cannot detect a regression confined to the declared sample size or particular folds of the actual run.

This matters especially for S5. The planted fit measures \(16^2/8000=0.032\), one quarter of the intended \(32^2/8000=0.128\). It provides no second-size check at the proposed boundary. The same weakness applies to the power cells and controls.

I classify this as major because the declaration currently specifies the correct learners. I found no evidence that the declared fits already have the wrong widths.

**Confidence:** High.

**Smallest fix.** Validate the recorded minimum and maximum widths, expected model counts and member types on every successful key of each single-member support cell and control. Reject invalid evidence before computing the published outcome. Add a planted wrong-width test with otherwise passing rejection rates. Keep default-library readings separate because their selected widths legitimately vary.

### 2. Blocker — A declared Cox learner can lose a column and receive a verdict

`src/cleverly/_design_width.py:674–680`

**Input.** The registered C law at 2,000 rows and three covariates. Use a custom Cox learner with design

\[
W_1,\ W_2,\ W_3,\ A W_1.
\]

This is a plausible model allowing treatment-effect modification while constraining the treatment effect at the reference covariate value. The learner truthfully declares `cleverly_design_columns(p) = p`. There are four input and four output columns. It has no standalone treatment coefficient.

**Result from a public fit.**

```text
record.hazard_columns       3.0
rank of fitted design       4
survival resolution licensed True
```

The calculation takes `max(total - 1, within_arm)`. Here both operands are 3. Neither establishes whether the fourth coefficient belongs to a standalone treatment term.

At the current boundary, the implementation accepts \(9/2000\) when the model actually requires \(16/2000\).

The plan's proposed formula has the same defect. The existing constant-width declaration test at `tests/unit/test_model_columns.py:247–250` exercises a case where the second operand happens to recover the missing column. It does not establish the general claim.

**Confidence:** High.

**Smallest fix.** Only subtract a treatment column when the learner declares that it retains a standalone treatment term. Otherwise charge the full declared width, or require an explicit declaration of the width beside treatment. Add the four-column witness above.

### 3. Blocker — Interaction-only dose designs can be substantially undercounted

`src/cleverly/_design_width.py:481–487`, `:797`, `:1117–1132`

**Input.** Seven equally spaced dose atoms from 0 to 3, two independent binary covariates, the natural course and the capped +1 shift, density route with seven bins, a main-terms logistic mechanism, and an outcome pipeline using

```python
PolynomialFeatures(
    degree=(2, 2), interaction_only=True, include_bias=False
)
```

This is a supported sklearn specification for pairwise interactions without standalone main effects. I used the change's own dose fixture with larger ordinary sample sizes.

**Result.** The actual logistic design had 45 columns. Its rank with an intercept, less the seven-dimensional atom space, was **15**. The recorded count was **7**.

| Rows | Recorded | Actual | Largest permitted integer | Licensed |
|---:|---:|---:|---:|---|
| 3,000 | 7 | 15 | 11 | Yes |
| 4,000 | 7 | 15 | 12 | Yes |
| 5,000 | 7 | 15 | 14 | Yes |
| 5,500 | 7 | 15 | 14 | Yes |

At 3,000 rows the actual ratio is \(225/3000=0.075\), well above O5's 0.0405.

The two errors compound. The code replaces the dose and atom indicators with six independent indicators before expanding the features. That substitution preserves the usual degree-through-two span, but it need not preserve the **exact-degree-two** span. It then subtracts six treatment columns even though the transformed design has no standalone indicators.

In the real design there are seven independent dose-specific slopes for each covariate and one covariate product, giving \(7+7+1=15\).

At 2,000 rows another existing width safeguard refused this fit. Increasing the sample size exposes the incorrect license, so a test confined to the original fixture size would miss it.

**Confidence:** High.

**Smallest fix.** Treat atomic-dose designs with polynomial minimum degree above one as unread until their actual dose-plus-indicator span is accounted for. More generally, subtract only the treatment subspace actually present after transformation. Add a rank comparison and a public bound assertion at 3,000 rows.

### 4. Minor — Multiple binary decisions count redundant treatment squares

`src/cleverly/_design_width.py:706–716`

**Input.** The two-decision panel in `tests/unit/test_model_columns.py:327–351`, changing its outcome learner from interaction-only quadratics to ordinary quadratics.

**Result.**

```text
recorded hazard_columns       18.0
widest fitted rank minus 2    16
```

With two binary decisions, \(A_1^2=A_1\) and \(A_2^2=A_2\). The cross-decision product \(A_1A_2\) is a genuine additional column.

`indicators` becomes false whenever there is more than one treatment block. That preserves the cross-decision product but also counts both redundant squares.

The current global panel row requires one decision, so I found no erroneous license from this particular overcount.

**Confidence:** High.

**Smallest fix.** Preserve indicator-block information through expansion, suppressing repeated powers within each block while retaining products across blocks. In the meantime, qualify the count's documentation for multiple decisions.

### 5. Minor — The promised full-fit equivalence check is shorter than declared

`tests/unit/test_calibration_columns_design.py:106–121`

**Input.** The longitudinal nuisance-only route on T1.

**Result.** Plan section 5 requires 20 keys per estimator. The test specifies 20 for D2 and **6** for T1. Its two routes also share the same revision, so this test cannot establish the separate section 4 requirement that the numerical results remain unchanged across revisions.

My independent cross-revision spot checks passed.

**Confidence:** High.

**Smallest fix.** Raise the T1 count to 20 and preserve a small set of independently established numerical reference values for the cross-revision requirement.

## Checks that passed

| Check | Result |
|---|---|
| Study cell table, sizes, libraries and intended roles | No finding. The declaration contains the planned 26 cells and 46,000 property fits. |
| Wilson gate directions | No finding. A size count of 190/3,000 gave upper 0.072620, power 780/1,000 gave lower 0.753281, and control 95/1,000 gave lower 0.078345. All passed as intended. |
| Step-up pilots | No finding. The recorded final switches are 0.8, 1.2, 1.3 and 1.5. Recomputing the target times for every recorded step reproduced the declared values. |
| Sample seeds | No finding. All 50,600 seeds checked were distinct across property fits, recorded pilot fits and primary fits. The 46,000 property fit seeds were also distinct. |
| Failure accounting | No finding in the planted cases. Nine lost S1 fits beside 190 survival rejections withdrew that curve's new cap. A failed K1 survival control stopped both point curves. Losing 200 R7 fits withdrew the survival cap through the correct-model reading. |
| Withheld readings | No finding in the declared decision logic. Withheld size readings count against size, and withheld power and control readings count against their respective gates. |
| Ordinary atomic dose models | No finding. The four-atom pairwise outcome fixture recorded 9, matching rank beyond the atom space. The 13-atom main-terms fixture recorded 2. |
| Added bounded functions | No finding. One independent draw gave ranks 16 for S4 and 45 for K1. |
| Continuous-time longitudinal widths | No finding in the sampled T1 fit. It returned 20 survival, 10 censoring and 10 visit models, each with 15 coefficients including treatment. |
| Numerical stability across revisions | No finding in the comparisons below. |

### Cross-revision numerical comparisons

The following values agreed in both worktrees, including the displayed final digits.

| Reading | Statistic | p-value |
|---|---:|---:|
| Point survival | 1.990765027754947 | 0.5743256685091735 |
| Point censoring | 2.846929169964105 | 0.4158326918034181 |
| Panel survival | 11.287756043688015 | 0.18592150558319018 |
| Panel censoring | 1.3526844064974692 | 0.8523755665399586 |
| Continuous longitudinal survival | 4.97383251633585 | 0.17372331463066448 |
| Continuous longitudinal visit | 5.512467493595718 | 0.5976804833636498 |

The continuous longitudinal censoring reading was withheld on both revisions.

The four-atom dose bound also agreed.

```text
lower       0.4651277687780365
upper       0.786807650167452
CI lower    0.44237825912163997
CI upper    0.8066977479605617
```

Its recorded count changed from `None` to `9.0`, as intended. The point and panel hazard counts changed from absent to `3.0` and `7.0`. These comparisons establish that the corresponding new count assertions distinguish the two revisions.

## Limits of the review

- I did not run a test suite, the study, a pilot, or an end-to-end shard publication.
- I checked the primary truth's reuse, target and recorded value (`-0.125039430051202`). I did not independently integrate the law to establish that value.
- I did not establish the new tests' complete mutation sensitivity. I examined their assertions and used individual cross-revision probes. In particular, the new study modules themselves are absent on the base revision.
- I spot-checked the allowed independent-review material and evidence. I did not inspect any excluded review file.
- I did not verify every supported learner, transformation, serialization format or historical configuration. The counterexamples above are enough to disprove the universal counting claim.
- The panel overcount and the two undercounts use ordinary model specifications. None of the reported findings relies on contrived numerical scaling.

## Commits reviewed

| Material | Commit |
|---|---|
| Library comparison base | `9055fcedecf5b5bf9eb8588beda878ee802b287d` |
| Library change | `fcc4c4cb59af5b25530b49c6de9d11dea9db1fd2` |
| Plan revision 5 | `71ed6e2fffbf22288615ba45cc15ff765a6cc63a` |

## Reproduction record

### Tools and commands

I used one persistent Bash session through the shell execution and standard-input tools. **No app, connector, browser, `gh`, or additional agent was used.** All working files and downloaded dependencies were under `/dev/shm`. Nothing was pushed or posted.

The following is the command inventory in compact form. Repetitions, background execution, output redirections and equivalent line-range inspections are combined.

```bash
cd /dev/shm
export HOME=/dev/shm TMPDIR=/dev/shm
export PYTHONDONTWRITEBYTECODE=1 HISTFILE=/dev/null
export GIT_TERMINAL_PROMPT=0
bash --norc
stty -echo

B=9055fcedecf5b5bf9eb8588beda878ee802b287d
H=fcc4c4cb59af5b25530b49c6de9d11dea9db1fd2

git clone -q --filter=blob:none --no-checkout \
  https://github.com/esbraun/cleverly-tmle.git tmle
cd tmle
git fetch -q origin claude/project-thread-57b0wa main
git sparse-checkout init --no-cone
printf '/*\n!/tests/canonical/*/\n' > .git/info/sparse-checkout
git checkout -q "$H"
git worktree add -q ../base "$B"
pwd

cd /dev/shm
P=rows/X344
git clone -q --filter=blob:none --no-checkout \
  https://github.com/esbraun/cleverly-beta-plans.git plans
cd plans
git checkout -q 71ed6e2fffbf22288615ba45cc15ff765a6cc63a -- \
  "$P"/{plan.md,scope.md,evidence,independent-plan-review{,-check,-repeat,-repeat-check}.md}

D=/dev/shm/plans/$P
cd /dev/shm/tmle
export GIT_PAGER=cat OPENBLAS_NUM_THREADS=1
df -h /dev/shm
git rev-parse HEAD
git -C ../base rev-parse HEAD
git diff --stat "$B...$H"
git diff "$B...$H" -- src/cleverly/_design_width.py
git diff -U1 "$B...$H" -- src ':!src/cleverly/_design_width.py'
git diff -U1 "$B...$H" -- tests/studies/longitudinal_calibration.py
git diff -U0 "$B...$H" -- tests/unit/test_*registry.py
git diff "$B...$H" -- tests/tiers.py \
  tests/canonical/calibration_columns/regenerate.py

wc -l "$D"/{plan.md,scope.md}
grep -n '^#' "$D/plan.md"
sed -n '1,36p;35,96p;96,143p;144,256p;267,276p' "$D/plan.md"
cat "$D/scope.md"
grep -niE 'seed|gate|power|failure|indicator|dose|second|treatment|rank|coverage|truth' \
  "$D"/independent-plan-review{,-check,-repeat,-repeat-check}.md
head -3 "$D/evidence/columns.csv"
grep -E ',(45|16),' "$D/evidence/columns.csv" |
  grep -E 'LD|CT|45' | head -25

C=tests/studies/calibration_columns
M=tests/unit/test_model_columns.py
W=src/cleverly/_design_width.py
grep -nE '^def|^class' "$C"*.py
nl -ba "$C.py"
nl -ba "${C}_properties.py"
cat "${C}_pilot.py" "${C}_pilot.json"
grep -nE 'def |Polynomial|indicators|total - treatment' "$W"
sed -n '410,474p;723,973p;1037,1144p;1220,1245p' "$W"
sed -n '2900,2950p;3150,3170p' \
  src/cleverly/validation/_interpretation.py
grep -n '^def ' "$M" tests/unit/test_calibration_columns_design.py
sed -n '1,265p;275,430p;430,522p;523,655p' "$M"
sed -n '40,186p;279,500p' tests/unit/test_calibration_columns_design.py
grep -nE 'def|COLUMNS' tests/unit/test_longitudinal_calibration_registry.py
sed -n '107,143p' tests/unit/test_longitudinal_calibration_registry.py
grep -nE 'def|calibration' tests/unit/test_crowded_fits_registry.py

python -c 'import numpy,scipy,pandas,sklearn'
export PYTHONPATH=src:.:/dev/shm/deps
python -c 'import tests.studies.calibration_columns'
python -m pip install -q --target ../deps narwhals --no-deps
python -m pip install -q --target ../deps cloudpickle --no-deps
python -m pip install -q --target ../deps pytest pyarrow
python -c 'import sklearn; print(sklearn.__version__)'
python -c 'import tests.unit.test_model_columns; import tests.studies.calibration_columns_properties'

# Scripts below were written using cat with heredocs, and
# sed extraction/substitution of the stated fixture definitions.
python ../dose.py
python ../cox.py
python ../gate.py
python ../multi.py
python ../more.py
python ../checks.py
for dir in ../base .; do
  (cd "$dir" && python ../compare.py)
  (cd "$dir" && python -Wignore ../ct.py)
done
jobs
wait
```

I also used `head`, `grep`, `cut`, `cat`, `nl`, `sed -i` and `echo` to inspect and adjust the temporary probes and their output. The Python dependencies were imported directly from the temporary directory. No pytest invocation was made.

### Probe scripts, short form

These use the change's fixture helpers solely to construct individual fits or synthetic records.

**Dose rank and licensing**

```python
import numpy as np
import tests.unit.test_model_columns as m

original = m._dose_frame
for n in (2000, 3000, 4000, 5000, 5500):
    m._dose_frame = lambda k: original(k, n)
    cases = [(7, (2, 2))]
    if n == 2000:
        cases += [(4, 2), (10, (2, 2)), (13, 1)]
    for k, degree in cases:
        with m._designs(m.LogisticRegression) as designs:
            f = m._dose_fit(k, degree, 1, density_bins=k)
        b = m.omitted_variable_bounds(
            f, "ey_policy[+1]", cf_y=.3, cf_d=.2, level=.95
        )
        ranks = [
            np.linalg.matrix_rank(np.c_[np.ones(len(x)), x]) - k
            for x in designs if x.shape[1] > 2
        ]
        print(n, k, degree, f.config.fitted_columns,
              ranks, b.limit_reading.licensed)
```

**Declared Cox learner**

```python
import numpy as np
from tests.unit import test_model_columns as m

class H(m.CosineCox):
    def cleverly_design_columns(self, p):
        return p

    def _wide(self, X):
        X = np.asarray(X)
        return np.c_[X[:, 1:], X[:, 0, None] * X[:, 1:2]]

s = m.pit_study
frame = s.draw("C", 0, s.SMOKE_STREAM, "columns")
e = s.estimator("C", 1)
e.hazard_library = (H(0),)
f = e.fit(frame, time="time", event="event",
          treatment=s.laws.TREATMENT,
          baseline=list(s.laws.COVARIATES))
x = frame[[s.laws.TREATMENT, *s.laws.COVARIATES]].to_numpy()
r = m.resolve("censored_pit", "survival",
              m.censored_pit_configuration(f, "survival"))
print(f.record.hazard_columns,
      np.linalg.matrix_rank(H(0)._wide(x)), r.licensed)
```

I also tried the version retaining all three treatment interactions, with declaration `2*(p-1)`. It recorded 5 against rank 6 and correctly remained outside the current cap.

**Wrong-width study records**

```python
import numpy as np
import pandas as pd
from tests.studies import calibration_columns as c
from tests.studies import calibration_columns_properties as p

a = pd.DataFrame({"group": "S5", "replicate": range(3000)})
for clock in c.CURVES:
    fields = dict(
        p=np.where(a.replicate < 150, .01, .5),
        columns_min=16, columns_max=16, models=10,
        main_models=10, interaction_models=0, treatment_models=0
    )
    for k, v in fields.items():
        a[clock + "_" + k] = v
print(c.gate_verdicts(a))
r = pd.DataFrame(dict(
    property=c.FAMILY, cell="S5__survival", role="positive",
    replicate=a.replicate, n=8000, requested_replicates=3000,
    failed_replicates=0, truth=.05, estimate=a.survival_p,
    std_error=1., covered=a.survival_p > .05,
    rejected=a.survival_p < .05
))
print(p.summarize_properties(
    pd.concat([r, a.add_prefix("record_")], axis=1)
))
table = pd.DataFrame(dict(cell=c.PROPERTY_CELLS[c.FAMILY],
                          passed=True))
print(c.final_outcome(table, primary_passed=True))
```

**Multiple-decision panel**

```python
from tests.unit import test_model_columns as m

frame, _ = m.make_longitudinal_survival(500, seed=1)
e = m.LTMLE(
    {"always": 1, "never": 0},
    outcome_learner=m._products(squares=True),
    treatment_learner=m._logistic(),
    censoring_learner=m._logistic(),
    pseudo_learner=m.LinearRegression(),
    survival_model="hazard", targeting="one_step",
    n_folds=2, random_state=0
)
with m._designs(m.LogisticRegression) as designs:
    f = m._quiet(lambda: e.fit(
        frame, outcome=["Y1", "Y2"], treatment=["A1", "A2"],
        baseline=["W1", "W2"], time_varying=[[], ["L2"]],
        censoring=["C1", "C2"]
    ))
print(f.config.hazard_columns, m._widest(designs) - 2)
```

**Seeds, truths, pilot times, individual widths and failure accounting**

```python
import json
import numpy as np
from collections import Counter
from tests.studies import calibration_columns as c
from tests.studies import calibration_columns_properties as p
from tests.studies import calibration_columns_pilot as h
from tests.unit.test_calibration_columns_design import _planted

keys = p.payloads()
z = [c.sample_seed(s, g, i) for g, i, n, s in keys]
print(c.fits(), len(set(z)))
print(Counter(c.fit_seed(s, g, i)
              for g, i, n, s in keys).most_common(3))
print(c.primary_truth(), c.PRIMARY_ESTIMAND,
      c.CELLS["D1"].target_time)

for law, steps in json.loads(c.PILOT_ARTIFACT.read_text()).items():
    for j, r in enumerate(steps):
        a = h.step_cell(law, j)
        assert a.raised == (r["switch"], r["target_time"])
        z.extend(c.sample_seed(c.PILOT_STREAM, a.name, i)
                 for i in range(400))
z.extend(c.replicate_seed(c.STUDY, "C", i) for i in range(1000))
print(len(z), len(set(z)))

for g in ("S4", "K1", "T1"):
    a = c.CELLS[g]
    f = c.draw(a, 123)
    if g != "T1":
        print(g, np.linalg.matrix_rank(
            f[list(c.laws.COVARIATES) + list(a.added)]
        ))
    else:
        readings, models = c.nuisances(a, f, 34)
        print([(k, len(v), v[0].center_.size)
               for k, v in models.items()])

for g, k in [("S1", 190), ("P1", 780), ("K1", 95)]:
    print(c.reading_verdict(c.CELLS[g], "survival", k,
                            c.CELLS[g].replicates))
for rates, lost in [
    ({"S1__survival": 190}, {"S1": 9}),
    ({"K1__survival": 90}, {}),
    ({}, {"R7": 200})
]:
    t = _planted(rates, lost)
    print(t.loc[~t.passed, "cell"].tolist(),
          c.final_outcome(t, primary_passed=True))
```

**Cross-revision point, panel and dose comparisons**

I copied only fixture definitions into the temporary comparison script so that each worktree imported its own library and studies.

```bash
sed -n '56,60p;101,133p;283,295p;523,560p' \
  tests/unit/test_model_columns.py >> ../compare.py
```

The script used the corresponding individual imports from the fixture module, followed by this body.

```python
for f in [
    _survival_fit(3, [CoxHazard("main")],
                  [CoxHazard("interaction")]),
    _panel_fit({})
]:
    print([(k, v.statistic, v.p_value)
           for k, v in censored_pit(f).items()])
    record = f.config if hasattr(f, "config") else f.record
    print(getattr(record, "hazard_columns", "absent"))

f = _dose_fit(4, 2, 2, density_bins=4)
b = omitted_variable_bounds(
    f, "ey_policy[+1]", cf_y=.3, cf_d=.2, level=.95
)
print(b.lower, b.upper, b._ci_lower, b._ci_upper,
      f.config.fitted_columns)
```

**Cross-revision continuous longitudinal comparison**

```python
import numpy as np
from tests.studies import longitudinal_calibration as l
from cleverly.survival import diagnostics as d, CoxHazard

old = CoxHazard._fit_standardized
seen = []

def wrapped(self, *a, **kw):
    if not seen:
        for x in (*a, *kw.values()):
            if isinstance(x, np.ndarray) and x.ndim == 2:
                print(x.shape, np.linalg.matrix_rank(x))
        seen.append(True)
    return old(self, *a, **kw)

CoxHazard._fit_standardized = wrapped
f = l.ct_fit(l.CELLS["CF1"], l.draw("CT", 400, 7).frame, 3)
print([(k, r.statistic, r.p_value)
       for k, r in d.censored_pit(f).items()])
```

**Recommendation.** Add the fitted-width validation before committing the study run. Correct the declared-learner and exact-degree dose counts before treating the seven capped rows as reliable.