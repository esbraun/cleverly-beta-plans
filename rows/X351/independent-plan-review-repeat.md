# X351 independent plan review, repeat

**Verdict — revise before implementation.** B1 partly closed, B2 closed, M1 closed, B3 partly closed.

**Counts — 1 blocker, 2 major, 0 minor.**

| Amendment | Verdict | Finding |
|---|---|---|
| B1 — default test | Partly closed | False convergence and a coding-dependent verdict |
| B2 — weighted Gram | Closed | No finding |
| M1 — hazard contributions | Closed | No finding |
| B3 — scaled ridge | Partly closed | Invariance under rescaling does not extend to mixing |

## Findings

### 1. Blocker — B1 can turn a solved fit into an unsolved fit

**Location:** Section 2, “The default test”, and `evidence/tiny_weight.py:17–24`.

**Confidence:** High.

I constructed a two-column effect-modification fluctuation with 500 rows, an initial prediction of 0.5, propensity 0.5, alternating treatment, and one indicator carried by a single row of weight `1e-6`. The other rows have exactly cancelling residuals. The initial fit solves both equations mathematically.

I compared the indicator `V` with `V + 1.2`. Both designs have full rank and pass the stated design conditioning threshold. This is a shift of the modifier, with no shrinking of the design.

I used the proposed floor and the library's actual score summation, `contribution.mean(axis=0)` from `fluctuation/_score.py:151–154`.

| Coding | Weighted design condition number | Shipped one-step | Rev 4 probe | Accepted steps |
|---|---:|---|---|---:|
| `V` | 4.99e8 | Solved | Solved | 0 |
| `V + 1.2` | 2.97e9 | Solved | **Unsolved** | 2 |

The shifted initial score was `[0, −9.32587341e−18]`. The amplified rounding error was enough to start the walk, which then stalled with a residual of `1.46425827e−9` on the exceptional row.

The supplied evidence uses `H.T @ residual`, whereas the library averages the matrix of row contributions. That distinction matters here. With the evidence's summation, this particular shifted case converged.

**This amendment breaks a fit that works today.** Both shipped fits stopped correctly at zero steps. The proposed test changes the verdict solely because of a shift.

The example is deliberately difficult, but its weight is precisely the `1e-6` case for which the amendment claims to have repaired convergence.

**Smallest fix:** Accumulate the score directly in the whitened design, using a numerically stable summation, instead of whitening a previously accumulated raw score. Use the same calculation for acceptance and stopping. Add the cancelling-residual example with both codings as a regression test, exercising the production summation path.

### 2. Major — B1's floor can declare an unsolved equation solved

**Location:** Section 2, “The default test”, especially “It implies the score table” and “The floor”.

**Confidence:** High.

The revised text acknowledges that the floor can exceed the requested relative tolerance. The remaining problem is that the plan still calls this convergence and requires the score table to agree with that verdict.

Consider two disjoint indicator columns, 500 rows, propensity 0.5, initial predictions 0.5, and a final row of weight `1e-6` carrying the second column alone. Every outcome equals its initial prediction except the final one, whose residual is `2e-9`.

For this input,

\[
L=\sqrt{500/10^{-6}}=22360.68,
\]

\[
\sqrt{s^\top G^+s}
=2\times10^{-9}\sqrt{10^{-6}/500}
=8.9443\times10^{-14}.
\]

The requested `tol=1e-10` gives `tol/L = 4.4721e-15`. The floor raises that to `1e-13`.

| Solver | Converged | Steps | Final relative score |
|---|---|---:|---:|
| Shipped one-step | Yes | 2 | 9.2651e−11 |
| Proposed test without floor | Yes | 2 | 4.7656e−11 |
| Proposed test with floor | Yes | 0 | **2.0000e−9** |

The floor certifies a score **20 times the requested tolerance**, even though the equation is readily solvable. Multiplying the exceptional indicator by 100 reproduced the same result.

The floor itself is invariant in exact arithmetic on a fixed retained span. The failure here is the meaning of convergence. Finding 1 shows the additional finite-precision coding problem.

**Smallest fix:** Keep `tol/L` as the convergence certificate. Treat the numerical floor as a reason to check for stagnation or recompute accurately. If the requested tolerance cannot be certified, distinguish that outcome from convergence. Apply the same distinction to the declared-rule “solved is met” shortcut.

