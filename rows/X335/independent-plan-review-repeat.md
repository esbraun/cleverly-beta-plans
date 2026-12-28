# X335 independent plan review, repeat

# Verdict — Amend before declaring the study. No hold on implementation.

**0 blockers · 1 major · 3 minors**

Rev 4 closes the three original major findings in the ways the independent check requested. The revised gates reject the demonstrated gross variance errors at R1. I reproduced the proposed `.995` and `.061` forecasts under the assumptions in `chances.py`.

One important gap remains in what constitutes evidence that the correction actually ran. There is also a discrepancy between the measured spread of the SE ratio and the units used in the forecast.

## 1. Closure of the confirmed findings

These are verdicts on the plan amendments. X335 has no implementation to verify yet.

| Finding | Verdict | Reason |
|---|---|---|
| B1 — Known-mechanism rare arm | **Closed** | S7 specifies the open bound, uses the applicable `.930` result and identifies the default refusal. |
| B2 — Mean of C | **Partly closed** | The general claim is withdrawn. The revised exchangeability argument still needs a qualification. See finding 3. |
| B3 — Red cells that ship | **Closed** | Diagnosis, precedence and numerical floors are present. The additional O-cell exclusions resolve the conflicting decisions. |
| M1 — True variance reading | **Closed** | The rescaled and constant-SE experiments are distinguished. |
| M2 — Harness rejects corrected SE | **Closed** | Both harness checks are identified, including the check of the added variance. |
| M3 — Refusals, withholding and fallback | **Partly closed** | The requested accounting and 2% rule are present. Fallback remains an unguarded route around testing the correction. See finding 1. |
| M4 — Failure contract | **Closed** | The exception boundary is narrowed and the summation error has a witness. |
| M5 — Witnesses | **Closed** | Known mechanism for zero, signed samples for clipping and separate centred and uncentred readings. |
| M6 — Memory | **Closed** | The amendments remove the retained row arrays and count the pair workers. |
| m1 — Ratio trimming | **Closed** | Binding and nonbinding trims are distinguished. |
| m2 — Time and length | **Closed** | The revised wording distinguishes SE growth from interval growth and reconciles the time factor. |
| E1 — R1 pass probability | **Partly closed** | More draws suffice at the stated centre. The spread convention needs correction. See finding 2. |

For findings outside the requested study and theory repeat, these are documentary closure judgments based on the permitted independent check and amendment record, without a fresh review of the underlying design.

## 2. Findings

### 1. Major — A cell can pass without exercising the correction

**Location** — `plan.md:220,224–226,236`

**Failing input** — A regression confined to one route causes every pair calculation on that route to fall back. The ordinary curve interval remains available. Consider P1, where the standing study's uncorrected SE ratio is `.979`.

**Evidence** — The revised gate includes fallback intervals in its denominator. The 2% rule counts attempts without an interval. A fallback has an interval.

The following is therefore a possible passing result.

| P1 measurement | Result |
|---|---:|
| Attempts | 16,000 |
| Corrected intervals | 0 |
| Fallback intervals | 16,000 |
| Without interval | 0% |
| Covered | 15,200 |
| Exact 99% coverage interval | [.94539, .95433] |
| SE ratio | .979 |
| Approximate 99% ratio interval | [.96490, .99310] |

Both numerical legs pass. No red-cell diagnosis is triggered. The correction has never been evaluated successfully in this cell.

This is a constructed counterexample to the decision rule, not an observed failure of X332. Reporting the counts makes the failure visible to an attentive reader, but the declared decision can still be green.

The R1 and U1 laws provide much stronger protection against universal fallback because their original intervals undercover. That protection does not extend to every route.

**Confidence** — High.

**Smallest fix** — Keep fallback intervals in the operational coverage denominator. Add a separate acceptance condition for successful pair computation, with a declared maximum fallback rate and mandatory investigation of unexpected fallback causes. A cell with no corrected fits cannot certify the correction.

### 2. Minor — R1's measured spread is used in different units

**Location** — `evidence-review/r1.py:5–6,10–14`, `evidence/chances.py:23,30–31,38`, `plan.md:218–219`

**Failing input** — R1 with ratio `.952`, measured spread `.83`, 32,000 sizing draws and 64,000 study draws.

