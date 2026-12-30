# X369 independent reading of plan rev 4

This reading ran without the installed library.

## Verdict — Do not build rev 4 as written

**2 blockers · 4 major · 2 minor**

The rev 3 split counterexample is excluded. The remaining problems concern the variance argument, the scope and display of the warning, and a public refit route. The decision to hold policies and warn near ties stands.

## 1. Independence of the folds

**No finding on the rev 3 blocker.** `plan.md:64–81`.

Conditional on an independently drawn split, the limiting \(L_i\) are independent centered cluster contributions. Consequently,

\[
\operatorname{Var}\left(\sum_i L_i\mid\text{split}\right)
=\sum_i E(L_i^2\mid\text{split}).
\]

This repairs the failed step. The remaining variance qualifications are in answer 2.

I repeated the sign example in `evidence-review/rev3/split.py:3–14`, adding equal-sized folds. Each cell uses 50,000 NumPy samples, seed 369. The figures are mean jackknife variance divided by empirical variance.

| Split | 400 clusters | 4,000 clusters |
|---|---:|---:|
| Random, ¼ and ¾ | 1.014 | 0.998 |
| Stratified by sign, ¼ and ¾ | 1.354 | 1.333 |
| Random, equal | 0.979 | 0.993 |
| Stratified by sign, equal | 0.981 | 0.993 |

With equal folds the two-fold average is exactly the grand mean, irrespective of the allocation. In this example the stratified jackknife is consistent too.

**Minor — Independence is stronger than necessary.** `plan.md:71,85`.

- Ordinary random splitting qualifies when the independent units are kept whole.
- Random grouping by cluster qualifies.
- Outcome- or treatment-stratified splitting falls outside the stated guarantee. Some such splits work. The blanket assertion that data-dependent allocation makes the variance wrong should say *can make it wrong*.

**No finding on the ordinary library draw.** `longitudinal/estimator.py:8016–20,12885–12950`, `learners/crossfit.py:1395–1404`. The grouped draw permutes distinct cluster labels without reading measurements or cluster sizes. The separate design-stratified route requires replicate weights, refused beside this jackknife. A single in-sample fold has no allocation issue and cannot fit this policy.

A caller supplying `frozen_folds` gets row-count, cluster-integrity and positive-mass checks, with no warning about allocation independence. The public refit returns experimental support with “This estimate was built outside a classified fit.” See `estimator.py:9917–31,11914–22,12864–84`, `_support.py:311–12`. The proposed technical documentation is the only guidance on this assumption. Multiple supplied draws present a separate problem in answer 6.

## 2. Weights, scores and the variance limit

**Blocker — The proof needs its variance scale outside the shortcut.** `plan.md:72,74–76,80–83`.

Write \(s_J^2=\sum_i E L_i^2\). The two primary conditions in (b) permit \(Js_J^2\to0\). For example, independent fair signs with \(L_i=\pm J^{-3/2}\) satisfy both exactly, with \(s_J^2=J^{-2}\).

The assumed squared deletion remainder \(o_P(J^{-1})\) can then exceed the entire variance. Cauchy–Schwarz cannot establish relative agreement of the fitted squares. Step 2 has the corresponding problem for the full error.

There is a second distinction within the same proof. A remainder \(o_P(J^{-1/2})\) establishes first-order equivalence in probability. It need not establish equivalence of actual variances. A remainder equal to one with probability \(1/J\) and zero otherwise satisfies that probability bound and has variance asymptotic to \(1/J\).

Require a nondegenerate scale throughout, or state the remainder and fitted-contribution conditions relative to \(s_J\). For the literal variance claim, require mean-square control of the full remainder. Alternatively, claim consistency for the variance of the asymptotic linear term.

**Major — The weight shortcut needs a population qualification.** `plan.md:60,66,72`.

For fixed masses, bounded cluster means, uniformly bounded fourth moments of the relevant training scores and bounded limiting coefficients, the proposed shortcut is sound. The useful calculation is

