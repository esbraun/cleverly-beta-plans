# X334 independent plan review, repeat

**Verdict — Keep the hold.** B3 is partly closed, B1 is closed, M4 is partly closed, the pre-bound ordering is open, and the revised limit argument is partly closed.

**Counts — 1 blocker, 3 major, 0 minor.**

| Amendment | Verdict | Principal reason |
|---|---|---|
| B3 — overlapping groups | Partly closed | The cancellation repair works, but the package pilot does not calculate the proposed supplement from the fitted records. |
| B1 — indistinguishable policies | Closed | No finding. The record-based branch and support label address the original ambiguity. |
| M4 — refits | Partly closed | The inventory is useful, but the first 200 replicates cannot settle the remaining replicates. |
| Pre-bound treatment chance | Open | The change can remove a previously effective supplement. |
| Limit argument | Partly closed | The stated positivity condition needs strengthening. |

## Findings

### 1. Blocker — The new ordering can erase protection that the previous ordering supplied

**Location** — Section 2, reach sets 1–3, T11, `hidden_variance.py:15–28`, `bounded_chance.py:10–23`.

**Input.** A plausible stochastic intervention with 6,000 observations and two subpopulations where the treatment mechanism is bounded below at .05.

| | First subpopulation | Second subpopulation |
|---|---:|---:|
| Rows | 600 | 500 |
| Treatment chance | .04 | .004 |
| Absolute policy gap | 1 | .2 |
| Treated observations | 24 | 2 |
| Treated outcomes | All zero | One zero, one event |
| Initial treated prediction | .04 | .04 |

The other 4,900 observations have no policy gap. A common initial prediction is plausible with a pooled outcome regression. The policy gaps can arise from comparing treatment of everyone against treatment probabilities of zero and .8 respectively.

**Result.** I evaluated the reference directly.

| Quantity | Previous bounded order | New pre-bound order |
|---|---:|---:|
| First subpopulation's ordering weight | 20 | 25 |
| Second subpopulation's ordering weight | 4 | 50 |
| Maximum reach | .01424736 | 0 |
| Added variance from this group | .0000520042 | 0 |

Previously, the first cut isolated 24 treated patients without an event. The amendment puts the two mixed-outcome patients first. Every eligible weight cut now contains both outcome values. The prediction cut cannot distinguish the subpopulations, and the full-weight cut is unavailable for this single discrete node.

This is a regression in precisely the case the supplement was introduced to address. The evidence in `bounded_chance.py` uses equal policy gaps throughout the affected subpopulations. It cannot detect this reversal.

The example establishes loss of the supplement on an achievable input. I did not estimate repeated-sampling coverage for this law.

**Confidence — High.**

**Smallest fix.** Retain both the bounded and pre-bound node-weight orders and take the largest reach across them. Add the example above to T11, including a mutation that removes the bounded order. Specify separately that the residual weights always use the bounded mechanism.

### 2. Major — The two-stochastic-policy pilot substitutes cell means for fitted records

**Location** — Section 2a.3, “A patient in two groups,” section 5 `two_stochastic`, `pilot_two_stochastic.py:19–30`.

**Input.** The proposed study cell itself, replicate zero. This is a real package fit using the supplied pilot.

The pilot fits outcome and pseudo-outcome regressions with continuous noise covariates. It subsequently constructs the supplement using empirical path means, sets each group's contribution from the final outcome residual alone, and supplies path-constant predictions. The proposed implementation requires the fitted predictions and the weighted residuals at every relevant node.

**Result.** I captured the pilot's internal quantities after the fit.

| Quantity | Value |
|---|---:|
| SD of the pilot's signed sum of group contributions | .01517870 |
| SD of the fitted difference influence curve | .01483653 |
| SD of their difference | .00325945 |
| Maximum absolute difference | .06736091 |
| Reported new SE factor on that replicate | 2.37331828 |

The two curves need not coincide generally because a fitted influence curve can also contain other terms. The numerical discrepancy matters here because the pilot explicitly constructs its credit from a different regression and omits intermediate residuals. It does not establish that the proposed fitted-record calculation produces the reported SE factor or the advertised 4,000-fit control results.

