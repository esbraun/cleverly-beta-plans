# X340 independent review

**Verdict — Hold the change.** I found a regression in clustered plug-in inference and a gap in the coverage claim that the study is intended to establish.

**2 blockers · 3 major · 1 minor**

The two blockers concern the implementation and the evidence. Neither establishes that rev 15's mathematical definition of reach is itself wrong.

## Findings

### 1. Blocker — B1 can pass while the intervals restored by reach cover below .90

`tests/studies/cumulative_bound_omission.py:634–641`  
`tests/studies/cumulative_bound_omission_pilot.py:178–181`

The stated claim at lines 9–12 concerns intervals with a ratio below .95 and a reach below .65. B1 gates all shown intervals together. K4 has a separate gate for the restored intervals, but B1 does not.

**Input.** Contrived paired records for the declared 30,000 B1 draws. Show 11,100 intervals, including 9,990 restored by reach. Let all 1,110 shown intervals with a high ratio cover, and let 8,982 of the restored intervals cover.

| Reading | Result |
|---|---:|
| Share shown | .3700 |
| Coverage of all shown intervals | .9092 |
| Lower 99% exact limit, all shown | .9019 |
| Coverage of restored intervals alone | **.8991** |
| `price` gate | pass |
| `selection` gate | pass |
| Pilot decision on these records | `declare` |

The code follows the literal B1 gate in section 5. That gate does not establish the claim in the same section. The plan's observation that nearly all shown draws are restored needs a check of its own if it is to justify the substitution.

**Confidence:** High.

**Smallest fix.** Apply `covers_the_price` to the shown B1 draws with `ratio < CUT` as well, and apply the same subset check in the pilot. Recalculate the design power for that gate. Alternatively, narrow the published claim explicitly to aggregate shown coverage.

### 2. Blocker — Withholding an interval changes the clustered plug-in numbers

`src/cleverly/longitudinal/estimator.py:6261–6289,6332–6367`  
`src/cleverly/inference/influence.py:1326–1330,1353–1356,5350`

The new status can be assigned before the clustered variance and reference are finalized. `restamp_cluster_reference` skips an already-withheld estimate. Consequently, the weighted cluster variance is not installed, and the estimate loses the Student t reference.

**Input.** A continuous outcome with rare treatment in two strata, 6,000 observations, 60 clusters of 100, observation weight 5 in one cluster and 1 elsewhere, one fold, fixed lower bound .1. I used the new test's `_groups(4, 6000)` generator and `_one_node` estimator.

These are actual fits on both commits.

| Quantity | Merge base | Change |
|---|---:|---:|
| Always estimate | .000428620 | .000428620 |
| Always plug-in SE | .017875927 | .017875161 |
| Always plug-in interval lower | −.040522448 | −.034606053 |
| Always plug-in interval upper | .041379687 | .035463292 |
| Contrast estimate | .003704952 | .003704952 |
| Contrast plug-in SE | .026709769 | .026737672 |
| Contrast plug-in interval lower | −.057483123 | −.048699922 |
| Contrast plug-in interval upper | .064893026 | .056109826 |

The change correctly withholds `always`, with ratio .789746 and reach .842932. The contrast inherits that status. But recomputing the clustered SE from the change's own curve with `data.weights` gives **.026709769**, exactly the merge-base value.

The diagnostic contrast also disagrees with its algebraically identical derived contrast.

| Diagnostic | Built-in contrast | `result.contrast()` |
|---|---:|---:|
| Ratio | .913114229 | .913214611 |
| Reach | .564145437 | .563556706 |

The discrepancy comes from the missing centring mass of the withheld input. Both contrasts remain withheld in this example.

This matters to the plan's assurance that changing which intervals are shown leaves the plug-in study readings unchanged. In particular, a change to the reference distribution can change a coverage indicator even when the curve is unchanged.

**Confidence:** High.