\[
\sum_i w_i^4\leq \max_i w_i^2\sum_i w_i^2=o(J^2).
\]

This controls concentration of the squares and the maximum contribution when \(s_J^2\) is bounded below by a constant times \(1/J\). Fourth moments are sufficient, stronger than necessary. They justify the shortcut. They do not independently justify replacing fitted scores with limiting scores.

For random masses, the observed checks alone are insufficient. Consider independent fair signs, no training term, and independent masses equal to \(J\) with probability \(J^{-2}\), otherwise one. Normalize to population mean one.

- With probability tending to one, every observed mass is ordinary. Both sample weight checks pass.
- The population second moment of mass tends to two.
- The observed sum of squared contributions divided by its expectation tends to one half.

The variance floor holds and scores are zero. This contradicts the shortcut, although the primary condition (b) correctly excludes the example. State the shortcut for fixed masses under suitable conditional centering, or add population tail control.

## 3. Covariate choices and the second table

**No finding on the eight numerical rows.** `plan.md:167–178`, `probes/output-modifier.txt:8–15,21`. Every reported coverage and SE/SD agrees with the stored output.

**Major — The interpretation exceeds the experiment.** `plan.md:31,97,167–180`, `independent-plan-read-rev3-check.md:13–15`.

`probes/modifier.py:13–21` uses Gaussian covariates and a continuous distribution at the limiting cut. Its `row70` threshold is the training mean plus 0.524 times the **known population standard deviation**. Calling that the training 70th percentile misdescribes the calculation.

The conclusion that a row-wise cut loses nothing is stated more generally than demonstrated. A moving mean can cross an atom and switch a substantial group.

I tested a two-row cluster example. Let \(Z\) be standard normal, with row covariates \(0,Z\). The first row has potential outcomes \(-2Z,2Z\), the second zero under either arm. Treat rows above the training mean of the covariate. The zero-valued rows switch together, and both population policies have value zero. The held calculation reduces to the fold-sign calculation, with an immaterial reversal of sign.

| Clusters | Held coverage | Mean SE / spread |
|---:|---:|---:|
| 100 | .872 | .725 |
| 300 | .866 | .716 |
| 1,000 | .869 | .716 |

Five folds, 50,000 samples per row, seed 369. These are analytical fold-mean simulations.

The favorable statement should be confined to cuts whose contributions settle in mean square, as (d) requires. The three-standard-error observation also belongs to the simulated designs. It is no general threshold. The training-mean row at 100 clusters actually gives identical reported coverage for main and held.

## 4. The sentence on ties

**Blocker — The proposed display change is incomplete.** `plan.md:220,238`.

Adding `POLICY_TIE` to `_APART_CONDITIONS` makes `support_conditions()` return it (`_support.py:490,527–532`). The estimate representation indexes a fixed dictionary for every returned condition (`inference/_summaries.py:231–237,272`). Without another entry, `repr(estimate)` raises `KeyError`.

The ordinary summary removes recognized conditions from the additional reason and prints the cluster note through dedicated code (`_summary/_estimates.py:186–188,431–476`). The new condition needs its own rendering path. T8 should exercise the representation and the actual summary.

**Major — The proposed scope fails the requested per-plan check.** `plan.md:220,238`.

| Estimate | Planned sentence |
|---|---|
| Classified fitted categorical plan | Yes |
| Contrast involving it | Yes |
| Fixed sibling | **Yes** |
| Entirely fixed fit | No |
| Public refit of fitted plan | **No** |

The fixed sibling and public refit exceptions are deliberate in rev 4. T8 explicitly preserves them.

`estimator.py:9178–88` computes one fitted-policy flag across all regimens. `_support.py:3238–43,3291,3342,5240–59` records treatment kinds and the fit-wide flag without associating the fitted node with its visit or estimate. That also leaves ambiguity for a dose policy alongside categorical visits.

Use the actual contributing plans and fitted visit kinds when attaching the qualification. Preserve the public refit's unclassified label while supplying the relevant caveat separately. Test a fixed-only contrast in a mixed fit too.

## 5. Cost of the convergence rule

