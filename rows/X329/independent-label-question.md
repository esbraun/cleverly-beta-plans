_Independent answer on the support label, 2026-12-24. Row X329, cleverly-tmle commit `6c2842cc481a`, plan rev 4. The text below is unedited._

**Verdict — Choose (a), `supported` with a visible caution. Selection is the leading explanation in S5. The evidence is persuasive, but the plan is too categorical in ruling out a contribution from the small arm.**

## 1. Selection, the small arm, or both?

**Selection is the dominant explanation. High confidence in that conclusion, moderate confidence that the small arm contributes negligibly in S5.**

The strongest evidence is the combination of these results in revision 4.

| Diagnostic | 95% coverage |
|---|---:|
| Larger study, 476 marked draws | 87.6% |
| Larger study, 1,500 random unmarked draws | 94.7% |
| Always-control value on those 476 marked draws | 80.5% |
| Always-control value on the random unmarked draws | 95.1% |
| Frozen rules, fresh samples, 1–20 treated followers | 95.9% |
| Limit study, 80 marked draws | 85.0% |
| Limit study, all 4,000 draws | 95.3% |

The always-control comparison is particularly compelling. Its estimator uses no treated followers, yet its error is larger on the marked samples. The marked learned-rule estimates have mean standardized error +0.96, and their misses are overwhelmingly in one direction, 12.2% high against 0.2% low. The reported SE/SD ratio is 1.08.

That pattern fits selection very well. A sample in which controls happen to look unusually good encourages the learner to recommend control almost everywhere. Conditioning on that recommendation selects samples with unusually favorable control outcomes. Cross-fitting prevents each observation from training its own rule, but the overlapping training samples still allow this association at the whole-sample level.

### Independent simulation

I ran 20,000 draws of 2,000 observations under the S5 law, with ten folds. It took 8.6 seconds.

I used a first-order approximation to the logistic learner and an oracle-weighted residual score. I then froze the learned decisions, covariates, treatments, intermediate values and weights, and independently regenerated the outcomes. This preserves the exact follower counts in each paired comparison.

| Subset | Draws | Original coverage | Redrawn-outcome coverage |
|---|---:|---:|---:|
| All | 20,000 | 94.5% | 95.1% |
| Old treated-arm trigger | 466 | 84.1% | 95.1% |
| Zero treated followers | 54 | 66.7% | 96.3% |
| Rule treats at most 5% | 580 | 82.1% | 94.8% |
| Rule treats at most 10% | 1,491 | 89.3% | 93.8% |

On the 466 marked draws, the original mean standardized score was **+1.06**. The treated followers' mean contribution to that score was **−0.09**. The always-control score covered only 76.8%.

This independently reproduces the selection mechanism while holding actual arm scarcity fixed. It is a simplified simulation, not a reproduction of the package's TMLE.

### What the evidence cannot separate

I would change the plan's categorical causal wording for four reasons.

- **The replay changes several things together.** `replay.py` evaluates one frozen fold rule at a time as a known rule on fresh samples. It changes sample dependence, nuisance fitting, realized followers and the relationship between the ten rules. Its 1–20 criterion is a raw count, whereas the old label uses an effective count below 20.
- **The control comparison establishes a shared source of error.** It does not identify the incremental effect of arm scarcity on the learned-rule estimator. Both values share much of their data and influence curve.
- **The treated-share gradient is partly selected.** `marked_draws_read.py` combines random unmarked draws with deliberately sampled low-gain draws in its share bins. The plan acknowledges this, but those bins cannot establish population warning rates. The same qualification applies to the 34 zero-share observations.
- **Pooling ignores residual heterogeneity.** The relevant residual variance involves squared weights multiplied by conditional residual variance. The reported 84.8% coverage in the extreme heteroscedastic example is a genuine limitation. The supplied pilot script itself stops at a residual SD ratio of 10.

The empirical SE/SD ratios also measure dispersion around a conditional mean. They do not establish that every component of the variance estimate is correct.

My preferred conclusion for the plan would be:

> In S5, the evidence points primarily to selection-induced upward error. Few treated followers alone did not reproduce the shortfall on fresh samples. An additional effect of arm scarcity or an interaction with selection remains possible.

## 2. What does `supported` certify?

**The marginal interpretation is right within the registered study population. High confidence.**

The user guide defines `supported` through successful simulation evidence for the relevant setup and stated conditions. It does not promise 95% coverage conditional on every observed feature of a fit.

The S5 limit study illustrates the distinction directly.

- Overall coverage is **95.3%**.
- The old label marks **2%** of draws.
- Their coverage is **85.0%**, compared with approximately **95.5%** elsewhere.

Consequently, including them changes overall coverage by about **0.21 percentage points**.

The evidence supports retaining the marginal claim. It does not justify ignoring a reproducible conditional failure that users can recognize before interpreting their interval.

Two qualifications matter.

1. The relevant population must respect whatever reporting, refusal and eligibility conditions the registry actually specifies. Some omitted-variable-limit claims explicitly concern reported limits.
2. The old trigger was already an operational diagnostic. The plan investigated its performance after the run, but the subset definition was not invented solely by searching the coverage results.

The finding deserves a visible caution even though it does not invalidate the registered marginal result.

## 3. Which option and which trigger?

**Choose (a). Moderate-to-high confidence in the status decision, moderate confidence in the proposed trigger.**

I would retain the pooled effective follower count for the cross-fitted deterministic value and add a separate caution for a **learned binary rule assigning at most 5% of observations to its less frequently recommended arm**, including zero.

Use the out-of-fold recommendations in the relevant target population, with appropriate stratum and sampling weights. A rule's recommendation share is observable without the population oracle used by the evidence scripts.

The 5% cutoff is provisional. S5 provides the evidence for the low-treatment direction. Extending it symmetrically to the other direction is a design choice that needs validation.

### Warning performance

For clarity, define a false positive as a warning on an interval that covers, and a miss as a noncovering interval receiving no warning. These measure prediction of individual interval failures, which is a demanding standard for a risk diagnostic.

| Trigger | Draws warned | False-positive rate among covering intervals | Miss rate among noncovering intervals | Coverage among warned |
|---|---:|---:|---:|---:|
| Old count, larger study, estimated | 2.38% | 2.2% | 94.6% | 87.6% |
| Old count, limit study | 2.00% | 1.8% | 93.6% | 85.0% |
| Old count, my simulation | 2.33% | 2.07% | 93.28% | 84.12% |
| Treated share ≤5%, my simulation | 2.90% | 2.52% | 90.55% | 82.07% |
| Treated share ≤10%, my simulation | 7.46% | 7.04% | 85.47% | 89.27% |

The larger-study estimate extrapolates the random unmarked sample. The simulated share thresholds use realized out-of-fold recommendations.

The 5% trigger catches **104 of 1,101 misses**, compared with 74 for the old trigger, and covers the zero-treatment case. Most warnings still accompany intervals that cover, approximately 82%. The diagnostic identifies elevated risk and has limited ability to predict individual failures.

The 10% trigger buys additional sensitivity at a substantial increase in warnings. I would start at 5%.

There is also a different kind of false alarm. A genuinely near-constant optimal rule may be perfectly well estimated. The S4 result of approximately 95.1% coverage for commonplace one-sided rules illustrates this. A generic caution should avoid asserting that the estimate is biased merely because the rule is one-sided.

Suggested wording:

> **Supported — caution.** The learned rule recommends nearly the same treatment for everyone. In simulations, samples that produced such rules sometimes also made their estimated value look too favorable. The interval was validated across repeated samples and may cover less often in this situation.

I would reserve `experimental` for a failure of the applicable support conditions or stronger evidence that this recognizable class should be excluded from the validated population. Documentation alone would give the individual reader too little help.

## What I could not check