### 3. Major — B3's scaled ridge still depends on the coding

**Location:** Section 2, “The ridge of the hazard walk”, `evidence-review/hazard_rule.py:17–21`, and `longitudinal/hazard.py:4323–4342,4444–4445`.

**Confidence:** High.

The proposed correlation ridge is equivalent, away from the variance floor, to

\[
M(C)=C+10^{-12}\operatorname{diag}(C).
\]

It transforms correctly under column rescaling and permutation. For a general invertible recoding \(B\), however,

\[
\operatorname{diag}(B^\top CB)
\ne B^\top\operatorname{diag}(C)B.
\]

Consequently, the walk can change before a declared rule stops it.

I used the supplied hazard example with 1,500 rows, seed 0, modifier effect 1.5, `scaled_var`, and M1's corrected covariance. I recoded the original design `[1, A, W, A*W]` as

```text
[10000, 10000*A, W + 10000, A*(W + 10000)]
```

This preserves the interaction coefficient directly. The library accepted the design. The coding is intentionally ill-conditioned, but it involves no shrinking of the design by `1e-6` or less.

| Design | Interaction estimate | SE | Final joint ratio |
|---|---:|---:|---:|
| Original | 1.4916521493 | 0.1731673822 | 0.9354 |
| Mixed, scaled ridge | 1.4914970181 | 0.1731510462 | 0.9430 |
| Mixed, original metric transformed by congruence | 1.4916521522 | 0.1731673569 | 0.9354 |

The proposed ridge moves the estimate by **0.000896 standard errors**, about 896 times the plan's `1e-6` criterion. Transforming the original metric correctly reduces the difference to `1.65e-8` standard errors.

A milder shift and scale of 1,000 also moved the estimate by about `8.9e-6` standard errors.

There is a second detail worth fixing in the same change. The evidence helper receives `sigma` after the library has already applied its absolute diagonal floor. Thus the helper does not establish scale invariance when that floor binds.

**Smallest fix:** Regularize in a design-whitened basis, or add a suitably scaled multiple of a positive-definite design Gram matrix that transforms by congruence. Apply the floor in that basis too. Include an accepted mixed design in the regression test.

The observed discrepancy is small statistically. It nevertheless exceeds the explicit invariance criterion, and the algebra explains why.

## Checks that passed

### B2 — closed, no finding

I checked the distinction between the sign-based fitting columns and the original scoring columns. Using the scoring Gram for `sample_size` restores the appropriate transformation of the score norm.

The supplied revised probe produced these back-transformed estimates.

| Column multiplier | Four-cell model | One dose column |
|---:|---:|---:|
| 1 | 7.235211746105753 | 5.049965005745942 |
| 10 | 7.235211746105753 | 5.049965005745950 |
| −0.1 | 7.235211746105742 | 5.049965005745945 |

All six fits converged in nine steps. The absolute standard errors agreed to rounding. The evidence wrapper multiplies the SE by the signed multiplier, so its negative printed SE for the negative coding is a wrapper artifact.

The library's disjoint-support restriction makes normalization by each column's own weighted mean magnitude sufficient for this route.

### M1 — closed, no finding

I compared the revised expression with `longitudinal/hazard.py:5254–5258`. It builds the same contributions used to construct the reported coefficient's influence curve before applying the inverse Jacobian.

The joint statistic is unchanged by that invertible Jacobian transformation. The revised unit-weight rule therefore measures the intended covariance. Retaining score contributions under other weights is consistent with the stated narrower bound.

On the strong-modifier hazard example, the corrected final ratio was `0.9354`, while the old cell-centred covariance gave `0.6386` at that same endpoint. This confirms that the distinction is material and that the amendment addresses it.

## Limits of the review

- I tested the amended prototype and small adaptations of its evidence. There is no revision-4 library implementation to verify.
- The B1 examples are solver-level probes. I calculated their weighted design conditioning directly. I did not run a future X333 implementation.
- The M1 numerical check used one cause and unit weights. I checked the multi-cause construction against the reporting code, without running a separate competing-risk fit.
- I did not replay the full bit-for-bit preservation claim, run a test suite, or run a study.
- Shrinking a whole design by `1e-6` or less is contrived. None of the three findings requires that operation. A tiny observation weight is a different issue.