**No finding on the reported count.** `plan.md:219`, `evidence-review/rev3/mixed.py:21–39`, `summary.txt:1–3`.

I independently matched the 50 stored main and patched records.

| Full fit | Samples | Previously available fixed intervals | Lost |
|---|---:|---:|---:|
| Converged | 35 | 26 | 16 |
| Unconverged | 15 | 13 | 13 |

Eleven of the first sixteen losses followed one failed deletion. All sixteen separate fixed fits recovered exactly the original standard errors and deletion values.

**Minor — Qualify the denominator and advice.** The 16/26 figure concerns converged full fits in one deliberately difficult design. State that qualification.

`estimator.py:3756–58` checks convergence across the whole result. `inference/cluster_jackknife.py:750–760` propagates a missing refit to every estimate reading it. The cost follows directly.

Fitting a plan alone is sensible for a standalone estimate affected by a sibling. It cannot restore a joint contrast, guarantee convergence, or establish coverage. The warning should say so. The trial `probes/converge.patch:9–18` does not yet contain the proposed advice.

## 6. Buildability and tests

**Major — Multiple supplied draws bypass the repeated-split refusal.** `plan.md:139–140,215–218`.

`estimator.py:8057–60,9810–24` checks configured `self.repeats`. The public refit can supply multiple frozen folds or seeds while that setting remains one (`12038–50,12864–97`).

The implementation then resolves additional policies, fits multiple draws, combines estimates by their median and calls the jackknife with only `draws[0]` (`9197–9212,9222–24,9254–56,9390–9407`). The proposed holding code would likewise receive only the first draw's plans. The variance can therefore concern another estimator.

Validate the realized draw count before policy resolution for this route. Test both frozen-fold and frozen-seed sequences.

The ordinary holding mechanism is implementable. `regimen.py:1759–63,1998–2009` preserves the resolved dynamic regimen in each fold. Narrow the `RegimenSpec` type before accessing `.plan`, as the trial patch already guards (`probes/held.patch:24–28`, `regimen.py:218–19,319,731`).

### Can each test fail?

`plan.md:227–240`.

| Test | Assessment |
|---|---|
| T1 | **No finding.** All four stored mutations break equality. Add the promised independent split and covariance assertions missing from `oracle.py:28–36`. |
| T2 | **No finding** if expected contrast variance is calculated independently from the hand-refit matrix. |
| T3 | **No finding** for hand-refit comparisons. Parallel and study comparisons detect route discrepancies but can share a serial defect. |
| T4 | **No finding** for its regression purpose. The call counter is needed to distinguish rechoosing an identical policy. |
| T5 | Reset the scripted call budget before public refit, including the deserialized copy. The stated lifetime limit of \(V\) otherwise rejects the intended new calls. |
| T6 | **No finding.** Count actual calls independently of preview and require successful refits. |
| T7 | Replay the original fold choices in hand deletions. Rechoosing can change convergence. Assert the full fit converges and the failure set is nonempty. Add a mixed-fit check for the new warning and sibling suppression. |
| T8 | Fails the requested scope and misses the rendering failure described above. |

`probes/output-oracle.txt:1–5` shows exact agreement for the trial patch and discrepancies of 1.1759, .4392, twenty failed refits, and .7270 under the four mutations. Those are stored results. The oracle script itself prints comparisons instead of asserting them.

## What I could not check

Both requested commits were present; both worktrees finished clean. The environment lacks `narwhals`, so importing the pinned library failed. No dependency was installed. I could run the independent NumPy experiments and recheck stored records, but could not execute the library, pending tests, type checker or display changes. I checked the modifier table against its source and saved output without regenerating the full experiment.

## Commands and tools

One persistent Bash session through `exec_command` and `write_stdin`. No other external tool. The following command inventory uses repository-relative names and substitutes `$REVIEW` for the requested working directory. Repeated source inspections are grouped by command and arguments.

<details>
<summary>Shell commands and numerical checks</summary>

