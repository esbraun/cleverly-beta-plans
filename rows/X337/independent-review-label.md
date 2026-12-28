# X337 independent review, the few-events label per estimate

**Verdict: Changes requested.** I found a reproducible error in the support labels of replayed contrasts, a gap in the explanation of few events, and a regression-test gap. I found no estimate resting on a flagged solve that incorrectly became `supported` in the finished change.

**Counts: 0 blockers, 2 major, 1 minor.**

## Findings

### 1. Major — A replay gives a clean component the warning of its contrast

`src/cleverly/longitudinal/estimator.py:15178–15185` — `_refit_bound`

**Input.** I used the `G31.isotonic` example, retaining five second-visit events among people treated at both visits. This is a deliberately constructed rare-event example with otherwise ordinary data. I replayed the fit at its original propensity bounds.

Only `always` at visit 2 had a flagged floor. The `never` solves had effective event counts of 339, 271.70 and 42.

**Observed output** for `risk_regimen[never @ t=1]`:

| Where read | Support | Estimate | 95% CI |
|---|---|---:|---|
| Original fit | supported | 0.6205242991 | [0.5889068262, 0.6511505236] |
| Replay, standalone | supported | 0.6205242991 | [0.5889068262, 0.6511505236] |
| Replay, component of `always vs never` | experimental | 0.6205242991 | [0.5889068262, 0.6511505236] |

The last record acquired the few-events reason. Nothing about its own solves justified that warning.

I also reproduced this with competing causes, five folds and no projection. I augmented the `G13.cross_fitted` example with a second copy of its untreated baseline rows, giving 669 rows, and used seed 4. The only flagged cell was `continue_if_l2`, death, visit 2, with two events. The replay's `never` death risk was `supported` standalone and `experimental` inside that contrast.

The changed code computes the right floor reason for the contrast, but that reason reaches both of its components. The new replay test compares only the top-level dictionary.

**Confidence: high.**

**Smallest fix.** Stamp replayed components using the contributors of each component's own name. Alternatively, rebuild each contrast's component tuple from the independently stamped replayed levels. Assert that each component's few-events condition agrees with its standalone record, including when exactly one arm is sparse.

### 2. Major — The tests do not protect the projection wiring or several other routes

`tests/unit/test_measured_targets.py:1191–1239`; `src/cleverly/longitudinal/estimator.py:8685,15178`; `src/cleverly/_support.py:4465`

**Input.** For a second `G31.isotonic` example I retained five visit-2 events in the *never-treated* arm. I simulated removing the projection expansion by temporarily replacing `_with_projected` with the identity in the Python process.

| Output | Finished code | Without expansion |
|---|---|---|
| `never`, visit 1 | experimental, few events | **supported**, no few-events reason |
| `never`, visit 2 | experimental, few events | experimental, few events |

The change therefore matters on an actual fitted estimate. The new projection test calls the helper directly. Deleting the call at the fit site while retaining the helper leaves that test's assertion unchanged. The end-to-end fixture used by the other new tests has `isotonic=False`.

Other evidence gaps in the reviewed diff:

| Part | What the new tests miss |
|---|---|
| Replay | Nested components, demonstrated by finding 1 |
| Multiple draws | The test changes a contributor dictionary by hand. It does not exercise the collection of contributors from actual repeats. |
| Bands | No test of the `band` or `bootstrap_band` exception |
| Ratios and derived estimates | No end-to-end test using a sparse and a clean input |
| Working models and shared hazard solves | No assertion that every dependent estimate retains the condition |
| Saved results and variance refits | No round-trip or refit assertion for mixed labels |

The two-visit rare-outcome test at line 1239 also asserts the helper's return value without asserting the reported estimates' support. It cannot establish by itself that the final stamping step works.

**Confidence: high** for the missing coverage in this diff. I did not inspect unrelated tests or run a suite.

**Smallest fix.** Add the fitted isotonic example above, assert the visit-1 support and reason, and repeat the assertion after bound replay. Extend the existing mixed-label fixture to check nested components, a ratio, a derived estimate, a band and a save/load round trip. Add a shared-solve fixture and a real repeated fit. Check actual labels as well as substrings.

### 3. Minor — The few-events reason does not identify the offending solve or its count

`src/cleverly/longitudinal/estimator.py:6645–6647`; `src/cleverly/_support.py:5134–5187`

**Input.** The unchanged 400-row `G13.cross_fitted` example from the added tests.

The score report identifies two offending cells:

| Regimen | Cause | Visit | Effective events |
|---|---|---:|---:|
| always | death | 2 | 3 |
| continue_if_l2 | death | 2 | 2 |

Both estimates receive the same few-events sentence:

> A group has initial predictions within 0.0005 of an end of the outcome range, and fewer than 10 effective events or effective residuals.

