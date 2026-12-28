# X340 independent plan review

**Verdict — Reopen rev 13 before coding the reach.** I found two counterexamples in which the reach restores seriously misleading intervals, including one with correct nuisance models. The proposed study and census would miss both.

**3 blockers · 5 major findings · 1 minor finding**

The counterexamples below use actual fits of the pinned library, the reach prototype where applicable, and independent calculations. The coverage calculations are sums of binomial probabilities conditional on specified treatment and retention counts. They are not simulation studies.

## Blockers

### B1. The policy mass can underestimate the clipped population by a factor of 50

**Sections 2 and 3, `evidence/reopen/cap3.py:14–19`, `longitudinal/sequential.py:316–326`**

**Input.** One visit, 40,000 independent observations, two equally sized baseline strata with identical laws. Treatment probability .02. Retention probability .20 on treatment and 1 otherwise. A stochastic intervention assigns treatment with probability .20. The outcome is an independent fair coin. Every nuisance is fitted by cell means. The cumulative lower bound is .018.

Fix the balanced treatment and retention counts at 800 treated, 160 retained treated and 39,200 retained untreated. There are 80 retained treated observations in each baseline stratum.

The following are the actual fits at balanced outcome counts.

| Fit | Estimate | SE | R | Reach | Interval |
|---|---:|---:|---:|---:|---|
| Clipped | .5000 | .002677 | .3281 | .5810 | [.49475, .50525] |
| Unclipped | .5000 | .008160 | 1 | 0 | [.48401, .51599] |

I reproduced those numbers with both the iterated-mean and hazard engines. The hazard reach follows directly from its proposed .5 multiplier.

The true clipped intervention mass is

\[
.20(1-.004/.018)=.155556.
\]

The prototype gives **.003111**. It uses the retention probability of the observed arm for the other arm. Consequently, on the 98% who were untreated it calculates a treated probability of .02, which exceeds the bound. On the remaining 2% it uses .004. The resulting mass is exactly 2% of the appropriate mass.

This is a failure of the population calculation even with perfectly measured treatment and retention probabilities.

For a second fit I changed six retained treated successes to failures. The clipped estimate was .4925, with interval [.48726, .49774], \(R=.3286\), and \(C=.5816\). The unclipped interval [.47656, .50845] covered .5. Both engines reproduced the result.

**Coverage check.** With these fixed counts, write \(U\sim\mathrm{Bin}(160,.5)\) and \(V\sim\mathrm{Bin}(39200,.5)\), independently. The estimate is \(.2U/160+.8V/39200\). Summing their probabilities using the library's logit interval, with conservative bounds on within-cell variances and between-stratum variation, gives the following bounds.

| Quantity | Conditional result |
|---|---:|
| Share for which the reach restores the interval | At least .9990 |
| Clipped coverage | At most .483 |
| Unclipped coverage | At least .930 |

The bounds allow both rare-arm stratum counts to range from 25 to 55 successes out of 80, and common-arm proportions from .48 to .52. The probability outside these ranges is at most .000904. Inside them the reach is at most .627.

This is the requested harmful law with many added intervals. It requires neither a wrong outcome model nor a handful of followers.

**Confidence — high.**

**Smallest fix.** Evaluate retention at each policy arm before summing over the arms. Where that prediction is unavailable, disable the reach exemption for that route. Add this exact law to the gates, including the hazard version. The corrected reach on the balanced frame is approximately 29.05.

### B2. Every upper-bound-only omission receives zero reach

**Sections 1–3, `utils/bounds.py:282–287`, `longitudinal/sequential.py:5308–5324`**

**Input.** One visit, 40,000 observations, half in each of two strata. Treatment probabilities .9 and .4. Outcome probabilities .7 and .3. Estimate `always` with a constant outcome learner and a correct cell-probability treatment learner. Set `g_bounds=(.01,.5)`.

This is an accepted library configuration. The coded omitted curve detects clipping in both directions. The reach uses only the positive part of \(1-g/g_b\).

| Bound | Estimate | SE | R | C | Interval |
|---|---:|---:|---:|---:|---|
| (.01, .5) | .557143 | .004359 | .07614 | 0 | [.54858, .56567] |
| (.01, 1) | .500000 | .003359 | 1 | 0 | [.49342, .50658] |

The truth is .5. The clipped estimate misses by **13.1 reported standard errors**. Rev 13 would restore the interval.

This is systematic. The population limit of the clipped fit is

\[
\frac{1.8(.7)+1(.3)}{1.8+1}=.557143.
\]

Its bias stays fixed as the sample grows, the reach stays zero, and the ratio tends to zero. Coverage tends to zero. The unclipped fit is consistent.

The identity's monotonicity and nonnegativity conditions also cease to hold with this upper bound.

**Confidence — high.**

