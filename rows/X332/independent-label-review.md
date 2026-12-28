# X332 independent review of the support label

**Verdict — Changes requested.** Fresh fits enforce the decision, but previously saved fits can still present withdrawn support claims.

**Counts — 1 blocker · 1 major · 1 minor**

## Findings

### 1. Blocker — Loading a previously supported fit restores the withdrawn label

**Location:** `src/cleverly/_support.py:4536–4545`, `src/cleverly/_summary/_estimates.py:536–538,605–615`

**Input:** Save a ten-fold stacked `LearnedRule()` fit with `Static(1)` at the merge base. Load it at `5af1a8ba`. Repeat with `NaturalCourse()`.

**Observed:**

| Operation | Learned value | Comparator | Contrast |
|---|---|---|---|
| Base fit | supported | supported | supported |
| Load base artifact at head | supported | supported | supported |
| Refit loaded object at head | experimental | experimental | experimental |
| Fresh head fit, saved and loaded | experimental | experimental | experimental |

The loaded learned value still says `Row T44.stacked covers this configuration.` The natural-course case retains `T58.natural_course.stacked`. Neither row exists in the reviewed registry.

Both revisions report version `0.2.12`. The loaded object's `estimate.support`, `to_frame()`, short summary and full summary preserve the old classification. Neither summary contains `experimental`.

This defeats the requested guarantee for saved results. The new classification logic works when invoked, but these readers consume the persisted support record.

**Confidence:** High. I reproduced both cases.

**Smallest fix:** On loading, migrate obsolete P11 support records to the current experimental classification, including the learned contrasts and stored split estimates. Preserve the original numerical results and historical provenance. Add a regression fixture saved by the merge-base implementation.

### 2. Major — Fixed comparator values lose their own support, and the summary misstates the evidence

**Location:** `src/cleverly/_support.py:2479–2482,4536–4545`, `src/cleverly/_support_families/_tmle.py:581–587`, `src/cleverly/_summary/vocabulary.py:630–632`, `src/cleverly/study.py:3439–3441`

**Input:** Fit `LearnedRule()` beside `Static(1)` or `NaturalCourse()` using the default stacked report. Inspect the comparator's own estimate separately from the contrast.

**Observed:**

| Target | Base | Head |
|---|---|---|
| `ey_known_regime[always 1]` | supported, T44.stacked | experimental |
| `ey_natural_course[natural course]` | supported, T58.natural_course.stacked | experimental |

The fixed comparator in the first fit has estimate `0.759474`. The short summary says:

> No validation study covers this kind of fit, so cleverly marks ey_known_regime[always 1] experimental.

The removed T44 limits explicitly report the calibration of `Static(1)` itself. At the non-exceptional law, its SE ratio was **0.999**, with **0.950 coverage over 5,600 draws**. The study measured this target.

The code deliberately excludes these target names from the learned-rule reason, yet still removes their support along with the entire configuration. The `LearnedRuleContrast` documentation incorrectly attributes every row's experimental status to the learned-value problem.

Section 2b explicitly requires removing every P11 row. Consequently, the registry deletion itself follows the plan. The collateral change to fixed targets and the explanation given to users are the gap.

**Confidence:** High for the label change and misleading explanation. Medium for whether the owner intended to withdraw fixed-target support as well.

**Smallest fix:** Preserve the independently measured comparator targets through target-specific qualification outside P11. If their withdrawal is intentional, give them a distinct reason explaining that their joint configuration no longer has a support row, and correct the summary and documentation accordingly. Keep learned values and contrasts experimental.

### 3. Minor — The public learned-value documentation incorrectly requires cross-fitting

**Location:** `src/cleverly/study.py:3231–3244`, compared with `study.py:7958–7963`

**Input:** `CausalStudy(...).identify(LearnedRuleValue()).estimate(TMLEMethod(cross_fitting=CrossFitting(enabled=False), ...))`.

**Observed:** The public docstring says:

> The fit needs cross-fitting with at least two folds.

The actual in-sample fit succeeds on both revisions.