## Reproducibility

### Commits read

| Repository | Commit |
|---|---|
| Library | `581e1a3acf893c2df80c077c036cae12568ee152` |
| Plan, revision 4 | `4ab941da1db4d0c64a1109c8f7ad5fbb54acfab5` |
| Plan amendment baseline | `d877f3e730fb1bc58d65a337f3b5373c8ce813ef` |

### Probe scripts

These are shortened reproductions of the probes. Run them from `rows/X351/evidence` with the environment below.

**B1 — supplied inputs and perturbed initial solution**

```python
import tiny_weight as t, numpy as np, prototype as P
t.FLOOR = 1e-13

for u in [1e-6, 1e-9, 1e-12]:
    print(t.one((u, 0)))

y,q,p,c,g,w,a = t.hard.make("onerow", 0)
i = p[:,2] == 1
w[i] = 1e-6
init = t.InitialFit(q, {1.:q, 0.:q})
y = init.shrunk(.9995).observed.copy()
y[i] += 2e-9
for B in t.CODES:
    X = p @ B
    sm = t.Submodel(c@B, {1.:X/g[:,None],
        0.:-X/(1-g)[:,None]}, ("a","b","c"),
        "effect_modification")
    o,ok,k,L = t.solve(y,init,sm,w)
    f = P.shipped(y,init,sm,w,warn=False)
    print(ok,k,L,y[i]-o.observed[i],
          f.converged,f.n_iter,y[i]-f.targeted.observed[i])
```

**B1 — floor regression**

```python
import tiny_weight as t, numpy as np, prototype as P
n = 500
q = np.full(n,.5)
w = np.ones(n)
w[-1] = 1e-6
x = np.eye(2)[(np.arange(n)==n-1).astype(int)]
init = t.InitialFit(q,{1.:q,0.:q})
y = q.copy()
y[-1] += 2e-9
for b in [1,100]:
    X = x*[1,b]
    H = 2*X*(-1.)**np.arange(n)[:,None]
    sm = t.Submodel(H,{1.:2*X,0.:-2*X},
                    ("a","b"),"effect_modification")
    f = P.shipped(y,init,sm,w,warn=False)
    print(b,f.converged,f.n_iter,f.trace[-1])
    for t.FLOOR in [0,1e-13]:
        o,ok,k,L = t.solve(y,init,sm,w)
        print(t.FLOOR,ok,k,L,y[-1]-o.observed[-1])
```

**B1 — coding and summation regression**

Create `means.py` using the `sed` command below. It changes only the accumulation of the score to match the library.

```python
import means as t, numpy as np, prototype as P
n = 500
q = np.full(n,.5)
w = np.ones(n)
w[0] = 1e-6
init = t.InitialFit(q,{1.:q,0.:q})
a = (-1.)**np.arange(n)
y = q.copy()
y[2:] += a[2:]*np.repeat([.25,-.25],249)
t.FLOOR = 1e-13

for m in [0,1.1,1.2,1.3,1.4]:
    X = np.column_stack([np.ones(n),m+(np.arange(n)==0)])
    H = 2*X*a[:,None]
    sm = t.Submodel(H,{1.:2*X,0.:-2*X},
                    ("a","b"),"effect_modification")
    o,ok,k,L = t.solve(y,init,sm,w)
    f = P.shipped(y,init,sm,w,warn=False)
    print(m,np.linalg.cond(X.T@(w[:,None]*X)),
          ((w*(y-q))[:,None]*H).mean(0),
          ok,k,y[0]-o.observed[0],f.converged,f.n_iter)
```

I also ran this with the evidence's original summation, first with the exceptional row last and then first.

**B1 — additional conditioning probe**