**Smallest fix.** Apply the reach exemption only when the upper bound is 1, or when no relevant upper clipping occurred. Retain the ratio-only decision for upper clipping until a separate derivation and gate cover it.

### B3. The proposed end of the row does not meet the accepted scope

**`scope.md`, Acceptance criteria, sections 2a, 5, 8 and 9**

The scope requires at least .925 coverage where the unclipped fit attains it, comparison on the same draws by a declared margin, preservation of covering fits, or a documented limit if separation fails.

Rev 13 allows .90 in B1, omits its paired loss gate, accepts three registered floor changes, and concludes that there is no open question before coding. The existing B1 evidence already shows .923 versus .962 on shown draws in `sim3.txt`. The plan's larger probe reports .916 versus .957.

I also constructed a reverse example.

**Input.** One visit, 100,000 observations. A 2% group receives treatment with probability .01, the rest with probability .5. The outcome is an independent fair coin. Bound .2. Compare a correctly specified constant outcome learner with correct separate cell means. Fix the corresponding treatment counts at 20 and 49,000.

| Outcome learner | Balanced-frame R | Balanced-frame C | Clipped coverage | Unclipped coverage |
|---|---:|---:|---:|---:|
| Constant | .7044 | 4.2862 | .9457 | .9937 |
| Separate cell means | .7044 | 4.2862 | .8327 | .9429 |

The two balanced library fits have the same estimate, SE, ratio and reach. The coverage calculation sums the independent binomial counts under each estimating equation. The fitted constant borrows information from the large group, while the saturated regression preserves the small group's sampling variation.

The former is a common, correctly specified fit that loses its interval. This example lies outside the registered-study stop rule. B1 and B2 above show the opposite failure.

The named exception is openly disclosed. The problem is that the plan has changed the scientific acceptance criteria without resolving the original one. These results do not prove that every possible diagnostic fails. They do show that the proposed two-number diagnostic cannot support the stated general claims.

**Confidence — high.**

**Smallest fix.** Reopen the scope explicitly. Either meet its original gates or end this row as the documented limitation it permits. A narrower empirical screening rule could then be considered under separately stated acceptance criteria.

## Major findings

### M1. The error identity does not establish an upper bound or the stated variance guarantee

**Section 2, “The reach”, “Why .65”, and “So a shown interval rests on one of two arguments”**

For a fixed lower bound and a correct mechanism, the telescoping coefficient for a static plan is sound. With \(r_t=g_t/g_{b,t}\), it is

\[
v_t=\frac{I_{t-1}}{g_{t-1}}(r_{t-1}-r_t).
\]

The proposed mass is an upper bound on this coefficient under those assumptions. Three subsequent steps go beyond the identity.

* The conditional mean of the targeted pseudo-outcome residual is generally \(E[Q^*_{t+1}\mid H_t,A_t]-Q_t^*\). It need not equal \(Q_{0,t}-Q_t^*\). The later regression error matters.
* Neither pooled RMS is a pointwise upper bound on the regression error on a particular clipped history. The hazard multiplier .5 bounds a binary standard deviation, not a risk-regression error.
* Even with the correct mass and a correct cell mean, the claimed missing-variance bound of approximately \(C^2/k\) omits a covariance term.

For the last issue, take a single clipped cell dominating the variance, \(g/g_b=.9\), with \(k=16\) followers. In units of reported variance,

\[
C=\sqrt{k}(1/.9-1)=.4444,\qquad
C^2/k=.01235.
\]

The actual variance shortfall is

\[
1/.9^2-1=.23457.
\]

It is **19 times** the proposed bound. The omitted curve is correlated with the reported curve.

The normal calculations .6524 and .4640 are correct conditional on a correct SE and the stipulated bias. They do not establish those premises.

**Confidence — high.**

**Smallest fix.** Separate the telescoping identity from the empirical RMS approximation. Remove the upper-limit, missing-variance and coverage-guarantee language. Give a separate variance argument or retain the ratio decision when variance shortfall is substantial.

### M2. The census can miss its own stopping condition

**Section 2a, section 5a finding 12, `evidence/reopen/replay.py:7–20`, `replayread.py:7–17`, `tests/studies/few_cluster_longitudinal_designs.py:59–64,448–470,524–542,608–627`**

The stated stop requires at least 1,000 draws **per checked estimate**. The replay uses 100 draws and groups on design, cluster count, size, family and kind, dropping the estimate name.

There are additional discrepancies.

* The registered study constructs contrasts against `always` by calling `compose()` when absent from `result.estimates`. The replay iterates only `result.estimates`.
* The study has cluster ladders from 4 or 6 through 20, then 30 and 39, both size laws and dedicated step streams. The replay samples 12, 20 and 39 equal, and 39 unequal, on the scaled latent.
* The replay approximates the old decision by `clip <= .05` and uses `R>0` as the raw-zero test. It does not reconstruct the actual two status decisions, including inherited withholding, T2 and other competing statuses.
* Failed fits disappear from the replay denominator.