**Smallest fix.** Finalize the weighted cluster variance, centring mass and diagnostic reference independently of the truncation status. Preserve the refusal of inferential accessors. Add a paired regression test for weighted clustered levels, built-in contrasts and derived contrasts that cross the old and new withholding rules.

### 3. Major — The study can certify an inconsistent implementation of the second condition

`tests/studies/cumulative_bound_omission.py:407–428,611–620,629–641`  
`tests/unit/test_cumulative_bound_omission_design.py:108–145`

The records contain `reach`, but none of the relevant pass/fail gates reads it. The clipped-cell gate checks the share withheld and the share below the ratio cut separately. It never checks whether the recorded pair explains the decision.

**Input.** Contrived P1 records, 6,000 draws, ratio .8 and reach .01 on every draw, all withheld by a mutant that ignores reach. Bounded coverage .475, open coverage .960, old clipped share .01.

| Gate | Output |
|---|---|
| Reference | pass, lower limit .9530 |
| Control | pass, upper limit .4917 |
| Withheld | pass, both shares 1.0000 |
| Old line | pass, shown share 1.0000 |

Every recorded pair says to show the interval. The study passes the mutant.

The design test's own supposedly good K4 fixture has the reverse inconsistency. It supplies ratio .9 and the default reach 1.0 while showing every interval.

This does not mean the current estimator makes those decisions. It means the study cannot independently detect the inconsistency.

**Confidence:** High.

**Smallest fix.** Add a decision-consistency gate using independently restated cuts and the recorded pair. For the fixed-bound S1, P1 and B1 levels, check the actual truncation status against that decision wherever no other withholding reason applies. Record the inherited level and T2 triggers for K4. Give the design tests internally consistent good records and deliberately inconsistent mutants.

### 4. Major — The pilot declares K4 with no restored intervals

`tests/studies/cumulative_bound_omission_pilot.py:151,166–181`  
`tests/studies/cumulative_bound_omission.py:634–635`

**Input.** Contrived 4,000-draw K4 pilot, all ratios 1, all intervals shown, identical bounded and open coverage of .94.

The full gate calculation and the pilot decision disagree.

```text
reference  pass   open_low 0.9297
kept       pass   shown 1.0000
shown      pass   shown_low 0.9297
added      red    added nan; added_low 0.0000
decision          declare
```

`added.mean()` is `nan`. With the finite shown coverage as the first argument, `min(.94, nan)` returns .94. The red `added` gate is also outside `SHARE_GATES`.

A broken ratio calculation that returns 1 everywhere could therefore get K4 through the pilot without a single observation of the effect it is supposed to measure.

**Confidence:** High.

**Smallest fix.** Require a nonempty, finite restored subset before permitting declaration. Send an empty subset to design review. Keep insufficient coverage of a populated subset as a reason to reopen the plan.

### 5. Major — The raw-zero-only RMS has no effective removal control

`src/cleverly/longitudinal/_omission.py:254–266`  
`tests/unit/test_cumulative_bound_omission_reach.py:392–416,430–441,853–870`

The third RMS is implemented. The new witnesses do not distinguish it from the fourth RMS when it matters.

I replaced `residual_size` with the test file's own `_without("zero")` helper.

| Existing witness | Original reach | Without third RMS |
|---|---:|---:|
| `groups`, seed 4, contrast | .687667 | .687667 |
| Small raw-zero stratum | .133990 | .133990 |
| Large raw-zero stratum | 16.872486 | 16.872486 |

The raw-zero stratum cases have no other clipped group to dilute the fourth reading. The pinned groups draw is controlled by another reading.

**Input that exposes the omission.** A contrived modification of the existing 20,000-row `groups` draw. Subtract 2 from treated outcomes in stratum 1 and set treated outcomes with `W >= 2` to 3. Keep the same five folds and bound .1.