```bash
bash --noprofile --norc -i
unset HISTFILE
export GIT_PAGER=cat
mkdir -p "$REVIEW"
cd "$REVIEW"
git clone -q --filter=blob:none --no-checkout https://github.com/esbraun/cleverly-tmle tmle
git -C tmle sparse-checkout set --no-cone '/*' '!/tests/canonical/'
git -C tmle checkout -q 3e2fe8ff77aef201fcbadd6e344bd4af0fd6205a
git clone -q --filter=blob:none --no-checkout https://github.com/esbraun/cleverly-beta-plans plans
git -C plans sparse-checkout set --no-cone '/rows/X369/'
git -C plans checkout -q b2857ffdaebdce8625680c096d0812eadfb7daa0
pwd
ls
git -C plans diff ba92594b..b2857ffd -- rows/X369/plan.md
p=plans/rows/X369
ls tmle
wc -l $p/*.md
nl -ba $p/plan.md | sed -n '65,185p'
c=tmle/src/cleverly
e=$c/longitudinal/estimator.py
x=$c/learners/crossfit.py
s=$c/_support.py
g=$c/longitudinal/regimen.py
r=$p/evidence-review/rev3
show(){ nl -ba "$1" | sed -n "$2"; }
cat $p/independent-plan-read-rev3*.md
show $p/plan.md '45,64p;219,264p'
show $p/plan.md '1,19p;210,218p'
cat $r/split.py
cat $r/fits.py
cat $p/evidence-review/repeat/mass.py
nl -ba $p/probes/modifier.py
nl -ba $p/probes/output-modifier.txt
cat $p/probes/{converge,held}.patch
cat $r/{mixed.py,summary.txt}
nl -ba $r/mixed.py | tail -28
cat $p/probes/output-oracle.txt
cat $r/summary.py
head -5 $r/mixed-{main,patch}.txt
nl -ba $p/probes/oracle.py
cat $r/short-patch.txt | head -8
nl -ba $p/evidence-review/repeat/convergence.py | head -90
cat $r/short.py | head -70
nl -ba $r/stress.py | head -60
show $p/probes/held.patch '24,29p'

grep -nE 'frozen_folds|make_folds|split_folds|draw_folds|stratif|group.*fold' $e $x
show $e '12860,12972p'
show $x '1355,1375p'
grep -nE 'psu|survey|split_plan|jackknife' $e | grep -E '^(7|8|9|12|13)'
show $e '8010,8026p;9917,9935p;10067,10085p;11984,12010p'
grep -nE 'len\(draws\)|draws\[0\]|self.repeats' $e
grep -nE 'split_plan|stratif|frozen_folds|random_partition' $c/estimators/tmle.py | tail -40
show $e '9175,9221p;9798,9858p;11908,11925p;12038,12055p'
grep -n 'draws =' $e
show $e '6886,6896p;9250,9278p'
git -C tmle rev-parse HEAD
git -C plans rev-parse HEAD
grep -nE 'fitted_policy|_cluster_condition|_APART_CONDITIONS|CLUSTER_POPULATION|def support_for|def for_estimate|mixed|categorical' $s
show $s '3215,3250p;3320,3365p'
show $s '510,527p;696,742p;4728,4756p;5240,5270p'
grep -nE 'FittedPolicy|fold_plans|class Plan|\.plan =|RegimenSpec' $g | head -65
grep -nE 'UNCLASSIFIED|support_for|classification' $c/inference/cluster_jackknife.py
show $g '1205,1248p;1746,1773p;1998,2010p'
grep -rnE 'without_cluster_condition|support_conditions\(|CLUSTER_POPULATION' $c --include='*.py' | head -50
show $s '3290,3316p'
grep -nE 'mixed|continuous|categorical' $c/interventions/fitted.py
show $e '8305,8359p;9290,9312p'
show $c/_summary/_estimates.py '174,194p;439,485p'
show $c/inference/_summaries.py '230,276p'
grep -rnE 'cluster_population|support_conditions' $c/longitudinal --include='*.py'
show $c/inference/cluster_jackknife.py '739,778p'
show $e '9325,9374p;10339,10359p'
grep -nE 'mypy|pyright' tmle/pyproject.toml
grep -nE 'def dumps|def loads' $c/*.py
show $e '9380,9409p'
grep -rnE '^def (dumps|loads)\(' $c --include='*.py'
grep -nE 'class Regimen|class DynamicRegimen|^    (plan|arms):' $g
show tmle/pyproject.toml '202,216p'
show $g '205,257p'
show $e '8051,8066p;8364,8397p;9219,9251p;9941,9984p'
grep -nE 'refit|pickle|callable' $c/estimators/serialize.py | head -24
grep -nE 'def .*jackknife|_jackknife\(' $e
grep -rn 'def median_estimates' $c
show $c/inference/influence.py '5834,5894p'
show $e '10412,10461p'
grep -nE 'def |FittedPolicy|joint|study' $p/probes/routes.py | tail -50
grep -n 'def .*\|@' $c/inference/cluster_jackknife.py | tail -20
git -C tmle status --short
git -C plans status --short
show $c/inference/cluster_jackknife.py '613,627p;778,807p'
show $s '527,533p'
grep -n 'class .*\|def .*' tmle/tests/unit/test_cluster_jackknife.py | tail -36
grep -n 'def .*\|_held' $p/probes/held.patch | head
grep -n 'n_folds\|folds\|seed' $r/rare.py | head
history | tail -35
history | head -22
show $x '1389,1411p'
show $e '3754,3759p'
grep -n 'UNCLASSIFIED\|outside a classified' $s
grep -n 'def .*\|^class ' $c/_summary/_estimates.py | head -26

python -B -c 'import numpy'
PYTHONPATH=tmle/src python -B -c 'import cleverly'
export PYTHONPATH=tmle/src OPENBLAS_NUM_THREADS=1
python -B -c 'import pandas,sklearn;from cleverly.longitudinal import LTMLE'
```