| Revision | Estimate | SE | 95% interval | Label |
|---|---:|---:|---|---|
| Base | 0.759346 | 0.013612 | [0.731667, 0.785009] | supported |
| Head | 0.759346 | 0.013612 | [0.731667, 0.785009] | experimental |

The same file's `available_methods()` documentation correctly describes the in-sample route. This inconsistency predates the change, but remains in the documentation edited to explain the new decision.

**Confidence:** High.

**Smallest fix:** Describe both targets in `LearnedRuleValue`. State that cross-fitted evaluation requires at least two folds, while disabling cross-fitting estimates the value of the single rule learned on all rows. Both are experimental.

## What I checked and found sound

### (a) Fresh learned-rule fits — no finding

I compared actual fits using 2,000 observations, binary treatment and outcome, and GLM nuisance learners.

| Configuration | Base learned value | Head learned value |
|---|---|---|
| In sample | supported | experimental |
| Stacked | supported | experimental |
| Fold evaluated | supported | experimental |
| Two folds | supported | experimental |
| Two repeated splits, fold evaluated | supported | experimental |
| 500 equal-sized clusters | supported | experimental |
| Fixed observation weights | supported | experimental |
| Baseline strata, overall and both strata | supported | experimental |
| Intermediate fixed at either level | supported | experimental |
| Fold covariance disabled | unavailable | experimental |

Fresh contrasts, including the copied-comparator case, read experimental. The copied contrast was zero, and its summary correctly identified that the rule copied the comparator.

Fresh refits, same-revision save/load round trips, individual retargets, repeated-split component estimates, frames, summaries and the derived contrast I probed all retained the experimental classification.

The two-fold and explicitly disabled covariance cases carried the additional covariance omission reason. Ordinary ten-fold fits did not.

### (b) Other targets — no additional finding

- The registry comparison found exactly **27 removed rows**, all P11. No other family lost a registry row.
- A known static regime with the intermediate held fixed remained supported at both levels.
- The optimal value with a known mechanism and static comparator retained T57.known_regimes support on both revisions.
- Retargeting that optimal fit to its contrast alone or known comparator alone changed from experimental to supported. Conversely, an estimated-mechanism optimal contrast retarget changed from supported to experimental. Both changes correct the previous use of the learned-rule family for subsets of an optimal fit. The retarget now agrees with its parent configuration.
- I found no evidence that this change implemented the separate X331 decision. I treated that decision as outside the requested implementation review.

### (c) Reasons, limits and exemptions — no additional finding

The learned-value reason agrees with section 2b. The removed cluster-limit entries correspond to withdrawn P11 rows. The retained in-sample design limit belongs to T57.in_sample.

The exemptions account for the retired evidence families. The intermediate and EP studies retain surviving non-P11 rows, which explains their absence from the newly added exemptions.

## What I could not check

- I did not independently verify the studies' numerical results, rerun studies, inspect their artifacts, or review the variance repair.
- I did not exercise every specialized learner, stochastic comparator, failed pair fit, bootstrap route or sensitivity reader. I cannot certify every reader beyond the source and runtime surfaces listed above.
- I did not inspect serialization implementation files outside the permitted source list. Finding 1 identifies the observable persistence failure and the in-scope classification and display sites.
- The first shell terminated when I interrupted a stalled default-learner fit. Its `/dev/shm` workspace was lost. I had to open a replacement shell and recreate the library worktrees. This departed from the one-shell instruction. All reported comparison fits and cross-revision artifact tests ran together in the replacement shell.

## Commits read

`b4d54281`, `b940ca29`, `8fead5c7`, `5ad5dbb0`, restricted to the seven specified source files. I compared runtime behavior at `581e1a3acf893c2df80c077c036cae12568ee152` and `5af1a8ba1fa427a51de4ac34b582efab825eb063`.

I read `scope.md` and section 2b of `plan.md`. I also listed the plan's headings to locate section 2b. I opened no review file.

## Commands and tools

**Tools:** Shell execution and terminal input only, through `exec_command` and `write_stdin`. No app, connector, browser, `gh`, agent, test suite or study runner. No pushes or posts.

Below is the command record in short form, consolidating repeated terminal polls, output filtering and interactive Python commands. All generated scripts, dependencies, worktrees and saved fits were under `/dev/shm`.