The independent check computes the absolute spread

\[
s=\sqrt{n}\,\operatorname{SD}(\widehat r).
\]

The forecast uses `.83` as the relative spread, giving

\[
\operatorname{SD}(\widehat r)
 =\frac{.952\times .83}{\sqrt n}.
\]

At 64,000 draws those standard errors are `.003281` and `.003123`, respectively.

My independent integration gives the following results.

| Convention | R1 pass probability | Sum of 15 misses |
|---|---:|---:|
| Published `chances.py` convention | .995457 | .060878 |
| Absolute `.83` throughout R1 | .991444 | .064891 |

Both clear `.10`. The numerical discrepancy is small enough to retain the proposed allocation.

The sensitivity matters nearer the boundary. At a ratio of `.947`, the independent check's own reading, the corresponding probabilities are `.954337` and `.933766`. Holding the other fourteen forecasts fixed, the absolute-spread calculation gives a total miss sum of **.122569**.

**Confidence** — High on the units and arithmetic. Medium on which spread the eventual study harness will estimate.

**Smallest fix** — Define the spread once. Use the measured absolute spread additively throughout the prediction and interval calculation, or convert it explicitly to a relative spread by dividing by the estimated ratio. Apply the same convention in the sizing pilot and the final declaration.

### 3. Minor — Exchangeability alone does not prove the nonnegative product

**Location** — `plan.md:82`, changed sentence of section 2.

**Failing input** — Equal-sized folds with exchangeable but negatively dependent learner randomness.

Take a fair random sign \(Z\), independent of the observations, and suppose the two conditional mean differences are \(m_{vu}=aZ\) and \(m_{uv}=-aZ\). These differences have the same law and their joint distribution is exchangeable.

Nevertheless,

\[
E[m_{vu}m_{uv}]=-a^2.
\]

For \(a=.1\), the expectation is `−.01`. Equality in distribution does not establish the claimed mean of squares.

The original overstatement about the mean of C has been substantially repaired. This remaining issue concerns the explanation of one component of the approximation. The revised text already acknowledges that other cross terms have unknown signs.

**Confidence** — High.

**Smallest fix** — State the conditioning and independence assumption explicitly. Conditional on the common training data and any shared randomness, require the two remaining fold contributions to be independent with equal conditional means. Their expected product is then the expected square of that common mean. Otherwise leave its sign unrestricted.

### 4. Minor — The sizing procedure has no terminal decision for an unattainable target

**Location** — `plan.md:218–219,223–237`

**Failing input** — An implementation with no diagnosed defect whose genuine coverage in a gated cell is `.920`, or whose true SE ratio is `.930`.

More sizing draws cannot make such a cell highly likely to demonstrate that its 99% interval lies inside the required band.

At true coverage `.920`, the chance that a two-sided 99% Clopper–Pearson lower endpoint reaches `.920` is at most `.005`, regardless of the sample size. At a true ratio of `.930`, the forecast's 64,000-draw ratio test passes with probability approximately `.00469`.

The instruction that a cell unable to reach its share receives more pilot fits has no stopping condition for this case. The `.927` diagnosis threshold does not resolve a persistent ratio problem.

**Confidence** — High.

**Smallest fix** — Specify a maximum sizing budget and an outcome of “cannot attain the declared assurance.” At that point declare the study infeasible at the proposed limits, or proceed with an explicitly lower forecast and the original decision rules. Preserve all pilot readings.

## 3. Independent calculation of the chances

I used deterministic Gaussian quadrature over the sizing uncertainty, exact binomial probabilities for the coverage leg, and normal CDFs for the SE-ratio leg. I did not run the supplied simulation or any study.

The calculation below uses the published relative-spread convention to check the published numbers on their own terms.

| Cell | Study draws | Probability of passing |
|---|---:|---:|
| P1 | 16,000 | 1.000000 |
| P2 | 16,000 | .999999 |
| U1 | 8,000 | .996127 |
| U2 | 8,000 | .992853 |
| U3 | 8,000 | .997616 |
| U4 | 16,000 | .999830 |
| U5 | 16,000 | .997385 |
| U6 | 16,000 | .988208 |
| U7 | 16,000 | .998163 |
| U8 | 8,000 | 1.000000 |
| U9 | 16,000 | .985100 |
| R1 | 64,000 | .995457 |
| O1 | 8,000 | .996127 |
| O2 | 8,000 | .996127 |
| O3 | 8,000 | .996127 |
| **Sum of misses** | | **.060878** |