| Always level | Original | Without third RMS |
|---|---:|---:|
| Ratio | 0 | 0 |
| Reach | **.776727** | **.630777** |
| Status | `truncated_cumulative_plugin` | `influence_curve` |
| Simultaneous band | absent | includes `always` |

This is a concrete test that would fail when the third reading is removed. The existing named zero witnesses do not fail under this mutation. I did not run the whole suite to claim that no other test anywhere catches it.

**Confidence:** High.

**Smallest fix.** Add this modified draw as a pinned control, asserting the two reaches and the level's status under `_without("zero")`.

### 6. Minor — The warning rounds a withholding ratio onto the passing boundary

`src/cleverly/longitudinal/estimator.py:5909–5913`

**Input.** Ratio .949, reach .651. The rule correctly withholds.

The actual formatting helper returns:

```text
bound_ratio 0.95, omission_reach 0.65
```

The displayed ratio fails the strict `< .95` condition. A reader using the warning's numbers cannot reproduce the decision.

**Confidence:** High.

**Smallest fix.** Increase precision around either boundary, or print the satisfied comparisons alongside the rounded values. Test values immediately on each side.

## What I checked and found sound

| Check | Result |
|---|---|
| Two-node static, dynamic rule, categorical policy and both orders of mixed static/policy nodes | No finding. Independent cell-share reconstruction agreed. |
| Observation weights and SDR residual calculations | No finding. Maximum absolute reconstruction discrepancy was 1.67 × 10⁻¹⁶ across the in-sample probes. |
| Extra retention predictions changing ordinary fitted values | No finding in the paired fits. |
| Balanced P1, iterated means and hazard | No finding. Both had ratio .3281 and withheld. Reaches were 29.0502 and 58.1005, respectively. |
| Lower-bound shortfall, previous bounded weight, policy numerator, suffix sum of residual sizes | No finding in the implementation inspected. |
| Upper-bound fallback and the eliminated competing-factor multiplication | No finding in the relevant branches inspected. |
| Direct two-condition comparison | No finding. The implementation uses `< .95` and `>= .65`. |
| Absolute slopes in derived errors, scale conversion, signed omitted curves | No finding apart from the clustered centring problem above. |
| Raw-zero refit and persistence | No finding. Original, refit and restored contrast reach were all .68766723035004. The saved result retained withholding. |
| Band exclusion | No finding on the raw-zero witness. The original withheld level was excluded. |
| S1, P1, K4 and B1 law settings, nominal sizes and draw counts | No finding in the declarations inspected. |
| Exact coverage limits and paired-score construction | No finding in the formulas inspected. |

For the ordinary paired comparisons I hashed the ordered point estimates, plug-in SEs and raw influence-curve bytes together. The following prefixes matched between the merge base and the change.

| Fit | Matching SHA-256 prefix |
|---|---|
| LTMLE | `aaeafbb0498c` |
| Weighted LTMLE | `22a93e7b3341` |
| SDR | `c7d6fbd6048e` |
| Weighted cross-fitted LTMLE | `32bbc579a75f` |
| Cross-fitted SDR | `1e007b8b5684` |
| Balanced P1 hazard | `6c4dc3b86de4` |
| Balanced P1 iterated | `6c4dc3b86de4` |

Those comparisons exclude the weighted, clustered counterexample in finding 2.

## Limits of this review

I did not run a test suite, the study, its pilot, or a simulation of its operating characteristics. The study counterexamples use synthetic records and establish what the decision code accepts. They do not estimate how frequently those records occur under the proposed laws.

I did not independently reconstruct every held-design, pooled, learned-rule, backward-hazard, competing-risk, repeated-fold, jackknife or replicate-weight route. Some were inspected only in source. I did not establish that every new test fails when its corresponding implementation is removed.

`pytest` and `pyarrow` were unavailable. I used selected fixture and gate function definitions directly, without importing or executing the test suites or the study driver. I installed the missing library dependencies `narwhals` and `cloudpickle` under `/dev/shm`.