The committed `replay.txt` illustrates the pooling directly. One `rule_mean` reading has 200 rows but only 100 draws. A 7% loss on one of two equally represented estimates and no loss on the other becomes 3.5%.

Even without pooling, a cell with a true 7% loss has probability **.2914** of yielding five or fewer losses in 100 draws. Five losses give a lower exact 95% limit of .0164. An initial screen can easily miss a real stop.

The named `stochastic_mean` exception is numerically candid. Its reported .212 loss and .933 coverage clearly activate the stated stop. The claim that the other estimates escape it has not been established.

**Confidence — high.**

**Smallest fix.** Replay the registered row builder, including composed contrasts and the declared streams, keyed by estimate name. Compare both actual status paths on the same draws. Require the promised count for each claimed cell and report missing draws. Freeze the exception list before this pass.

### M3. K4 and B1 do not gate the population whose coverage they claim

**Section 5, “The claim it gates”, gate table, pilot rules and red-cell decisions**

The stated new claim concerns the added set

\[
A=\{R<.95,\ C<.65,\ \text{otherwise eligible}\}.
\]

Both gates read all shown intervals. The original ratio-passing intervals can conceal poor coverage in \(A\).

For example, suppose K4 shows all draws, .80 pass the ratio and cover .96, and .20 are restored and cover .84. Aggregate coverage is .936. Suppose the reference covers .94 overall with few paired disagreements. The aggregate gates can pass despite clear failure of the new condition.

A second mutant sets the reach to zero on just the hazard-policy route in B1 of this review. S1, K4 and the planned Mix B1 do not exercise it. All three gates could remain unchanged.

There is also a decision gap. The red-cell paragraph does not assign an outcome to the new *price* and *small reach* gates. The pilot specifies B1's replacement threshold but does not explicitly assign B1 a pilot sample count in the sizing list.

**Confidence — high.**

**Smallest fix.** Gate the added set itself, with a minimum number of added intervals and its own absolute and paired reference coverage. Retain the existing aggregate checks. Declare the red-cell action and pilot count for each new gate.

### M4. The working-model interface discards information needed for the reach

**Section 8, `longitudinal/msm.py:1065–1098,1108–1154`, `longitudinal/blip.py:613–650,1650–1668`**

The proposed coefficient reach multiplies each cell's scalar `omission_reach_scaled` by an absolute projection loading. The implementation permits a design and projection weight that vary by observation. The coefficient curve multiplies the cell contributions by those row-specific loadings before aggregation.

**Input.** Two equally sized baseline groups, projection loading 0 in the first and 2 in the second. Put all the clipped mass in the first group, then move the same mass to the second. Hold the cell RMS and scalar cell reach fixed.

The relevant weighted mass changes from 0 to twice the original mass. The filed scalar is identical. No operation on that scalar alone recovers both answers.

There is also an outcome-scale issue. `cell_terms()` explicitly unscales the residuals before constructing coefficient curves. Section 8's formula uses scaled cell reach and omitted curves without specifying the corresponding unscaling. A continuous outcome multiplied by 100 exposes this error.

For blips, pre-node retention can move the projection weight even when no within-cell cumulative bound moves. The cell reach in that case is zero. The proposed reach for this additional source is unspecified.

**Confidence — high.**

**Smallest fix.** Preserve the information needed to aggregate mass with absolute row-level coefficient loadings, apply the outcome scaler explicitly, and specify pre-node retention's contribution. Require an unequal-loading and continuous-outcome witness before committing X338 to this interface.

### M5. The reach routes and tests leave consequential cases unspecified

**Sections 3–4, tests 5, 6, 11, 13 and 14, `inference/results.py:1176–1223,1429–1430,1460–1480`, `inference/influence.py:5594–5650`, `longitudinal/separable.py:714–734`**

Five omissions matter.

| Route | Failing input or control | Consequence |
|---|---|---|
| Derived estimates | Two levels with SE .10 and .10, each reach .40, contrast SE .05 | Correct reach is 1.60. Adding standardized reaches gives .80. With contrast SE .20 the correct value is .40. |
| Repeated fits | Draws \((R,C)=(.2,.1),(.8,.8)\) | The second draw withholds. Reporting the minimum ratio from the first draw, as current code does, misexplains the decision. |
| Stored results | A saved ratio-only result loaded after the field is added, followed by a derived contrast or restricted mean | No recorded numerator exists. The plan gives no compatibility or refusal rule. |
| Separable effects | Composed survival .8 and factual survival .08 at a later node | The actual factor in the clever weight can be 10. Adding two static-arm masses does not account for it. |
| Trimmed and continuous policies | Mixed categorical/continuous nodes, arm-dependent retention or a trim that changes the implied mechanism | The prototype's `fit.node_ratio is not None` branch applies across visits. It does not distinguish categorical policy nodes by visit. The plan's tests do not require this mixed witness. |