**Arithmetic — no finding.** The reported `.995` and `.061` reproduce, as does the ordering of the four least likely passes.

### Exact coverage thresholds

| Draws with intervals | Minimum hits for .92 | Minimum hits for .90 |
|---:|---:|---:|
| 8,000 | 7,423 | 7,269 |
| 16,000 | 14,809 | 14,498 |
| 64,000 | 59,057 | 57,796 |

For 16,000 draws, P1 and P2 additionally require at most 15,633 hits.

The R1 coverage pass probability at `.933` is `.999999998` under the stated sizing model. Nearly all its forecast risk comes from the SE-ratio leg.

The increase from 32,000 to 64,000 study draws is justified. With half as many sizing draws as study draws, the old allocation would pass with probability `.920184` under the published spread convention, or `.894328` under the absolute convention, at the revised centre.

### What the miss sum establishes

The sum gives a union bound on the probability of at least one miss among the fifteen modelled cells. It does not require independence between cells. The model does assume independent coverage and ratio errors within each cell.

The `.060878` calculation is a provisional forecast. It does not include the new missing-interval gate, the primary, or the negative controls. It also assigns the same pilot readings to all three O cells.

Those qualifications matter. For example, a cell with a genuine missing-interval probability of exactly 2% has a probability of `.47899` of exceeding the observed 2% limit at 8,000 attempts. The R1 estimate of `.65%` is comfortably removed from that boundary.

At `.65%` withholding, 64,000 attempts yield about 63,584 intervals. Using that effective size gives an approximate R1 pass probability of `.995277` under the published convention, or `.991147` using absolute spread. The denominator adjustment alone is immaterial here.

## 4. Can the gates stop a wrong variance and pass a right one?

### R1 mutations — no finding

Applying rule 3 to the supplied independent check's measurements gives the intended decisions.

| R1 implementation | Coverage | SE ratio | Outcome |
|---|---:|---:|---|
| No term | .851 | .73 | Stop |
| Half C | .907 | .85 | Stop |
| Planned correction | .933 | .95 | Pass at the stated centre |
| Twice C | .951 | 1.11 | Stop |
| Squares | .986 | 1.53 | Stop |

The half-C mutation is particularly useful. Its coverage alone could qualify for a tolerated miss. Its ratio prevents shipping.

The fold's own mechanism remains a counterexample to discrimination by coverage and SE ratio alone. Its `.9321` coverage and `.9467` ratio are compatible with passing. Rev 4 explicitly acknowledges this and assigns the distinction to the longhand comparison. **No finding** on that division of responsibility.

### O1–O3 amendment — no finding

The additional exclusion from both general SE-ratio rows is correct.

For example, an O cell with coverage interval `[.912,.928]` and ratio interval `[.910,.940]` fails both ordinary gates but satisfies both rule-3 floors. After diagnosis finds no defect, it has one outcome, shipping with a stated limitation.

Changing the ratio interval to `[.899,.929]` makes it wait. An upper endpoint of `1.071` also makes it wait. Neither case enters the generic straddle rerun.

The lower and upper limits are now operationally unambiguous for these cells.

U8 deliberately has no inflation guard. Its pilot ratio of `1.0919` motivates the exception. The study therefore cannot establish satisfactory SE calibration at 500 rows. That limitation should survive into any public claim.

### Conditional coverage — no finding on the stated estimand

For 8,000 attempts, exactly 160 missing intervals and 7,280 covered intervals among the remaining 7,840 give an exact lower endpoint of `.920752`. The coverage gate passes, although only `.910` of attempts produce covering ordinary intervals.

This is legitimate for the expressly declared coverage conditional on showing an interval. It would be misleading to describe it as unconditional coverage. The new counts and companion plugin reading are useful protections against that misinterpretation.

### Conservative calibration — no finding on the arithmetic