## Commits reviewed

| Material | Commit |
|---|---|
| Library change | `6952f661ae6d8b0b6873f5a4f42d0ef9e3e666c3` |
| Comparison worktree | `d613cd90310e1883208dbb7e6d01e149f9533ba4` |
| Plan, rev 15, and permitted supporting material | `f86d06edc967313e4a785abb126b4ea643e98a4c` |

## Reproduction record

All work used one persistent Bash shell. The following is the short-form command record, with repeated reads and exploratory retries consolidated. Repository addresses are represented by the two public URLs supplied in the request.

### Setup and inspection commands

```bash
cd /dev/shm
bash --norc -i
unset HISTFILE
export HOME=/dev/shm TMPDIR=/dev/shm PYTHONDONTWRITEBYTECODE=1
stty -echo

git clone -q --filter=blob:none --no-checkout "$TMLE_URL" tmle
cd tmle
git fetch -q origin claude/project-thread-qairtg main
git sparse-checkout init --no-cone
printf '/*\n!/tests/canonical/*/\n' > .git/info/sparse-checkout
git checkout -q 6952f661ae6d8b0b6873f5a4f42d0ef9e3e666c3
git worktree add -q ../base d613cd90310e1883208dbb7e6d01e149f9533ba4

cd /dev/shm
git clone -q --filter=blob:none --no-checkout "$PLANS_URL" plans
cd plans
git checkout -q f86d06edc967313e4a785abb126b4ea643e98a4c -- \
  rows/X340/{plan.md,scope.md,evidence,evidence-review,independent-plan-review{,-check,-repeat,-repeat-check,-repeat-2,-repeat-2-check}.md}

cd /dev/shm/tmle
export GIT_PAGER=cat OPENBLAS_NUM_THREADS=1
export PYTHONPATH=src:../deps:.
p=../plans/rows/X340
l=src/cleverly/longitudinal
i=src/cleverly/inference/influence.py
r=src/cleverly/inference/results.py
u=tests/unit/test_cumulative_bound_omission_reach.py
d=tests/unit/test_cumulative_bound_omission_design.py
s=tests/studies/cumulative_bound_omission

pwd
df -h /dev/shm
git rev-parse HEAD
git -C ../base rev-parse HEAD
git status --short
git diff --stat d613cd9...6952f66
git diff --name-only d613cd9...6952f66
git diff d613cd9...6952f66 -- "$l"
git diff d613cd9...6952f66 -- "$l/sequential.py"
git diff d613cd9...6952f66 -- "$l/estimator.py"
git diff d613cd9...6952f66 -- "$i" "$r"
git diff --stat d613cd9...6952f66 -- \
  "$l"/{_omission,estimator,sequential}.py "$i" "$r" "$u" "$s"*.py

grep -n '^#' "$p/plan.md"
sed -n '49,329p' "$p/plan.md"
head -24 "$p/scope.md"
grep -nE 'reach|mass|pilot|K4|B1|raw|upper|cluster|^#' \
  "$p"/independent-plan-review*.md
find "$p/evidence" "$p/evidence-review" -name '*.py'
grep -nE 'def |0.65|level' "$p/evidence/cellp.py" \
  "$p/evidence-review"/{quiet_laws,reach_sizes,reach_variants}.py

wc -l "$s"*.py "$u"
# Source navigation and selected line-range reads with
# grep -n/-A, sed -n, nl -ba, head, tail, awk and cut:
# $l/{_omission,sequential,estimator,regimen,data}.py
# src/cleverly/inference/{influence,results,cluster,delta}.py
# src/cleverly/{_inference_status,estimators/serialize}.py
# $u, $d, tests/unit/test_cumulative_bound_omission*.py
# tests/studies/cumulative_bound_omission*.py
# tests/studies/_cumulative_bound_omission_law.py
# tests/studies/few_cluster_longitudinal_designs.py
# tests/discrete_law_hazard_time_varying.py

grep -A14 '^dependencies' pyproject.toml
python -V
python -c 'import numpy,pandas,scipy,sklearn'
python -c 'import sklearn; print(sklearn.__version__); import cleverly'
python -m pip install -q --target ../deps --no-deps narwhals
python -m pip install -q --target ../deps --no-deps cloudpickle
python -c 'from tests.unit import test_cumulative_bound_omission_reach'
python -c 'from tests.studies import cumulative_bound_omission_pilot'
```