```python
import tiny_weight as t, numpy as np
t.FLOOR = 1e-13
y,q,p,c,g,w,a = t.hard.make("onerow",0)
for u in [1e-6,1e-9,1e-12]:
    w[p[:,2]==1] = u
    for m in [0,1,2,3]:
        B = np.eye(3)
        B[2,2] = (1e-6/u)**.5
        B[0,2] = m
        X,H = p@B,c@B
        sm = t.Submodel(H,{1.:X/g[:,None],
            0.:-X/(1-g)[:,None]},("a","b","c"),
            "effect_modification")
        o,ok,k,L = t.solve(y,t.InitialFit(q,{1.:q,0.:q}),sm,w)
        print(u,m,np.linalg.cond(X.T@(w[:,None]*X)),
              ok,k,(y-o.observed)[p[:,2]==1])
```

**B2**

```python
import weighted_gram as W
for b in [1,10,-.1]:
    print(W.F.b2(("fix",b,"sample_size",7)),
          W.codings.col(("fix","dose",b,"sample_size")))
```

**M1 and B3 — mixed coding**

```python
import hazard_rule as h
D = h.D
for a in (0,10000,5000,1000):
    def shifted(*args):
        X = D(*args)
        X[:,2:] += a*X[:,:2]
        X[:,:2] *= a or 1
        return X
    h.D = shifted
    print(h.go((1,"curve","W",1,0,1.5)))
```

The preliminary version omitted `X[:,:2] *= a or 1` and passed `a or 1` as the fourth argument of the tuple.

**B3 — congruence control**

```python
import hazard_rule as h, numpy as np
D = h.D
B = np.kron([[10000,10000],[0,1]],np.eye(2))
h.D = lambda *args: D(*args)@B

def congruent(curves,sigma):
    F = curves.reshape(4,-1)
    U = np.linalg.solve(B.T,F)
    C = U@U.T/U.shape[1]
    return B.T@(C+1e-12*np.diag(C.diagonal()))@B

h.scaled = congruent
print(h.go((1,"curve","W",1,0,1.5)))
```

### Commands and tools

Only the shell execution and shell-input tools were used. **No app, connector, browser, `gh`, or external review service was used.** No push or post was made.

The initial shell exited during setup after an interrupt. Its `/dev/shm` checkout disappeared. I repeated setup and kept the replacement shell open through all inspection and probes. All working files and downloaded dependencies were under `/dev/shm`.

Here is the command list in short form, consolidating repeated status checks and shell-input polling.

