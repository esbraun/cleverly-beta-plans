# X343 independent plan review, repeat

**Verdict — Rev 6 needs another revision before implementation.** The hazard correction is substantially sound. The score route still admits a consequential silent fit, and its probe does not faithfully implement the proposed rule.

**Counts — 1 blocker, 1 major, 2 minor.**

## Findings

### 1. Blocker — A silent score slope still receives a supported interval

**Location** — §2.2, Leading rows and silent directions, §5.1 `score_slope`, `probes/routes.py:30–41`.

**Input** — Use `score_24_2000_.02_.12_.4_cv`, changing only the distribution of the 1,976 low scores from uniform on `[0,.02]` to uniform on `[0,.15]`. Keep the 24 high scores uniform on `[.9,1]`, the treatment allocation, outcome risks, learners and five folds. Seeds 7 and 16 both give zero events among the high scores in both arms.

| Seed | True slope | Estimate | Reported 95% interval | Exact-rule share | Current label |
|---|---:|---:|---|---:|---|
| 7 | .09467 | −.12070 | [−.31839, .07699] | 0 | supported |
| 16 | .09474 | −.12135 | [−.31771, .07501] | 0 | supported |

Both intervals miss. Both survive the proposed rule.

The high scores carry 82.26% and 82.61% of the squared centered score loading. For seed 7, the two sides separately carry 80.70% and 83.66% in the high group. Consequently, reaching 90% requires including low scores with varying outcomes. The leading set loses its silence. The continuous score basis supplies no exact direction confined to the high group.

There is substantial actual noise at stake. Under the stated randomized treatment and outcome law, the high group's share of the outcome-noise component of the slope variance is

\[
\frac{H[.02(.98)+.12(.88)]}
 {H[.02(.98)+.12(.88)]+L[2(.4)(.6)]},
\]

where \(H,L\) are the high and low sums of squared centered scores. This gives **54.74% and 55.34%**. Restricting the existing share calculation to the high group gives .795 and .792, respectively.

This is a counterexample to the broad protection claimed for score slopes. It does not establish a population coverage rate from two fits.

**Confidence — high.**

**Smallest fix** — Add these two regression cases and a second score law with dispersed low scores. For scores, also examine a separated high-loading group before requiring 90% cumulative loading. Apply the existing variance threshold to that group and check the resulting losses. Until that works, narrow the claim about score slopes.

### 2. Major — The score probe's loading approximation can reverse the decision

**Location** — `probes/routes.py:37–39`, §2.2, code row 10.

The probe divides the solved loading by a fixed signed two, regresses the result on the score basis, and multiplies the silent part by two. The fit estimates treatment probabilities. Its actual inverse treatment weights vary by row.

On the unmodified five-fold score law, seed 0, the fitted weights range from **1.546 to 3.230**. The probe's reconstructed loading differs from the exact one by as much as 2.779.

**Input that changes the decision** — Use seed 0 of the same five-fold law. Among the 24 high scores, put one event in each arm, on the first high row of that arm. Set those two scores to .72510 untreated and .93 treated. Leave the other high outcomes zero.

| Quantity | Probe | Exact loading |
|---|---:|---:|
| Untreated event's absolute loading | 71.212756 | 69.015905 |
| Leading-set inclusion cut | 71.209311 | 69.018550 |
| Silent share | 0 | .459771 |
| Decision | Show | Withhold |

The current interval is [−.25616, .40230], covering the true slope .10743. Both high arms vary. This is also the requested example of a good fit newly withheld, under the written rule.

The input deliberately exercises the boundary. It establishes disagreement between the probe and the specification. It does not establish that the reported 1,294/1,296 count changes on the original draws.

**Confidence — high.**

**Smallest fix** — Read the fitted arm weights from the pooled fluctuation. For the unweighted difference-scale probe, the exact leading loading is available directly from the calibration basis,

```python
B = np.c_[np.ones(n), v-v.mean()]
ell = n * (B @ np.linalg.inv(B.T @ B)[:, 1]) * (2*a-1)
```

Carry the silent part through the actual row weights. Recompute the score evidence and retain this boundary case as a test.

### 3. Minor — The hazard rounding reference differs from the specified one

**Location** — §2.2, Leading rows, `probes/hz.py:32–35`.

The plan specifies the maximum of the sum of the absolute **coefficient-wise** contributions before cancellation. The probe first solves for the combined contrast, then sums absolute contributions through cells and the walk's two arrays. Those operations do not commute.

**Input** — `hor_40_.25_.2`, seed 0, coefficient order `(1,d,v,h,vh)`.