Their respective reasons subsequently report **about 10** and **about 9** effective rows for a separate inverse-propensity-weight diagnostic. Neither gives the actual event count of 3 or 2.

The isotonic example makes the omission more consequential. The visit-1 `always` risk has 163 events at its own visit, yet its warning does not say that the five-event visit-2 solve is responsible.

The threshold sentence is true. The explanation is insufficient to identify why a particular estimate was held back. The implementation retains one fit-wide reason and a set of exemptions, discarding the association between each affected estimate and its offending rows.

**Confidence: high.**

**Smallest fix.** Retain the offending row identifiers and relevant effective counts per affected estimate. Format the explanation with regimen, cause where applicable, visit, and whether the event or residual criterion fired. For shared or projected solves, name the contributing visit even when it differs from the displayed estimate's visit.

## Checks with no finding

| Check | Result |
|---|---|
| A sparse fitted estimate incorrectly reading `supported` | **No finding** in the probes below. |
| Ordinary competing-risk levels and fitted contrasts | **No finding.** Four of 20 estimates retained the few-events warning, exactly the two affected levels and their reference contrasts. Ten clean estimates became supported. |
| Ratios and user-defined contrasts | **No finding.** The sparse input retained its warning, including when the derived estimate was given a clean estimate's name. |
| Restricted means and time lost | **No finding.** With restricted horizons 2 and 3, 12 of 50 estimates retained the condition. The shorter restrictions were unaffected. Top-level replay agreed. |
| Isotonic curves | **No finding** for the fitted levels. The five-event solve affected both visits of its curve and the dependent contrasts. |
| Per-horizon hazard targeting | **No finding.** Effective counts were 8, 24.05, 37.89, 47.25 and 55.04. Only the two visit-1 risks and their contrast received the warning. |
| Shared one-step hazard targeting | **No finding.** On 250 rows of `G31.competing`, all 24 estimates retained the warning from the shared four-event floor. |
| Working-model coefficients | **No finding.** All four `G62.msm` coefficients received the warning with effective counts of 3 and 2 in separate fits. |
| Simultaneous band | **No finding** for the tested band. It remained experimental and retained the condition. Its support row independently disallowed bands. |
| Saved result | **No finding.** Saving and loading the five-fold example preserved the four affected names and the inspected component labels. |
| Estimates, variances, intervals and floors | **No finding.** The parent and finished versions produced byte-identical numerical record files, including the band endpoints and the inspected replay. |

The numerical comparison covered 84 fitted estimates across four configurations, another 10 replayed estimates, and the reported score-row floors. Both output files had 144 lines and `cmp` reported no difference.

## Limits of the review

- I did not establish safety for every possible public configuration. In particular, I did not exercise bootstrap bands, replicate-weight variance, jackknife variance, or a change of bounds that creates or removes a sparse solve.
- I tried a two-repeat fit. Its configuration was independently experimental, so it was not a decisive witness for the repeated-fit support rule.
- The tested derived estimates and simultaneous band have independent restrictions on support. Their reasons establish propagation of the condition, but cannot independently demonstrate that the condition alone prevents a supported label.
- I did not verify every residual-count case or introduce artificial score rows into fitted results.
- I reviewed the added tests statically and used individual fits and a process-local mutation probe. I ran no test suite or study.
- The altered event counts, duplicated untreated rows and truncated samples were deliberately constructed probes. The first competing-risk example was used unchanged.

## Commits read

- Library comparison parent `8ae8ec3fd83c7fad2f410eaa7dec8a5dd782b11f`
- Reviewed change `f48f605a`
- Finished library `e2168c34b432d2439fa7d2cbd19838dadde99958`
- Plan repository `f86d06edc967313e4a785abb126b4ea643e98a4c`

The later-commit check found no subsequent changes to the two implementation files between the reviewed commit and the finished checkout.

I read the specified diff, `plan.md`, `scope.md`, and selected relevant lines of `independent-review-check.md`. I opened no other review.

## Reproduction and command record

I used one persistent Bash shell through the shell execution and standard-input tools. **No app, connector, browser, `gh`, or other external service tool was used.** Nothing was pushed or posted. All checkouts, temporary files, downloaded packages and saved results were under `/dev/shm`.

Below is the shortened command record. Repeated interactive inspections and probes are consolidated into equivalent scripts.

### Shell and setup

