# X343 independent review

# Verdict — Amend before shipping

**1 blocker · 3 major · 4 minor findings**

The implementation closely follows revision 10's arithmetic. The most serious problem is in the rule itself. I found a single-node projection with a genuinely silent outcome cell, ordinary treatment overlap, and **65% coverage of the nominal 95% interval**. The rule showed every interval without even applying its new label.

The study has two gate-accounting problems that should be fixed before its declaration. I did not run the study or a test suite.

## Findings

### B1 — Blocker — A silent cell can cancel its own evidence of missing variance

**Questions (1), (2). Confidence high.**

`src/cleverly/inference/_silent_outcomes.py:398–402,449–466`  
`docs/technical-reference/inference.md:1103–1125`

The netting calculation includes the outcome variation **between** a silent cell and other cells in the evidence against silence. That variation can be large even when the residual variation that the rule is supposed to detect is entirely absent.

I used a point-treatment difference projection on a binary modifier \(V\), with 600 observations, 150 in each treatment-by-modifier cell, and an arm-specific linear outcome regression.

- In three cells, cost is uniform on 0.09 to 0.11.
- In the treated \(V=1\) cell, cost is 15 with probability \(1/150\), zero otherwise.
- All four population means are 0.1. The true effect-modification coefficient is zero.

This represents a group with rare expensive claims beside groups with nearly fixed costs. The balanced design is deliberate. There is no confounding, missingness, poor overlap, competing cause, or late visit.

The probability of observing no expensive claim in the affected cell is

\[
(149/150)^{150}=0.36665.
\]

On the first such sample I obtained:

| Quantity | Result |
|---|---:|
| Estimate | −0.0995093 |
| Reported 95% interval | [−0.1018343, −0.0971529] |
| Rows detected in silent directions | 150 |
| Pooled residual mean square | 0.00005228 |
| Silent contribution \(S\) | 0.125473 |
| Excess \(E\) | 2.927043 |
| Noise \(D\) | 0.699141 |
| Final silent share | **0** |
| Status | `influence_curve` |

The positive side contains the silent treated group and the opposite modifier's controls. Their different means generate a large fourth moment. The subtraction is \(2D=1.39828>S\), wiping out the entire silent contribution.

I ran two independent short probes.

| Samples | Shown | Covered truth | Silent share zero |
|---|---:|---:|---:|
| 100 conditional on no expensive claim | 100 | 0 | 100 |
| 100 unconditional | 100 | 65 | 100 |
| Of those, the 35 without a claim | 35 | 0 | 35 |

This is a different failure from the plan's acknowledged cancellation between an early and a late node. There is only one node, the silent direction is detected exactly, and no event occurs in that direction. Nor is the problem the stated all-zero/all-one pair of cells.

The code implements the planned formula here. The formula fails the broader protection claimed for projections with a silent cell.

**Smallest fix:** exclude the silent direction's own contribution from the variation used to offset it. In particular, do not let between-cell differences in fitted levels count as evidence of within-cell noise. Add this law to the development probes and reassess the existing loss cells before fixing the revised rule. Until then, remove the assertion that this is a cautious bound and document this miss explicitly.

### M1 — Major — A contrast inherits a silent label that its own reading clears

**Questions (1), (4). Confidence high.**

`src/cleverly/inference/results.py:948–955,970–974,1106–1113`  
`src/cleverly/_summary/_estimates.py:207–218`

Use the route fixture `frame(300, events=False)` with a point MSM containing intercept, treatment and \(V\), without interaction. The coefficient of \(V\) is labelled. Now request a contrast on treatment and \(V\).

| Estimate | Own silent share | Reported status |
|---|---:|---|
| Treatment | 0 | `influence_curve` |
| \(V\) | 0.0443194 | `sparse_arm_plugin` |
| Treatment + 0.1 \(V\) | 0.00046287 | `sparse_arm_plugin` |
| Treatment + 0.25 \(V\) | 0.00272607 | `sparse_arm_plugin` |
| Treatment + 0 \(V\) | 0 | `sparse_arm_plugin` |

None of these contrasts was sparse by row count. Nevertheless all three carried `CONSTANT_OUTCOME_REASON`, including the identity contrast whose gradient on the labelled coefficient is zero.

The corresponding base fit and contrast had `influence_curve` and no such reason.

`_status_before_deciding` discards a component's withholding status when the combination can be assessed afresh. It leaves the component's sparse status in place. `_derived_support` also inherits the component's explanatory text. The later decision can add a label but cannot remove this inherited one.

That violates the plan's requirement that a combination read its own share, with no change below 1%. It also makes the summary give an incorrect reason for an experimental classification.

**Smallest fix:** preserve the status and support preceding a coefficient-specific silent label, as is already done for withholding. Recompute both from the combination's own records, retaining genuinely fit-wide restrictions. Include a nonzero-gradient example and an identity contrast in the tests.

