# X340 independent plan review, second repeat

## Verdict

**No blocker. One major finding and one minor finding.** The four-RMS definition closes the confirmed blocker. The revised variance bound is still false, even for one visit. Test 13 needs a more precise witness for one of its controls.

I would correct those two points before implementation. Neither finding requires changing the reach or its threshold.

## Findings

### Blocker — no finding

**Section 2, `plan.md:61–68`. High confidence.**

The four root mean squares agree with `evidence-review/reach_sizes.py` and the `full` calculation in `random_folds.py`. In particular, positive clipped probabilities continue to contribute when a follower has a raw zero. The observation weight and policy numerator belong in all four calculations.

I reproduced the original witness and tested a separate five-fold draw.

| Contrast | R | Rev 14 C | Rev 15 C | Rev 15 decision |
|---|---:|---:|---:|---|
| Original quiet follower, fitted probability .00004 | .183 | .343 | 5.505 | Withhold |
| Five folds, three raw-zero followers | 0 | .1686 | .6877 | Withhold |

The first contrast estimates .00124766 against truth .00199568. Its interval [.00096222, .00154631] misses. The fourth RMS catches it.

The second draw has ten additional followers with positive clipped probabilities. The second RMS catches it even with the fourth present.

### Major — the effective count does not establish the stated variance bound

**Section 2, `plan.md:84`. High confidence. Confirmed by a library fit.**

One visit, 1,000 independent rows, ten treated, alternating binary outcomes, constant fitted treatment probability .008, lower bound .01, constant outcome regression .5. The treatment learner deliberately supplies a probability slightly below the empirical .010.

| Quantity | Value |
|---|---:|
| Reported SE | .15819300 |
| Raw-weight SE | .19774125 |
| Actual SE ratio | **1.250000** |
| R | .800000 |
| C | .632139 |
| Effective k | 10 |
| Claimed upper limit | **1.199900** |

The estimate receives an interval under rev 15. Its raw-weight SE exceeds the claimed upper limit.

The problem is the substitution of the reach's mass for the followers' omitted weight. In this example,

\[
m=1-.008/.01=.20,\qquad
\frac{\sum_i o_i}{n}=\frac{10(125-100)}{1000}=.25.
\]

Cauchy–Schwarz does give

\[
\sum_i o_i^2e_i^2
\leq \max_i o_i\sum_i o_ie_i^2.
\]

It supplies no inequality making .25 at most .20. The earlier check explicitly conditioned its successful numerical verification on the mass being at least the followers' own (`independent-plan-review-repeat-check.md:72`). Rev 15 omits that condition.

There are two further qualifications. Independent-row `influence_variance` uses `ddof=1`, so even the original witness gives 1.2500 against 1.2499. Clustered inference uses a delete-one-cluster jackknife with cluster-specific centring and denominators (`src/cleverly/inference/cluster.py:429–459`). Effective cluster counts alone do not supply that proof. A raw-zero follower also makes the ordinary finite omitted-weight argument unavailable.

**Smallest fix.** Remove the unconditional bound and its implied coverage guarantee. If retaining the derivation, restrict it to one visit, positive raw probabilities and independent rows, and use the actual omitted follower mass. For the ordinary unweighted case, with \(M=\sum_i o_i/n\),

\[
\frac{SE_{\rm raw}}{SE_b}
\leq
1+\sqrt{\frac n{n-1}}\,
\frac{M s}{SE_b\sqrt{k}}.
\]

Substitution of the plan's \(C\) requires \(M\leq m\). Leave clustered fits out until separately derived. No decision code needs changing.

### Minor — test 13 under-specifies its raw-zero witness

**`plan.md:220,237`. High confidence.**

The original frame necessarily fails the control that removes the fourth RMS. The five-fold instruction does not uniquely select a draw that fails the other control.

With the stated 20,000 rows, five folds, four thin groups, \(D=4\), bound .1 and the remaining `quiet_laws.py` defaults, draw 0 gives \(R=0\), rev 14 \(C=1.1378\), full \(C=3.8052\). Both withhold. Merely requiring a raw zero and a withheld interval is insufficient.