```bash
bash --noprofile --norc -i
unset HISTFILE
export HOME=/dev/shm TMPDIR=/dev/shm
export PYTHONDONTWRITEBYTECODE=1 OPENBLAS_NUM_THREADS=1
cd /dev/shm
git clone -q --filter=blob:none --no-checkout \
  https://github.com/esbraun/cleverly-tmle.git tmle
pwd; ls; df -h .
python -c 'import numpy, scipy, pandas, sklearn'
# Interrupt and replacement shell after the session exited.
cd /dev/shm; ls
export HOME=/dev/shm TMPDIR=/dev/shm
export PYTHONDONTWRITEBYTECODE=1 OPENBLAS_NUM_THREADS=1
export HISTFILE=/dev/null
exec bash --noprofile --norc -i
pwd; ls -a
export HISTFILE=/dev/shm/history
PS1='$ '
python -c 'import numpy, scipy, pandas, sklearn'
git clone -q --filter=blob:none --no-checkout \
  https://github.com/esbraun/cleverly-beta-plans.git plans &
git clone -q --filter=blob:none --no-checkout \
  https://github.com/esbraun/cleverly-tmle.git tmle &
jobs; ls; du -sh *
set +o history
export GIT_PAGER=cat
cd /dev/shm/plans
wait %1
git checkout -q 4ab941da1db4d0c64a1109c8f7ad5fbb54acfab5 -- \
  rows/X351/{plan.md,scope.md,evidence,evidence-review,independent-plan-review.md,independent-plan-review-check.md}
git diff d877f3e7 4ab941da -- rows/X351/plan.md rows/X351/evidence

cd /dev/shm/tmle
git fetch -q origin main
git sparse-checkout init --no-cone
printf '/*\n!/tests/canonical/*/\n' > .git/info/sparse-checkout
git checkout -q 581e1a3acf893c2df80c077c036cae12568ee152
ls
cd /dev/shm/plans/rows/X351
ls evidence
sed -n '123,141p' plan.md
ls evidence-review
cat independent-plan-review-check.md
cat evidence-review/hazard_rule.py
ls /dev/shm/tmle
cat evidence-review/fix.py

cd evidence
export PYTHONPATH=$PWD:$PWD/../evidence-review:/dev/shm/tmle/src
H=/dev/shm/tmle/src/cleverly/longitudinal/hazard.py
grep -nE 'SIGMA_FLOOR|_full_metric|sigma =|def .*sigma|_rule_state' "$H"
sed -n '5210,5280p' "$H"
head -65 ../evidence-review/hard.py  # missing at this path
python -c 'import tiny_weight,weighted_gram,hazard_rule'
grep -A22 '^dependencies' /dev/shm/tmle/pyproject.toml
head -55 hard.py
sed -n '4323,4359p;4438,4485p' "$H"

export PYTHONPATH=/dev/shm/deps:$PYTHONPATH
python -m pip install --disable-pip-version-check --no-cache-dir \
  -q --no-deps -t /dev/shm/deps narwhals
python -c 'import sklearn;print(sklearn.__version__);import tiny_weight,weighted_gram,hazard_rule'
grep -nE 'def (ldesign|job)|ltmle|ldesign|1500' routes.py
head -90 prototype.py
head -37 routes.py
python -m pip install --disable-pip-version-check --no-cache-dir \
  -q --no-deps -t /dev/shm/deps cloudpickle
export OMP_NUM_THREADS=1
python -c 'import tiny_weight,weighted_gram,hazard_rule'

grep -A22 'def b2' ../evidence-review/findings.py
grep -A43 'def weighted_form' \
  /dev/shm/tmle/src/cleverly/fluctuation/submodel.py
grep -A17 'def col' ../evidence-review/codings.py
sed -n '3965,4010p' "$H"
grep -nE 'tol|norm|while|relative' \
  /dev/shm/tmle/src/cleverly/fluctuation/one_step.py | tail -40
head -30 ../evidence-review/findings.py
sed -n '4359,4377p;4422,4446p' "$H"
grep -n 'def score_columns' -A18 \
  /dev/shm/tmle/src/cleverly/fluctuation/_score.py
sed -n '151,156p' /dev/shm/tmle/src/cleverly/fluctuation/_score.py

# Scripts above were written with cat > /dev/shm/NAME.py <<'PY'.
python /dev/shm/b3.py &
# Edited the preliminary b3.py with sed -i to the mixed version above.
python /dev/shm/b3.py &
python /dev/shm/b1.py &
python - <<'PY' &
import weighted_gram as W
for b in [1,10,-.1]:
    print(W.F.b2(('fix',b,'sample_size',7)),
          W.codings.col(('fix','dose',b,'sample_size')))
PY
cat /dev/shm/b3.py
python /dev/shm/cell.py &
python /dev/shm/mix.py &
python /dev/shm/control.py &
python /dev/shm/pairs.py &
sed -e 's/w\[-1\]/w[0]/g;s/\[:498\]/[2:]/g;s/==499/==0/;s/\[-1\]/[0]/g' \
  /dev/shm/pairs.py > /dev/shm/first.py
python /dev/shm/first.py &
sed 's/H.T@(w\*(y-c.observed))\/n/((w*(y-c.observed))[:,None]*H).mean(0)/' \
  tiny_weight.py > /dev/shm/means.py
sed 's/import tiny_weight/import means/;s/H.T@(w\*(y-q))\/n/((w*(y-q))[:,None]*H).mean(0)/' \
  /dev/shm/first.py > /dev/shm/real.py
python /dev/shm/real.py &
cat /dev/shm/real.py
jobs
ps -o pid,etime,time,comm -p 1062,1064,1083
wait
git -C /dev/shm/tmle rev-parse HEAD
git rev-parse d877f3e7 4ab941da
grep 'sc=lambda' /dev/shm/means.py
python -c 'print((1.491652149302186-1.491497018078243)/.17316738219762082,(1.4916521521644095-1.491652149302186)/.17316738219762082)'
```

**Recommendation:** Repair score accumulation and convergence certification before implementing B1. Keep the B2 and M1 amendments. Replace the coordinatewise hazard ridge with a congruence-equivariant regularization before claiming invariance under general accepted recodings.