### M2 — Major — The study uses different populations for the intercept gate's numerator and denominator

**Question (6). Confidence high.**

`tests/studies/working_model_few_events.py:414–422,483–490`  
`tests/unit/test_working_model_few_events_design.py:268–304`

The numerator increments `item.bystander` before determining whether the target had an interval under the old rule. The denominator counts only attempts where the target did have such an interval.

A successful fit with an already-withheld target and a newly withheld intercept contributes one to the numerator and zero to the denominator.

For example, consider 10,000 eligible attempts, 74 newly withheld intercepts among them and one additional excluded attempt with a newly withheld intercept.

| Reading | 99% exact upper limit | Gate |
|---|---:|---|
| 74/10,000 | 0.00990551 | Pass |
| 75/10,000, as implemented | 0.01002012 | Fail |

The existing synthetic attempt-accounting test gives the intercept and target identical eligibility. It therefore cannot detect this disagreement.

There is a second statistical qualification here. Unlike the fixed samples of silent and varying fits, the intercept gate reads a random number of attempts stopped by the target's decision. When those decisions are associated, an ordinary fixed-sample binomial limit has no general exact-coverage guarantee.

**Smallest fix:** count the intercept only after the target passes `before()`, and use a prespecified fixed prefix of eligible attempts for its exact gate. Test the case where intercept and target eligibility differ.

### M3 — Major — Three study gates can pass without their declared sample

**Question (6). Confidence high on the code, medium on the likelihood of occurrence in the final run.**

`tests/studies/working_model_few_events.py:478–481,504–515`  
`tests/studies/evidence/replication.py:1563–1586,1629–1646`

The silent and varying gates explicitly require `len(taken) == size`. The coverage, control and loss gates slice to their declared sizes but never check that the slices are full.

The shared replication machinery can return the successful rows while recording failed keys separately.

A numerical example using the declared coverage gate:

| Covered | Available | 99% lower limit | Result |
|---:|---:|---:|---|
| 9,460 | 10,000 | 0.93991253 | Fail |
| 9,460 | 9,999 | 0.94001158 | **Pass** |

Losing one uncovered observation changes the gate's verdict. The design says the result requires 10,000 shown intervals.

This issue is independent of the placeholder replicate counts. It remains after replacing them with final counts.

**Smallest fix:** require the declared length for each of the three gates, explicitly record incomplete samples, and add a synthetic missing-key test. Keep the separate failure-accounting machinery.

### m1 — Minor — The band refusal recommends a grid that still cannot produce a band

**Question (1). Confidence high.**

`src/cleverly/effect_curves.py:688–700`

I used a projection with three groups represented by an intercept and two indicators. One group contained 24 silent observations, another 20 observations with varying outcomes.

For grid points \((V,X)=(0,0),(0,1),(1,0)\), the returned references were:

```text
df         [inf, 19, 0]
withheld   [False, False, True]
silent     [0, 0, 0.99999871]
```

The message identifies point 2 and says to leave such points out to get a band over the others.

After removing point 2, `band_refusal()` still refuses the band because point 1 requires a Student-t reference.

**Smallest fix:** report both reasons when both apply, or recommend retaining only the points that satisfy all band requirements. Test a mixed grid.

### m2 — Minor — The claimed maximum storage per outcome row is too small

**Questions (1), (5). Confidence high.**

`src/cleverly/inference/_silent_outcomes.py:236–242,284–296`  
`src/cleverly/estimators/_memory.py:308,354,611–633`  
`src/cleverly/longitudinal/_memory_guard.py:1544`

`OutcomeRows` stores two arrays that the stated \(2p+2\) maximum omits: the indices of silent rows and the distinct outcome values.

For \(m\) entries, \(p\) coefficients, \(k\) silent rows and \(u\) outcome values, the actual number of eight-byte array elements is

\[
mp+2m+u+k+kp.
\]

I constructed a two-column indicator design with 600 rows, 540 of which have outcome zero, and 60 distinct positive costs.

```text
Array sizes     1200, 600, 600, 61, 540, 1080
Actual          4081 elements = 32648 bytes
Claimed maximum 3600 elements = 28800 bytes
```

That is 13.4% above the claimed maximum for the record. I did not establish that the complete fit exceeds the memory guard's overall margin.

**Smallest fix:** include `silent` and `values` in the bound, or use the safe \(2p+4\) element bound. Update the formula and test a record with many silent rows and distinct positive costs.

### m3 — Minor — The tests miss the exact minimum size of a separated top group

**Question (5). Confidence high for the targeted assertions.**

`src/cleverly/inference/_silent_outcomes.py:493`  
`tests/unit/test_silent_outcomes.py:220–286`

The tests reject two rows, but the positive boundary examples use more than three.

