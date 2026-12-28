# X355 independent review

# Verdict — Do not ship unchanged

**2 blockers, 3 majors, 1 minor.**

The main calculation works on most routes I examined. Two defects defeat the withholding rule on ordinary public interfaces. The first is a mathematical error in the working-model calculation. The second exposes an interval and a support label that the fit explicitly withdraws elsewhere.

## Findings

### B1. A zero marginal shift suppresses a large working-model shift

**Blocker · Questions 1, 2, 5 · High confidence**

`src/cleverly/longitudinal/unseen_history.py:308–310`

```python
if not any(visit.node.share > 0.0 for visit in own):
    continue
```

This shortcut is invalid for fitted tilts. Signed contributions can cancel in a regimen mean while reinforcing one another in a coefficient.

**Reproduction.** Two visits, 2,000 observations, a binary baseline covariate `W`, a natural-course first visit, and second-visit tilt factors `(1, 3, 2)`. Compare against the natural course using an identity-link working model with terms `1, z, W, z:W`. Use a marginal `DummyClassifier` treatment learner.

| A1 | A2 | W=0 | W=1 |
|---:|---:|---:|---:|
| 0 | 0 | 450 | 50 |
| 0 | 1 | 50 | 450 |
| 1 | 0 | 50 | 50 |
| 1 | 1 | 50 | 50 |
| 1 | 2 | 400 | 400 |

The outcome is Bernoulli(.3), seed 0. The balanced counts make the cancellation exact. The underlying setting, treatment choice varying by baseline group and a marginal propensity learner, is plausible.

**Hand calculation.** The fitted second-visit probabilities are `(.3, .3, .4)`, so \(D=2\) and \(q_2=.4\). After `A1=0`, nobody received level 2. Its signed contributions are

\[
s_0=.4(1-1/2)=.2,\qquad
s_1=.4(1-3/2)=-.2.
\]

The marginal sum is zero. Within the two baseline groups the contributions, divided by the group sizes, are \(+.08\) and \(-.08\). The interaction therefore moves by **.16 per unit of common prediction error**.

| Quantity | Observed |
|---|---:|
| Both recorded regimen shares | 0 |
| Interaction estimate | .003239 |
| Interaction SE | .007821 |
| Reported 95% CI | [−.012091, .018569] |
| Shift required by section 2.2 | .073779 |
| Shift in SEs | **9.43** |
| Recorded shift | `None` |
| Status | `influence_curve` |

I raised the prediction by .2 only at `(A1=0,A2=2)`. The interaction became −.028761, a movement of .032, or **4.09 SEs**. Lowering it by .2 produced .035239.

This uses a common error within the missing history. The section 2.6 exception about errors differing between covariate groups does not explain it.

**Smallest fix.** Remove the marginal-share shortcut. Skip only absent visits or visits proven to have no contribution before aggregation. In memory, replacing the condition with `if not own:` gave the expected interaction shift `.07377858962002802` and `unseen_history_plugin`.

Add this case beside `tests/unit/test_unseen_history_status.py:306`.

### B2. A reported contrast exposes its withheld component's ordinary interval

**Blocker · Questions 1, 2, 4, 5 · High confidence**

`src/cleverly/longitudinal/estimator.py:6326–6343, 6381–6393, 6606–6619`

`with_components()` captures the two means before `_judge_unseen_means()` replaces them. The attached components retain their old inference status, support and absence of a shift.

**Reproduction.** The supplied `late_start(1000)` law, `late_plan()`, reference `never`, horizons `[1,2,3]`, hazard model with iterative targeting.

```python
a = result["risk_regimen[late @ t=3]"]
b = result["ate_regimen[late vs never @ t=3]"].components[0]
```

| Public result | `a` | `b` |
|---|---|---|
| Name | Same | Same |
| Inference | `unseen_history_plugin` | `influence_curve` |
| Support | `experimental` | **`supported`** |
| `.ci` | `CapabilityError` | **(.194616, .241432)** |

The iterated-mean fit also leaks its interval, `(.194667, .241496)`.

This is consequential even when the reported contrast correctly keeps its own interval. With treatment-path counts `(2000,880,120)` for `(00,10,11)`, a `.03` second-visit policy and reference `always`, the contrast was shown while its component exposed the withheld mean's CI `(.283147,.317510)`. The same happened with `variance="policy_weighted"`.

**Smallest fix.** After judging all estimates, rebuild each recorded `components` tuple from the judged means by name. Preserve the contrast's independently calculated status. In the latter example, making this replacement preserved the contrast's MOVER interval exactly.

Test the component's `.ci`, `.inference`, `.unseen` and `.support` against the corresponding reported mean on both covariance routes, including after loading.