I found a discriminating draw using the same generator.

| Input | Value |
|---|---|
| Law, rows, bound, folds | `groups`, 20000, .1, 5 |
| Parameters | `thin=4 D=4 p1=.006 g1=.065 p2=.004 g2=.05` |
| Generator seed | `[344,4]` |
| Followers with raw zero / positive clipped probability | 3 / 10 |
| Rev 14 C | .1686 |
| C dropping only RMS 2 when a zero exists | **.6003** |
| Full C | **.6877** |

**Smallest fix.** Pin this draw or another verified equivalent. Assert that the specified mutant gives \(C<.65\) and the correct calculation gives \(C\geq.65\), with \(R<.95\). Keep the original frame as the independent control for RMS 4.

## Independent random-fold check

New seed **93847**, 6,000 laws per fold count, 400 draws per law. The check's figures pool 12,000 laws per fold count. I used its script and filters unchanged.

Each entry is **previous check / new run**.

| Folds | Rule | Shown | Laws under .90 | Laws under .85 | Laws losing over 5% of good draws |
|---:|---|---:|---:|---:|---:|
| 5 | 5% line | .996 / .996 | .298 / .3024 | .255 / .2631 | .003 / .002 |
| 5 | Ratio alone | .145 / .148 | .004 / .0020 | .000 / .0000 | .651 / .644 |
| 5 | Rev 14 | .485 / .486 | .024 / .0229 | .012 / .0126 | .332 / .319 |
| 5 | Rev 15 | .452 / .453 | .003 / .0037 | .000 / .0009 | .360 / .344 |
| 10 | 5% line | .997 / .997 | .298 / .2921 | .254 / .2477 | .004 / .004 |
| 10 | Ratio alone | .162 / .161 | .003 / .0018 | .000 / .0007 | .649 / .653 |
| 10 | Rev 14 | .500 / .500 | .021 / .0225 | .011 / .0095 | .314 / .325 |
| 10 | Rev 15 | .469 / .469 | .003 / .0027 | .000 / .0000 | .340 / .347 |

The unclipped coverage filter retained 5,277 and 5,302 laws respectively. Raw zeros occurred in .649 and .622 of their draws.

For the intervals added by rev 15:

| Folds | Eligible laws | Mean coverage | 5th percentile | 1st percentile |
|---:|---:|---:|---:|---:|
| Previous check, pooled | — | .978 | .940 | .920 |
| 5 | 3,142 | .978 | .940 | .921 |
| 10 | 3,205 | .977 | .937 | .916 |

The new run supports the reported improvement. Its five-fold worst eligible shown coverage is .833, so the earlier rounded .000 under .85 should not be interpreted as impossibility. This is a one-visit formula probe, with an in-sample unclipped comparator. I draw no conclusion about whether coverage near .90 is acceptable.

## Remaining questions

**Routes filing infinity — no finding. High confidence in the specification.** Sections 2 and 3, `plan.md:74–78,184`, exclude continuous doses, trims, separable targets, upper clipping and unavailable arm-specific retention. The nonzero-slope propagation is explicit. The pooled and declared branches bypass the ordinary per-arm prediction path (`sequential.py:2015–2053,2083–2095`). The joint learner refuses stochastic policies (`joint.py:1018–1037`).

I reproduced the pooled witness. Both retention routes have .2 on 800 rows and 1 on 39,200 rows, with \(R=.328113\). The observed record cannot distinguish them. The new instruction to inspect the route resolves that ambiguity. The reach is still unimplemented, so actual filing of infinity remains an implementation test.

**Pilot rule (c) — no finding. High confidence.** `plan.md:316` distinguishes K1–K3 and E at .92 from K4, B1 and K4's added draws at .90. Both outcomes are attainable. For example, with 1,000 eligible shown draws, 919 successes reopen K1 and 920 clear this condition. For K4, 899 reopen it and 900 clear this condition, subject independently to its added-draw reading.