I changed only the separated-group condition from at least three to at least four entries, leaving the leading-set condition intact.

| Number at the top | Original contribution | Mutant contribution |
|---:|---:|---:|
| 2 | 0 | 0 |
| 3 | 275.349365 | **0** |
| 6 | 263.381378 | 263.381378 |
| 8 | 256.644661 | 256.644661 |

The constructed case has top loadings 10, all zero outcomes, followed by four times as many loadings of 5 with alternating outcomes.

The targeted positive and negative boundary checks do not distinguish this mutation.

Two other test names overstate their evidence. `test_the_joint_test_and_the_band_leave_out_a_withheld_coefficient` at `test_silent_outcome_routes.py:718` never calls the joint test. The repeat test at line 917 passes three manually selected records to `deciding_reference`, without fitting a repeated estimator.

**Smallest fix:** add the three-row positive case, call `heterogeneity_test()` in the joint-test check, and exercise a real repeated fit with differing split decisions.

### m4 — Minor — Several descriptions state a stronger or different rule

**Questions (1), (6). Confidence high.**

- `docs/technical-reference/inference.md:1099–1125` calls the rule of three the upper 95% limit. It is an approximation for independent equal-probability trials. For three such trials the exact one-sided upper limit is 0.6316, whereas \(3/m=1\). The effective-size substitution, pooled residual cap and netting do not preserve a confidence-bound interpretation.
- `docs/technical-reference/inference.md:1114` describes the denominator as the reported variance without the plan's exception for jackknife and replicate refits. The implementation and `test_silent_outcome_routes.py:583–606` deliberately use the linearized variance there.
- `src/cleverly/inference/_silent_outcomes.py:369–371` describes the excess as a sum of squared residuals. Line 451 actually uses outcomes centred on the varying set's own mean. B1 demonstrates why the distinction matters.
- `tests/studies/working_model_few_events_law.py:5–12` says every treatment is a fair coin split evenly and every law is linear in \(V\). The continuous treatment is uniform, the confounded and persistent-treatment laws have other assignment mechanisms, and the score law uses a step in the risk. The score truth at lines 578–581 correctly integrates that step.
- `tests/studies/working_model_few_events.py:22` describes `survival_late` as silent at node 2 only. Node 1 can also be silent with probability \(0.85^{24}=0.0202\) from no events alone. The classifier correctly examines both nodes.

**Smallest fix:** describe the quantity as a heuristic variance allowance, specify the variance exceptions and actual centring, and qualify the study's introductory descriptions. No change to the score truth or survival classifier is needed.

---

## Answers to the six questions

### (1) Does every route compute the planned reading?

**The central arithmetic and the investigated route mappings have no finding.** The exceptions concern interpretation and propagation, principally B1, M1 and m1.

I independently checked a six-row block:

\[
\eta=(2,2,2,-1,-1,-1),\qquad
Y=(0,0,0,0,1,1),\qquad
\hat\sigma^2=0.2.
\]

The positive side has three equally loaded silent rows. Its effective size is three, its other-value squared distance is one, and its variance allowance is

\[
S_+=\min(0.2,3/3)\,(4+4+4)=2.4.
\]

The negative side varies and has no silent contribution. The sides are netted separately. Thus the unnormalised answer is 2.4 and the variance increment is \(2.4/36=0.0666667\).

The implementation returned `2.4000000000000004`.

I also removed the outcome records from individual fitted combinations and recomputed the deciding degrees of freedom. On the silent high-dose fixture, all twelve routes changed from a silent refusal to a positive deciding reference.

| Route | Silent share | df without outcome record |
|---|---:|---:|
| LTMLE | .957 | 46.1 |
| SDR | .956 | 25.0 |
| IPSI | .941 | 25.0 |
| Iterated survival | .959 | 36.5 |
| Hazard | .958 | 425.6 |
| Competing hazard | .957 | 399.3 |
| Blip | .957 | 116.8 |
| Censored blip | .960 | 107.5 |
| Point MSM | .931 | 268.6 |
| Point projection | .956 | 208.6 |
| DR-TMLE projection | .957 | 136.4 |
| Score calibration | .958 | 203.3 |

Additional checks:

- A continuous-treatment MSM gave .94666 without events, zero with events.
- A weighted clustered projection gave .94732.
- Three actual repeated cross-fitted splits gave .95690, .95649 and .95598.
- Fold targeting gave .95674.
- JK1 replicate weights gave .96206. For that coefficient, the stored variance was .001537904553620353 against .001537904553620352 from the reported diagnostic.
- Saved and reloaded contrasts retained identical shares on the repeated, clustered and fold-targeted examples.
- The simultaneous band omitted the withheld coefficient. The joint heterogeneity test raised `CapabilityError`.
- The attached bootstrap summary correctly marked the withheld coefficient diagnostic. Calling `fit.bootstrap.interval()` directly still returns the raw percentile numbers with its generic descriptive disclaimer. That distinction predates the change.