### M1. A fitted probability of exactly zero erases a positive contribution

**Major · Questions 1, 2, 5 · High confidence**

`src/cleverly/longitudinal/unseen_history.py:343–346, 353–355`

For a follower with a positive intervention density and a fitted cumulative denominator of zero, both branches assign a raw weight of zero. The fit itself can give that observation a large positive bounded weight.

**Reproduction.** Seed 42, 2,000 observations, normally distributed `W`, first treatment probability .98, second treatment probability .5 among the treated and zero among the untreated. Outcome Bernoulli(.3). Policy `.5` at both visits. Three-fold LTMLE with `KNeighborsClassifier(10)`.

Of 43 initially untreated observations, 33 had zero out-of-fold fitted probability for their observed treatment.

| Reading | Value |
|---|---:|
| Recorded \(U\) | .01125 |
| Recorded shift / SE | .151 |
| Bounded contribution from the 33 discarded rows alone | .4125 |
| Estimate | .297051 |
| SE | .033959 |
| Reported CI | [.235030, .367574] |

Increasing only the missing-history prediction by .4 changed the estimate to **.397421**, a movement of **2.96 SEs**. Both fits supplied ordinary intervals. The added error was below the estimated outcome SD of approximately .457, and the modified predictions remained valid probabilities.

The poor fitted propensity falls within the general learner limitation of section 2.6. The additional implementation problem is the discontinuity at exactly zero. An arbitrarily small positive denominator increases the reading, while zero eliminates it. Tree and nearest-neighbour classifiers can produce this routinely.

**Smallest fix.** Distinguish a zero numerator from a zero denominator on an otherwise contributing follower. Treat the latter as an undefined raw contribution and conservatively withhold or flag it. Using the stored bounded weight as a fallback withheld the example in memory. Apply the same decision under ratio trimming.

### M2. Recomputing a bootstrap interval loses the diagnostic designation

**Major · Questions 1, 2, 5 · High confidence**

`src/cleverly/inference/bootstrap.py:290–390`  
`src/cleverly/inference/results.py:2778–2789`

**Reproduction.** The two-visit table `(00:500,10:250,11:250)`, seed 5, half treated initially, `.1` late-start probability, marginal treatment learner, 20 bootstrap replicates.

```python
key = "ey_regimen[q]"
a = result[key].bootstrap
b = result.bootstrap.interval(key)
```

| Reading | Attached summary | Recomputed summary |
|---|---:|---:|
| `diagnostic` | `True` | **`False`** |
| `withheld` | `True` | **`False`** |
| Percentile limits | [.285301,.324358] | [.285301,.324358] |

The second summary prints ordinary percentile column headings. All 20 replicates succeeded.

The underlying raw-bootstrap interface predates this change. The new status reaches the attached summary but leaves this other public route open. The distinction matters because the user is explicitly told the bootstrap cannot establish coverage here.

**Smallest fix.** Retain per-estimand diagnostic and withholding metadata in the fitted result's `BootstrapResult`, and apply it when `.interval(name)` creates a new summary. Keep raw standalone bootstrap calculations available.

### M3. The warning describes a sensitivity coefficient as a population percentage

**Major · Questions 1, 2, 5 · High confidence**

`src/cleverly/longitudinal/estimator.py:6914–6929`  
`src/cleverly/longitudinal/unseen_history.py:8–36`  
`src/cleverly/validation/longitudinal.py:286–291`  
`docs/technical-reference/longitudinal-tmle.md:912–954`

For fitted tilts, the extra treatment-model term changes the meaning of \(U\). Its absolute signed sum is a sensitivity calculation. It generally differs from the probability of the missing histories.

**Reproduction.** The change's own `THREE_LEVELS` table, marginal treatment learner, natural first visit and second-visit factors `(1,4,2)`.

- Half the sample has `A1=0`.
- The fitted tilted density is `(.2,.4,.4)`.
- The policy probability of the missing path `(0,2)` is therefore **20%**.
- The signed calculation correctly gives \(U=.025\).

The warning says:

> Regimen 'q' at horizon 2: 2.5% of its population is in treatment histories that no unit following the regimen has.

With factors `(1,4,1.375)`, the corresponding probability is **15.714%** and the recorded reading is zero.

The claim that the prediction error leaves the standard error unchanged is also too strong. In the first example, adding .2 to that prediction changed the SE from `.01166091` to `.01168273`. In the cancellation example the estimate stayed fixed while its SE changed from `.01213306` to `.01215333`.

There is a related wording problem at `src/cleverly/_inference_status.py:1464`. A level can have observed recipients but no followers, as the added test at `test_unseen_history_share.py:245` demonstrates.

