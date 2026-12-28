# X347 independent plan review, repeat

**Recommendation — amend before implementation.** Rev 5 closes the original B2 and B3 mechanisms. B4 needs a narrower refusal and an explicit policy-arm check.

## Blockers

No finding.

## Major findings

### B4 — The refusal discards a valid fit after a full node

**Plan item 7, implementation item 8, T15. High confidence.**

I used 400 rows, the known rule `A=W`, 200 followers, 180 positive-weight followers who all failed at visit 1, and 20 zero-weight survivors. There was no censoring. The control remained supported.

| Estimate | Hazard repair | Iterated mean |
|---|---:|---:|
| Rule, visit 1 | 1, withheld | 1, withheld |
| Rule, visit 2 | 1, withheld | 1, withheld |
| Control, visit 1 | .5744681 | .5744681 |
| Control, visit 2 | .6808511 | .6968171 |

Each control estimate and interval matched its corresponding control-only fit. Adding the proposed shared positive-weight guard and suppressing the erroneous rule hint refused **both entire fits**.

Here the empirical survival probability after visit 1 is zero. Later hazards carry zero mass in the cumulative incidence. Requiring another supported risk set loses an estimable result and unrelated control inference.

**Smallest fix:** retain the check’s exception after an absorbing full node for an attainable limit. Carry the cumulative incidence forward, withhold its interval, and skip subsequent unsupported regressions. Keep the refusal when censoring emptied the risk set or a bound leaves positive survival mass. Change T15 accordingly.

### B4 — Aggregate support can conceal an unsupported policy arm

**Implementation item 8, `sequential.py:3733–3743, 3745–3781, 4109–4110`. High confidence in the counterexample, medium confidence in the intended implementation.**

I assigned weight 1 to 200 untreated rows and weight 0 to 200 treated rows. Untreated risk was .2. A stochastic policy assigned treatment probability .9.

| Model | Estimate | 95% interval |
|---|---:|---:|
| Hazard, `fix.patch` | .02045 | .011853–.035062 |
| Iterated mean | .20000 | .189130–.211332 |

Both still passed when I made `_require_regimen_followers` read positive weights. The separate `_check_policy_arm_support` could still see the zero-weight treated observations.

The policy has followers, but 90% of its intervention mass has no weighted outcome support. Neither interval is justified.

**Smallest fix:** specify that the positive-weight training mask reaches **both** checks, including their fold-specific and recursion callers. Check demanded policy levels against positive-weight histories as well. Add this example to T15. The present aggregate-support cases would miss this defect.

## Minor findings

### B2 — T7 does not independently test projection exclusion

**Implementation item 9, T7, `estimator.py:5004–5019`. High confidence.**

With 160 of 200 followers failing at visit 1 and the rest failing at visit 2, bounded above by .1, both repaired algorithms gave:

| Horizon | Estimate | 95% interval |
|---|---:|---:|
| 1 | .800000 | .738731–.849822 |
| 2 | .820000 | withheld |

The first horizon matched its standalone fit. The second is correctly `.8 + .2 × .1 = .82`.

I then disabled only the projection exclusion while retaining the repaired earlier-horizon state. **The numerical output was identical.** The two levels were already ordered.

**Smallest fix:** add a direct projection test with an ordinary .80 followed by an excluded .55. Require `.80, .80` and an unchanged ordinary influence curve. Ordinary joint projection gives `.675, .675`. Retain T7 for the state-reuse repair.

### B3 — T10 needs an explicit significance level, and the reason is too specific

**Implementation item 10, T10, `inference/bootstrap.py:602–616`. High confidence.**

I used 40 draws with deviations 1 through 40 and unit standard errors, replacing the first specified number of standard errors with zero.

| Zero SEs | 95% critical value | 90% critical value | Draws read |
|---:|---:|---:|---:|
| 0 | 39 | 37 | 40 |
| 1 | 40 | 38 | 40 |
| 2 | no finite value | 39 | 40 |
| 20 | no finite value | no finite value | 40 |

At 95%, rank 39 already lands on infinity with two zero scales. T10 should explicitly use 90% for its two-versus-twenty example, or one versus twenty at 95%.

A zero standard error can also arise from all events, a constant contrast, or a zero numerator and denominator. Infinity in the last case is a conservative convention. The proposed explanation about losing every event is too narrow.

**Smallest fix:** name the zero replicate standard errors in the reason and pin the alpha, rank, count and absence of a band. The sketch still constructs a band with missing endpoints, as the amendment acknowledges.