### Setup and source inspection

```bash
cd /dev/shm
HISTFILE=/dev/null bash --norc -i
stty -echo
export HOME=/dev/shm TMPDIR=/dev/shm PYTHONDONTWRITEBYTECODE=1
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1
export GIT_PAGER=cat
export PYTHONPATH=/dev/shm/tmle/src:/dev/shm/deps

git clone -q --filter=blob:none --no-checkout \
  https://github.com/esbraun/cleverly-tmle.git tmle
cd tmle
git fetch -q origin claude/project-thread-pzqu72
git sparse-checkout init --no-cone
printf '/*\n!/tests/canonical/*/\n' > .git/info/sparse-checkout
git checkout -q 5af1a8ba1fa427a51de4ac34b582efab825eb063
git worktree add -q --detach ../base \
  581e1a3acf893c2df80c077c036cae12568ee152

cd /dev/shm
git clone -q --filter=blob:none --no-checkout \
  https://github.com/esbraun/cleverly-beta-plans.git plans
cd plans
git checkout -q a4bdad1d1cd570861096f13cd2c362f4eda7b5d7 \
  -- rows/X332/plan.md rows/X332/scope.md
cat rows/X332/scope.md
grep -n '^#' rows/X332/plan.md
sed -n '151,171p' rows/X332/plan.md

cd /dev/shm/tmle
pwd
ls /dev/shm
python -m pip install -q --target ../deps narwhals cloudpickle

files=(src/cleverly/{_support.py,_support_families/{_tmle,_limits,_exempt}.py,study.py,_summary/{_estimates,vocabulary}.py})
for i in b4d54281 b940ca29 8fead5c7 5ad5dbb0
do
  git show --format=%h "$i" -- "${files[@]}"
done
git show --format= b4d54281 -- "${files[1]}" |
  grep -E 'T[0-9]|P11|P12|known|natural|contrast|supported'
git show --format= b4d54281 -- "${files[1]}" |
  grep -B2 -A18 'contrast_measured ='

grep -nEi 'support|experimental|learned.rule|optimal.rule|P11|P12|fold_covariance|T[0-9]' \
  "${files[@]}"
nl -ba "${files[0]}" |
  sed -n '508,642p;2472,2486p;2526,2537p;4534,4582p;5866,5919p'
nl -ba "${files[1]}" |
  sed -n '578,602p;662,680p;729,897p'
nl -ba "${files[3]}" | sed -n '242,286p'
nl -ba "${files[4]}" |
  sed -n '3225,3256p;3414,3443p;7938,7968p'
nl -ba "${files[5]}" | sed -n '600,616p;661,705p'
```

The first shell installed the two missing dependencies separately. After the interruption, I repeated the library checkout, worktree setup and dependency installation in the replacement shell. I did not need to reopen the plans repository.

### Probe 1 — API discovery and common data

I used `python -c`, `python -iq` and `python -iq ../p.py` for interactive discovery. The common script was written with `cat > ../p.py`.

```python
import cleverly as c, numpy as np, pandas as pd, inspect as i

T = c.estimators.TMLE
L = c.interventions.LearnedRule
S = c.interventions.Static
N = c.interventions.NaturalCourse

# Interactive discovery
for obj in [c, c.interventions, c.estimators, c.learners,
            c.IdentifiedEffect, c.CausalResult, T,
            c.estimators.TMLEResult]:
    print(dir(obj))
for obj in [T, T.fit, T.refit, T.retarget, c.load,
            c.CausalStudy, c.PointTreatment, c.TMLEMethod,
            c.CrossFitting, c.LearnedRuleValue,
            c.LearnedRuleContrast, L, S, N]:
    print(i.signature(obj))

g = np.random.default_rng(7)
n = 2000
a = g.binomial(1, .5, n)
w = g.normal(size=n)
d = pd.DataFrame(dict(
    y=g.binomial(1, .2 + .55*a), a=a, w=w,
    id=np.arange(n)//4, wt=1+(w > 0), s=w > 0))

def fit(reg=None, kw={}, data=d, **opts):
    return T(
        outcome_learner=c.learners.GLM(),
        treatment_learner=c.learners.GLM(),
        random_state=1, learned_rule=opts.pop("learned_rule", L()),
        interventions=reg, **opts
    ).fit(data, outcome="y", treatment="a",
          covariates=["w"] + (["s"] if "strata" in kw else []),
          **kw)
```