Split simulation:

```bash
python -B - <<'PY'
import numpy as np
r=np.random.default_rng(369)
for J in (400,4000):
 for n in (J//4,J//2):
  m=J-n
  a,b=r.binomial([n,m],.5,(50000,2)).T
  for strat in (False,True):
   if strat:a,b=np.rint((a+b)*n/J),a+b-np.rint((a+b)*n/J)
   x,y=2*a/n-1,2*b/m-1
   v=((x+y)/2).var()
   h=(1-1/J)/4*(n*(1-x*x)/(n-1)**2+m*(1-y*y)/(m-1)**2)
   print(J,n,strat,np.round([J*v,J*h.mean(),h.mean()/v],4))
PY
```

Row-cut simulation:

```bash
python -B - <<'PY'
import numpy as np
r=np.random.default_rng(369)
for J in (100,300,1000):
 k=J//5
 z=r.standard_normal((50000,5))*np.sqrt(k)
 s=np.where(z.sum(1,keepdims=True)-z<0,1,-1)
 err=(z*s).sum(1)/J
 se=np.sqrt((1-1/J)*r.chisquare(J-5,len(z)))/(5*(k-1))
 print(J,(abs(err)<1.96*se).mean(),se.mean()/err.std())
PY
```

Paired convergence records:

```bash
python -B - <<'PY'
from pathlib import Path
a,b=([x.split() for x in Path('plans/rows/X369/evidence-review/rev3/mixed-'+v+'.txt').read_text().splitlines()] for v in ('main','patch'))
for flag in ['True','False']:
 rows=[(m,p) for m,p in zip(a,b,strict=True) if m[1]==flag]
 assert all(m[:4]==p[:4] for m,p in rows)
 old=[(m,p) for m,p in rows if 'plugin' not in m[4]]
 lost=[(m,p) for m,p in old if 'plugin' in p[4]]
 print(flag,len(rows),len(old),len(lost),
       sum(m[2]=='1' for m,p in lost),
       sum(len(p)>6 and m[4]==p[5] and p[6]=='True'
           for m,p in lost))
PY
```

</details>