I found no new loading-sign or cause-index error in the hazard walk, no missing survival horizon in the examined mappings, and no evidence that the risk columns of a score assessment acquire calibration loadings.

### (2) Can a wrong interval still show beyond the stated limits?

**Yes. B1 is the blocker.** Its unconditional coverage was 65/100. The interval was shown without the new label even in all 35 silent samples.

The existing limits concerning an isolated event, mixed treatment paths, unsupported score gaps, separate designs and early-versus-late netting already cover several other plausible failures. I have not counted those again.

### (3) Can a good interval be withheld beyond the stated limits?

**Yes in practice, but no finding of a separate implementation defect.**

I used another law with a structural zero. In the first 24 of 600 observations the outcome is necessarily zero under either treatment. Elsewhere it is Bernoulli(.3) independently of treatment. Treatment is balanced and the true effect-modification coefficient is zero.

Over 100 independently generated samples:

| Measurement | Result |
|---|---:|
| Base intervals shown | 100 |
| Base intervals covering zero | 92 |
| New intervals withheld | 100 |
| Mean silent share | .9554 |
| Mean unchanged plug-in SE | .03946 |

The rule discarded all 92 intervals that covered. Its withholding rate can therefore reach 100% on a relatively ordinary subgroup with a structurally impossible event.

This is consistent with the plan's explicit inability to distinguish structural from sampling zeros. I would document that extreme cost, but would not treat it as a violation of the algorithm.

### (4) Do estimates, shown standard errors, unrelated labels, warnings or seeds change?

**No finding on the numerical estimates and standard errors checked. M1 is a label regression.**

I compared the actual base worktree with the head in separate Python processes, using the same generated observations.

- **74 estimates** across 24 fits matched on the binary representations of the estimate and plug-in SE and the bytes of the complete influence curve.
- All 12 varying-outcome fits matched on statuses and captured warning text as well.
- Silent-outcome fits changed the expected statuses and the shared refusal wording. Some otherwise retained coefficients acquired the intended small-share label.
- The unnecessary contrast label in M1 is additional.
- All three bootstrap draw arrays on the 24-refit projection matched between commits. Their SHA-256 prefixes were `bee4449992`, `0242b8399b`, `fe405bb314`.
- The simultaneous band changed from three estimates to two, as intended.
- The shared structural helper returned identical row masks on 100 independently generated weighted designs, including zero weights. Both output streams hashed to `024e8e1caea6cf0cbbf6bcb9325672a864348da47611fa3d9d13a4741cd20f8c`.

The branch test at `test_silent_outcome_routes.py:881` disables `silent_variances` inside the new implementation. That alone cannot establish equivalence with the base. The separate-worktree comparison is stronger evidence for the cases above.

### (5) Do the tests fail without each part?

**Mostly for the calculation. The evidence is incomplete for integration and boundaries.**

I used one-at-a-time in-memory mutations and evaluated the relevant assertion inputs independently. I did not invoke pytest.

| Removed or broken part | Original → mutated reading | Existing targeted assertion detects it |
|---|---:|---|
| Silent leading set | 3 → 0 | Yes |
| Separate signs | 3 → 0 | Yes |
| Weight removal, consistently across selection | 0 → 3 | Yes |
| .8 extension | 0 → 2.62885 | Yes |
| Separated group | 2.54100 → 0 | Yes |
| Minimum group-size restriction | 0 → 17.8290 | Yes |
| Half-of-side restriction | 0 → 2.54912 | Yes |
| Silent directions | .831707 → 0 | Yes |
| Rule-of-three cap | 3 → 10 | Yes |
| Netting | 257.4571 → 300 | Yes |
| Cause separation | 3 → 1.63069 | Yes |
| Avoiding double counting | 3 → 6 | Yes |
| Minimum separated group changed from 3 to 4 | 275.3494 → 0 on new input | **Boundary missing** |

Two initially attempted local mutations left the fast preliminary screen untouched. I repeated those probes with consistent loading selection and the actual `.8` constant changed.

The separate outcome-record ablation across the twelve routes is reported under (1). See m3 for the remaining test gaps.

### (6) Does the unrun study contain errors?

**Yes. M2 and M3 concern gates. m4 concerns descriptions.**

Otherwise, **no finding** from reading the declared law and truth calculations for the end-of-study group, continuous modifier, score slope, cumulative survival risk, competing-risk difference, blip, clustered and weighted variants, centred average and four-visit projection.

The cause-specific two-visit truth uses the correct survival factor against both causes. The score slope uses the step-function law. The clustered normal threshold construction preserves marginal risks. The larger hazard cells have distinct codes and retain the inherited gate machinery. The main property, smoke and pilot roots are distinct.