| Cell | Calibrated | Conservative only |
|---|---:|---:|
| P1 | .997909 | .002091 |
| P2 | .961584 | .038415 |

At a true SE ratio of `1.10`, the probability of the conservative reading is `.009730`, confirming the stated `.010`.

The declaration also permits a genuine ratio of `1.08` to receive that reading with probability `.82456`, and `1.09` with probability `.23673`. This is a substantive tolerance. The explicit shortfall row, owner and exclusion from green calibration are therefore important.

## 5. Sizing, limits and possible concealment

**Choosing the study size from independent sizing draws is sound.** The study should use fresh seeds and a fixed size after declaration. Conditional on the chosen size, the usual independent-study inference retains its interpretation.

Choosing acceptance limits after inspecting sizing draws requires a distinction.

- A limit with an external scientific justification, fixed before independent confirmation, can be evaluated honestly by the fresh study.
- A limit selected because a pilot narrowly misses the earlier criterion changes the claim being confirmed. Fresh seeds do not restore the original criterion.

Rev 4 repeatedly says that floors stay fixed. I find no proposal to relax those floors during sizing.

At `.927` true coverage, the probabilities of missing the `.92` floor are `.60785`, `.23690` and `.0000214` at 8,000, 16,000 and 64,000 draws respectively. This illustrates why resizing near the boundary can be necessary even for a genuinely acceptable method.

The following distinctions should remain visible in the declaration and eventual report.

1. **Nominal coverage versus an accepted shortfall.** At `.933` and 64,000 draws, the 99% coverage interval for 59,712 hits is `[.93041,.93552]`. It passes `.92` while clearly excluding `.95`.
2. **Calibration versus conservative acceptance.** A P cell receiving the conservative reading has not demonstrated the ordinary calibration criterion.
3. **A tolerated miss versus a pass.** An O or R1 cell between the two floors remains a failed ordinary gate even when the shipping decision permits it.
4. **The first run versus a rerun.** The first failed or straddling result must remain visible alongside the fresh declaration. A successful rerun alone is insufficient evidence of what happened across the procedure.
5. **Operational intervals versus corrected intervals.** The fallback gap in finding 1 is the most consequential remaining opportunity to conceal a failure.

The declared readings are defensible as release decisions provided those categories remain separate. They do not support a general claim of nominal 95% coverage or uniformly calibrated variance.

## 6. What I checked and found sound

- The specified library and X332 commits were available, and their checked-out hashes matched.
- The R1 allocation, published probability arithmetic, exact coverage boundaries and conservative probabilities reproduce.
- The O-cell precedence amendment resolves the original conflict.
- The revised S7 declaration addresses the known-mechanism bound problem.
- The R1 mutation results supplied in the permitted check lead to the intended rule-3 decisions.
- X332's actual `FoldTransfer` calculation gave the following results on a small signed example.

| Raw covariance | Baseline variance | Reported variance | Covariance after scaling by 10 |
|---:|---:|---:|---:|
| −.04 | .05 | .05 | −4 |
| +.04 | .05 | .09 | +4 |

The clipping and squared scaling behaved as expected.

### What I could not check

X335's implementation, actual study execution, eventual confidence-interval construction, measured sizing-pilot spreads and achieved fallback frequencies do not exist yet. I did not reproduce the underlying 17,673 rare-arm draws, refit the pilot laws or run the standing studies.

The independent R1 check uses a draw-count-weighted average of three estimated ratios. The individual draw records needed to compute an exact pooled ratio and its dispersion were unavailable in the permitted evidence. My calculations take `.933`, `.952` and `.83` as inputs.

The closure judgments for amendments outside the repeat's reading scope do not constitute a second independent review of those sections.

## 7. Commits and reproducibility

| Material | Commit |
|---|---|
| Library | `0c2e4d0b10d18cfe5c62e57d4531848690a5d936` |
| X332 worktree | `8fead5c7d0c83aca7aa859b014e9497c1c6b6fbb` |
| Previous plan for diff | `1fc6be62` |
| Rev 4 plan and evidence | `6a4c9b728034596907766445a613e2e86a0d68ce` |

### Probe 1 — Independent probability calculation

Run from `plans/rows/X335`. This is the compact form of the quadrature probe, including the boundary clipping added after the first calculation encountered invalid extreme normal nodes.