| Contrast | Plan's reference | Probe's reference |
|---|---:|---:|
| \(v-vh\) | 58.486800 | 88.619842 |
| Intercept + .04v | 2.279097 | 2.187848 |
| Sum of all five coefficients | 61.996008 | 59.656536 |

The first contrast therefore has rounding cuts of \(5.849\times10^{-8}\) and \(8.862\times10^{-8}\). I found no resulting decision change on these fits. The ordinary published horizon contrast and cause difference agreed in my checks.

**Confidence — high.**

**Smallest fix** — Compute the reference from the coefficient-space walk loading before multiplying by the contrast.

```python
B = pc.design(np.arange(n)) @ np.linalg.inv(C["j"]).T
top = (w[:, None] * np.abs(B * a).sum(-1)).max()
```

Add the \(v-vh\) example to the rounding test.

### 4. Minor — The census still has two sampling instructions

**Location** — §2a(4) and §5.2.

The stop table counts the first 400 fits **that main shows**. Section 5.2 specifies 400 replicates on the registered study's seeds. Those samples can differ.

**Failing input** — Suppose main withholds two of the first 400 attempts. Four newly withheld intervals occur in those attempts, and the next two main-shown fits include a fifth new withholding.

- First 400 attempts give four new withholdings and continue.
- First 400 main-shown fits give five and stop.

The distinction matters particularly for the registered thin-cell studies that already withhold intervals.

**Confidence — high.**

**Smallest fix** — Make §5.2 say to continue in registered seed order until 400 main-shown intervals have been collected for each gated estimate. Keep the separate count of new labels.

## Disposition of the first review

These refer to the confirmed findings in the permitted remediation table.

| Finding | Status | Assessment |
|---|---|---|
| 1 — Hazard loading and silent parts | **Partly closed** | The walk map works. The rounding reference still differs from the specification. |
| 8 — Continuous dose | **Closed** | Observed design and weights are identified, including exclusion outside the dose range. The probe reproduced the intended decisions. |
| E1 — Score slope | **Partly closed** | The route is included, but findings 1 and 2 above remain. |
| 2 — Shared record under replicate refits | **Closed at plan level** | Code row 14 and the proposed contrast test address the lost design identity. |
| 3 — Outcomes of competing causes | **Closed** | The changed probe uses `cell_outcomes` and the any-event mask for earlier events. |
| 4 — Score reason and log-ratio ordering | **Closed at plan level** | A separate reason and ordering tests are specified. |
| 5 — Cluster interpretation | **Closed** | Both directions of error from using row-level noise are acknowledged. |
| 6 — Sum identity, covariance and noise bound | **Closed** | The revised statements distinguish the cell identity, omitted covariance and chosen cap. |
| 7 — Fixed samples and either-way classification | **Closed for the study gates** | Separate fixed samples and a single study definition are specified. |
| 9 — Stop conditions | **Partly closed** | The table resolves which decisions stop the row. The census denominator remains ambiguous. |

## Checks with no finding

- **Hazard linear map.** On `two_40_.25_.2_1.`, seed 0, the maximum relative discrepancy was \(1.25\times10^{-16}\) for the individual cause, difference and sum. On `hor_40_.25_.2`, seed 0, it was at most \(2.72\times10^{-16}\). No finding on the map itself.
- **Continuous dose.** On `dose_24_.05_.35`, seeds 0, 1 and 2, the cases were varying, silent, varying. The shares were 0, .940747 and 0. The library constructs the observed dose design and zeroes weights outside the requested range. No finding.
- **Fixed binomial samples.** The two-sided exact 99% cutoffs agree with the stated numbers, including the special cells.

| Gate | Verified passing boundary |
|---|---:|
| Coverage, 10,000 | ≥9,461 covered |
| Control, 10,000 | ≤9,442 covered |
| Silent .98, 1,500 | ≤16 misses |
| Silent .85, 1,500 | ≤189 misses |
| Varying .01, 8,000 | ≤57 withheld |
| Varying .01, 3,000 | ≤16 withheld |
| Early .45, 500 | ≤245 misses |

- **Stop table.** No finding on counting new withholdings separately from labels, the second pilot rejection, or the declared decision and loss stops.
- **Reported totals.** The revised silent and varying aggregate counts reconcile with the component rows, excluding the stated early-risk exception.

## Limits of verification

There is no implementation of the proposed rule to exercise end to end. I used the permitted probe functions and independent calculations. I did not run studies, test suites, the census, the full published draws, replicate refits or the prospective pilot. I therefore cannot independently certify the reported Monte Carlo totals, joint pass probabilities, runtime budget, or the behavior of the future status and serialization changes.

The two score counterexamples are individual fits. The high-group variance calculation concerns the outcome-noise component under the specified law. It is not an estimate of full unconditional coverage.

## Commits read