The gate code's reconstruction of an attempt stream by placing withheld attempts before the kept attempt is correct for each class separately.

I did not treat placeholder replicate counts, the pending registrations, or the planned publication of the two original red cells as defects.

---

## Scope and limitations

I reviewed the pinned diff, the named implementation files and their reporting paths, the new tests, changed documentation, and the new study code. I used purpose-built short probes and fixture-building functions extracted from the route test file.

I did **not** run a test suite, the new study, a pilot, the registered-study reruns, documentation builds or a full peak-memory benchmark. I did not independently fit every combination of estimator, link, censoring mechanism, targeting scheme, user-defined policy, replicate refit and contrast component. Some of those paths were checked by tracing their implementation and tests. The mutation results describe targeted assertions, not a whole-suite mutation score.

The empirical coverage figures are development probes, not registered evidence. The 100-fit unconditional result in B1 has a Monte Carlo standard error of approximately 4.8 percentage points.

### Commits reviewed

| Material | Commit |
|---|---|
| Library head | `440a2eeb6d076b18415550bf166390c2604499be` |
| Library comparison base | `f51e492abcafd6dc01df7cb9e5a55061c49ca4ff` |
| Plan, revision 10 | `238c6e5cc61bb121778d89e37637cd83d2e73802` |

I opened only the four permitted plan-folder files. No implementation review or other plan review was opened.

## Reproduction record

### Commands and tools

One persistent Bash shell, through the shell execution and terminal-input tools. No app, browser, connector, `gh`, additional agent, push, post or external publication.

Below is the compact command list, grouping repeated source inspections and output reads. All generated files and dependency installations were under `/dev/shm`.

```bash
cd /dev/shm
HISTFILE=/dev/null bash --noprofile --norc -i
stty -echo
export HOME=/dev/shm TMPDIR=/dev/shm PYTHONDONTWRITEBYTECODE=1
export GIT_PAGER=cat OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
export PS1='$ ' PS2=''

B=f51e492abcafd6dc01df7cb9e5a55061c49ca4ff
H=440a2eeb6d076b18415550bf166390c2604499be
A=238c6e5cc61bb121778d89e37637cd83d2e73802

git clone -q --filter=blob:none --no-checkout \
  https://github.com/esbraun/cleverly-tmle.git tmle
cd tmle
git fetch -q origin claude/project-thread-e1wmkx main
git sparse-checkout init --no-cone
printf '/*\n!/tests/canonical/*/\n' >.git/info/sparse-checkout
git checkout -q "$H"
git worktree add -q --no-checkout ../base "$B"
(cd ../base
 git sparse-checkout init --no-cone
 git sparse-checkout set --no-cone '/src/'
 git checkout -q "$B")

(cd ..
 git clone -q --filter=blob:none --no-checkout \
   https://github.com/esbraun/cleverly-beta-plans.git plans
 cd plans
 git fetch -q origin "$A"
 git checkout -q "$A" -- \
   rows/X343/{plan,scope,progress,independent-plan-review-4-check}.md)

export PYTHONPATH=src:../deps:..
python -c 'import cleverly'
python -m pip install --target ../deps --no-deps narwhals cloudpickle
python -c 'import sklearn,numpy; print(sklearn.__version__,numpy.__version__)'

C=src/cleverly
P=../plans/rows/X343
T=tests/unit/test_silent_outcome
S=tests/studies/working_model_few_events

git diff --stat "$B" HEAD
git diff "$B" HEAD >../d
git diff -U1 "$B" HEAD -- src ':!*_silent_outcomes.py'
git diff --numstat "$B" HEAD
git diff --shortstat "$B" HEAD
git diff --check "$B" HEAD
git status --short
git rev-parse HEAD
git -C ../base rev-parse HEAD
git -C ../plans rev-parse "$A"

cat "$P"/{plan,scope,progress,independent-plan-review-4-check}.md
cat "$C"/inference/_silent_outcomes.py
nl -ba "$C"/inference/_silent_outcomes.py
```

The remaining read commands used `git diff`, `cat`, `nl -ba`, `sed -n`, `rg -n`, `grep`, `awk`, `head`, `tail`, `wc`, and `diff` over the following files and their relevant line ranges.

```text
../d
pyproject.toml
src/cleverly/
  _inference_status.py
  _summary/_estimates.py
  effect_curves.py
  msm.py
  targets/base.py
  estimators/{_memory,_arm_leverage,base,tmle,ep}.py
  inference/{_silent_outcomes,_projection_leverage,influence,
             results,bootstrap,cluster}.py
  longitudinal/{msm,hazard,blip,structural,_structural_leverage,
                estimator,sequential,_memory_guard,_blip_memory}.py
  plotting/_curves.py
tests/unit/
  test_silent_outcomes.py
  test_silent_outcome_routes.py
  test_projection_deciding_outputs.py
  test_working_model_few_events_design.py
  test_snmm_few_rows_design.py
  test_replicate_weights.py
  test_{point,longitudinal}_memory_guard.py
tests/studies/
  working_model_few_events{,_law,_properties}.py
  projection_thin_cells.py
  evidence/replication.py
docs/roadmap.md
docs/technical-reference/{inference,conditional-effects,evidence,
                          point-treatment-tmle}.md
docs/user-guide/conditional-effects.md
```