The derived-estimate issue is preventable by implementing the intended numerator calculation consistently. Section 3 says to store a reach and add reaches, without fully specifying the numerator conversion or the correct SE after transformation. The existing code stores the standardized ratio separately from the curve. A similarly explicit distinction is needed here.

Test 13's independent reconstruction is useful, but reconstructing the same observed-arm retention substitution will bless the wrong answer in B1. Test 14 needs an explicit \(R\ge.95,\ C\ge.65\) witness to reject a reach-only implementation.

**Confidence — high on the required information and missing tests, medium on the magnitude of the separable and mixed-policy failures.**

**Smallest fix.** Store an unstandardized numerator on a declared scale, standardize at each final estimate, and add the cases above to the route tests. Preserve the deciding draw's paired diagnostics. Give old artifacts an explicit unsupported-recomputation path. Derive the separable and mixed-policy mass from their actual weights before enabling the exemption.

## Minor finding

### m1. The evidence tables use different cuts without a consistent audit trail

**Section 5a finding 12, `evidence/reopen/cut.py:10–17`, `evidence/reopen/v3/table.txt`, `evidence/reopen/README.md`**

`cut.py` computes .329, .5, .6, .66 and .75 and prints .329, .5, .66 and .75. The plan uses .65. `sim3.py` and `replayread.py` do use .65.

For example, a draw with \(R=.8,C=.655\) is shown in the .66 table and withheld by the declared rule. This matters particularly for the cells deliberately placed at the cut.

**Confidence — high.**

**Smallest fix.** Regenerate the descriptive tables at .65 and label each table with its threshold, code revision and denominator.

## Checks with no finding

| Check | Result |
|---|---|
| Feasibility of computing the coded ratio | **No finding.** The balanced saturated fit independently gives .7044, matching the library. Its .833 versus .943 coverage illustrates a genuine omission the ratio detects. |
| Static lower-bound telescoping coefficient | **No finding** under a correct mechanism, common fixed lower bound, and appropriate at-risk history. |
| Use of at-risk rows | **No finding** for the static-plan mass. Excluding current nonfollowers would be wrong. |
| Normal-reference cut arithmetic | **No finding.** The reported .6524 and .4640 bias values are correct under the assumed normal model and SE. |
| S1 as a regression witness | **No finding.** The retained evidence shows the older reach leaves harmful intervals in place. Accumulating later residual sizes addresses that particular failure. |
| K4 and B1 sample sizes in isolation | **No finding** with the proposed full-study counts and the plan's central assumptions. For example, 11,400 shown B1 draws at true .916 give approximately .9996 probability of clearing the .90 exact lower-limit gate. This does not establish the combined design power or added-set coverage. |
| Coded derived omission | **No finding.** The existing `smooth_contrast` and ratio paths compute the omitted curve before deciding support, and stored restricted means use the linear-functional path. |
| Named exception disclosure | **No finding** about the reported exception being concealed. It is stated explicitly. The completeness of the search and the resulting acceptance decision are separate findings above. |
| Structural check | **No finding** in preserving its previously measured refusal condition as a separate rule. |

## Limits of this review

I did not run a test suite, registered study, Monte Carlo study, or full census. I did not reproduce the 4,125-draw exception or the claimed combined study power. The independent coverage calculations condition on treatment and retention counts, as specified above.

I exercised actual static, stochastic, censored and hazard fits. I inspected the code for separable effects, trimming, continuous and mixed policies, weights, clusters, repeated splits, stored results and working models. I did not establish separate numerical coverage counterexamples for every one of those routes, or for long panels and clustered wrong-model fits. The two blockers with numerical fit evidence already defeat the proposed general rule.

The reach is not implemented on the branch. All statements about its eventual status decisions apply the proposed rule to the coded ratio and the prototype or hand-computed reach.

I opened only `plan.md`, `scope.md` and material inside `evidence/` in the plan row. I did not open a review or progress file.

## Commits read

| Material | Commit |
|---|---|
| Library | `26816f20eb95bb244bc55038de4b3b872e725c85` |
| Verified merge base | `45645f681277d86eeb02caeaabf3206d14cba452` |
| Plan, scope and evidence | `3bf83ddd62c6d7c67ea22acefe45ed65858aa90b` |

The checked-out plan paths matched the requested commit.

## Commands and tools

**Tools used:** shell execution and shell-session input only. No app, connector, browser, `gh`, delegated agent, push or post.