**Smallest fix.** Describe fitted-tilt \(U\) as the estimated movement per unit of common error. Reserve population percentages for actual probability mass. Say the influence curve lacks the missing-history outcome residual and therefore cannot measure the extrapolation bias. Use “no follower” consistently. Include the initial-hazard and earlier-tilt qualifications that section 2.6 gives.

### m1. Some planned regression tests do not distinguish the failure they claim to cover

**Minor · Question 5 · High confidence**

`tests/unit/test_unseen_history_status.py:392–396, 765–778`  
`tests/unit/test_unseen_history_share.py:862–881`

Three examples:

- The ordinary band test produces `simultaneous=None` because only one estimate remains eligible. Its assertion passes against an empty tuple. If a band did exist, `SimultaneousBands` has `.bands`, not `.names`. I verified this on a two-regimen fit with a real band.
- The repeated-fit test has the new status on **all three draws**. It cannot distinguish taking the first draw's status from taking the precedent across draws. With `late_plan(.01846)`, three folds and three repeats, I obtained \(B=(.499187,.498575,.500762)\). The combined estimate correctly withheld. A first-draw-only mutation showed it.
- Replacing `100 * record.share` with `record.share` printed `.23%` instead of approximately `23%` for the late-start example. The warning test's assertions on category, plan and history still hold.

**Smallest fix.** Require a nonempty eligible band and inspect its actual keys. Add a mixed-status repeat fixture. Assert the numerical warning reading and its meaning.

## Answers by number

### (1) Does every route compute the planned reading?

**No.** B1 is a direct violation of section 2.2. B2 and M2 are incomplete propagation. M1 identifies an unresolved denominator case.

Here is a separate hand check on an ordinary stochastic policy.

Take 1,000 rows with treatment histories `00:500`, `10:250`, `11:250`. The fitted first-treatment probability and the policy probability are both .5. The policy starts .1 of untreated people late. Only `01` is missing.

\[
U=\frac{500}{1000}\frac{.5}{.5}(.1)=.05.
\]

The fitted estimate was `.3081873345`, giving

\[
\sigma=.4617444,\quad
U\sigma=.02308722,\quad
SE=.01966950,\quad B=1.174.
\]

The implementation returned `.05000000000000044`, shift `.02308722056`, and `unseen_history_plugin`. Raising the missing prediction by .2 moved the estimate by `.01000067`, against `.01` by hand.

Other route checks:

| Route | Result |
|---|---|
| Binary fitted tilt | .0170132. Omitting the treatment term gave .130435. No finding. |
| Declared binary tilt | .1272727, matching \(.7(.2/1.1)\). No finding. |
| Three-level fitted tilt | .025 and zero on the two cancellation examples. No finding for the means. |
| Hazard paths | .160000, matching \(.5\times.5\times.8\times.8\). No finding. |
| Hazard with later covariate | .1891496583 against .1891496583 from the independent row calculation. No finding. |
| Two competing causes | .1267372 on both iterated-mean fits and .1266899 on both hazard fits. No finding. |
| Continuous dose surrounded by categorical decisions | .2497262 with and without `.95` trimming. No finding. |
| Mixed dose and flag | Zero on both density and classifier routes. No finding. |
| Categorical modified policy | .25 with and without trimming in the three-visit identity-map example. No finding. |
| Held treatment lost to censoring | .46. Removing the held-node contribution gave zero. No finding. |
| Five-fold SDR | .1915885 with and without trimming in the bound probe. No finding. |
| Sequential IPW and g-computation | New status reached the late horizons. No finding in the calculation. |
| Reported and custom differences | Both gave shift .00391876 for the iterated-mean twin policies. No finding in the gradient calculation. |
| Risk ratio and restricted time lost | Shifts .01637904 and .00164223 respectively. Both withheld. No finding. |
| Isotonic projection | Two shifts of .0210981 from unprojected shifts zero and .0421962. No finding. |
| Repeats, save/load, fitted-bound replay | Correct mixed-status precedence, preserved derived decisions and exact fitted-bound replay on all five checked draws. No finding. |
| Observation weights | Weighted hazard reading .2133333, matching \((2/3)(.32)\). No finding. |
| Cluster jackknife and replicate refits | Withheld estimates and their derived ratios retained finite diagnostic SEs. No finding on the checked designs. |
| At-risk positivity | .15 and one warning on each engine for half the rows at probability .001 with policy mass .3. No finding. |

### (2) Can a wrong interval still show?

**Yes.** B1 and B2 establish this independently of the stated statistical limitations. M2 supplies another public reporting route. M1 is a practical interaction with the learner limitation.

The strongest counterexample is B1. A prediction error less than half an outcome SD moves the interaction over four SEs while the library displays the ordinary interval. The same error applies to the entire missing treatment history.