I also used `pwd`, `which rg`, `ls`, `du`, `df`, `jobs`, `basename`, `dirname`, `sha256sum`, shell redirections, background jobs, here-documents and `sed -i` on temporary probe files. The Python execution commands were:

```bash
sed '/^@pytest.mark.parametrize("law", \["group/,$d' \
  "${T}_routes.py" |
  grep -v -E 'CONSTANT_OUTCOME_REASON|_silent_outcomes' >../h.py
sed -i '/import pytest/d' ../h.py

for p in src ../base/src; do
  PYTHONPATH=$p:../deps python ../bits.py >../$(basename $(dirname "$p"))bits
done
diff ../basebits ../.bits
awk '/True/{print}' ../.bits | diff - <(grep True ../basebits)

python ../q.py
python -u ../laws.py
PYTHONPATH=../base/src:../deps python -u ../old.py
python -u ../cash.py
python -u ../cash2.py

for p in src ../base/src; do
  PYTHONPATH=$p:../deps python ../boot.py
done

python ../check.py
python ../mut.py
python -u ../extra.py
python -u ../end.py
python -u ../band.py
python ../fin.py
python -u ../rep.py

for p in src ../base/src; do
  PYTHONPATH=$p:../deps python ../sn.py | sha256sum
done

git status --short
exit
```

The first import lacked `narwhals`. The temporary fixture helper initially required `pytest`, so I removed that unused import instead of installing a test runner. I also corrected two exploratory probe accesses from `std_error` to `plugin_std_error` for withheld estimates and from `plugin_interval()` to the `plugin_interval` property.

### Probe scripts, compact form

`h.py` contains the fixture constructors and `ROUTES` through `slope()` from the checked-out `test_silent_outcome_routes.py`, extracted by the command above. No test functions from that file were run.

**Base comparison and outcome-record ablation — `bits.py`, `end.py`**

```python
from h import *
import h, hashlib

h.quiet = lambda call: call()
def digest(x):
    return hashlib.sha256(str(x).encode()).hexdigest()[:10]

for route, fit in ROUTES.items():
    for events in (True, False):
        with warnings.catch_warnings(record=True) as ws:
            warnings.simplefilter("always")
            r = fit(frame(24, events=events))
        es = list(r.estimates.values())
        print(route, events, digest([
            (float(e.psi).hex(), float(e.plugin_std_error).hex(),
             e.influence_curve.tobytes()) for e in es
        ]), digest([str(w.message) for w in ws]),
              *[e.inference for e in es])

# Head only
for route in ROUTES:
    p = slope(route, frame(24, events=False, dose=True)).deciding[0]
    plain = replace(p, design=replace(p.design, outcomes=()))
    print(route, p.silent_share, plain.deciding_df)
```

**Silent-cell cost law — `cash.py`, `cash2.py`**

```python
from h import *
from cleverly.inference._silent_outcomes import _block_sums

for unconditional in (False, True):
    results = []
    for seed in range(100):
        d = frame(300, events=False, seed=seed)
        cell = (d.V == 1) & (d.A1 == 1)
        d.Y = np.where(cell, 0.,
            np.random.default_rng(seed+321).uniform(.09, .11, 600))
        if unconditional:
            d.loc[cell, "Y"] = 15*np.random.default_rng(
                seed+701).binomial(1, 1/150, 150)
        model = EffectModification(
            Linear(["V"]), Modifiers(["V"]), "difference")
        r = point(d, outcome_learner=LinearRegression(),
                  outcome_by_arm=True, q_bounds=(0., 15.),
                  effect_modification=model)
        e = list(r.estimates.values())[1]
        p = e.deciding[0]
        b = p.design.outcomes[0]
        if seed == 0 and not unconditional:
            print(e.psi, e.plugin_interval, p.silent_share,
                  b.silent.size, b.variance,
                  _block_sums(b, p.coefficients, 1e-9))
        lo, hi = e.plugin_interval
        results.append((d.Y.max() < 1, e.supplies_inference,
                        lo <= 0 <= hi, p.silent_share))
    a = np.array(results)
    print(a.sum(0), a[a[:, 0] > 0].sum(0))
```

**Structural-zero loss and exploratory balanced-group law — `laws.py`, `old.py`**