## Disposition

| Finding | Rev 5 | Would the proposed test catch omission? |
|---|---|---|
| B2 | Original defect closed. Earlier-state reuse and excluding withheld levels are sound. | State reuse yes. Projection exclusion independently no. |
| B3 | Original defect closed conservatively. The joint critical value can rise or the whole band disappear. Point estimates and pointwise inference remain unchanged. | Yes, with the numerical clarification above. |
| B4 | Positive-weight support is correct for both models. The full-node refusal goes too far, and policy-level support needs specification. | Ordinary missing support yes. T15 currently requires the over-refusal and misses partial policy support. |

**Registered studies — no finding in the draws checked.** I counted directly from the registered laws and seeds for `canonical_hazard_multinode`, without fitting. Across 2,400 base and 2,400 four-node draws, the five regimens had minimum first-visit event counts of `(151,79,139,250,250)` and `(35,30,33,84,84)` respectively, ordered never, always, rule, policy, stay. The minimum remaining event-free follower counts were 181 and 25. Neither stream supplies a changed draw. This was a targeted search, not an exhaustive clearance of section 5. I found no verified registered numerical change.

## Commits and execution record

- Library `e59fdeb8458d27a852d4f4dd1c1f962501e9c7d9`
- Plan amendments `b38488f13cbca4b79ffa2d136ad7c6342f82ed11` → `cf99577da3149859a6f357afa75c2b8cd73b09dd`

**Tools:** shell execution and terminal input only. No app, connector, `gh`, test suite, study runner, push or post. All writes were under `/dev/shm`. The original shell exited when I interrupted a stalled probe. Its workspace was unavailable on reconnect, so I repeated setup in one replacement shell. This deviated from the single-shell requirement.

<details>
<summary>Command record, with repository URLs abbreviated to omit account details</summary>

`LIB` and `PLANS` denote the two public clone URLs supplied in the request. `OLD`, `NEW` and `BASE` denote the hashes above. Repeated terminal polls are omitted.

```bash
cd /dev/shm && HISTFILE=/dev/null bash --noprofile --norc
export HOME=/dev/shm TMPDIR=/dev/shm PYTHONDONTWRITEBYTECODE=1 PS1='$ '
git clone -q --filter=blob:none --no-checkout "$LIB" tmle
cd tmle
git fetch -q origin claude/project-thread-mf2t03
git sparse-checkout init --no-cone
printf '/*\n!/tests/canonical/*/\n' > .git/info/sparse-checkout
git checkout -q "$BASE"
cd /dev/shm
git clone -q --filter=blob:none --no-checkout "$PLANS" plans
cd plans
git fetch -q origin claude/project-thread-31bgud
git checkout -q "$NEW" -- rows/X347/{plan.md,scope.md,probes,independent-plan-review.md,independent-plan-review-check.md,evidence-review}
p=/dev/shm/plans/rows/X347
git diff "$OLD" "$NEW" -- rows/X347/plan.md
ls $p/{probes,evidence-review}
export GIT_PAGER=cat
df -h /dev/shm
git diff "$OLD" "$NEW" -- rows/X347/plan.md | grep -E '^\+|^@@'
e=$p/evidence-review
cd /dev/shm
cp -a tmle try
cd try
git apply $p/probes/prototype.patch
ls
cat $e/fix.patch
cat $e/support.py
python -c 'import numpy,pandas,scipy,sklearn'
git apply -R $p/probes/prototype.patch && git apply $e/fix.patch
export PYTHONPATH=$PWD/src:$e OPENBLAS_NUM_THREADS=1 X347=drop
cat $e/helpers.py
grep -nE 'B2|B3|^def |argv' $e/findings.py
cd src/cleverly/longitudinal
grep -n -A50 '^def _require_regimen_followers' sequential.py
grep -n '_require_regimen_followers' *.py
python -c 'import cleverly'
cd ../../..
grep -A15 '^dependencies' pyproject.toml
python -m pip install -q --target src --no-deps narwhals
python -c 'import cleverly'
sed -n '3655,3750p' src/cleverly/longitudinal/sequential.py
head -36 $e/findings.py
ls tests/studies | grep -E 'hazard|surv|boot'
python $e/findings.py | grep B2
python $e/support.py b4 | grep -E 'static|B4 iter'
python -m pip install -q --target src --no-deps cloudpickle
python -c 'import sklearn,cleverly; print(sklearn.__version__)'
head -33 $e/findings.py
grep -nE 'seed|rare|^N|^R|^def ' tests/studies/survival_node_bounds_{properties,law}.py | head -45
python $e/findings.py | grep B2
python $e/support.py b4 | grep -E 'static|B4 iter'
```