### (3) Can a good interval be withheld? How often?

**Yes.** Some losses are inherent in the chosen rule. I found no additional implementation defect in these examples.

I used two independent-treatment laws of my own. Each had 1,000 observations, independent fair binary `W` and `A1`, `P(A2=1|A1=1)=.5`, late-start probability \(p\), and independent Bernoulli(.3) outcomes. The target is exactly .3. The policy uses .06 instead of \(p\) among the initially untreated.

I fitted 80 seeds per law, checking the actual retained `plugin_interval` endpoints.

| True late-start probability | Empty samples | Withheld | Withheld intervals containing .3 | All diagnostic intervals containing .3 |
|---:|---:|---:|---:|---:|
| .002 | 25/80 | 31.25% | 25/25 | 77/80 |
| .005 | 8/80 | 10.00% | 8/8 | 79/80 |

These are small exploratory counts. They establish a real cost on an outcome law without an extrapolation error. They do not establish conditional coverage for the withheld population generally.

### (4) Did any other fit change?

**No finding in the numerical comparisons.**

I compared eight configurations, three horizons apiece, against the specified base worktree. They included static, supported stochastic, hazard, repeated cross-fit, clustered, unequal-weight, empty-history and SDR fits, with bootstrap also checked.

Across **24 estimates**, the hexadecimal point estimates, hexadecimal plug-in SEs and influence-curve byte digests matched. The retained split seeds and fold-assignment digests matched, including repeated-fit seeds `821328063` and `1529665512`.

The bootstrap replicate estimates and replicate SE arrays also matched byte for byte in a separate withheld-mean comparison.

The changes in the comparison logs were confined to the expected statuses and positivity warnings on the two empty-history configurations. Support labels matched on the unaffected configurations.

B2 is an inconsistency within the new result object. Its stale component retained the old answer.

### (5) Do the tests fail without each part?

**No.** The numerical assertions are generally well targeted. The missing combinations and weak assertions above remain material.

I made individual in-memory substitutions and reran small probes corresponding to the added assertions. I did not run pytest or any test suite.

| Part removed or altered individually | Control → mutation | Existing assertion distinguishes it? |
|---|---|---|
| Raw-weight correction | .191589 → .036 | Yes |
| Trim reconstruction | .191589 → .036 | Yes |
| Path survival | .16 → .20 | Yes |
| Fitted three-level tilt term | .025 → .20 | Yes |
| Signed aggregation before absolute value | 0 → .101020 | Yes |
| Fitted binary tilt term | .017013 → .130435 | Yes |
| Special handling of declared tilts | .127273 → .011570 | Yes |
| Held-node contribution | .46 → 0 | Yes |
| Observation weights on paths | .213333 → .16 | Yes |
| Sum across empty histories | .20 → .04 | Yes |
| Continuous outcome SD | 5.185917 → .05 | Yes |
| IPW eligibility for the rule | New status → `adaptive_baseline_plugin` | Yes |
| Isotonic averaging | [.021098,.021098] → [0,.042196] | Yes |
| Custom contrast gradient | Withheld → shown | Yes |
| Ratio gradient | Withheld → shown | Yes |
| Inclusive cutoff | Exactly .5 withheld → shown | Yes |
| Truncation replay calculation | New status → truncation status | Yes |
| Refit status unwrapping | `False` → `True` in `refit_withheld` | Yes, direct refit test |
| Policy probabilities in warning | .15 → .50 | Yes |
| Numerical warning percentage | 23% → .23% | **No** |
| First draw decides a mixed-status repeat | Withheld → shown on my fixture | **Existing fixture cannot distinguish** |
| Zero marginal shift implies zero coefficient shift | B1 | **Missing case** |
| Stale contrast components | B2 | **Missing case** |
| Recomputed bootstrap summary loses status | M2 | **Missing case** |

The bootstrap test at `test_unseen_history_status.py:680` still reported zero failed replicates when I removed the new exception in `refit_withheld`. That specific test does not exercise that exception. Bootstrap replicates consume the point values and plug-in SEs directly. The dedicated jackknife/refit test does exercise it.

## Review coverage and limitations

**Sound where checked.** The main positive-weight calculation, signed tilt arithmetic for means, declared tilt treatment, hazard survival walk, treatment-history aggregation, continuous and mixed node handling, threshold comparison, ordinary derived gradients, replay reconstruction, observation weighting, at-risk policy warning and seed preservation.

**Not checked exhaustively.** I did not run the test suites, registered studies, study manifest, every legal combination of estimator options, multiple-imputation combinations, all plotting and sensitivity interfaces, every bootstrap variant, or a full mutation campaign. The cost counts are independent short probes. I excluded X362 as requested.