```python
from h import *

for m in (24, 300):
    rows = []
    for seed in range(100):
        d = frame(m, events=False, seed=seed)
        truth = 0.
        if m == 300:
            d.Y = np.random.default_rng(seed+123).binomial(1, .04, 600)
            d.loc[:299, "Y"] = 0.
            truth = .02
        e = slope("projection", d)
        lo, hi = e.plugin_interval
        rows.append((e.supplies_inference, lo <= truth <= hi,
                     e.deciding[0].silent_share, e.plugin_std_error))
    print(m, np.mean(rows, axis=0))

# Base comparison used m=24, e.ci and no silent_share access.
```

The second, conditional exploratory law was a preliminary check of netting. Its designated truth is not used in any finding. B1 uses the fully specified independent cost law instead.

**Contrast and mixed-grid probes — `q.py`, `band.py`, `fin.py`**

```python
from h import *
from cleverly._inference_status import CONSTANT_OUTCOME_REASON as note

for m in (24, 60, 120, 240, 300, 400, 500):
    for route in ("projection", "working model"):
        r = ROUTES[route](frame(m, events=False))
        for e in r.estimates.values():
            p = e.deciding[0]
            print(m, route, p.silent_share, e.inference,
                  p.sparse, note in e.support.reason)
        c = r.contrast(lambda t: t[0]+.0001*t[-1], list(r.estimates))

for m in (300, 400):
    r = ROUTES["working model"](frame(m, events=False))
    for x in (0., .1, .25, .5, 1.):
        c = r.contrast(lambda b: b[0]+x*b[1], list(r.estimates)[1:])
        print(x, c.inference, c.deciding[0].silent_share,
              c.deciding[0].sparse, note in c.support.reason)

# Preliminary grid scan
for m in (8, 12, 16, 24, 36):
    c = point(frame(m, events=False)).effect_curve().model
    u = c.references(dict(V=np.linspace(0, 1, 101), X=np.zeros(101)))
    print(m, np.flatnonzero(~u.withheld & np.isfinite(u.df)))

d = frame(24, events=False)
d.X = ((d.index >= 24) & (d.index < 44)).astype(float)
d.loc[24:43, "Y"] = (np.arange(20) % 4 < 2).astype(float)
c = point(d).effect_curve().model
for g in (dict(V=[0., 0., 1.], X=[0., 1., 0.]),
          dict(V=[0., 0.], X=[0., 1.])):
    print(c.references(g), c.band_refusal(g))
```

**Bootstrap, repeats, saved results, doses and replicate weights — `boot.py`, `check.py`, `extra.py`, `rep.py`**

```python
from h import *
from cleverly import ReplicateDesign
import hashlib

d = frame(24, events=False, dose=True)
r = point(d, n_bootstrap=24, simultaneous=True)
k = "cate_projection[V]"
e = r.estimates[k]
b = r.bootstrap.interval(k)
print(e.inference, e.bootstrap.withheld, e.bootstrap.diagnostic)
print(b.ci, b.withheld, b.diagnostic, b.n_replicates)
print(b.summary(), e.bootstrap.summary(), r.simultaneous)
print(r.effect_curve().predict(dict(V=[1.], X=[0.]), interval=True))
print([hashlib.sha256(x.tobytes()).hexdigest()[:10]
       for x in r.bootstrap.draws.values()])

for options in (dict(repeats=3, cross_fit=True, n_folds=3),
                dict(weights="w", id="g"),
                dict(cross_fit=True, n_folds=3, targeting_scheme="fold")):
    r = point(d, **options)
    e = list(r.estimates.values())[1]
    print(e.inference, [p.silent_share for p in e.deciding])
    r.save("/dev/shm/a.pkl")
    for f in (r, cleverly.load("/dev/shm/a.pkl")):
        c = f.contrast(lambda x: x[0]+x[1], list(f.estimates)[:2])
        print(c.inference, [p.silent_share for p in c.deciding])

# _doses copied from test_silent_outcome_routes.py:810–831.
for ev in (False, True):
    _, r = _doses(24, events=ev)
    e = list(r.estimates.values())[-1]
    print(e.name, e.inference, e.deciding[0].silent_share)

try:
    point(d).heterogeneity_test()
except Exception as exc:
    print(type(exc), str(exc)[:80])

cols = {f"r{i}": np.where(np.arange(600)%60 == i, 0., 60/59)
        for i in range(60)}
r = point(d.assign(one=1., **cols), weights="one",
          replicates=ReplicateDesign(tuple(cols), "JK1"))
for e in r.estimates.values():
    p = e.deciding[0]
    print(e.name, e.inference, p.silent_share,
          p.coefficients @ p.design.variance @ p.coefficients,
          e.plugin_std_error**2)
```

**Hand calculation, mutations and record storage — `mut.py`, `extra.py`, `end.py`**