### Probe 1 — paired fits and hand reconstruction

I extracted only the fixture definitions and their imports from the new test file. The line numbers below refer to the reviewed change.

```bash
sed -n '13,21p;23,24p;35,36p;38p;42,128p;505,537p' "$u" >../f
sed -n '129,236p' "$u" >>../f
```

The appended Python was equivalent to:

```python
import hashlib

for k in ("ltmle", "weighted", "sdr", "folds",
          "sdr_folds", "hazard", "iterated"):
    r = _rare_arm(k) if k in ("hazard", "iterated") else _fitted(k)
    h = hashlib.sha256()
    for e in r.estimates.values():
        for x in (e.psi, e.plugin_std_error, e.influence_curve):
            h.update(np.asarray(x).tobytes())
    print(k, h.hexdigest()[:12])
    if hasattr(next(iter(r.estimates.values())), "bound_ratio"):
        if k in ("ltmle", "weighted", "sdr"):
            print(max(abs(_filed(r, a) - _rebuilt(r, a))
                      for a in PLANS))
        else:
            print([(e.bound_ratio, e.omission_reach, e.inference)
                   for e in list(r.estimates.values())[:2]])
```

```bash
for v in tmle base; do
  PYTHONPATH=../$v/src:../deps:. python ../f >../$v.out 2>&1
done
cat ../{tmle,base}.out
```

### Probe 2 — study gates and pilot decisions

This extracts the arithmetic and decision functions. It does not call a draw, fit, driver or pilot runner.

```python
from __future__ import annotations
import sys, math
import numpy as np
import pandas as pd
from dataclasses import dataclass, field
from scipy.optimize import brentq
from scipy.stats import norm
from cleverly.utils.quantiles import beta_quantile

def read(suffix, first, last):
    path = "tests/studies/cumulative_bound_omission" + suffix + ".py"
    exec("".join(open(path).readlines()[first-1:last]), globals())

read("", 76, 125)
read("", 459, 661)
study = sys.modules["__main__"]
read("_pilot", 44, 51)
read("_pilot", 151, 191)

cases = [
    ("k4", "kept", 4000, 4000, 0, 3760, 3760),
    ("b1", "price", 30000, 11100, 9990, 10092, 28920),
    ("p1", "clipped", 6000, 0, 0, 2850, 5760),
]
for name, role, n, shown, added, hits, ref in cases:
    CELLS = {name: Cell(name, role, "", 1, 1, "",
             floor=.90 if name == "k4" else .925,
             old_line=name == "p1")}
    j = np.arange(n)
    b = pd.DataFrame(dict(
        cell=name, arm="bounded", replicate=j,
        ratio=np.where((j < added) | (j >= shown), .8, 1.),
        reach=np.where(j < shown, .4, .8),
        withheld=(j >= shown).astype(int),
        covered=((j >= shown-hits) if name == "b1"
                 else (j < hits)).astype(int),
        clipped=.01))
    if name == "p1":
        b.reach = .01
    rows = pd.concat([b, b.assign(
        arm="open", covered=(j < ref).astype(int))])
    print(name, decisions(rows).decision.tolist())
    print(gate_table(rows)[["gate", "verdict", "reading"]])
```

I also tried smaller synthetic B1 and P1 records while developing this probe. The final numbers above use their full declared sizes.