The independent vectorized search is substantially better evidence for the algebra. Its regression residuals are included, and its supplied reference comparison passed.

**Confidence — High** in the implementation discrepancy, medium in its impact on the reported coverage.

**Smallest fix.** Extract the actual fold-specific predictions and weighted residuals in the pilot, or remove the noise regressors and demonstrate that the fitted regressions equal the cell construction. Recheck the pilot and the control gates before treating their claimed separation as established.

### 3. Major — The 200-replicate stopping rule can miss a changed verdict

**Location** — Section 5, “Refits for the added variance,” first two bullets, `audit_groups.py:24–35`.

**Input.** A calibration group with 4,000 committed replicates, such as `canonical-categorical-ltmle/interval_calibration/dynamic__correctly_specified` in the supplied CSV. Consider a group just inside its calibration ceiling, with one additional covered truth resulting from a supplement after replicate 200.

This is a plausible boundary case. I am using illustrative coverage counts, without claiming these are that group's actual committed counts.

**Result.** The library's default calibration band ends at .98, with a 99% exact interval. The corresponding upper Clopper–Pearson endpoints are

| Covered | Upper endpoint | Ceiling verdict |
|---:|---:|---|
| 3,895 / 4,000 | .97981923 | Pass |
| 3,896 / 4,000 | .98003870 | Fail |

One newly covered replicate suffices. The first 200 can have no supplement and pass every proposed width check while the other 3,800 contain that replicate.

Even if the replicates were inspected in a uniformly random order, a single decisive replicate would have a 95% chance of escaping the screen. The proposed fixed prefix supplies no stronger guarantee.

The CSV's smallest-factor calculation also applies a common symmetric multiplier to every replicate. It does not establish a bound on selective widening of the actual skew intervals.

**Confidence — High.**

**Smallest fix.** For each potentially affected group, calculate the remaining margin to its actual verdict in counts. Stop only when a deterministic bound on the unexamined replicates cannot exhaust that margin. Otherwise refit all replicates. The first 200 remain useful for prioritizing the work.

### 4. Major — Pointwise positivity does not imply the asserted uniform cut bound

**Location** — Section 2, “What follows,” item 2, amended pre-bound order.

**Input.** A fixed observational law with a continuous covariate \(X\) uniform on \((0,1)\), treatment chance \(g(X)=X\), unit observation weights, a constant treated outcome of zero and a nondegenerate control outcome. Compare treatment of everyone with a stochastic policy that treats half the population independently.

The treatment mechanism can be bounded in the curve. The new order still reads the true pre-bound chance. This is a familiar weak-overlap example.

**Result.** The treated group's order is proportional to \(1/X\). Consider the prefix \(X\le n^{-1/2}\).

- Its expected number of units is \(\sqrt n\).
- Its expected number of treated followers is \(1/2\).
- Its probability of containing no treated follower tends to \(e^{-1/2}=.60653\).

The last calculation follows from

\[
P(X\le n^{-1/2}, A=1)=\int_0^{1/\sqrt n}x\,dx=\frac1{2n}.
\]

On the empty-follower event, this cut has reach of order \(n^{-1/2}\), even though the order is an ordinary fixed covariate function, the outcomes are bounded and the difference has positive influence-curve variance. Its squared reach is of order \(1/n\). The asserted \(O(\log^2 n/n^2)\) conclusion does not follow.

In particular, bounding the estimated mechanism for the curve does not bound the true probability of becoming a follower away from zero.

If “positivity” already means a **uniform** lower bound on all relevant true follower probabilities, the example falls outside that meaning. The amendment needs to say so. For the longitudinal and continuous-treatment extensions, it also needs the corresponding bounded mass and full-weight assumptions.

**Confidence — High** in the counterexample under pointwise positivity.

**Smallest fix.** State uniform overlap for eligible followers, including observation and continuation probabilities, bounded relevant density ratios and masses, and the fixed-complexity or suitable fixed-fold conditions for the orders. Restrict the rate claim to those conditions.

## What I checked and found sound