**End rule — no finding. Moderate confidence.** Section 2a question 4, `plan.md:142`, is capable of terminating the reach. A confirmed blocker reproduced under the specified four-RMS calculation ends it. A program that replaces the positive-probability RMS when a zero exists demonstrably departs from that calculation and can be corrected.

The distinction is defensible. Its practical safeguard is an independent reconstruction from the frame and predictions. If that reconstruction reproduces a blocker, changing the definition to repair it would violate the end rule. The variance error above concerns an unused explanatory inequality and does not establish another blocker in the reach itself.

## Commits, tools and commands

**Commits read**

- Library `ad6f53f6e1df8fdbcc6bd009e144f0a159d57e1c`
- Plan baseline `1370affb6a197ef6f1a1165c628e2295320a8e5c`
- Plan revision `1f367c783b22bd8a027df521a54709c27e32a9b9`

**Tools.** One persistent Bash shell through `exec_command` and `write_stdin`. Git, Python, pip, grep, sed, cat, cut, head, tail, ls and Bash builtins. No app, connector, browser, `gh`, test suite or study runner. No push or post. Missing `narwhals` and `cloudpickle` were installed under `/dev/shm`.

**Command log**, with repeated reads grouped and repository URLs abbreviated to their supplied names.

```bash
HISTFILE=/dev/null bash --noprofile --norc -i
export TMPDIR=/dev/shm PYTHONDONTWRITEBYTECODE=1 GIT_PAGER=cat OPENBLAS_NUM_THREADS=1
cd /dev/shm
git clone -q --filter=blob:none --no-checkout "$LIBRARY_URL" tmle
cd tmle
git fetch -q origin claude/project-thread-qairtg
git sparse-checkout init --no-cone
printf '/*\n!/tests/canonical/*/\n' > .git/info/sparse-checkout
git checkout -q ad6f53f6e1df8fdbcc6bd009e144f0a159d57e1c
cd /dev/shm
git clone -q --filter=blob:none --no-checkout "$PLANS_URL" plans
cd plans
git checkout -q 1f367c783b22bd8a027df521a54709c27e32a9b9 -- \
 rows/X340/{plan.md,scope.md,evidence,evidence-review,plan-remediation-12.md,independent-plan-review-repeat.md,independent-plan-review-repeat-check.md}
git diff 1370affb 1f367c78 -- rows/X340/plan.md
cd rows/X340
cat evidence-review/random_folds.py
grep -inE 'fold|seed|draw' independent-plan-review-repeat-check.md
for f in 5 10; do python evidence-review/random_folds.py 6000 93847 $f & done

# C and E below abbreviate the repeated paths.
C=independent-plan-review-repeat-check.md
E=evidence-review
sed -n '92,102p;74,81p' "$C"
sed -n '139p' plan.md
cat $E/{reach_sizes,witness}.py
git diff -U0 1370affb 1f367c78 -- plan.md |
 grep -E '^@@|^\+.*pool' | cut -c1-500
sed -n '74p;142p;184p;223p' plan.md
cat $E/quiet_laws.py
export PYTHONPATH=/dev/shm/tmle/src:/dev/shm/tmle:evidence-review
python $E/witness.py | cut -c1-200
grep -A35 '^def influence_variance' /dev/shm/tmle/src/cleverly/inference/influence.py
T=/dev/shm/tmle
L=$T/src/cleverly
grep -A14 '^dependencies' $T/pyproject.toml
grep -rn '^def influence_variance' $L
sed -n '26,31p;68,73p' "$C"
ls $E | grep quiet
export PYTHONPATH=/dev/shm/deps:$PYTHONPATH
python -m pip install -q --no-cache-dir --target /dev/shm/deps narwhals
sed -n '429,470p' $L/inference/cluster.py
grep -nE 'p1=|g1=|thin=|\.0[0-9]' "$C" | head -8
python $E/witness.py | cut -c1-220
sed -n '24p' "$C"
grep -rh 'groups 20000' $E | head -5
S=$L/longitudinal/sequential.py
grep -nE 'pool|_retention_factor' $S | tail -25
python -m pip install -q --no-cache-dir --target /dev/shm/deps cloudpickle
python $E/witness.py | cut -c1-220
grep -nE 'groups|thin|p1' plan-remediation-12.md
sed -n '2618,2667p' $S
jobs
sed -n '220,221p' plan.md
ls $E
grep -nE 'thin|g1|p1' "$C" | cut -c1-180
```