**Commits read.** The cumulative diff was `f22542f3098f..1ba609f0c3d1`, 29 files, 4,546 diff lines. I inspected the history and change summaries for `c7f15defbf0`, `417045cfaa8`, `6a882dd8bfc`, `1ba609f0c3d`, and identified `633a39ae48d` as the merge. I used the pinned plan, scope, allowed checks and relevant probe material. I did not open another review or progress file.

## Commands, tools and probe scripts

One persistent Bash shell, Git, Python 3.12 and ordinary shell utilities. **No app, connector, browser, `gh`, subagent, push or post.** All checkouts, scripts, dependency installations, serialized fits and logs were under `/dev/shm`. The reviewed worktree was clean at the end.

The following is the compact command and script record. Repeated inspections and redirections are grouped. Repository URLs are represented by the two public URLs supplied in the question.

### Shell commands

```bash
cd /dev/shm
export HOME=/dev/shm TMPDIR=/dev/shm HISTFILE=/dev/null
export PYTHONDONTWRITEBYTECODE=1 GIT_TERMINAL_PROMPT=0
bash --noprofile --norc -i
stty -echo
export PS1='> ' OPENBLAS_NUM_THREADS=1 GIT_PAGER=cat

git clone -q --filter=blob:none --no-checkout "$LIBRARY_URL" tmle
cd tmle
git fetch -q origin claude/project-thread-wxqcm9 main
git sparse-checkout init --no-cone
printf '/*\n!/tests/canonical/*/\n' > .git/info/sparse-checkout
git checkout -q 1ba609f0c3d1a822719b37bab529fbca8fba2e2e
git worktree add -q --detach /dev/shm/base \
  f22542f3098f216e7f1ae12a3e69629bc8ee345e

cd /dev/shm
git clone -q --filter=blob:none --no-checkout "$PLANS_URL" plans
cd plans
git checkout -q 271dfe5be6aac98364035a93f28fc58f498c47f7 -- \
  rows/X355/{plan.md,scope.md,probes,independent-plan-review-check.md,independent-plan-review-repeat-check.md}
```

The plan checkout encountered a transient HTTP 503. I recovered by fetching its probe blobs together and repeating the restricted checkout.

```bash
git ls-tree -r 271dfe5 -- rows/X355/probes |
  cut -f1 | cut -d' ' -f3 |
  git fetch --stdin --no-write-fetch-head origin
git checkout 271dfe5 -- rows/X355/{plan.md,scope.md,probes,independent-plan-review{,-repeat}-check.md}

cd /dev/shm/tmle
p=../plans/rows/X355
l=src/cleverly/longitudinal
i=src/cleverly/inference
s=tests/unit/test_unseen_history_status.py
a=tests/unit/test_unseen_history_share.py

df -h .
python -V
python -m pip list
grep -A15 '^dependencies' pyproject.toml
python -m pip install --target ../deps 'narwhals>=2' 'cloudpickle>=3'
export PYTHONPATH=src:/dev/shm/deps:.
python -c 'import cleverly'

git diff --stat f22542f3098f HEAD
git diff f22542f3098f HEAD >../d
git diff f22542f3098f 1ba609f0c3d1 | wc -l
git diff --numstat f22542f HEAD
git diff --check f22542f HEAD
git log --oneline f22542f..HEAD
git log -5 --format='%h %s' HEAD
git rev-parse --short=12 HEAD
git -C ../base rev-parse --short=12 HEAD
for c in c7f15defbf0 417045cfaa8 6a882dd8bfc 1ba609f0c3d; do
  git show --stat --oneline "$c"
done
```

Inspection commands used `cat`, `cat -n`, `ls`, `sed -n`, `grep -n`, `grep -R`, `head`, `tail`, `cut`, `wc`, and `git diff -U0/-U1` over these paths:

```bash
cat -n $l/unseen_history.py
cat -n $i/unseen_history.py
ls $p/probes
cat $p/scope.md $p/independent*check.md
sed -n '22,265p;302,353p;388,410p' $p/plan.md
grep -n '^#' $p/plan.md
sed -n '20,66p' $p/probes/proto3.py
grep -nE 'history|policy|warning|zero' $p/probes/results.md

git diff -U1 f22542f HEAD -- $l/estimator.py $i/results.py
git diff -U0 f22542f HEAD -- $l/sequential.py $l/msm.py \
  $i/{cluster_jackknife,influence,replicate}.py
git diff -U0 f22542f HEAD -- docs src/cleverly/_* \
  src/cleverly/assessment.py src/cleverly/validation
git diff -U1 f22542f HEAD -- tests/docs_map.py \
  tests/unit/test_{inference_status_registry,longitudinal_mixed_node_sites}.py

cat tests/unit/_unseen_history_support.py
grep -n '^def ' "$s" "$a" tests/unit/test_longitudinal_at_risk_positivity.py
# Selected relevant definitions and surrounding lines with grep and sed:
# $l/{estimator,sequential,regimen,data,hazard,hazard_backward,ipsi,ratio_trim}.py
# $i/{results,influence,replicate,cluster_jackknife,multiplier,bootstrap}.py
# src/cleverly/{_inference_status,assessment,validation/longitudinal,
#               validation/_longitudinal_summary,learners/crossfit}.py
# $s, $a, tests/unit/test_longitudinal_at_risk_positivity.py
# docs/technical-reference/{inference,longitudinal-tmle}.md
# docs/user-guide/{assessment,longitudinal-estimators,survival}.md
```

### Probe helpers

I extracted the fixtures and fit builders with `sed` into `../h.py` and `../extra.py`, removing pytest imports. No test runner was used. The essential helper extraction was:

```bash
{
  sed -n '7,79p;102,104p;201,235p;523,547p;639,653p' "$s" |
    sed '/import pytest/d;/from cleverly.inference.replicate/d;
         s/from \._unseen/from tests.unit._unseen/'
  sed -n '582,641p' "$a"
} >../h.py
```

`extra.py` added the rare-treatment fixture and fit builder from `test_longitudinal_at_risk_positivity.py:1055–1143`, and `late_group`, `group_move` and `Rare` from `$a:163–182,735–747`, with their sklearn and cleverly imports.

### Probe A — fitted-tilt interaction

```python
from h import *
f = table({(0,0):500, (0,1):500, (1,0):100,
           (1,1):100, (1,2):800})
f.loc[:999, "W"] = np.r_[np.zeros(450), np.ones(50),
                          np.zeros(50), np.ones(450)]
plans = {k: DynamicRegimen(k, (
    Incremental(1.), tilt(1,3,2) if k=="t" else tilt(1,1,1)
)) for k in "tn"}

def fit(o):
    return quiet(lambda: IPSI(
        plans, msm=interaction_model({"t":1., "n":0.}),
        **settings(**ITERATED, outcome_learner=o,
                   treatment_learner=DummyClassifier())
    ).fit(f, outcome="Y", treatment=["A1","A2"],
          baseline=["W"], time_varying=[[],[]]))

r = fit(logistic())
print([(x.unseen_history.share, x.psi_scaled)
       for x in r.msm_fits[0].fits])
print([(e.psi,e.plugin_std_error,e.inference,e.unseen)
       for e in r.estimates.values()])
print(model_moves(fit,[at(0,2)]))
for eps in (.2,-.2):
    print(fit(Moved(at(0,2),eps))["msm_regimen[z:W]"].psi)
```

The preliminary variant used `THREE_LEVELS`, factors `(1,4,1.375)` and `W` run lengths `(490,260,10,240)`. I repeated the balanced probe with the in-memory shortcut fix.

### Probe B — components, hand calculation and bootstrap

```python
from h import *
for opt in (ITERATED, HAZARD):
    r = late_fit({"late":late_plan(),"never":0},
                 reference="never", horizons=[1,2,3], **opt)
    c = r["ate_regimen[late vs never @ t=3]"].components[0]
    print(c.name,c.ci,c.inference,c.support.label,
          r[c.name].inference,r[c.name].support.label)

f = table({(0,0):500,(1,0):250,(1,1):250},5)
r = two_visits(f,.1,treatment_learner=DummyClassifier(),
               n_bootstrap=20)
k = "ey_regimen[q]"
print(record(r,"q"),r[k].psi,r[k].plugin_std_error)
for x in (r[k].bootstrap,r.bootstrap.interval(k)):
    print(x.diagnostic,x.withheld,x.ci,x.summary())
```

I also adapted `$s:173–191` with `11` counts 15, 60 and 120, preserving 1,000 initially treated rows, for both covariance rules. I replaced `components[0]` in memory with the judged mean and compared intervals.

### Probe C — zero fitted propensity

```python
from h import *
from sklearn.neighbors import KNeighborsClassifier
rng = np.random.default_rng(42)
n = 2000
f = pd.DataFrame(dict(W=rng.normal(size=n),
    A1=rng.binomial(1,.98,n), Y=rng.binomial(1,.3,n)))
f["A2"] = f.A1*rng.binomial(1,.5,n)
for k in (10,20,40):
    for eps in (0,.2,.4):
        r = two_visits(f,.5,n_folds=3,
            treatment_learner=KNeighborsClassifier(k),
            outcome_learner=Moved(at(0,1),eps))
        x = next(iter(r.fits.values()))
        e = r["ey_regimen[q]"]
        zero = x.cumulative_unbounded[:,0]==0
        print(k,eps,zero.sum(),record(r,"q").share,
              e.psi,e.plugin_std_error,e.inference,e.plugin_interval)
        print(sum(x.steps[0].clever[zero & (f.A1==0)])*.5/n)
```