| Material | Commit |
|---|---|
| Library before change | `018cb8218644bfc1231fdc13ca85ad52046de3a3` |
| Plan diff base | `f1957278a7bf51eb71590690fd03ea8d53f42b0c` |
| Plan rev 6 | `46e79d95c5d703142282aef8660404df97218cb2` |

I read the requested diff, the remediation table and relevant library source. I opened no other review or progress file.

## Reproduction record

One persistent Bash shell throughout. Tools used were shell execution and shell input, Git, Python, pip and ordinary shell text utilities. **No app, connector, browser or `gh`.** No push, post or repository edit. All working files and downloaded dependencies were under `/dev/shm`.

### Probe scripts, short form

These use the checked-out probe modules. The score script instruments `routes.score` in memory, keeping its actual fit and variance calculation.

**Score fits and exact loading**

```python
import inspect, routes
source = inspect.getsource(routes.score)

def check(mode, seed, low=.02, edge=(.72510,.93)):
    s = source.replace("0,.02,n", f"0,{low},n")
    if mode == "edge":
        s = s.replace("Z=np.c_", """
    for arm in (0,1):
        i=np.where(hi & (a==arm))[0]
        y[i]=0
        y[i[0]]=1
        v[i[0]]=edge[arm]
    Z=np.c_""")
    s = s.replace("    return dict", """
    exact=n*(B@np.linalg.inv(B.T@B)[:,1])*(2*a-1)
    H=eta/exact
    def share(l,e):
        return sim.share2([(l,e,np.zeros(n),y,np.mean(q**2))],V)[-1]
    print(seed,h,H.min(),H.max(),max(abs(l-exact)),
          s_,share(exact,eta),share(exact*hi,eta*hi),
          c.psi,lo,up,tv,c.supplies_inference)
    for z in (-l,-exact):
        u=np.sort(z[z>0])[::-1]
        cut=.8*u[np.searchsorted(np.cumsum(u**2),.9*(u**2).sum())]
        print(cut,z[(y==1)&hi])
    return dict""")
    routes.__dict__["edge"]=edge
    exec(s,routes.__dict__)
    print(routes.one("score_24_2000_.02_.12_.4_cv",seed))

for seed in (0,1,2):
    check("base",seed)
for seed in (7,16,20,23):
    check("wide",seed,.15)
check("edge",0)
```

I also used the zero-risk high-group diagnostic at seeds 0–2 and the intermediate event-score pairs `(.70,.70)`, `(.93,.745)` and `(.73,.93)` to locate the decision boundary.

**Seed selection and variance calculation**

```python
import numpy as np
for seed in range(40):
    r=np.random.default_rng(seed)
    a=r.permutation(np.arange(2000)%2)
    r.uniform(size=2024)
    if not r.binomial(1,.02+.1*a[:24]).sum():
        print(seed)

for seed in (7,16):
    r=np.random.default_rng(seed)
    a=r.permutation(np.arange(2000)%2)
    v=r.uniform(0,.15,2000)
    v[:24]=r.uniform(.9,1,24)
    b=v-v.mean()
    H=b[:24]@b[:24]
    L=b[24:]@b[24:]
    print(H,L,H/(H+L),H*.1252/(H*.1252+L*.48))
    for sign in (1,-1):
        z=((2*a-1)*b*sign).clip(0)
        print((z[:24]**2).sum()/(z**2).sum())
```

**Hazard map and rounding**

```python
import contrasts,hz,numpy as np
for name in ("two_40_.25_.2_1.","hor_40_.25_.2"):
    print(contrasts.one(name,0))
    P,A,pc=hz.C["m"]
    data,m,_=hz.C["f"][0]
    J=len(hz.C["f"])
    inv=np.linalg.inv(hz.C["j"]).T
    B=pc.design(np.arange(data.n))@inv
    cases=([[0,0,1,0,0,-1]] if J==2 else
           [[0,0,1,0,1],[0,0,1,0,.5],[1,0,.04,0,0],
            [0,0,1,0,-1],[1,1,1,1,1]])
    for a in cases:
        ph=np.einsum("icp,jp->jic",m.design,
                     (inv@a).reshape(J,-1))
        plan=np.max(abs(B*a).sum(-1))
        probe=max((np.einsum("cit,ic->it",P,abs(ph[l]))+
                   np.einsum("citj,jic->it",abs(A),abs(ph))).max()
                  for l in range(J))
        print(a,plan,probe)
```

**Continuous dose**

```python
import routes
for seed in (0,1,2):
    print(routes.one("dose_24_.05_.35",seed))
```

**Exact gate arithmetic**