One procedural deviation occurred. The first shell terminated when I interrupted the file-by-file lazy Git fetch. Its `/dev/shm` contents did not survive. I started one replacement shell, fetched the permitted evidence blobs in a batch, and completed all reading and probes there. All created files and dependency installations were confined to `/dev/shm`.

The following is the command inventory. Repository owner components are omitted as requested. Repeated inspection commands are grouped by command and arguments. `r` denotes the checked-out plan row and `t` the library checkout.

<details>
<summary>Setup, inspection, calculations and verification commands</summary>

```bash
cd /dev/shm
HISTFILE=/dev/null bash --norc -i
stty -echo
export HOME=/dev/shm TMPDIR=/dev/shm XDG_CACHE_HOME=/dev/shm
export PYTHONDONTWRITEBYTECODE=1 OPENBLAS_NUM_THREADS=1

git clone -q --filter=blob:none --no-checkout <library-public-url> tmle
cd tmle
git fetch -q origin claude/project-thread-qairtg
git sparse-checkout init --no-cone
printf '/*\n!/tests/canonical/*/\n' > .git/info/sparse-checkout
git checkout -q 26816f20eb95bb244bc55038de4b3b872e725c85
cd /dev/shm
git clone -q --filter=blob:none --no-checkout <plans-public-url> plans
cd plans
git checkout -q 3bf83ddd62c6d7c67ea22acefe45ed65858aa90b \
  -- rows/X340/plan.md rows/X340/scope.md rows/X340/evidence
# Interrupted during the initial evidence fetch.
# The first shell also had queued inspection commands.
cd /dev/shm/plans/rows/X340
wc -l plan.md scope.md
grep -n '^#' plan.md
df -h /dev/shm
head -180 plan.md
pwd

# Replacement shell.
cd /dev/shm
ls
HISTFILE=/dev/null bash --norc -i
stty -echo
export HOME=/dev/shm TMPDIR=/dev/shm XDG_CACHE_HOME=/dev/shm
export PYTHONDONTWRITEBYTECODE=1 OPENBLAS_NUM_THREADS=1
p=3bf83ddd62c6d7c67ea22acefe45ed65858aa90b
git clone -q --filter=blob:none --no-checkout <plans-public-url> plans
cd plans
git checkout -q "$p" -- rows/X340/{plan.md,scope.md} 2>../log
cd rows/X340
grep -n '^#' plan.md
head -130 plan.md
r=$PWD
git ls-tree -r "$p" -- evidence | awk '{print $3}' |
  git fetch -q --no-tags --no-write-fetch-head \
  --filter=blob:none --stdin origin 2>/dev/shm/fetchlog
git checkout -q "$p" -- evidence 2>>/dev/shm/fetchlog

cd /dev/shm
git clone -q --filter=blob:none --no-checkout <library-public-url> tmle
cd tmle
git fetch -q origin claude/project-thread-qairtg
git sparse-checkout init --no-cone
printf '/*\n!/tests/canonical/*/\n' > .git/info/sparse-checkout
git checkout -q 26816f20eb95bb244bc55038de4b3b872e725c85 2>../liblog
t=$PWD
cd "$r"
sed -n '131,191p;216,302p;388,446p' plan.md
sed -n '203,215p;365,386p' plan.md
cat scope.md evidence/reopen/cap3.py
head -95 evidence/reopen/sim3.py
cd "$t"
git rev-parse HEAD
export PYTHONPATH=$t/src:$t
python -c 'import cleverly'
grep -A16 '^dependencies' pyproject.toml
python -m pip install --target /dev/shm/deps --no-deps narwhals -q
export PYTHONPATH=/dev/shm/deps:$PYTHONPATH:$r/evidence/reopen
python -c 'import cleverly,sklearn;print(sklearn.__version__)'
cd src/cleverly
grep -nE 'one_step|def _score_terms' longitudinal/hazard.py
git grep -n 'bound_ratio' -- '*.py' | head -85
python -m pip install --target /dev/shm/deps --no-deps cloudpickle -q
python -c 'import cleverly,sklearn;print(sklearn.__version__)'
grep -nE 'hazard|fit\(' "$t/tests/discrete_law_hazard_time_varying.py" | tail -25
grep -nE 'cumulative_with_unbounded|node_ratio|g_bounds' longitudinal/sequential.py | head -42
cat "$r/evidence/reopen/replayread.py"
sed -n '521,580p;5539,5572p' longitudinal/sequential.py
grep -nE 'censor|retention' longitudinal/sequential.py | head -42
cat "$r/evidence/reopen/replay.py" | head -70
grep -nE 'survival=|event=|hazard_learner=' "$t"/tests/test_longitudinal_hazard*.py | head -14
sed -n '316,329p' longitudinal/sequential.py
cd "$t"
git grep -n 'Stochastic(' tests | head -12
git grep -n 'censoring=\["C1"\]' tests | head -8
grep -nE 'def .*floor|PROPERTY_|CLUSTERS|SIZES' tests/studies/few_cluster_longitudinal_designs.py | head -35
ls "$r/evidence/reopen" | head -60
sed -n '25,64p' tests/longitudinal_policies.py
sed -n '560,606p' tests/studies/few_cluster_longitudinal_designs.py
head -20 "$r/evidence/reopen/replay.txt"
grep -n 'class Cell' tests/discrete_law_hazard_time_varying.py
sed -n '40,80p' tests/e2e/test_hazard_survival.py
grep 'import Stochastic' tests/longitudinal_policies.py

cd /dev/shm
cat > probe.py <<'PY'
# Initial one-visit treatment, retention and stochastic-policy probe.
# The corrected executable version is given below.
PY
export PYTHONWARNINGS=ignore CLEVERLY_NUM_THREADS=1
python probe.py
sed -i 's/SDR,Stochastic/SDR\nfrom cleverly.interventions import Stochastic/' probe.py
python probe.py
sed -i 's/baseline=\["W"\]/baseline=[]/' probe.py
python probe.py 2>&1 | tail -8
sed -i 's/baseline=\[\]/baseline=["W"]/;s/np.zeros(len(a))/np.arange(len(a))\/\/2%2/' probe.py
python probe.py 2>&1 | tail -10
sed -i 's/x.inference_status/x.supplies_inference/' probe.py
python probe.py
grep -nE 'def .*interval|def .*wald' "$t"/src/cleverly/inference/influence.py | head -24
sed -n '3156,3226p' "$t"/src/cleverly/inference/influence.py
sed -n '303,338p' "$r/plan.md"
grep -nE 'def .*trim|implied|node_ratio' "$t"/src/cleverly/longitudinal/hazard.py | head -36
head -55 "$r/evidence/reopen/B1_floor_replay.py"

cat > calc.py <<'PY'
# Binomial probability summation and exact gate calculations below.
PY
python calc.py
cd "$t/src/cleverly"
grep -nE 'fluctuat|weighted.*offset' longitudinal/sequential.py | tail -32
grep -nE 'BOUND|upper' utils/bounds.py | head -25
sed -n '1190,1225p' inference/results.py
grep -nE 'def _fluctuate_node|intercept|as a weight' longitudinal/sequential.py | head -25
grep -nE 'def _finish|point|correction' longitudinal/sdr.py | head -25
grep -nE 'def .*omitted|unbounded <|bounded >|!= bounded' longitudinal/sequential.py
sed -n '193,203p' "$r/plan.md"
cd /dev/shm
sed 's/for b in/ dumm=0\nfor b in/' probe.py |
  sed 's/^ dumm=0/d.loc[1:11:2,"Y"]=0/' > off.py
python off.py
sed -n '5296,5338p' "$t/src/cleverly/longitudinal/sequential.py"
cat > reverse.py <<'PY'
# Static constant-versus-cell-mean probe and probability summation.
PY
python reverse.py
cat > upper.py <<'PY'
# Upper-bound probe below.
PY
python upper.py

cd "$t/src/cleverly"
grep -nE 'scaled|loading|inverse' longitudinal/msm.py | tail -32
grep -nE 'def .*save|def .*load|pickle' estimators/serialize.py | head -18
grep -nE 'retention|probabilit|inverse' longitudinal/separable.py | tail -24
grep -n 'def .*ratio\|def .*contrast\|median_estimates' inference/results.py | head -35
grep -nE 'CANDIDATES|STEP|chain' "$t/tests/studies/few_cluster_longitudinal_designs.py" | head -24
sed -n '1020,1098p' longitudinal/msm.py
sed -n '700,741p' longitudinal/separable.py
sed -n '5970,6053p' longitudinal/estimator.py
sed -n '715,754p;880,917p' "$t/tests/studies/few_cluster_longitudinal_designs.py"
sed -n '343,365p' "$r/plan.md"
grep -nE 'clip|ratio' longitudinal/sequential.py | grep -E '^3[0-6]' | head -35
sed -n '1108,1158p' longitudinal/msm.py
grep -nE 'class .*Blip|cell_terms|residual|retention' longitudinal/blip.py | tail -29
grep -n 'bound_ratio\|omission\|omitted_curve' inference/results.py
grep -nE 'def .*omitted_ratio|centring' inference/influence.py | head -29
sed -n '1,32p' "$r/evidence/reopen/sim3.txt"
history | tail -12

cd /dev/shm
sed -e 's/^d\[.W.\]=1\*a/i=np.arange(100000); a=i<2000; d=pd.DataFrame(dict(W=a*1))/' \
  -e 's/20400/51000/g;s/19600/49000/g;s/39200/98000/g;s/9000,10601/23000,26001/g;s/40000\*39999/100000*99999/g;s/800\*\.98/2000*.98/g;s/\[5,40\]/[5,100]/g;s/w==40/w==100/g' \
  reverse.py > pair.py
python pair.py
cd "$t"
git grep -n 'survival_model="hazard"' tests/unit | head -10
git merge-base HEAD origin/main
cd "$r"
git diff --cached --quiet "$p" -- plan.md scope.md evidence
echo $?
cd "$t"
sed -n '2550,2610p' tests/unit/_capability_sweep_support.py
grep -nE 'survival_outcome|survival=|outcome=\[|event=' tests/unit/test_longitudinal_bounds.py | head -16
grep -nE 'survival|event' src/cleverly/longitudinal/estimator.py | grep '^8[34]' | head -24
head -20 /dev/shm/pair.py
sed -n '8430,8465p' src/cleverly/longitudinal/estimator.py
grep -n 'outcome_type\|outcome_kind\|survival: bool' src/cleverly/longitudinal/estimator.py | tail -15
cd /dev/shm
sed -e 's/LTMLE({/LTMLE(survival_model="hazard",regimens={/' \
  -e 's/outcome="Y"/outcome=["Y"]/' \
  -e 's/CellMeans()/CellProbabilities()/' \
  -e '/print(caps/d' probe.py > hz.py
python hz.py 2>&1 | tail -6
history | grep -E '^ +[0-9]+ ' | cut -c1-94
sed 's/d.loc\[1:11:2,"Y"\]=0/d.loc[1:11:2,"Y"]=0/;s/LTMLE({/LTMLE(survival_model="hazard",regimens={/;s/outcome="Y"/outcome=["Y"]/;s/CellMeans()/CellProbabilities()/;/print(caps/d' off.py > hzoff.py
python hzoff.py
cat "$r"/evidence/reopen/README.md | head -28
grep -nE 'def .*risk|def .*cumulative|def .*admi' "$t/src/cleverly/longitudinal/estimator.py" | head -28
grep -nE 'always|never|FOLDS|CROSS|def estimands|LADDERS' "$t/tests/studies/few_cluster_longitudinal_designs.py" | head -32
grep -nE 'k2_l3_censored_end|\.65|\.66' "$r/evidence/reopen/v3/table.txt" | head -10
sed -n '5880,5908p' "$t/src/cleverly/longitudinal/estimator.py"
grep -nE 'class .*Result|def .*repeat|def .*draw' "$t/src/cleverly/inference/results.py" | head -25
history | sed -E 's@github.com/[^/ ]+/@github.com/OWNER/@g' > /dev/shm/commands.txt
sed -n '55,76p;518,561p;608,642p' "$t/tests/studies/few_cluster_longitudinal_designs.py"
sed -n '1460,1498p' "$t/src/cleverly/inference/results.py"
grep -n 'def .*ratio\|def .*contrast\|def .*restrict' "$t/src/cleverly/longitudinal/estimator.py" | head -20
grep 'k2_l3_censored_end' "$r/evidence/reopen/v3/table.txt" | head -2
sed -n '1410,1444p;3341,3381p;5250,5269p' "$t/src/cleverly/longitudinal/estimator.py"
grep -nE 'ratio|trim' "$t/src/cleverly/longitudinal/sequential.py" | grep -E 'implied|trimmed' | head -15
grep -nE '^def |^class ' "$t/src/cleverly/longitudinal/blip.py" | grep -E 'curve|influence|stage|cell'
head -30 "$r/evidence/reopen/cut.py"
grep -nE 'def .*trim|def .*cumulative|def bound_implied|maximum|minimum' "$t/src/cleverly/longitudinal/ratio_trim.py" | head -30
grep -nE 'class |def ' "$t/src/cleverly/longitudinal/blip.py" | grep -E 'fit|equation|projection|curve' | head -17
grep -n 'def omitted_ratio' "$t/src/cleverly/inference/influence.py"
history | sed -E 's@github.com/[^/ ]+/@github.com/OWNER/@g' > /dev/shm/commands.txt
wc -l commands.txt
sed -n '613,650p;1650,1672p;2364,2399p' "$t/src/cleverly/longitudinal/blip.py"
sed -n '4840,4872p' "$t/src/cleverly/inference/influence.py"
history | sed -E 's@github.com/[^/ ]+/@github.com/OWNER/@g' > /dev/shm/commands.txt
```