Terminal interruption used Ctrl-Z, Ctrl-C and `pwd`. Reconnection attempted `cd /dev/shm/try && HISTFILE=/dev/null bash --noprofile --norc`. Setup was repeated from `/dev/shm` with the same clones, fetches, hashes and plan paths, using the following narrower library checkout and dependency installation.

```bash
printf '/src/\n/tests/studies/*.py\n/tests/studies/evidence/*.py\n' > .git/info/sparse-checkout
git checkout -q "$BASE" 2>../err
# Plan path checkout as above, with 2>../err2
p=/dev/shm/plans/rows/X347
e=$p/evidence-review
cd /dev/shm
cp -a tmle try
cd try
git apply $p/probes/prototype.patch &&
git apply -R $p/probes/prototype.patch &&
git apply $e/fix.patch
export PYTHONPATH=$PWD/src:$e OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 X347=drop GIT_PAGER=cat
python -m pip install -q --target src --no-deps cloudpickle narwhals
l=src/cleverly/longitudinal
b=src/cleverly/inference/bootstrap.py
sed -n '620,680p' $b
grep -nE 'weight|support' $e/fix.patch | head -22
cat >check.py <<'PY'
from support import *
from cleverly.inference.bootstrap import studentized_critical_value as cv
for k in [0,1,2,20]:
 s=np.ones((40,1));s[:k]=0
 for alpha in [.05,.1]: print(k,alpha,cv(np.array([0.]),np.arange(1.,41.)[:,None],s,alpha=alpha))
d=weighted(False); d['C2']=1; d.Y2=d.Y2.fillna(0); d.loc[f[20:],['Y1','Y2']]=1
for h in [[1],[1,2]]:
 go('full',d,{'rule':rule,'ctl':0},'ctl',h,fx=fx,censoring_learner=Const())
go('empty',weighted(False),{'rule':rule,'ctl':0},'ctl',[1,2],fx=fx,censoring_learner=Const())
PY
grep -A5 '^def studentized' $b
timeout 30 python -u check.py >out 2>&1 &
sed -n '1,22p;30,34p' $e/findings.py | sed '/^# B2/i g=np.random.default_rng(1).permutation(f); e1=np.zeros(400,bool); e2=e1.copy()' >two.py
timeout 30 python -u two.py >two 2>&1 &
s=tests/studies
grep -nE 'rare|^N |^N_|^SAMPLE|^REPLIC|^def draw|^def _draw|^HORIZONS' $s/{hazard_multinode_law,hazard_mtp_law,point_survival_curve_properties,_option_trim_hazard_law,survival_node_bounds_law}.py
head -28 out
head -14 two
sed -n '354,372p' $e/fix.patch
grep -nE 'N =|_N =|HORIZON|hazard|rule|REPLICATES =' $s/point_survival_curve_properties.py | head -35
grep -nE 'N =|_N =|HORIZON|REPLICATES =|^SIZES' $s/{hazard_multinode,hazard_mtp,option_ratio_trim_hazard}_properties.py | head -30
sed -i '23i f=np.flatnonzero(F); n=np.flatnonzero(~F)' two.py
python two.py >two &
tail -23 out
grep -nE 'band|survival|^N ' $s/full_refit_bootstrap_properties.py | head -40
grep -nE 'N =|^N_|n=|seed|rare' $s/canonical_{hazard_multinode,point_survival_curve,survival_node_bounds}.py | head -36
grep -nE 'def following|def at_risk|def _check_policy_arm_support' $l/sequential.py
grep '^B2' two
grep 'full drop.*ctl @ t=2' out
sed -n '3745,3783p' $l/sequential.py
grep -rnE 'studentized_critical_value\(|bootstrap_band\(' src/cleverly --include='*.py' | head -30
grep -nE 'RATE_NS|RATE_SIZES|RATE_N |^SIZE' $s/*hazard*properties.py
grep -nE 'policy|Policy' $e/routes.py | head -15
head two
sed -n '10785,10850p' $l/estimator.py
sed -n '1790,1825p' src/cleverly/targeting_curves.py
grep -n 'Policy\|Stochastic' $s/point_survival_curve_properties.py
grep -nE 'bootstrap_band|studentized_critical' $s/*.py | head -20
grep -n 'RATE_SIZES =' $s/canonical_hazard*.py
cat two.py | tail -12
h=$s/long_horizon_properties.py
grep -nE 'BOOT|REGIMEN|HORIZON|^N |seed|draw\(|band_|band"|survival_model' $h | head -62
sed -n '195,203p' $s/point_survival_curve_properties.py
jobs
head two
ps -o pid,etime,pcpu,comm | tail
sed -n '60,80p;357,382p;724,745p' $h
grep -nE 'BOOT_BAND_STUDIES|def band_config|B_GATE|^S2|def draw\(' $s/long_horizon*.py | head -30
grep -n -A6 'def policy_probabilities' $s/point_survival_curve_properties.py
grep -nE 'def _target|last_ordinary|ordinary|saved' $l/hazard.py | tail -20
grep -n 'def _rule_hint' $l/sequential.py
cat >policy.py <<'PY'
from support import *
from cleverly.interventions import Stochastic
d=weighted(False); d['C2']=1; d.Y2=d.Y2.fillna(0); d['wt']=1.*(A==0); d['Y1']=1.*(np.arange(400)%10==0); d['Y2']=d.Y1
for a in [.1,.9]:
 pol=Stochastic(lambda frame: np.tile([1-a,a],(len(frame),1)), "q", density_kind="known")
 go(str(a),d,{'q':pol},'q',[1],fx=dict(weights='wt'),modes=('drop','iter'))
PY
python -u policy.py >pol &
sed -n '5105,5175p' $l/hazard.py
head -16 two
grep -n ' as D' $h
grep -n -A14 'def band_config' $s/*.py | head -18
grep -n 'band_config' $s/*.py | head
cat pol
jobs
head two
git show HEAD:tests/long_horizon_design.py 2>../err3 | grep -A22 '^def band_config'
grep -n 'def _upper_rank' -A8 $b
sed -n '5195,5270p' $l/hazard.py
cat pol
grep '^B2' two
git show HEAD:tests/long_horizon_design.py | grep -A6 '^BAND'
grep -n 'def _.*replicate\|std_errors\|plugin_std_error' $l/estimator.py | tail -26
grep -n -E 'zero|limit|band' $e/band_sim.py | head -23
ps -p 1850,1890 -o etime,pcpu,stat
sed 's/("off", "drop")/("drop",)/;s/for iso in (False, True):/for iso in (True,):/; /go(f"B2/a\        go(f"solo {al}", frame(e1,e2), {"rule":rule},"rule",[1],targeting=al,isotonic=iso)' two.py >solo.py
python -u solo.py >solo &
sed -n '11338,11375p' $l/estimator.py
grep -n 'B3\|T10\|B2\|study' $p/independent-plan-review-check.md | cut -c1-340 | head -19
grep 'B2' two
sed -n '3733,3746p;4105,4118p' $l/sequential.py
grep -n 'separated\|std_error\|bootstrap' $e/band_sim.py | head -12
cat solo
head two
sed -n '33,46p;76,85p;114,120p' $p/independent-plan-review-check.md
grep -inE 'rare|empty|no events|no event|zero event|structural zero' $s/*hazard*.py $s/*survival*law.py | grep -v continuous | head -26
grep -n 'def .*support\|preflight.*support' $l/estimator.py | tail -24
v=$s/hazard_time_varying_multinode
sed -n '100,148p' ${v}_law.py
grep -nE 'rule|horizon|rate|REGIMENS' ${v}_properties.py | head -25
grep -nE 'rule|horizon|REGIMENS' $s/canonical_hazard_time_varying_multinode.py | head -23
grep -n 'def .*follow\|def at_risk' $l/*.py | grep -v sequential | head -15
grep '^B2' two
ps -p 1850 -o etime,pcpu
sed -n '8245,8274p;14694,14720p' $l/estimator.py
sed -n '4938,4968p' $l/data.py
head -36 $s/_option_trim_hazard_law.py
grep -n 'regimen\|risk\|hazard' $s/hazard_mtp_law.py | head -16
cat two | head
grep -n -A12 'def _project_fits' $l/estimator.py
cat >guard.py <<'PY'
import cleverly.longitudinal.sequential as seq
orig=seq._require_regimen_followers
def guard(data,plan,time,at_risk,fitted_on,**kw):
 return orig(data,plan,time,at_risk,fitted_on & (data.weights>0),**kw)
seq._require_regimen_followers=guard
from policy import *
d=weighted(False); d['C2']=1; d.Y2=d.Y2.fillna(0); d.loc[f[20:],['Y1','Y2']]=1
go('guard',d,{'rule':rule,'ctl':0},'ctl',[1,2],fx=fx,censoring_learner=Const(),modes=('drop','iter'))
go('solo',d,{'ctl':0},'ctl',[1,2],fx=fx,censoring_learner=Const(),modes=('drop','iter'))
PY
python -u guard.py >guard &
sed -n '4998,5028p' $l/estimator.py
grep -n -B5 -A5 'self._preflight_followers(' $l/estimator.py
jobs
head two
grep -n 'def _rule_hint' -A12 $l/sequential.py
cat guard
grep -lE 'survival_model=.*hazard' $s/*.py | xargs grep -EH '(^[A-Z_]*N = [0-9]{2,3}$|^RATE_SIZES = \([0-9]{2,3},|^PRIMARY_N = [0-9]{2,3}$)' | head -25
grep -n 'checked =' $l/estimator.py | tail
sed -n '6880,6897p' $l/sequential.py
grep 'one_ True' two
sed '/^from policy/i seq._rule_hint=lambda *args:""' guard.py >g.py
python g.py | grep '^guard' &
cat >mut.py <<'PY'
import cleverly.longitudinal.estimator as est
from dataclasses import replace
orig=est._project_fits
def mutant(fits):
 out,moves=orig({k:replace(v,hazard_barred=False) for k,v in fits.items()})
 return {k:replace(v,hazard_barred=fits[k].hazard_barred) for k,v in out.items()},moves
est._project_fits=mutant
import solo
PY
python mut.py >mut
diff solo mut
grep -n 'def .*draw\|^def .*seed\|^from ' $s/evidence/seeds.py | head -24
head -39 $s/canonical_hazard_time_varying.py
grep -nE 'rule|RULE|^def draw|^    def draw|^from |^import ' $s/hazard_time_varying_law.py | head -25
grep -nE 'rule|^RATE|^SEED|^SCENARIO|REGIMENS' $s/canonical_hazard_time_varying.py | head -18
sed -n '26,40p;58,82p' $s/evidence/seeds.py
grep -n 'hazard\|rule\|REGIMENS' $s/canonical_hazard_multinode.py | head -18
grep -n 'horizon\|cause\|rate' $s/hazard_msm_law.py | head -12
sed -n '328,361p' $s/hazard_time_varying_law.py
grep -nE 'THREE_ARM|LAWS|PRIMARY_N|REPLICATES =|scenario_seed_owners' $s/{hazard_time_varying_law,canonical_hazard_time_varying}.py | head -16
grep -n 'def _fit_rows\|_fit_rows(' $l/sequential.py
grep -n 'weighted\|weights' $l/sequential.py | grep -E '3[67][0-9][0-9]:|41[0-9][0-9]:'
sed -n '102,122p' $s/canonical_hazard_time_varying.py
sed -n '360,382p' $s/hazard_time_varying_law.py
grep -n 'def .*up\|def .*policy' $s/hazard_time_varying_law.py
grep -n 'scenario_seed_owners' $s/canonical_hazard_time_varying.py
grep -n 'def .*bootstrap\|_first_success' $b | head -13
u=$s/hazard_multinode_law.py
grep -nE 'def rule|def draw|^BASE|^FOUR|^from |^import |Y\{|A\{' $u | head -24
grep -nE '^SEED|PRIMARY_|^SCENARIOS|scenario_seed_owners' $s/canonical_hazard_multinode.py | head -10
sed -n '905,950p' $b
sed -n '292,310p;399,446p' $u
grep -n 'def .*rule\|def .*stay' $u
PYTHONPATH=$PYTHONPATH:$s python - <<'PY'
import numpy as np
from hazard_multinode_law import BASE,FOUR
for i,L in enumerate((BASE,FOUR)):
 low=np.full(5,2000); left=2000
 for r in range(2400):
  seed=int(np.random.SeedSequence(20261115,spawn_key=(i,r)).generate_state(1)[0])
  d=L.draw(2000,seed)
  a=d.A1.values; f=np.array([a==0,a==1,a==(d.W2.values>=2),a>=0,a>=0])
  low=np.minimum(low,(f & (d.Y1.values==1)).sum(1))
  for k in range(1,L.n_times+1):
   x=d[f'A{k}'].values
   f &= np.array([x==0,x==1,x==(d.W2.values>=2),x>=0,x==a])
   left=min(left,(f & (d[f'Y{k}'].values==0)).sum(1).min())
 print(L.name,low,left)
PY
```

</details>