- **B1 — No finding.** The amended branch reads policy records independently of variance. The no-gap label also applies to clustered fits. T9 distinguishes exact agreement, negligible tilt, one differing row and a genuinely different event-free group. This closes the specified design defect.
- **B3 algebra — No finding.** The per-unit factor ensures \(\sum_g f_i e_{ig}^2\le t_i^2\). It handles cancellation before credit is assigned. Adding node-level standard errors is conservative for unknown cross-node covariance of the supplemental parts.
- **T11 cancellation example — No finding.** Running the reference produced a zero curve weight on path `(1,1)`, added variance `.00008179`, and `.00004082` with plain squares and one sum.
- **Covariate-between-nodes calculation — No finding.** The supplied short reference comparison reported a largest relative discrepancy of `4.7e-13`.
- **M4 inventory — No finding on the counts.** I reproduced 549 groups, 331 recorded median correlations above .3, 97 potentially changing groups, and 35 affected studies. Two affected groups have missing median correlations. Counting only complete CSV rows would incorrectly give 34 studies.
- **Pre-bound order — No finding for its intended equal-gap use.** It separates chances previously tied by the mechanism bound. The regression is the replacement of the earlier order when gaps vary.

## What I could not check

No implementation of the amended library behavior exists at the specified commit. I could not verify actual record propagation, support-label rendering, interval inversion, or the resulting end-to-end study verdicts. I did not run test suites, coverage studies, the full audit or the 4,000-fit pilot. The single package fit and the short reference comparison are probes.

The hold should remain until the ordering regression is fixed and the evidence and refit gaps are addressed.

## Commits and material read

- Library `0c2e4d0b10d18cfe5c62e57d4531848690a5d936`.
- Plan amendment `3edd4ebb` → `189f025f511e25db638bf1215ec68ed6417f7245`.
- I read the specified amendment diff, the amended evidence and relevant adjacent definitions, and library source needed to interpret the audit and fit. I did not open other reviews, plan-review files or progress files.

## Commands and tools

One persistent Bash shell, Git, standard shell utilities and Python. Missing dependencies were installed under `/dev/shm`. No app, connector, browser, `gh`, test suite, study run, push or post was used.

Below is the command list in short form, with repeated inspection commands consolidated and the probe scripts reproduced.

### Setup and inspection

```bash
cd /dev/shm
HISTFILE=/dev/null bash --noprofile --norc -i
stty -echo
export TMPDIR=/dev/shm PYTHONDONTWRITEBYTECODE=1
export GIT_PAGER=cat GIT_TERMINAL_PROMPT=0

git clone -q --filter=blob:none --no-checkout \
  https://github.com/esbraun/cleverly-tmle.git tmle
cd tmle
git fetch -q origin main
git sparse-checkout init --no-cone
printf '/*\n!/tests/canonical/*/\n' > .git/info/sparse-checkout
git checkout -q 0c2e4d0b10d18cfe5c62e57d4531848690a5d936

cd /dev/shm
git clone -q --filter=blob:none --no-checkout \
  https://github.com/esbraun/cleverly-beta-plans.git plans
cd plans
git checkout -q 189f025f511e25db638bf1215ec68ed6417f7245 -- \
  rows/X334/{plan.md,scope.md,evidence,evidence-review,independent-plan-review.md,independent-plan-review-check.md}

git diff --stat 3edd4ebb 189f025f -- rows/X334/plan.md rows/X334/evidence
pwd
df -h .
git diff 3edd4ebb 189f025f -- rows/X334/plan.md rows/X334/evidence \
  > /dev/shm/d
grep '^diff\|^@@' /dev/shm/d | tail -70
cd rows/X334/evidence
sed -n '/^diff .*plan.md/,$p' /dev/shm/d | grep '^+'
cat hidden_variance.py audit_groups.py bounded_chance.py \
  nodes_covariate.py pilot_two_stochastic.py
cat -n hidden_variance.py
head -4 audit-groups.csv
sed -n '21,31p;60,81p;294,302p;365,375p' ../plan.md
grep -n 'tilt\|no gap' ../plan.md | grep -E 'T9|1e-1' | cut -c1-350
grep -n 'without discrete\|no discrete\|continuous treatment' \
  ../plan.md | cut -c1-400
grep 'mtp-pricing' audit-groups.csv | head
grep 'interval_calibration' audit-groups.csv | grep ',1.250,' | head -3
grep '1.25,' audit-groups.csv | head
awk -F, '$4!=""{print $1}' audit-groups.csv | sort | uniq -c

# Short aliases here for the absolute paths used in the shell
L=/dev/shm/tmle
A=$L/tests/studies/evidence
C=$L/src/cleverly
ls "$L"
grep -A18 '^dependencies' "$L/pyproject.toml"
grep -nE 'def |power|calibration' "$A/asymmetric_audit.py" | head -55
sed -n '639,680p;923,940p' "$A/asymmetric_audit.py"
grep -n 'calibration\|ceiling' "$A/registry.py" | head
sed -n '38,61p' "$A/registry.py"
grep 'confidence_level:' "$A/registry.py" | head
grep -n 'calibration_coverage' "$A"/*.py | head
grep -n 'influence_curve\|class Estimate' "$C/estimators/base.py" | head
grep -n 'class DynamicRegimen\|class Rule\|class Deterministic' \
  "$C"/{longitudinal,interventions}/*.py | head
sed -n '258,295p' "$C/longitudinal/regimen.py"
grep -n 'continuous\|density ratio' "$C/interventions/base.py" | head -20
grep -n 'continuous\|density ratio' "$C/longitudinal/estimator.py" | head -16

python hidden_variance.py
python nodes_covariate.py check
export PYTHONPATH=/dev/shm/tmle/src OPENBLAS_NUM_THREADS=1
export PYTHONPATH=$PYTHONPATH:/dev/shm/deps
python -m pip install -q --no-cache-dir --disable-pip-version-check \
  --target /dev/shm/deps --no-deps narwhals
python -c 'import cleverly'
python -m pip install -q --no-cache-dir --disable-pip-version-check \
  --target /dev/shm/deps --no-deps cloudpickle
```