### Probe 3 — raw-zero mutation, save/load, refit and band

The common fixture preamble for this and the remaining probes was made from probe 1 without its execution loop, plus the following definitions.

```bash
sed '/^import hashlib/,$d' ../f >../m
sed -n '344,416p;853,864p' "$u" >>../m
```

```python
from cleverly.longitudinal import _omission as o
from cleverly.estimators.serialize import load

warnings.simplefilter("ignore")
original = o.residual_size
r = _zero_beside_others()
r.save("../saved")
for a in (r, load("../saved"), r.estimator.refit(r.data)):
    print(a[CONTRAST].inference, a[CONTRAST].omission_reach)

for j in [4, *range(20)]:
    for fn in (original, _without("zero")):
        o.residual_size = fn
        a = _one_node(_groups(j), .1, folds=5,
                      q_bounds=(-11., 11.))[CONTRAST]
        print(j, a.bound_ratio, a.omission_reach, a.inference)

for share in (.005, .2):
    for fn in (original, _without("zero")):
        o.residual_size = fn
        print(share, _stratum(share)[ALWAYS].omission_reach)

# For the band probe, set simultaneous=True in _one_node.
for j in (3, 4, 5):
    for fn in (original, _without("zero")):
        o.residual_size = fn
        x = _groups(4)
        x.loc[(x.W == 1) & (x.A == 1), "Y"] -= 2
        x.loc[(x.W >= 2) & (x.A == 1), "Y"] = j
        r = _one_node(x, .1, folds=5, q_bounds=(-11., 11.))
        a = r[ALWAYS]
        print(j, a.bound_ratio, a.omission_reach, a.inference,
              list(r.simultaneous.bands) if r.simultaneous else None)
o.residual_size = original
```

The exploratory version varied the replacement outcome from 1 through 10 before subtracting 2 from the other stratum. I also checked the contrast before isolating the level.

### Probe 4 — clustered comparison, derived contrast and warning

```python
from cleverly.inference.influence import influence_variance
from cleverly.longitudinal.estimator import _omission_text
from dataclasses import replace

warnings.simplefilter("ignore")
for weight in (25., 5.):
    for bound in (.1, .3, .7):
        t = _groups(4, 6000)
        t["id"] = np.arange(len(t)) // 100
        t["v"] = np.where(t.id == 1, weight, 1.)
        r = _one_node(t, bound, columns={"weights": "v", "id": "id"})
        for e in (r[ALWAYS], r[CONTRAST]):
            se = np.sqrt(influence_variance(
                e.influence_curve, r.data.cluster, r.data.weights))
            print(e.name, e.inference, e.psi, e.plugin_std_error,
                  e.plugin_interval, se)

        # Change only
        for names in ([ALWAYS, NEVER], [NEVER, ALWAYS]):
            d = r.contrast(lambda x: x[0]-x[1], names, name="d",
                           gradient=lambda x: np.array([1., -1.]))
            print(names, d.bound_ratio, d.omission_reach)
        print(_omission_text(replace(
            d, bound_ratio=.949, omission_reach=.651)))
```

The weight-25 exploration used all three bounds. The reported weight-5 comparison used .1. The comparison worktree ran only the shared fit and plug-in calculations.

The scratch scripts were assembled and adjusted with `cat` heredocs and `sed`, then run with the following short-form commands. Some runs were backgrounded in the same shell.

```bash
python ../g
python ../m
python ../z
python ../w
for v in tmle base; do
  PYTHONPATH=../$v/src:../deps:. python ../v
done
python ../w5
# Inspect captured output and job completion
cat ../log ../mo ../zo ../zo2 ../zo3 ../zo4 ../zo5
cat ../wo ../wo5 ../go ../*.v ../*.5
jobs
```

**Tools used:** shell execution and persistent-shell input/output only. No app, connector, browser, `gh`, external posting or push. No repository changes outside `/dev/shm`.