- I checked out the requested code revision and inspected revision 4 of the plan, the permitted evidence scripts, the implementation and relevant documentation.
- I did not independently reproduce the stored study results. The evidence readers depend on the excluded canonical files and intermediate pickle files that were not supplied in the evidence directory.
- I could not verify the extreme residual-variance example directly from the supplied pilot script.
- My simulation approximates the learner and uses an oracle residual score. It omits fitted propensity and intermediate models, full targeting and the covariate-distribution component of the influence curve. Its warning rates are illustrative.
- The available evidence does not establish an optimal treated-share cutoff or its operating characteristics across other laws.
- I did not access the prohibited review or progress material.

## Tools and access

I used **only the shell**. No app, connector, MCP server or `gh` invocation. No push, deletion or cleanup. All working files were created under `/dev/shm`.

## Shell commands, in order

Repository-owner names, revision identifiers and branch-specific identifiers are redacted as requested. The first shell invocations did not share their temporary filesystem, so I continued in one persistent shell.

```bash
pwd && mkdir review-x329
```

```bash
cd review-x329 && git clone --filter=blob:none --no-checkout https://github.com/<owner>/cleverly-tmle tmle && cd tmle && git sparse-checkout set --no-cone '/*' '!/tests/canonical/' && git fetch origin <revision> && git checkout --detach FETCH_HEAD
```

```bash
pwd; ls -ld /dev/shm/review-x329; mkdir review-x329 && ls -ld review-x329; command -v git python3 Rscript
```

```bash
mkdir -p review-x329 && cd review-x329
git clone --filter=blob:none --no-checkout https://github.com/<owner>/cleverly-beta-plans --branch main plans && (cd plans && git sparse-checkout set --no-cone /rows/X329/scope.md /rows/X329/plan.md /rows/X329/evidence/ && git checkout main)
git clone --filter=blob:none --no-checkout https://github.com/<owner>/cleverly-tmle tmle && cd tmle && git sparse-checkout set --no-cone '/*' '!/tests/canonical/' && git fetch origin <revision> && git checkout --detach FETCH_HEAD
exec bash --noprofile --norc -i
```

```bash
stty -echo; PS1="> "; cd plans/rows/X329 && wc -l scope.md plan.md && ls evidence && cat scope.md
```

```bash
test ! -e tests/canonical && git branch -r --contains HEAD | grep project-thread; cd ../plans/rows/X329 && wc -l scope.md plan.md && ls evidence && cat scope.md && head -90 plan.md
```

```bash
sed -n '30,47p;93,$p' plan.md; cd evidence; wc -l *; cat marked_draws*.py; python3 -c 'import numpy,scipy'
```

```bash
sed -n '48,51p' ../plan.md; cat [!m]*py; cd ../../../../tmle; cat tests/studies/_learned_rule_intermediate_law.py | head -180; python3 -c 'import pandas, sklearn'
```

```bash
cat ../plans/rows/X329/evidence/{labels,read_counts,replay}.py; grep '^N_FOLDS' tests/studies/_learned_rule_law.py; grep -inE 'support|marginal' docs/user-guide/inference.md | head -16; df -h .
```