</details>

<details>
<summary>Python probe bodies and hand calculations</summary>

The final corrected `probe.py` body was as follows. The first attempts imported `Stochastic` from the wrong module, supplied a constant and then an empty baseline, and requested a nonexistent status attribute. The shell edits above corrected those issues.

```python
import pandas as pd,numpy as np
from cleverly.longitudinal import LTMLE,SDR
from cleverly.interventions import Stochastic
from tests.discrete_law_hazard_time_varying import CellProbabilities,CellMeans
from cap3 import parts,caps
from sklearn.dummy import DummyClassifier

a=np.arange(40000)<800
c=(~a)|(np.arange(40000)<160)
d=pd.DataFrame(dict(
    W=np.arange(len(a))//2%2,
    A=a*1,C=c*1,
    Y=np.where(c,np.arange(len(a))%2,np.nan)))
q=Stochastic(lambda h:np.tile([.8,.2],(len(h),1)),
             'q',density_kind='known')
for b in [.018,1e-6]:
    f=LTMLE({'policy':(q,)},g_bounds=(b,1.),n_folds=1,
        outcome_learner=CellMeans(),
        treatment_learner=CellProbabilities(),
        censoring_learner=CellProbabilities(),
        simultaneous=False,random_state=1).fit(
            d,outcome="Y",treatment=["A"],baseline=["W"],
            time_varying=[[]],censoring=["C"])
    for x in f.estimates.values():
        print(b,x.psi,x.plugin_std_error,x.bound_ratio,
              x.plugin_interval,x.supplies_inference)
    print(caps(f),parts(f,next(iter(f.fits.values())),True))
```