```python
from scipy.stats import binom
for n,p,k in [
    (10000,.94,9461),(10000,.95,9442),
    (1500,.02,16),(1500,.15,189),
    (8000,.01,57),(3000,.01,16),(500,.55,245)
]:
    print(n,p,k,binom.cdf(k,n,p),
          binom.cdf(k+1,n,p),binom.sf(k-1,n,p))
```

### Command list, short form

Repeated inspection and the in-memory probe variants above are consolidated here. The repository URLs are represented by the two public URLs in the supplied setup.

```bash
HISTFILE=/dev/null bash --norc -i
cd /dev/shm
export HOME=$PWD TMPDIR=$PWD PYTHONDONTWRITEBYTECODE=1
export GIT_TERMINAL_PROMPT=0 OPENBLAS_NUM_THREADS=1

git clone -q --filter=blob:none --no-checkout "$LIBRARY_URL" tmle
(
  cd tmle
  git fetch -q origin main
  git sparse-checkout init --no-cone
  printf '/*\n!/tests/canonical/*/\n' > .git/info/sparse-checkout
  git checkout -q 018cb8218644bfc1231fdc13ca85ad52046de3a3
)
git clone -q --filter=blob:none --no-checkout "$PLAN_URL" plans
cd plans
git checkout -q 46e79d95c5d703142282aef8660404df97218cb2 -- \
  rows/X343/{plan.md,scope.md,probes,evidence-review,independent-plan-review.md,independent-plan-review-check.md}
git diff f1957278 46e79d95 -- rows/X343/plan.md rows/X343/probes > ~/d
wc -l ~/d
tail -25 rows/X343/independent-plan-review-check.md
grep '^@@' ~/d
cd rows/X343
tail -15 independent-plan-review-check.md
grep '^+' ~/d | sed '/^+++ b.*probes/,$d'
sed -n '/^diff .*probes/,$p' ~/d | grep -v '^-'
grep '^ ' ~/d | grep -E 'gate|variance|silent|leading|study|pilot|loss|H\^|eta|score'
grep -E '^[- ]' ~/d | grep -E '9,4|attempt|replicate keys|pilot|sample of|1,500'
grep -E '^( |\+).*([Ff]old|[Kk]nown|propens|[Rr]andom)' ~/d | head -12
grep -nE '^@@|^ .*([Pp]ass|[Gg]ate|[Rr]ed)' ~/d | head -35
sed -n '49,80p;215,217p;254,262p;264,269p' ~/d
sed -n '99,115p;270,273p' ~/d

export PYTHONPATH=/dev/shm/tmle/src
python -c 'import cleverly'
grep -A15 '^dependencies' ~/tmle/pyproject.toml
python -c 'import numpy,pandas,scipy,sklearn;print(numpy.__version__,sklearn.__version__)'
python -m pip install -q --target ~/deps --no-deps narwhals
export PYTHONPATH=$PYTHONPATH:$HOME/deps:$HOME/tmle
L=~/tmle/src/cleverly
grep -nE '_corrected_scores|propensity|calibration' "$L/effect_curves.py" | tail -45
cd probes
python -c 'import routes;print(routes.one("score_24_2000_.02_.12_.4_cv",0))'
sed -n '2750,2828p' "$L/effect_curves.py"
python -m pip install -q --target ~/deps --no-deps cloudpickle
python -c 'import routes;print(routes.one("score_24_2000_.02_.12_.4_cv",0))'
sed -n '11146,11202p' "$L/estimators/tmle.py"
sed -n '1448,1477p' "$L/msm.py"
grep -n 'def event_by' "$L"/longitudinal/*.py
sed -n '3498,3527p' "$L/longitudinal/data.py"
grep -nE 'def (derived_deciding|contrast)|deciding_df|unestimable_shares|supplies_inference' \
  "$L/inference/influence.py" | head -35
sed -n '1069,1105p;1176,1209p' "$L/inference/influence.py"

# Python snippets printed above, supplied by heredoc or temporary files
python - <<'PY'
# Gate arithmetic, seed selection, variance, dose and hazard checks above
PY
cat > ~/s.py <<'PY'
# Score instrumentation above
PY
PYTHONPATH=.:$PYTHONPATH python ~/s.py
# sed substitutions selected the wide and edge variants above
sed ... ~/s.py | python
sed ... ~/s.py > ~/e.py
PYTHONPATH=.:$PYTHONPATH python ~/e.py
sed ... ~/e.py | python
cat > ~/h.py <<'PY'
# Hazard contrast calculation above
PY
PYTHONPATH=.:$PYTHONPATH python ~/h.py

history | cut -c1-80 | tail -45
history | head -25
git rev-parse f1957278 46e79d95
git -C ~/tmle rev-parse HEAD
```

No test suite or study was run.