### Probe 1 — Ordering regression

Two short Python invocations, combined here.

```python
from hidden_variance import *

n = 6000
m = np.repeat([1., .2, 0], [600, 500, 4900])
g = np.repeat([.04, .004, .5], [600, 500, 4900])
y = np.full(n, np.nan)
y[:24] = 0
y[600:602] = [0, 1]

for free in (None, g):
    args = dict(mass=m, g=np.maximum(g, .05), y=y,
                Q=np.full(n, .04), free=free)
    print(group_reach(**args, n=n))
    print(added([dict(node=1, sign=1,
        e=m/.05*np.nan_to_num(y-.04), **args)], n))
```

### Probe 2 — Package pilot

I used `cat > /dev/shm/p`, `python < /dev/shm/p`, `sed -i` to remove the preliminary `print(vars(e).keys())`, `cat >> /dev/shm/p`, and `sed -n '1,38p' /dev/shm/p`. The initial import attempts identified the two missing dependencies.

```python
import pilot_two_stochastic as p, sys
import numpy as np

def capture(f, event, arg):
    if f.f_code == p.one.__code__ and event == 'return':
        globals().update(f.f_locals)

sys.setprofile(capture)
print(p.one(0))
sys.setprofile(None)
print(yb, R, np.std(t), np.std(e.influence_curve),
      np.std(e.influence_curve-t),
      np.max(abs(e.influence_curve-t)))
```

### Probe 3 — Audit inventory

```python
import pandas as pd

d = pd.read_csv("audit-groups.csv")
print(d.smallest_factor.value_counts(dropna=False))
print(d.dropna().study.nunique())
print(d.dropna().sort_values("smallest_factor")
      .head(10).to_string(index=False))
t = d[d.smallest_factor.notna()]
print(len(t), t.study.nunique(), d.median_r.isna().sum(),
      (d.median_r > .3).sum())
print(t[t.median_r.isna()].head())
```

### Probe 4 — Calibration boundary

```python
from scipy.stats import beta

for c in [.95, .99]:
    k = max(i for i in range(3800, 3921)
            if beta.ppf((1+c)/2, i+1, 4000-i) <= .98)
    print(c, k, [beta.ppf((1+c)/2, j+1, 4000-j)
                 for j in [k, k+1]])
```

The limit counterexample was calculated analytically.