`calc.py`:

```python
import numpy as np
from scipy.stats import binom,norm,beta
from scipy.special import logit

a=np.arange(161)[:,None]
c=np.arange(18800,20401)
x=.2*a/160+.8*c/39200
p=binom.pmf(a,160,.5)*binom.pmf(c,39200,.5)
z=abs(logit(x)*x*(1-x))/norm.ppf(.975)
tail=4*(binom.cdf(24,80,.5)+binom.cdf(9407,19600,.5))
for se in [.00267735534,.00815985890]:
    print(se,(p*(z<=se*np.sqrt(1-.375**2))).sum()-tail,
          (p*(z<=np.hypot(se,.054/200))).sum()+tail)
print(tail,.001555556/(.00267735*np.sqrt(1-.375**2)))
for n in [11400,9000,1800]:
    print(n,beta.ppf(.005,round(.916*n),n-round(.916*n)+1),
          binom.sf(np.searchsorted(
              beta.ppf(.005,np.arange(1,n+1),
                       n-np.arange(1,n+1)+1),.90),n,.916))
print(binom.cdf(5,100,.07),beta.ppf(.025,5,96))
```

`reverse.py`, subsequently transformed into `pair.py` by the listed `sed` command:

```python
exec(open('probe.py').read().split('for b in')[0])
d['W']=1*a
d['A']=((np.arange(len(a))<20)|
        ((~a)&(np.arange(len(a))<20400)))*1
d['Y']=np.arange(len(a))%2
for model in [DummyClassifier(),CellMeans()]:
    f=LTMLE({'always':(1,)},g_bounds=(.2,1.),n_folds=1,
        outcome_learner=model,
        treatment_learner=CellProbabilities(),
        simultaneous=False).fit(
            d,outcome='Y',treatment=['A'],
            baseline=['W'],time_varying=[[]])
    x=next(iter(f.estimates.values()))
    print(x.psi,x.plugin_std_error,x.bound_ratio,caps(f))

from scipy.stats import binom
from scipy.special import logit
u=np.arange(21)[:,None]
v=np.arange(9000,10601)
p=binom.pmf(u,20,.5)*binom.pmf(v,19600,.5)
for w in [5,40]:
    h=(u*w+v*2)/(20*w+39200)
    for j in [5,40]:
        se=np.sqrt(((u*(1-h)**2+(20-u)*h**2)*j*j+
                   (v*(1-h)**2+(19600-v)*h**2)*4)/
                   (40000*39999))
        if w==40:
            se=np.sqrt((20*u/20*(1-u/20)*j*j+
                       4*v*(1-v/19600)+
                       800*.98*(u/20-v/19600)**2)/
                       (40000*39999))
        print(w,j,p[abs(logit(h)*h*(1-h))<1.959963985*se].sum())
```

`upper.py`:

```python
exec(open('probe.py').read().split('for b in')[0])
i=np.arange(len(a))
d['W']=i//20000
d['A']=(i%20000<np.where(i<20000,18000,8000))*1
d['Y']=(i%10<np.where(i<20000,7,3))*1
for h in [.5,1.]:
    f=LTMLE({'always':(1,)},g_bounds=(.01,h),n_folds=1,
        outcome_learner=DummyClassifier(),
        treatment_learner=CellProbabilities(),
        simultaneous=False).fit(
            d,outcome='Y',treatment=['A'],
            baseline=['W'],time_varying=[[]])
    x=next(iter(f.estimates.values()))
    print(x.psi,x.plugin_std_error,x.bound_ratio,
          x.plugin_interval,caps(f))
```

The remaining Python files were the direct transformations listed in the shell commands. No study driver was executed.

</details>