```python
import inspect, numpy as np
from typing import Any
from dataclasses import replace
import cleverly.inference._silent_outcomes as s
from cleverly.inference._silent_outcomes import *

ONE = np.ones(1)
src = open("tests/unit/test_silent_outcomes.py").read()
exec(src[src.index("def block("):src.index("def test_three")])

def mutate(name, old, new, *blocks):
    original = getattr(s, name)
    ns = vars(s).copy()
    exec(inspect.getsource(original).replace(old, new), ns)
    setattr(s, name, ns[name])
    try:
        return s.silent_variances(blocks, ONE)[0]
    finally:
        setattr(s, name, original)

print(hidden(block(np.r_[2.,2.,2.,-1.,-1.,-1.],
                   np.r_[0.,0.,0.,0.,1.,1.], variance=.2)))

def dose(n, r):
    return block(np.r_[np.linspace(.9,1,n), np.linspace(0,r,300)],
                 np.r_[np.zeros(n), np.arange(300)%2])

a = block(np.r_[np.ones(20),-np.ones(20),np.zeros(60)],
          np.r_[np.zeros(20),np.arange(80)%2])
t = block(*group(10,200), cause=1)
v = block(*group(30,200,events=15))
g = block(np.r_[np.full(8,10.),np.full(30,5.)],
          np.r_[np.zeros(8),np.arange(30)%2])
x = np.eye(4)[np.arange(40)//10]
y = np.r_[np.arange(30)%2,np.zeros(10)]
z = block(np.ones(40), y, parts=one_value_parts(x,y).sum(1),
          variance=.25)

# One edit at a time, restoring the original function after each.
edits = [
 ("_leading", "leading.size >= _SET_ROWS or known", "False", [a]),
 ("_block_sums", "eta = block.loadings @ combination",
                 "eta=abs(block.loadings @ combination)", [a]),
 ("_leading", "if ends.size:", "if False:", [dose(24,.3)]),
 ("_leading", "gaps + 1 >= _SET_ROWS", "gaps >= 0",
    [block(np.r_[3.,3.,np.linspace(0,.3,300)],
           np.r_[0.,0.,np.arange(300)%2])]),
 ("_leading", "held[gaps] >= _TOP_SHARE",
              "held[gaps] >= 0*_TOP_SHARE", [dose(8,.3)]),
 ("_block_sums", "if not block.silent.size:", "if True:", [z]),
 ("_set_variance", "3.0 / rows * away", "block.variance", [t]),
 ("silent_variances", "min(excess, bound) + bound", "0", [g]),
 ("silent_variances", "sums[block.cause]", "sums[causes[0]]", [v,t]),
 ("_block_sums", "~used[block.silent]",
               "np.ones_like(used[block.silent])",
    [replace(t, silent=np.arange(10), parts=np.ones((10,1)))])
]
for fn, old, new, blocks in edits:
    print(old, hidden(*blocks), mutate(fn, old, new, *blocks))

for n in (2,3,6,8):
    b = block(np.r_[np.full(n,10.),np.full(4*n,5.)],
              np.r_[np.zeros(n),np.arange(4*n)%2])
    print(n, hidden(b), mutate("_leading", "gaps + 1 >= _SET_ROWS",
                               "gaps + 1 >= 4", b))

eta,y = group(24,200,events=1)
w = np.ones(224)
w[0] = .05
print(hidden(block(eta*w,y,scale=w)), hidden(block(eta*w,y)))
b = block(np.r_[np.linspace(.85,1,24),np.zeros(200)],y)
print(hidden(b))
s._NEAR_LEADING = 1.
print(hidden(b))

x = np.column_stack([np.ones(600),np.arange(600)<540])
y = np.r_[np.zeros(540),np.arange(1,61)]
b = s.received_block(x,x,np.ones(600),np.ones(600),y,y,None)
print([v.size for v in vars(b).values() if isinstance(v,np.ndarray)])
```

**Structural-helper comparison — `sn.py`**

```python
import numpy as np
from cleverly.longitudinal._structural_leverage import one_value_rows

rng = np.random.default_rng(1)
for j in range(100):
    x = np.c_[np.ones(300), rng.binomial(1,.2,(300,6)),
              rng.normal(size=300)]
    w = rng.integers(0,4,300)
    y = rng.binomial(1,.03,300)
    y[x[:,1]>0] = 0
    print(np.packbits(one_value_rows(x,w,y)).tobytes().hex())
```

**Independent gate arithmetic — `extra.py` and inline Python**

```python
from scipy.stats import beta

for n,x in [(10000,9460),(9999,9460),(10000,9442),(9999,9442),
            (10000,74),(10000,75),(10000,76),(2000,9),(1999,9)]:
    print(n,x,beta.ppf(.005,x,n-x+1),
              beta.ppf(.995,x+1,n-x))

print((149/150)**150)
```

The library worktree was clean at the end. All mutations were confined to temporary Python processes.