```bash
cd /dev/shm
HISTFILE=/dev/null bash --norc
export HOME=/dev/shm TMPDIR=/dev/shm
export PYTHONDONTWRITEBYTECODE=1 GIT_TERMINAL_PROMPT=0

git clone -q --filter=blob:none --no-checkout \
  https://github.com/esbraun/cleverly-tmle.git tmle
cd tmle
git fetch -q origin claude/project-thread-mf2t03
git sparse-checkout init --no-cone
printf '/*\n!/tests/canonical/*/\n' > .git/info/sparse-checkout
git checkout -q e2168c34b432d2439fa7d2cbd19838dadde99958
git worktree add -q ../old f48f605a^

cd /dev/shm
git clone -q --filter=blob:none --no-checkout \
  https://github.com/esbraun/cleverly-beta-plans.git plans
cd plans
git checkout -q f86d06edc967313e4a785abb126b4ea643e98a4c -- \
  rows/X337/{plan,scope,independent-review,independent-review-check}.md
wc -l rows/X337/*.md
cd /dev/shm/tmle

df -h /dev/shm
export GIT_PAGER=cat
python -V
cat ../plans/rows/X337/{scope,plan}.md
grep -inE 'few.event|f48f|estimate|floor_reason' \
  ../plans/rows/X337/independent-review-check.md | tail -16

git diff --stat f48f605a^ f48f605a
git diff f48f605a^ f48f605a
git log --oneline f48f605a..HEAD -- \
  src/cleverly/{_support,longitudinal/estimator}.py
git diff --stat f48f605a HEAD -- \
  src/cleverly/{_support,longitudinal/estimator}.py
git rev-parse HEAD f48f605a^
git rev-parse --short HEAD
git -C ../old rev-parse --short HEAD
git diff f48f605a^ f48f605a | awk '
  /^@@/{split($3,a,","); n=a[1]+0; next}
  /^[+ ]/ && !/^\+\+\+/{
    if(/def test_|floor=few|few = floor_reason|if kind not|if self.isotonic|assert labelled|with_floor_condition\(classification, few|_with_projected\(contributors, fits/)
      print n,$0
    n++
  }'

export OPENBLAS_NUM_THREADS=1
export PYTHONPATH=src:.:/dev/shm/deps
python -c 'import cleverly'
python -c 'import numpy,pandas,scipy,sklearn,statsmodels'
python -m pip install -q --target ../deps narwhals
python -m pip install -q --target ../deps cloudpickle
python -m pip install -q --target ../deps pyarrow
```

### Probe 1 — Mixed estimates, derived estimates, replay and persistence

```python
import warnings, inspect, copy
import numpy as np
import pandas as pd
import cleverly as cl
from cleverly.longitudinal import estimator as m
from tests.studies.support_cases import CASES, study_fit
from sklearn.tree import DecisionTreeClassifier

warnings.simplefilter("ignore")

def case(row):
    return study_fit(next(c for c in CASES if c.row == row))

def few(r):
    return [n for n, x in r.estimates.items()
            if "Few events" in str(x.support.reason)]

def flags(r):
    return [(z.regimen, z.cause, z.horizon, z.outcome_floor.events)
            for z in r.diagnostics.score_equations().rows
            if z.outcome_floor and z.outcome_floor.few_events]

def replay(r):
    return m._refit_bound(r, r.repeats[0], r.config.g_bounds)

def show(x):
    print(x.name, x.support.label, x.support.reason)

def components(r):
    u = replay(r)
    for n, x in u.estimates.items():
        for j in x.components or ():
            print(n, j.name, j.support.label,
                  u.estimates[j.name].support.label, j.psi, j.ci)

e, d, k = case("G13.cross_fitted")
r = e.fit(d, **k)
N = list(r.estimates)
print(flags(r), few(r))
for x in r.estimates.values():
    show(x)
components(r)
print(r.curve(), r.incidence_total(), r.summary())

for i in (6, 7):
    show(r.ratio(N[i], N[i-4]))
    show(r.contrast(lambda a: a[0]-a[1], [N[i], N[i-4]]))
show(r.ratio(N[7], N[3], name=N[0]))
show(r.contrast(lambda a: a[0]-a[1], [N[7], N[3]], name=N[0]))
show(r.rmtl("always", 3, "death"))

r.save("../saved")
v = cl.load("../saved")
print(few(v))
for i in (14, 15):
    for j in v.estimates[N[i]].components:
        show(j)

def fit(**kw):
    b = copy.copy(e)
    vars(b).update(kw)
    return b.fit(d, **k)

for opts in (
    dict(restricted_horizons=(2,)),
    dict(restricted_horizons=(2,3)),
    dict(restricted_horizons=(2,3), isotonic=True, simultaneous=True),
    dict(isotonic=True), dict(simultaneous=True), dict(repeats=2),
    dict(survival_model="hazard"),
    dict(survival_model="hazard", targeting="one_step"),
):
    try:
        h = fit(**opts)
        print(opts, flags(h), few(h))
        if h.simultaneous:
            print(h.simultaneous.support)
        if "restricted_horizons" in opts:
            print(few(replay(h)))
    except Exception as err:
        print(err)

d = pd.concat([d, d[d.A1 == 0]], ignore_index=True)
for seed in range(10):
    h = fit(random_state=seed)
    if flags(h) and h.estimates[N[3]].support.label == "supported":
        print(seed, len(d), flags(h))
        components(h)
        break
```