**Five-fold probe and mutant**, including the exploratory draws.

```bash
cat > /dev/shm/q.py <<'PY'
exec(open("evidence-review/quiet_laws.py").read().split("rows = [];")[0])
for i in range(M):
 d=pd.DataFrame(draw(np.random.default_rng([344,i])))
 r=fit(d,(float(lo),1.))
 f={x.regimen.label:x for x in r.fits.values()}
 n=next(n for n in r.estimates if "vs" in n)
 v=reaches(r,{n:[(f["always"],1),(f["never"],-1)]})[n]
 print(i,r[n].bound_ratio,*(round(v[j],4)
       for j in ("rev14","plain","full")),flush=True)
PY
python /dev/shm/q.py groups 20000 .1 5 4 thin=4 D=4
python /dev/shm/q.py groups 20000 .1 5 6 thin=4 D=4 \
 p1=.01 g1=.04 p2=.003 g2=.06
sed -e '/^        a = z | c/a\        if a.any() and z.any(): plain = np.sum((W * nt * e2)[a]) / (W * nt)[a].sum()' \
 $E/reach_sizes.py > /dev/shm/reach_sizes.py
python /dev/shm/q.py groups 20000 .1 5 12 thin=4 D=4 \
 p1=.006 g1=.065 p2=.004 g2=.05
grep -nE '_retention_factor|pooled_censoring|pooled_competing' $S
```

**Variance arithmetic and remaining route inspection.**

```bash
python - <<'PY'
from math import sqrt
for g in [.009,.008]:
 C=(1-g/.01)*sqrt(1000*999)/100/sqrt(10)
 print(C,1+C/sqrt(10),.01/g)
PY
sed -n '2023,2068p;2082,2116p' $S
cat plan-remediation-12.md | head -18
history | cut -c1-88 | tail -60
grep -nE 'supplied=|supplied:|Supplied|tilted_censoring' \
 $L/longitudinal/{sequential,estimator,joint}.py |
 sed "s|$L/longitudinal/||" | head -45
grep -inE 'policy|stochastic' $L/longitudinal/joint.py | head -12
git rev-parse 1370affb 1f367c78
cat $E/witness_learners.py
sed -n '1858,1878p;2015,2026p' $S
sed 's/range(M)/[4]/; / v=reaches/i\
 x=f["always"]; a=x.cumulative_unbounded[:,0][x.steps[0].trained_on]; print(sum(a==0),sum((a>0)\&(a<.1)))' \
 /dev/shm/q.py | PYTHONPATH=/dev/shm:$PYTHONPATH \
 python - groups 20000 .1 5 1 thin=4 D=4 \
 p1=.006 g1=.065 p2=.004 g2=.05
```

**Variance fit.** The first invocation used `S=np.full(1000,2.)` and `Prob(.008)` and was rejected because the covariate was constant. The second used this equivalent fixed-probability learner with a varying covariate.

```bash
python - <<'PY'
exec(open("evidence-review/witness.py").read().split("S = np.repeat")[0])
class Fixed(Prob):
 def predict_proba(self,X):
  return np.tile([.992,.008],(len(X),1))
i=np.arange(1000)
d=pd.DataFrame(dict(S=i%2*1.,A=(i<10)*1,Y=i%2))
r=LTMLE({"always":(1,)},g_bounds=(.01,1.),
 outcome_learner=Pooled(),pseudo_learner=Pooled(),
 treatment_learner=Fixed(),**kw).fit(d,**col)
f=next(iter(r.fits.values()))
D=f.influence_curve_scaled
print(reaches(r,keys(r)),
 np.sqrt([influence_variance(x)
          for x in [D,D+f.omitted_curve_scaled]]),
 next(iter(r.estimates.values())).bound_ratio)
PY
```