The initial default-learner probe omitted the two GLM arguments. I interrupted it with `Ctrl-C`. I also inspected `vars`, `dir`, `inspect.signature`, `summary()`, `to_frame().T`, `inference_status` and `save()` on the resulting GLM fit.

### Probe 2 — Fit matrix, refitting and persistence

Short form of `m.py`:

```python
from p import *
import sys

v = sys.argv[1]
cases = dict(
    plain={}, fold=dict(cv_evaluation=True),
    two=dict(n_folds=2), ins=dict(cross_fit=False),
    rep=dict(repeats=2, cv_evaluation=True),
    cluster=dict(kw=dict(id="id"), cv_evaluation=True),
    wt=dict(kw=dict(weights="wt")),
    strata=dict(kw=dict(strata=["s"]), cv_evaluation=True),
    opt=dict(estimands=["ey_optimal_rule"], cv_evaluation=True),
    known=dict(learned_rule=None), natural=dict(reg=[N()]))
if v == "new":
    cases["off"] = dict(learned_rule=L(fold_covariance=False))

def labels(r):
    return [e.support.label for e in r.values()]

for k, options in cases.items():
    for b in [None, [S(1)]]:
        try:
            if (k == "known" and not b) or (k == "natural" and b):
                continue
            o = dict(options)
            if k == "opt" and b:
                o["estimands"] = ["ey_optimal_rule", "ate_optimal_rule"]
            r = fit(o.pop("reg", b), **o).single()
            f = r.to_frame()
            print(k, bool(b), labels(r), list(f.support),
                  "experimental" in str(r.summary()))
            if k in ["plain", "opt", "two", "natural", "ins"] and (
                    b or k == "natural"):
                path = "../" + v + k
                r.save(path)
                print(labels(c.load(path)))
                print(labels(r.estimator.refit(r.data, random_state=1)))
        except Exception as e:
            print(k, str(e)[:180])
```

I initially tried decorated estimate names in `retarget`, which raised errors. I repeated the probes using bare estimand names. The initial strata attempt omitted `s` from adjustment, and I corrected that declaration before comparing strata.

### Probe 3 — Optimal targets, subsets and public study interface

Short form of `extra.py`:

```python
from p import *

print(c.__version__)
known = {j: np.full(n, .5) for j in (0, 1)}
for o in [
    dict(cross_fit=False),
    dict(cv_evaluation=True, kw=dict(strata=["s"])),
    dict(cv_evaluation=True, learned_rule=None),
    dict(cv_evaluation=True, kw=dict(treatment_probabilities=known),
         estimands=["ey_optimal_rule", "ey_known_regime",
                    "ate_optimal_rule"]),
    dict(cv_evaluation=True, estimands=["ey_known_regime"]),
    dict(cv_evaluation=True, estimands=["ate_learned_rule"])
]:
    try:
        b = None if "cross_fit" in o or "strata" in o.get("kw", {}) else [S(0)]
        r = fit(b, **o).single()
        for k, e in r.items():
            print(k, e.support.label, e.support.reason[:85])
        if "estimands" in o:
            for nm in ["ey_optimal_rule", "ate_optimal_rule",
                       "ey_known_regime", "ey_learned_rule",
                       "ate_learned_rule"]:
                try:
                    z = r.estimator.retarget(
                        r.data, r.nuisance, estimands=[nm])[0]
                    print(nm, next(iter(z.values())).support)
                except Exception as e:
                    print(str(e)[:60])
    except Exception as e:
        print(str(e)[:145])

m = c.learners.GLM()
r = c.CausalStudy(
    d, design=c.PointTreatment("y", "a", ["w"])
).identify(c.LearnedRuleValue()).estimate(c.TMLEMethod(
    models=c.ModelSpec(outcome_learner=m, treatment_learner=m),
    cross_fitting=c.CrossFitting(enabled=False)))
print(r.to_frame().T)
```