The `.4` extension was run for `k=10`. The initial exploratory comparison used `DecisionTreeClassifier(random_state=1)` and one-nearest-neighbour on the balanced table, with and without `.95` trimming.

### Probe D — cost on independent laws

```python
from h import *
for p in (.002,.005):
    rows = []
    for seed in range(80):
        g = np.random.default_rng(seed)
        n = 1000
        w,a = g.integers(0,2,(2,n))
        b = g.binomial(1,np.where(a,.5,p))
        y = g.binomial(1,.3,n)
        f = pd.DataFrame(dict(W=w,A1=a,A2=b,Y=y))
        e = two_visits(f,.06)["ey_regimen[q]"]
        lo,hi = e.plugin_interval
        rows.append([not any((a==0)&(b==1)),
                     e.inference==UNSEEN,lo<=.3<=hi])
    z = np.asarray(rows)
    print(p,z.sum(0),z[z[:,1]].sum(0))
```

I initially checked normal-approximation limits and then reran with the library's actual endpoints, which are the counts reported above.

### Probe E — tilt messages, derived estimates and replay

```python
from h import *
from cleverly.longitudinal.estimator import (
    _unseen_sentences, _refit_bound, _fitted_replay_matches)
for v in (2,1.375):
    p = DynamicRegimen("q",(Incremental(1.),tilt(1,4,v)))
    for eps in (0,.2):
        r = tilt_fit(p,table(THREE_LEVELS),
                     outcome_learner=Moved(at(0,2),eps))
        e = next(iter(r.estimates.values()))
        print(e.psi,e.plugin_std_error,record(r,"q").share,
              next(iter(r.fits.values())).policy[-1][0],
              _unseen_sentences(r.fits.values()))

for opt in (ITERATED,HAZARD,dict(n_folds=3,repeats=2)):
    r = late_fit({k:late_plan(v,k) for k,v in
                  [("rare",.01),("rarer",.0005)]},
                 reference="rarer",horizons=[1,2,3],
                 simultaneous=True,**opt)
    r.save("/dev/shm/file.pkl")
    r = cleverly.load("/dev/shm/file.pkl")
    a,b = level("rare"),level("rarer")
    for e in [r[a],r[b],r.contrast(lambda x:x[0]-x[1],[a,b]),
              r.ratio(a,b),r.rmtl("rare",3,versus="rarer")]:
        print(e.inference,e.unseen and e.unseen.shift,e.plugin_std_error)
    print(list(r.simultaneous.bands) if r.simultaneous else None)
    print(_refit_bound(r,r.repeats[0],(.2,1.)).estimates.keys())

for opt in ({},HAZARD,dict(n_folds=3,repeats=3)):
    r = late_fit({"late":late_plan(.01846)},horizons=[1,2,3],**opt)
    for d in r.repeats:
        e = d.estimates[level("late")]
        print(e.unseen.shift/e.plugin_std_error,e.inference,
              _fitted_replay_matches(r,d,_refit_bound(r,d,r.config.g_bounds)))
```

I bracketed the repeat cutoff using `.012`, `.017`, `.020` and `.022` first.

### Probe F — other routes

```python
from extra import *
from extra import _rare_fit,_draw
from cleverly.interventions import Shift,ModifiedPolicy
from cleverly.longitudinal import SequentialGComputation
for engine in ENGINES:
    r,msg,rec = _rare_fit(_draw(lambda h:.3),engine)
    print(rec[1].treatment,len(msg))

for route in ("jackknife","refit"):
    r = grouped_fit(route)
    for e in (r[level("late")],r.ratio(level("late"),level("late",1))):
        print(route,e.inference,e.plugin_std_error)

f = table({(0,0):500,(1,0):250,(1,1):250},5)
f["D"] = np.random.default_rng(1).normal(size=1000)
for trim in (None,.95):
    for k in ("D","M"):
        step = (Shift(.1,cap=None) if k=="D" else
                ModifiedPolicy("identity",apply=lambda a,h:np.asarray(a),
                               policy_kind="known"))
        half = drawn(lambda h:share_of(.5,h),"half")
        p = DynamicRegimen("q",(half,step,half))
        r = quiet(lambda:LTMLE({"q":p},**settings(**ITERATED,
            ratio_trim=trim)).fit(f.assign(M=f.W),outcome="Y",
            treatment=["A1",k,"A2"],baseline=["W"],
            continuous_treatment=["D"] if k=="D" else []))
        print(k,trim,record(r,"q"))
```