```python
import csv
import numpy as np
from scipy.stats import binom, norm
from scipy.special import roots_hermitenorm

x, w = roots_hermitenorm(100)
w /= w.sum()
z = 2.5758
t = {
    a["cell"]: (float(a["exactg_cov"]), float(a["exactg_ratio"]))
    for a in csv.DictReader(open("evidence/summary.csv"))
    if a["exactg_cov"]
}

def calc(c, r, n, s=.7071, P=False, U=False, absolute=False):
    a = s / np.sqrt(n)
    b = a * np.sqrt(2)
    p = np.clip(c + x*np.sqrt(2*c*(1-c)/n), 0, 1)
    l = binom.ppf(.995, n, .92) + 1
    h = binom.ppf(.005, n, .98) - 1 if P else n
    C = w @ (binom.cdf(h, n, p) - binom.cdf(l-1, n, p))
    T = r + b*x*(1 if absolute else r)

    def F(q, d):
        cut = q-d*z*a if absolute else q/(1+d*z*a)
        return w @ norm.cdf((cut-T)/(a if absolute else a*T))

    A = F(1.07, 1) - F(.93, -1)
    B = F(1.07, -1) - F(1.07, 1) if P else 0
    return np.round([l, h, C, A, B, C*(1 if U else A+B)], 9)

keys = ("study study3 null_v10 weak const05 only1 only2 "
        "null3 null_v5 null_n500 const05_3 rare "
        "null_v10 null_v10 null_v10").split()
miss = 0
for i, k in enumerate(keys):
    n = 8000 if i in (2,3,4,9,12,13,14) else 16000
    v = (calc(.933,.952,64000,.83) if i == 11
         else calc(*t[k],n,P=i<2,U=i==9))
    print(k, *v)
    miss += 1-v[-1]
print(miss)

for n in [32000,64000,63584]:
    for r in [.952,.947]:
        for absolute in [False,True]:
            print(n,r,absolute,*calc(.933,r,n,.83,absolute=absolute))

for n in [8000,16000,64000]:
    print(n,binom.ppf(.995,n,.90)+1,binom.sf(.02*n,n,.02))

print(norm.sf(z/(1-z*.83/np.sqrt(64000))))
```

### Probe 2 — Exact intervals and boundary sensitivities

```python
from scipy.stats import beta, norm, binom

for n,k in [(8000,7360),(16000,15200),
            (64000,59712),(7840,7280)]:
    print(n,k,beta.ppf(.005,k,n-k+1),
              beta.ppf(.995,k+1,n-k))

for n in [8000,16000,64000]:
    print(n,binom.cdf(binom.ppf(.995,n,.92),n,.927))

for r in [1.08,1.09,1.10]:
    a = .7071/16000**.5
    print(r,norm.cdf((1.07/(1-2.5758*a)/r-1)/a))
```

### Probe 3 — X332 clipping and scaling

```python
import numpy as np
from cleverly.inference.fold_covariance import FoldTransfer

for b in [-.2,.2]:
    f = FoldTransfer(
        (np.array([[0,.1,0],[b,0,0],[0,0,0]]),),
        (np.arange(3),), .05)
    print(f.covariance,f.variance,f.scaled(10).covariance)
```

### Commands and tools used

One persistent Bash shell through the shell execution tool, with its session input and output polling. No app, connector, browser, `gh`, delegated agent, test suite or study. No pushes or posts. The missing Python dependencies `narwhals` and `cloudpickle` were installed under `/dev/shm`.

The complete shell command list follows in compact form. The three inline Python bodies are printed above. Repeated probes, failed imports and the corrected quadrature invocation are indicated.