### Probe 2 — Projection, replay components and mutation

Uses the imports and helpers above.

```python
for arm in (1, 0):
    b, f, g = case("G31.isotonic")
    f = f.copy()
    ix = f.query(f"A1=={arm} and A2=={arm} and Y2==1").index
    f.loc[ix[5:], "Y2"] = 0
    y = b.fit(f, **g)
    print(flags(y), few(y), y.isotonic_moves)
    print([(n, x.support.label) for n, x in y.estimates.items()])
    print(few(replay(y)))
    components(y)

    original = m._with_projected
    try:
        m._with_projected = lambda contributors, fits: contributors
        mutated = b.fit(f, **g)
        print(few(mutated))
        print([(n, x.support.label)
               for n, x in mutated.estimates.items()])
    finally:
        m._with_projected = original
```

### Probe 3 — Working models and hazard walks

```python
for row in ("G24.msm", "G34.msm", "G62.msm"):
    b, d, k = case(row)
    print(row, type(b), getattr(d, "shape", None), k)

z = b.fit(d, **k)
print(few(z))
b = copy.copy(b)
b.outcome_learner = DecisionTreeClassifier(max_depth=4, random_state=0)
for size in (350, 250, 180):
    z = b.fit(d.iloc[:size], **k)
    print(size, flags(z), few(z))
    for x in z.estimates.values():
        show(x)

for row in ("G31.competing", "G31.survival",
            "G31.weighted_per_horizon"):
    e, d, k = case(row)
    h = e.fit(d.subset(np.arange(250)), **k)
    print(row, flags(h), few(h), len(h.estimates))

e.outcome_learner = DecisionTreeClassifier(max_depth=3, random_state=0)
h = e.fit(d.subset(np.arange(250)), **k)
print([(z.horizon, z.outcome_floor.events, z.outcome_floor.few_events)
       for z in h.diagnostics.score_equations().rows])
print(few(h))
```

### Probe 4 — Numerical comparison against the parent

This script used the imports and `case` helper from probe 1. Its numerical output excluded support text.

```python
import sys
out = open(sys.argv[1], "w")

def record(r):
    print(len(r.estimates),
          sum(x.support.label == "supported" for x in r.estimates.values()),
          sum("Few events" in str(x.support.reason)
              for x in r.estimates.values()))
    for n, x in r.estimates.items():
        print(n, x.psi, x.variance, x.ci, file=out)
    for j in r.diagnostics.score_equations().rows:
        print(j.outcome_floor, file=out)
    if r.simultaneous:
        print(r.simultaneous.bands, file=out)
    return r

e, d, k = case("G13.cross_fitted")
record(e.fit(d, **k))
e.simultaneous = True
e.restricted_horizons = (2, 3)
record(e.fit(d, **k))

b, f, g = case("G31.isotonic")
f.loc[f.query("A1==1 and A2==1 and Y2==1").index[5:], "Y2"] = 0
y = record(b.fit(f, **g))
u = m._refit_bound(y, y.repeats[0], y.config.g_bounds)
for n, x in u.estimates.items():
    print(n, x.psi, x.variance, x.ci, file=out)
    if x.components:
        print(n, [(j.support.label, u.estimates[j.name].support.label)
                  for j in x.components])

b, d, k = case("G62.msm")
b.outcome_learner = DecisionTreeClassifier(max_depth=4, random_state=0)
record(b.fit(d.iloc[:250], **k))
```

### Remaining shell commands and inspections

```bash
# Probe scripts were written with cat heredocs, head and sed.
cat > ../p
python ../p
python -i -c 'import inspect, cleverly as cl;
from cleverly.longitudinal import estimator as m;
print(inspect.signature(m.LTMLE))'

head -4 ../p > ../check
cat >> ../check
python ../check ../new.out &
(cd ../old && python ../check ../old.out) &
wait
wc -l ../*.out
cmp ../new.out ../old.out

sed '/^out=/,$d' ../check > ../more
cat >> ../more
python ../more
sed -e 's/A1==1 and A2==1/A1==0 and A2==0/' \
    -e "s/'always'/'never'/" \
    -e '/^w=m/i show(b.fit(f,**g))' \
    -e '/^for row/,$d' ../more > ../mut
cat >> ../mut
python ../mut
sed '/^b,f,g=/,$d' ../mut > ../last
cat >> ../last
python -i ../last
```

Interactive Python inspection used `inspect.signature`, function starting-line lookup, `dir`, `vars`, `type`, `len`, `copy.copy`, DataFrame `head`, `groupby`, `query`, and the result methods printed above. I also inspected the available case identifiers and the fitted configuration, score rows, summary, curve, component and simultaneous-band records. No repository source was edited.