For the remaining small fits I extracted the construction portions of `$a:410–421,429–471,506–525,810–835`, using both engines for competing causes and both ratio learners for the mixed node. I compared their outputs with `share_by_hand` or the corresponding hand calculation, and called `late_fit` with `SequentialGComputation` and the IPW builder at `$s:785–793`.

### Probe G — base comparison

```python
from h import *
import hashlib
def sig(a):
    return hashlib.sha256(np.asarray(a).tobytes()).hexdigest()

# (configuration, late-start frequency, engine options)
cases = [
 ("cluster",.3,{"id":"id"}), ("weight",.3,{"weights":"wt"}),
 ("static",.15,{}), ("full",.3,{"n_folds":3,"repeats":2}),
 ("haz",.3,HAZARD), ("empty",0.,{}),
 ("sdr",0.,{"n_folds":3}), ("boot",.3,{"n_bootstrap":20})]
for k,p,opt in cases:
    f = late_start(1000,start=p).assign(
        id=np.arange(1000)%100,wt=1+np.arange(1000)%3)
    plans = {"never":[0,0,0]} if k=="static" else {"late":late_plan()}
    cols = {a:b for a,b in opt.items() if a in ("id","weights")}
    opts = {a:b for a,b in opt.items() if a not in cols}
    opts = ({} if k=="haz" else ITERATED) | opts
    with warnings.catch_warnings(record=True) as w:
        warnings.simplefilter("always")
        r = (SDR if k=="sdr" else LTMLE)(plans,**settings(
            **opts,horizons=[1,2,3],censoring_learner=logistic()
        )).fit(f,**LATE_COLUMNS,**cols)
        print(k,[(n,float(e.psi).hex(),float(e.plugin_std_error).hex(),
                  sig(e.influence_curve),e.inference,e.support.label)
                 for n,e in r.estimates.items()])
        print([(d.seed,sig(d.folds.assignment)) for d in r.repeats])
        print([(x.category.__name__,sig(str(x.message))) for x in w
               if x.category!=UserWarning])
```

I separately hashed `r.bootstrap.draws[key]` and `r.bootstrap.std_errors[key]` for Probe B on both checkouts.

### Probe H — individual mutations

The substitutions used this mechanism, restoring the original binding after each probe.

```python
from __future__ import annotations
import inspect,textwrap
def change(module,name,old,new,probe):
    original = getattr(module,name)
    source = textwrap.dedent(inspect.getsource(original))
    assert old in source
    scope = {}
    exec(source.replace(old,new),original.__globals__,scope)
    setattr(module,name,scope[name])
    try:
        print(name,probe())
    finally:
        setattr(module,name,original)
```

The substitutions were the individual operations in the question 5 table, including `stored*moved → stored`, bypassing trim reconstruction, removing path survival, `weights*end → weights*abs(end)`, disabling fitted-tilt handling, dropping the known-node exception, zeroing held-node mass and derived gradients, replacing weighted path averaging with unweighted averaging, summing by maximum, setting continuous SD to one, disabling projection averaging, using strict cutoff comparison, skipping replay attachment, and disabling refit unwrapping.

For additional checks I replaced the repeat-precedence function with first-draw replication, removed the zero marginal-share shortcut, and replaced the zero-denominator fallback with the stored weight in memory.

### Execution and comparison commands

```bash
# Scripts created under /dev/shm with cat heredocs and sed extractions.
python ../m.py
python ../sym.py
python ../cost.py
python ../cost2.py
python ../routes.py
python ../msg.py
python ../zero.py
python ../kn.py
python ../k2.py
python ../comp.py
python ../c2.py
python ../c3.py
python ../c4.py
python ../check.py
python ../mut.py
python ../more.py
python ../last.py
python ../other.py
python ../end.py

for t in base tmle; do
  PYTHONPATH=../$t/src:/dev/shm/deps:. python ../bits.py >../$t.log 2>&1
  PYTHONPATH=../$t/src:/dev/shm/deps:. python ../b2.py >../b$t 2>&1
  PYTHONPATH=../$t/src:/dev/shm/deps:. python ../bs.py >../bs$t 2>&1
done
diff ../base.log ../tmle.log
diff ../bbase ../btmle
# Repeated diff after normalizing the expected new status and warnings.
cat ../bsbase ../bstmle
git diff --check f22542f HEAD
git status --short
jobs
exit
```

Some independent probes ran as background jobs in that same shell. I used `sed -i` only on my temporary probe scripts to correct extraction and inspection errors. No repository source or test file was edited.