```bash
bash --noprofile --norc -i
export HOME=/dev/shm TMPDIR=/dev/shm HISTFILE=/dev/null \
 PYTHONDONTWRITEBYTECODE=1 GIT_TERMINAL_PROMPT=0
cd /dev/shm
git clone -q --filter=blob:none --no-checkout \
 https://github.com/esbraun/cleverly-tmle.git tmle
cd tmle
git fetch -q origin claude/project-thread-pzqu72
git sparse-checkout init --no-cone
printf '/*\n!/tests/canonical/*/\n' > .git/info/sparse-checkout
git checkout -q 0c2e4d0b10d18cfe5c62e57d4531848690a5d936
git worktree add -q /dev/shm/x332 \
 8fead5c7d0c83aca7aa859b014e9497c1c6b6fbb

cd /dev/shm
git clone -q --filter=blob:none --no-checkout \
 https://github.com/esbraun/cleverly-beta-plans.git plans
cd plans
git checkout -q 6a4c9b728034596907766445a613e2e86a0d68ce -- \
 rows/X335/{plan.md,scope.md,evidence,evidence-review,independent-plan-review.md,independent-plan-review-check.md}
export PAGER=cat
git diff 1fc6be62 6a4c9b72 -- \
 rows/X335/plan.md rows/X335/evidence/chances.py

cd rows/X335
nl -ba plan.md | sed -n '190,202p'
cat evidence/chances.py independent-plan-review-check.md
ls evidence*
python -c 'import scipy'
nl -ba plan.md | sed -n '203,206p;216,243p'
git diff -U0 1fc6be62 6a4c9b72 -- plan.md |
 grep '^+' | grep -Ei 'exchangeab|mean of C|unclipped|centred|randomness'
head -2 evidence/summary.csv
cat evidence-review/r1.py

cd /dev/shm/x332
git rev-parse HEAD
git -C ../tmle rev-parse HEAD
ls src/cleverly/inference
grep -nE 'ratio|spread' tests/studies/_learned_regimen_law.py | tail -20
grep -nE '^def |^class ' src/cleverly/inference/fold_covariance.py
grep -nE 'plugin_interval|curve_std_error' src/cleverly/inference/results.py

cd ../plans/rows/X335
grep -nE 'spread|\.86|\.83|ratio.*SD' independent-plan-review.md |
 cut -c1-450
cut -d, -f1,2,16,17 evidence/summary.csv
git diff -U0 1fc6be62 6a4c9b72 -- plan.md |
 grep '^+' | grep -E 'wrapper|propagate|trim|rescal|cache|sums|length'

# python - <<'PY' ... Probe 1, initially without np.clip
nl -ba evidence-review/r1.py | head -10
grep -nE 'true_sd|rescal|sqrt' evidence/summarize.py

cd /dev/shm/x332
sed -n '53,115p' src/cleverly/inference/fold_covariance.py
PYTHONPATH=src python -c 'import cleverly'
# PYTHONPATH=src python - <<'PY' ... Probe 3, missing dependency

cd ../plans/rows/X335
# python - <<'PY' ... Probe 1, corrected clipping and thresholds
grep -nE 'true_sd|rescal|_len' evidence/*.py
nl -ba evidence/chances.py | grep -E 'seen|true_r|READ|inside'
grep -n 'Why not centred' plan.md

cd /dev/shm/x332
grep -A13 '^dependencies' pyproject.toml
python -m pip install -q --no-cache-dir --no-deps \
 --target=/dev/shm/deps narwhals
export PYTHONPATH=/dev/shm/deps:/dev/shm/x332/src
python -c 'import cleverly'
ls tests/studies/*{gate,calibr,ratio}*
grep -nE 'def .*ratio|se_ratio' tests/studies/_*.py |
 grep -E 'def .*ratio|bootstrap' | head -20

cd ../plans/rows/X335
sed -n '52,68p' evidence/run_copy.py
grep -n 'R1\|rare' independent-plan-review.md | head -16

cd /dev/shm/x332
python -m pip install -q --no-cache-dir --no-deps \
 --target=/dev/shm/deps cloudpickle
# python - <<'PY' ... Probe 3, successful

cd ../plans/rows/X335
git diff -U0 1fc6be62 6a4c9b72 -- plan.md |
 grep '^+' | grep -E 'width|longer|SEs|times as|length|1\.30'
grep -n 'parity\|At a law where rules' plan.md | grep '^8'
# python - <<'PY' ... Probe 2
history | grep -Ev '^ *[0-9]+ +python - <<|^ *[0-9]+ +$' |
 cut -c1-130 | tail -90
```

The requested unfiltered diff displayed changes outside the specified repeat sections. I used those amendment lines for documentary closure checks. No other review or progress file was opened.