The initial known-mechanism attempt supplied scalar probabilities. The accepted probe used length-2,000 probability arrays.

### Probe 4 — Saved artifacts and label readers

Short form of `read.py` and related interactive checks:

```python
from p import *

for path in ["oldplain", "newplain", "newtwo", "oldnatural"]:
    r = c.load("../" + path)
    print(path, [(k, e.support.label, e.support.reason[:330])
                 for k, e in r.items()])
    print(list(r.to_frame().support))
    print("experimental" in str(r.summary()))
    print("experimental" in str(r.summary(detail="full")))
    print(r.estimator.refit(r.data, random_state=1).to_frame().support)
    print(r.contrast(lambda x: x[0]-x[1],
                     list(r.keys())[:2]).support.label)
    print(r.validate(), r.validate().to_frame())
    print(dir(r.diagnostics))

print([x.id for x in c._support.registered_rows()
       if "P11" in x.key.family])

for opts in [dict(n_folds=2), dict(learned_rule=L(fold_covariance=False)),
             dict(repeats=2), dict(kw={"id": "id"}),
             dict(kw={"weights": "wt"})]:
    r = fit([S(0)], **opts).single()
    print([(e.support.label, "covariance between" in e.support.reason)
           for e in r.values()])
    print(list(r.to_frame().psi))
    print([s for s in str(r.summary()).splitlines() if "covariance" in s])

r = fit([S(0)], repeats=2).single()
print([[e.support.label for e in t.estimates.values()] for t in r.repeats])
print(str(r.summary(detail="full")).count("experimental"))
print(c.load("../newplain").diagnostics.support())
```

I also tried calling the diagnostics facade directly, which is not callable. Its `support()` method measures treatment probabilities and refuses repeated-rule fits. It is a different meaning of support.

### Probe 5 — Registry comparison, retargeting and intermediate levels

Short form of `last.py`:

```python
from p import *

for path in ["oldopt", "oldplain", "oldtwo"]:
    r = c.load("../" + path)
    for name in r.keys():
        nm = name.split("[")[0]
        z = r.estimator.retarget(r.data, r.nuisance, estimands=[nm])[0]
        print(nm, next(iter(z.values())).support.label)

d["s"] = g.binomial(1, .5, n)
for row in c._support.registered_rows():
    print("ROW", row.id, sorted(row.key.family), list(row.evidence))

for b in [None, [S(1)]]:
    r = fit(b, dict(intermediate="s"), cv_evaluation=True,
            learned_rule=None if b else L(),
            intermediate_learner=c.learners.GLM())
    print(r.to_frame()[["estimand", "support"]])
```

The first intermediate attempt used `s = w > 0`, producing a singular GLM. I replaced it with the independent binary intermediate shown above.

### Probe execution and output comparison

```bash
# Scripts written with cat heredocs under /dev/shm.
# Corrections to the strata and intermediate inputs used sed -i.
cd /dev/shm/tmle

PYTHONPATH=../base/src:../deps python -u ../m.py old >../oldlog 2>&1 &
python -u ../m.py new >../newlog 2>&1 &

PYTHONPATH=../base/src:../deps python -u ../extra.py >../old2 2>&1 &
python -u ../extra.py >../new2 2>&1 &

python -u ../read.py >../readlog 2>&1 &

PYTHONPATH=../base/src:../deps python -u ../last.py >../old3 2>&1 &
python -u ../last.py >../new3 2>&1 &

# After correcting the intermediate and adding the registry output
PYTHONPATH=../base/src:../deps python -u ../last.py >../old4 2>&1 &
python -u ../last.py >../new4 2>&1 &
wait

cat ../{old,new}log
cat ../{old2,new2}
cat ../readlog
cat ../{old3,new3}
diff <(grep '^ROW' ../old4 | sort) <(grep '^ROW' ../new4 | sort)
tail -6 ../old4
tail -6 ../new4
```

I used `grep`, `head`, `tail`, `cut`, `awk`, `sed` and `nl` to restrict and format terminal output, and `exit()` to leave the interactive Python sessions.