```bash
export TMPDIR=/dev/shm HOME=/dev/shm OPENBLAS_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1
cat > ../paired.py <<'PY'
import numpy as np
from scipy.special import expit as L
r=np.random.default_rng(329)
def batch():
 x=r.uniform(-1,1,(100,10,200))
 def B(p):return 1.*(r.random(x.shape)<p)
 u=B(.5); g=L(.3*x-.2*u); a=B(g); q=L(.2+.6*a-1.2*x); z=B(q)
 h=z/np.where(a,g,1-g)/q
 p=L(.2+.5*x-.3*u+.3*z+a*(.1+x-.6*z))
 e=B(p)-p; fresh=B(p)-p
 X=np.stack([x*0+1,a,x,u,z,a*x,a*u,a*z,x*u,x*z,u*z],-1)
 def train(m):return m.sum(1,keepdims=True)-m
 I=train(X.swapaxes(-1,-2)@(X*(p*(1-p))[...,None]))
 b=np.linalg.solve(I,train(X.swapaxes(-1,-2)@e[...,None]))[...,0,None]
 c=-.5+b[:,:,1]+b[:,:,7]; s=1+b[:,:,5]
 d=(c+s*x+b[:,:,6]*u>0)
 share=d.mean((1,2))
 H=h*a*d
 def T(y):return y.sum((1,2))
 count=T(H**2)**2/np.maximum(T(H**4),1e-9)
 def score(D,E):
  v=h*(a==D)*E
  return T(v)/np.sqrt(T(v*v)-T(v)**2/2000)
 return np.stack([count,share,score(d,e),score(d,fresh),score(False,e),T(H*e)/np.sqrt(T((h*(a==d)*e)**2))])
m,t,y,f,k,w=np.concatenate([batch() for _ in range(200)],1)
bad=abs(y)>1.96
for flag in [m>=0,(m>0)&(m<20),m==0,t<=.05,t<=.1,(t>.05)&(t<=.1)&(m<20),(t>.05)&(t<=.1)&(m>=20)]:
 print(flag.sum(),bad[flag].sum(),np.round([flag[~bad].mean(),1-flag[bad].mean(),*[v[flag].mean() for v in (bad,abs(f)>1.96,abs(k)>1.96,y,w)]],4))
PY
time python3 ../paired.py
```

```bash
grep -A23 '## Read the support label' docs/user-guide/reading-output.md; grep -nE 'one_block|_own_regime|composition_count' cleverly/estimators/{tmle,_arm_leverage}.py; grep -inE 'coverage|support|conditional' docs/technical-reference/method-evidence/learned-rule-ovb-limits.md | head -24
```

```bash
grep -nE 'one_block|_own_regime|composition_count' src/cleverly/estimators/{tmle,_arm_leverage}.py; grep -nE 'S5|status|truth|withheld' tests/studies/ovb_limit_default_level_properties.py | head -32; grep -n 'S5' docs/technical-reference/method-evidence/learned-rule-ovb-limits.md | head -5
```

```bash
sed -n '679,713p;5461,5496p' src/cleverly/estimators/tmle.py; sed -n '643,675p' src/cleverly/estimators/_arm_leverage.py; sed -n '155,201p' tests/studies/ovb_limit_default_level_properties.py; grep -n -iE 'one-sided rule|marked|0.876|0.850' docs/technical-reference/method-evidence/learned-rule-ovb-limits.md | cut -c1-160
```

```bash
grep -nE 'center=|target=|status=|20_000' tests/studies/ovb_limit_default_level*.py | head -16; sed -n '80,92p' docs/technical-reference/method-evidence/learned-rule-ovb-limits.md; grep -n 'S5\|z = 1' docs/technical-reference/method-evidence/learned-rule-ovb-limits.md | tail -7 | cut -c1-190
```

```bash
sed -n '378,401p' docs/technical-reference/method-evidence/learned-rule-ovb-limits.md; sed -n '350,385p' tests/studies/ovb_limit_default_level.py; grep -nE 'S5|0\.87' docs/technical-reference/method-evidence/ovb-limit-default-level.md | grep -Ei 'marked|sparse|label|follower' | cut -c1-190 | head
```


---

_Check of this answer, 2026-12-24, by a session that did not write the change._

- The simulation was rerun from the script above. Seed 329 gives the same numbers. Seed 7 agrees: 465 draws with the old trigger cover .856, and .957 with redrawn outcomes; 60 draws with no treated follower cover .717.
- The script is a sound test of the question within its approximation: the redraw keeps the rule, the followers and the weights, and only breaks the link between the sample and the choice of the rule.
- **Take from it:** the caution should also cover a rule that treats no one. Those draws cover worst (.588 in plan section 1, .67 and .72 here), and the old count never marked them.
- **With care:** a share of at most 5% in either direction would also warn on S4 stratum 2, where most rules rightly treat everyone and coverage is .951. No draw was read for that direction.
- The weaker causal wording it proposes for the plan is right: an added effect of a small arm is not excluded.
