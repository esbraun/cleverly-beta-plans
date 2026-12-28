# X344 independent plan review

# Verdict — Revise before implementation

**2 blockers · 5 major findings · 3 minor findings**

The Cox and panel column caps are feasible. The dose proposal counts a model that the supported bound never fits. The proposed study can establish useful empirical boundaries, but several of its conclusions exceed what its cells and gates establish.

## Findings

### 1. Blocker — The dose bound never uses the proposed density design

**Location:** Plan §§1, 3.3, 4 test 3, 9.3. `estimators/_nuisance.py:2873–2879,2924–2977,3288–3314`. `sensitivity/omitted_variable.py:576–593,629–643`.

**Breaking input:** O5 itself, any of the three `dose_bins.py` experiments, and a dose with both continuous observations and declared atoms.

The implementation has three distinct routes.

| Dose support | Mechanism actually fitted | Shift bound |
|---|---|---|
| Entirely declared atoms | Multinomial atom classifier | Available |
| Atoms and continuous observations | Atom classifier and conditional density | Refused |
| Continuous observations | Conditional density | Refused |

The bound requires every observed and shifted dose to be a declared atom. Consequently, the density hazard table, its index, its indicators and its interaction columns never enter the supported calculation.

I instrumented the logistic fits and `_long_expansion` on a sample of O5's actual law.

| `density_bins` | Mechanism input | Coefficient shape | Lower limit | Upper limit |
|---:|---:|---:|---:|---:|
| 4 | 2,000 × 3 | 4 × 3 | .4427819438066096 | .8058762370629554 |
| 25 | 2,000 × 3 | 4 × 3 | .4427819438066096 | .8058762370629554 |

Both readings were licensed. There were **zero hazard-table calls**.

With a continuous uniform dose, the table was built, with shape `5742 × 6` at four requested bins. The bound then raised `CapabilityError` because the doses were not all declared atoms.

Finding 8 measures increasing numbers of atom categories. It supplies no evidence about increasing density bins. The proposed seven-column density count for O5 is fictitious.

**Confidence:** High.

**Smallest fix:** Replace the supported dose mechanism branch with the atom classifier's actual covariate design. Explicitly distinguish multinomial class multiplicity from input feature width. Delete the density-bin justification and its proposed licensing tests. Keep the existing refusal for non-atomic policies.

### 2. Blocker — The rule for a failed control preserves the known defect

**Location:** Plan §2a question 4, lines 124–126, and §5 lines 226–227.

**Breaking input:** K1 has 91 survival rejections out of 1,000, while the other gates pass. Alternatively, K2 fails its control on one clock.

The control requires at least 92 rejections. At 91, the prescribed action is to leave the affected rows as they are on main.

That restores unrestricted fitted-column width for the affected test. In particular, the existing evidence already contains the following correct-model failures.

| Test | Columns | Survival | Censoring |
|---|---:|---:|---:|
| Continuous survival | 45 | .1499 | .1835 |
| Continuous longitudinal | 45 | .33 | .45 |

A failure to reproduce a positive control does not establish that unrestricted width is safe. It also contradicts the more conservative fallback specified for a failed size or power cell.

**Confidence:** High.

**Smallest fix:** Make a failed control stop the proposed widening and trigger investigation. If shipping the conservative part separately, apply the original cells' column caps. Specify the outcome when a control and a supporting cell both fail, and test that decision table.

### 3. Major — The claimed \(d^2/n\) law needs substantially stronger conditions

**Location:** Plan §0 findings 1–4, §2 lines 74–85, §2a lines 96–98.

**Breaking input:** Correct Cox models with redundant columns, different information per coefficient, or penalties that materially change the fitted coefficient error.

I fitted the same data with an interaction model, ridge penalty 1, and five additional zero columns.

| Covariates | Counted columns | \(d^2/n\) | Survival statistic |
|---:|---:|---:|---:|
| 3 | 6 | .018 | 6.012938335359152 |
| 8 | 16 | .128 | 6.012938335359146 |

The proposed measure increased by a factor of 7.11. The statistic agreed to floating-point precision. Both configurations meet the proposed covariate and column ceilings.

This is a valid conservative counting rule. It does not establish that rejection rates follow the count itself.

There are further issues with the derivation.

- The actual statistic spreads conditional PIT intervals over bins, merges bins using observed occurrences and uses a null-centred empirical second-moment matrix. It is not the simple censoring-weighted empirical distribution described in §2.
- \(E[e^2]=O(d/n)\) requires control of information, risk-set occupancy, approximation error and regularisation, among other conditions.
- An upper order for the squared bias does not establish nonzero noncentrality of that order. The relevant projected bias may vanish.
- First-order cancellation depends on the fitting procedure and covariance structure. It does not follow from cross-fitting alone.

The equal-ratio pilot at 8,000 also has only 160 fits. Its survival rate of .0375 has Monte Carlo error .015. It is consistent with several substantially different scaling relationships.

**Confidence:** High.

**Smallest fix:** Present \(d^2/n\) as a conservative, theoretically motivated empirical axis. State conditions for the remainder calculation and distinguish a bound on squared standardized bias from an established rejection-rate law. Limit the empirical claim to the tested designs.

### 4. Major — The step-up study cannot establish the default library's advertised power boundary

**Location:** Plan §0 finding 6, §5 lines 180–205.

**Breaking input:** CW and CWc with eight covariates and the default library.

The supplied evidence gives these results.

| Law | Original three-column cells | 16-column interactions | Default library |
|---|---:|---:|---:|
| CW | .879 | .560 | .64 reported |
| CWc | .881 | .520 | .550 |

The proposed power gates change both the fitted library and, potentially, the wrong law. R1–R4 retain the original wrong laws but have no gate. The default library has no corresponding power gate at the final selected switches.

Consequently, every gate can pass while the default library detects approximately half the originally registered censoring errors. Nor would every gate passing establish that the default library meets .75 power at the newly selected errors.

The plan correctly acknowledges the loss and proposes publishing it. The remaining gap is the evidential meaning of the widened scope.

**Confidence:** High.

**Smallest fix:** Retain the original-switch readings. Add a default-library power check at each selected switch if default-library power is part of the supported claim. Otherwise explicitly restrict the new power claim to the interaction-only library and the selected alternatives. State that the original counterexample remains valid.

### 5. Major — S5 cannot settle the asserted scaling law or the full extrapolation

**Location:** Plan §2a line 98, §5 lines 176–192.

**Breaking input:** A configuration with 32 columns at 8,000 rows on Ch, Cc or a basis expansion, or the 80-column configuration at 50,000 rows.

S5 tests one law, one library and one larger sample size. Its gate requires a Wilson upper limit below .075. It tests acceptability at that point, without comparing rejection rates across sizes.

For example, these hypothetical results would both pass.

| Cell | Rejections | Rate |
|---|---:|---:|
| S1 | 60/3,000 | .020 |
| S5 | 180/3,000 | .060 |

The difference is approximately eight independent-sample standard errors. The proposed design has no gate that distinguishes this outcome from stable rejection rates at equal \(d^2/n\).

S4 separately records 16 covariates at 2,000 rows, outside the proposed covariate cap of eight. It is useful supporting evidence for functional expansions, but it is not an example of a newly licensed fit on those covariate axes.

**Confidence:** High.

**Smallest fix:** Change “settles it” to a statement about the particular larger-sample safety check. If equality or stability across sample sizes is required, predeclare a meaningful tolerance and comparison. Identify which cells are inside the proposed scope and which deliberately exceed another axis.

### 6. Major — O5's proposed rank test contradicts its proposed column count

**Location:** Plan §3.3 and §4 test 3. `tests/studies/sensitivity_limit_laws.py:93–108,118–129`.

**Breaking input:** The actual O5 law with its three possible baseline states.

The two covariates are `W1 = 1{W=1}` and `W2 = 1{W=2}`. Their product is identically zero.

My instrumented O5 fit returned:

```text
mechanism  input (2000, 3)   rank excluding intercept 2
outcome    input (2000, 28)  rank excluding intercept 11
```

The four-atom treatment block contributes three independent columns beside the intercept. The proposed rank witness therefore gives \(11-3=8\).

The existing structural counting helper gives **9** for the corresponding drop-first representation. With two independent binary covariates, my other probe produced rank 12 beside the intercept, hence the expected 9.

The cap can reasonably use the structural upper count. The proposed equality test on O5 cannot pass with that definition.

**Confidence:** High.

**Smallest fix:** Keep 9 if the intended measure is structural width. Test equality on a full-support covariate design and the upper-bound inequality on O5. Add the mutually exclusive indicators as a regression case.

### 7. Major — The dose theory asserts a direction of bias that is not guaranteed

**Location:** Plan §0 findings 7–8, §2 lines 85–86. `sensitivity/omitted_variable.py:2153–2161`.

**Breaking input:** A fitted representer with nonzero approximation or shrinkage error whose empirical fitting optimism does not dominate its squared error.

The default doubly robust estimator uses

\[
P_n\{2m(O,\hat\alpha)-\hat\alpha^2\}.
\]

For a fixed candidate representer, the Riesz identity gives

\[
P\{2m(O,\hat\alpha)-\hat\alpha^2\}
=\nu_0^2-\|\hat\alpha-\alpha_0\|_2^2.
\]

The population error is inward. In-sample fitting adds a dependent empirical term that can reverse the sign. Its dominance needs an argument or a measured condition.

For example, if \(\hat\alpha=.8\alpha_0\), the population expression is \(.96\nu_0^2\). Width alone cannot make that term outward.

The supplied results do establish outward drift on the sampled atomic laws. Even there the magnitude depends strongly on the estimand. With wide pairwise fits the mean's drift is about .59–.68 standard errors, whereas the contrast's is about 1.85–1.99.

**Confidence:** High.

**Smallest fix:** Separate population remainder and in-sample optimism. Restrict the sign statement to the measured experiments. Do not justify an unbounded mechanism dimension with that sign.

### 8. Minor — Repeated panel fits are already eligible

**Location:** Plan §2a line 105. `_interpretation.py:1133–1144`. `survival/_path_calibration.py:252`.

**Breaking input:** Six-node LD, ten folds, `repeats=2`, ordinary logistic hazards, with censoring falling back to the treatment learner.

My fit produced:

```text
repeats                  2
node widths              [2, 3, 4, 5, 6, 7]
survival   folds=10      share=.4410   licensed=True
censoring  folds=10      share=.2755   licensed=True
```

The configuration deliberately strips the repeat suffix because the diagnostic reads the first split. The registry's `replicates` field does not exclude this route.

**Confidence:** High.

**Smallest fix:** Correct the route table and add a repeated-fit regression test, including the fallback censoring learner and stored widths. Preserve the existing first-split behavior.

### 9. Minor — The visit-clock mutation test asks for a nonexistent verdict

**Location:** Plan §3.5, §4 test 6. `_interpretation.py:2730–2788`.

**Breaking input:** A continuous longitudinal fit with a narrow survival library and an excessively wide visit library.

I enumerated the continuous longitudinal registry rows.

```text
path_pit   survival
path_step  survival
path_pit   censoring
path_step  censoring
path_step  visit
```

There is no licensed global visit row. The only licensed visit reading is per-step, and the proposal explicitly leaves it uncapped. Thus the expected loss of visit coverage cannot occur.

**Confidence:** High.

**Smallest fix:** Use wide censoring with narrow survival for the positive isolation test, and reverse the two. Separately require an excessively wide visit library to leave the available verdicts unchanged while recording its own count.

### 10. Minor — Removing slack does not fail the proposed integer column-boundary test

**Location:** Plan §4 test 9. `_interpretation.py:1157–1184`. `tests/unit/test_crowded_fits_registry.py:196–225`.

**Breaking input:** All exact integer column boundaries for the four new ratios through 100,000 rows.

I enumerated the boundaries and counted cases where direct floating-point evaluation of `d*d/n` exceeded the corresponding stored cap.

```text
.128     0
.049     0
.0245    0
.0405    0
```

The configuration stores the fitted column count directly. The existing covariate calculation reconstructs the squared ratio from `p/n`, which has a separate rounding issue.

The proposed boundary and next-column assertions are useful. Removing slack survives this specific column mutation.

**Confidence:** High.

**Smallest fix:** Test slack explicitly with a representable value immediately above the cap, using `np.nextafter`, and retain the integer boundary tests for inclusivity. Extend the existing enumeration beyond 99 columns to cover the complete requested range.

## What I checked and found sound

| Check | Result |
|---|---|
| Feasibility of a column cap | **No finding.** The existing scope machinery accepts the intended count and rejects the next integer. |
| Continuous survival numerical invariance | **No finding in the independent probe.** Both statistics and p-values matched bitwise between the captured nuisance phase and completed fit. |
| Cox design arithmetic | **No finding.** Treatment-only, main and interaction designs support \(0,q,2q\). |
| Continuous longitudinal width | **No finding.** All 20 cause-specific, 10 censoring and 10 visit fits in my interaction probe had 14 coefficients beside treatment. |
| Tighter panel cap | **No finding.** Retaining seven columns at 2,000 is a defensible conservative choice. |
| Registered gate arithmetic | **No finding.** All three types of numerical gate can pass and fail. |
| Selected-time recomputation | **No finding.** The changed wrong laws have different target times, as the plan states. |
| Independent confirmatory seeds | **No finding.** Separating pilot and confirmation draws is sound, provided confirmation is genuinely independent. |
| Unknown count and widest-member principle | **No finding in the general design.** Treating unreadable widths as infinite is consistent with the existing helper. |

### Independent fit results

I used law C, 2,000 observations, eight covariates, interaction-only Cox libraries and ten folds. I applied the proposed scope in memory using `dataclasses.replace`.

| Reading | Statistic | p-value | Observed share | \(d=16\) | \(d=17\) |
|---|---:|---:|---:|---|---|
| Survival | 6.790829023129402 | .559359791310186 | .4380 | Inside | Outside |
| Censoring | 3.374960665934399 | .8482866321410957 | .3715 | Inside | Outside |

The next column gives `.1445`, above `.128`. Infinite width also failed. Neither comparison changed the numerical readings.

### Panel evidence

The supplied panel pilot has 35 censoring rejections in 600 fits. Its Wilson upper limit is **.08005**, above .075. At that estimated true rate, a 3,000-fit size gate would pass with probability approximately .951. This supports caution about widening. It does not prove 16 columns necessarily fail the population criterion.

The committed seven-column LD cells have 53 and 44 rejections out of 3,000. Both readily pass. The actual node widths in my fit agreed with the proposed maximum-of-nodes rule.

### Study design arithmetic

| Gate | Passing counts | Failing adjacent count |
|---|---:|---:|
| Size, 3,000 | ≤196 | 197 |
| Power, 1,000 | ≥777 | 776 |
| Over-rejection control, 1,000 | ≥92 | 91 |
| Step-up pilot, 400 | ≥340 | 339 |

I reproduced the plan's conditional joint pass probabilities of **.99815** and **.95226**. Even using the union bound, which does not require independent readings, the corresponding lower bounds are .99814 and .95168.

The pilot qualification probability at true power .80 is .006066 for one attempt, consistent with the plan. Ten independent attempts at that same power would give .05903 probability of at least one qualification. At true power .84 the one-attempt probability is .32088. The .85 pilot cutoff is therefore a selection rule, not a guarantee of .85 true power. The independent final gate remains essential.

Recomputed target times were 1.039213 for CW at 1.3 and .816970 for CWc at 1.6. Their censoring shares were .46652 and .41318, respectively.

## What I could not check

- No post-change implementation exists. Actual before-and-after equivalence, serialization, summary rendering and every proposed mutation test remain unverified.
- I did not run the new study, existing studies or test suites. The 8,000-row extrapolation, simultaneous success of the gates and computational budget remain prospective.
- Some evidence numbers are attributed solely to a prior review. I did not open that review. In particular, I could not independently audit the reported default-library selection frequencies, the additional six-law stress experiments or every switch pilot.
- The new ceiling for the atomic mechanism cannot be evaluated until its width definition is corrected.

## Commits read

| Repository | Commit |
|---|---|
| `cleverly-tmle` | `0c2e4d0b10d18cfe5c62e57d4531848690a5d936` |
| `cleverly-beta-plans` | `c3090c63bb2c4cb434b48de551e280c9c05dec66` |

Plan X344, rev 3. I read only the specified plan, scope and evidence material from its directory.

## Reproduction record

### Tools and commands

One persistent Bash shell through the shell execution and standard-input tools. Shell utilities used were `git`, `printf`, `cd`, `ls`, `wc`, `cat`, `df`, `which`, `rg`, `grep`, `sed`, `head`, `tail`, and `python`, including `pip`.

**Apps, connectors, `gh`, subagents, test runners and study runners:** None. No pushes or posts. All created files and downloaded dependencies were under `/dev/shm`.

The command list below consolidates repeated searches, source ranges and probe variants. The scripts following it give the short forms of the Python work.

```bash
bash --noprofile --norc
unset HISTFILE
export HOME=/dev/shm TMPDIR=/dev/shm PYTHONDONTWRITEBYTECODE=1
export OPENBLAS_NUM_THREADS=1 GIT_TERMINAL_PROMPT=0
cd /dev/shm
git clone -q --filter=blob:none --no-checkout \
  https://github.com/esbraun/cleverly-tmle.git tmle
cd tmle
git fetch -q origin main
git sparse-checkout init --no-cone
printf '/*\n!/tests/canonical/*/\n' > .git/info/sparse-checkout
git checkout -q 0c2e4d0b10d18cfe5c62e57d4531848690a5d936
cd /dev/shm
git clone -q --filter=blob:none --no-checkout \
  https://github.com/esbraun/cleverly-beta-plans.git plans
cd plans
git checkout -q c3090c63bb2c4cb434b48de551e280c9c05dec66 -- \
  rows/X344/plan.md rows/X344/scope.md rows/X344/evidence
cd /dev/shm/tmle
p=/dev/shm/plans/rows/X344
e=$p/evidence
s=src/cleverly
i=$s/validation/_interpretation.py
w=$s/_design_width.py
wc -l $p/{plan,scope}.md
ls $e
cat $p/scope.md
cat -n $p/plan.md
df -h /dev/shm
ls
which rg
git rev-parse HEAD
git -C /dev/shm/plans rev-parse \
  c3090c63bb2c4cb434b48de551e280c9c05dec66^{commit}
git ls-tree --name-only HEAD:tests/canonical | grep calibration

export PYTHONPATH=src:.
python -c 'import numpy,scipy,pandas,sklearn;print(numpy.__version__)'
python -c 'import sklearn;print(sklearn.__version__);import cloudpickle'
python -c 'import cleverly'
rg -A20 '^dependencies' pyproject.toml
python -m pip install -q --no-cache-dir --target=/dev/shm/deps \
  --no-deps narwhals
python -m pip install -q --no-cache-dir --target=/dev/shm/deps \
  --no-deps cloudpickle
export PYTHONPATH=/dev/shm/deps:src:.
python -c 'import cleverly'

cat $e/{pit_width,path_width,dose_bins,dose_drift}.py
head -2 $e/*.csv
cat $e/{columns,pit-basis}.csv
cat $e/dose.csv | grep -E 'bins-|narrow|2000-8-(pairs|outcome)' |
  grep '0.2739'
rg -n 'def |law|treatment|share' $e/pit_size.py

# Source searches, grouped by paths and search expressions
rg -n 'def |indicator|column|rank|_countable|_declared' $w
rg -n 'configuration|replicates|repeats|columns_squared|_SG_COLUMNS|fit.clusters' $i
rg -n 'arm_model_columns|Continuous(Longitudinal|Survival)Record\(' \
  src tests --glob '*.py'
rg -n 'design|interaction|default_library|coef_|selection|self.by' \
  $s/survival/{cox,engine,longitudinal}.py
rg -n 'def |bin|weight|hazard|visit|clock|repeat|path_pit' \
  $s/survival/{_pit,_path_calibration,diagnostics,_chunked}.py
rg -n 'Design|shape|width|cap_fits|clock_rows|library' \
  $s/survival/{longitudinal,_longitudinal_nuisance,_memory}.py
rg -n 'history_design|history_rows|markov|censoring_learner|hazard_learner|repeat' \
  $s/longitudinal/{data,hazard,estimator}.py
rg -n 'def treatment_block' $s
rg -n 'density|treatment_learner|ratio_learner|atom' \
  $s/estimators/{tmle,_nuisance}.py
rg -n 'atom|_long_expansion|_index_only|hazards|bins|def ' \
  $s/learners/density.py
rg -n 'atom' $s/learners | grep -E 'density|hazard'
rg -n 'MixedDensity\(|atom_probabilities=|def .*atom' $s
rg -n 'dose_atoms|continuous dose|doubly_robust|nu2 =|riesz' \
  $s/sensitivity/omitted_variable.py

sed -n '455,551p;756,822p;969,1194p;2440,2605p;2650,2860p;
  3040,3142p;5256,5455p' $i
sed -n '516,606p;846,870p;910,943p' $w
sed -n '131,151p;550,601p;724,741p;1218,1277p' $s/survival/cox.py
sed -n '267,284p;2441,2493p' $s/survival/engine.py
sed -n '1090,1116p;1538,1618p;2194,2216p' $s/survival/longitudinal.py
sed -n '224,313p' $s/survival/_longitudinal_nuisance.py
sed -n '232,256p;292,346p;445,490p' $s/survival/_pit.py
sed -n '157,190p;235,279p' $s/survival/_path_calibration.py
sed -n '1385,1478p' $s/survival/diagnostics.py
sed -n '3834,3897p' $s/longitudinal/data.py
sed -n '1675,1717p' $s/longitudinal/hazard.py
sed -n '10422,10452p' $s/longitudinal/estimator.py
sed -n '1639,1682p' $s/data/causal_data.py
sed -n '159,187p;1490,1554p;1571,1595p' $s/learners/density.py
sed -n '2870,2984p;3280,3328p;4242,4298p' $s/estimators/_nuisance.py
sed -n '561,595p;626,647p;2147,2161p;2217,2236p' \
  $s/sensitivity/omitted_variable.py

rg -n 't80|size|CW|NPH' tests/studies/_survival_calibration_laws.py
rg -n 'TARGET_TIME|observed_share|gate|configuration|WILSON_Z' \
  tests/studies/survival_calibration_continuous.py
rg -n 'LD|CTn|CT_COLUMNS|def |class ' \
  tests/studies/_longitudinal_calibration_laws.py
rg -n 'def |CoxHazard|CTn-|learner|regimens' \
  tests/studies/longitudinal_calibration.py
rg -n 'dose_atoms|density_bins|O5|PolynomialFeatures|def ' \
  tests/studies/*{ovb,sensitivity}*.py
rg -n 'def |^from' tests/discrete_law_shift.py
rg -n 'def |column|count|cap|share|hazard|censoring|rate' \
  tests/unit/test_{crowded_fits,survival_calibration_continuous,longitudinal_calibration,sensitivity_limit_coverage}_registry.py
sed -n '388,434p' tests/studies/_survival_calibration_laws.py
sed -n '140,184p;298,317p;450,480p;554,603p;795,833p' \
  tests/studies/survival_calibration_continuous.py
sed -n '78,158p;174,195p;268,327p;431,445p' \
  tests/studies/_longitudinal_calibration_laws.py
sed -n '295,318p;543,683p' tests/studies/longitudinal_calibration.py
sed -n '21,45p;93,132p' tests/studies/sensitivity_limit_laws.py
sed -n '115,175p;294,311p' tests/studies/ovb_limit_coverage.py
sed -n '148,159p' tests/discrete_law_shift.py
sed -n '195,227p' tests/unit/test_crowded_fits_registry.py

for a in survival_calibration_continuous longitudinal_calibration
do
  git show HEAD:tests/canonical/$a/gates.csv | head -24
done
git show HEAD:tests/canonical/longitudinal_calibration/gates.csv |
  grep -E 'CF1,.*global|CF5.*,.*global|LF5,.*global'
git show HEAD:tests/canonical/survival_calibration_continuous/gates.csv |
  grep ',power,'

# Probe scripts written with cat heredocs, variants with sed
python -u /dev/shm/probe.py
python -Wu -u /dev/shm/routes.py 2>/dev/shm/err
tail -10 /dev/shm/err
python -Wignore /dev/shm/cont.py
python -Wignore /dev/shm/o5.py
python -Wignore /dev/shm/ct.py
python -Wignore -u /dev/shm/limits.py
# Additional interaction and 13-atom variants piped from sed to python
# Joint gate calculation supplied directly to python by heredoc
exit
```

The first probe attempted to import the registered study module. Its evidence infrastructure required `pyarrow`, which was absent. I replaced that import with direct library calls and the law generator. I did not install the study infrastructure.

### Probe 1 — Survival feasibility, invariance and redundant columns

```python
import numpy as np
from dataclasses import replace
from sklearn.linear_model import LogisticRegression
from cleverly.survival import engine, _pit
from cleverly.survival.cox import CoxHazard
from cleverly.validation import _interpretation as I
from tests.studies import _survival_calibration_laws as L

old = engine.ContinuousSurvivalTMLE._initial

def grab(*args, **kwargs):
    global initial
    initial = old(*args, **kwargs)
    return initial

engine.ContinuousSurvivalTMLE._initial = grab

def run(p, terms, penalty, noise):
    f = L.draw("C", 2000, 937123)
    cols = list(L.COVARIATES)
    g = np.random.default_rng(52)
    for j in range(p - 3):
        f[str(j)] = g.normal(size=2000) if noise else 0.
        cols.append(str(j))
    lib = (CoxHazard(terms, penalty=penalty),)
    est = engine.ContinuousSurvivalTMLE(
        (1.295446,), cross_fit=True, n_folds=10,
        random_state=123, hazard_library=lib,
        censoring_library=lib,
        treatment_learner=LogisticRegression(C=np.inf))
    r = est.fit(f, time="time", event="event",
                treatment=L.TREATMENT, baseline=cols)
    for curve, before, through in [
        ("survival", "survival_before_time", "survival_through_time"),
        ("censoring", "retention_at_time", "retention_through_time")
    ]:
        def read(obj, end):
            return _pit.pit_reading(
                getattr(obj, before), getattr(obj, through),
                f.time.to_numpy(), f.event.to_numpy(),
                end, curve, last=1.295446)
        a = read(initial, float(initial.grid[-1]))
        b = read(r.record, r.record.grid_end)
        print(curve, a.statistic, a.p_value)
        if noise:
            row = next(x for x in I._censored_pit_rows()
                       if x.rule == curve)
            scope = replace(row.scope,
                covariates_per_row_max=.004,
                covariates_squared_per_row_max=.032,
                columns_squared_per_row_max=.128)
            cfg = I.censored_pit_configuration(r, curve)
            print(cfg.observed_share, [
                scope.mismatches(replace(cfg, fitted_columns=d))
                for d in (16, 17, np.inf)])
            c = read(r.record, r.record.grid_end)
            for key in ("statistic", "p_value"):
                print(len({float(getattr(x, key)).hex()
                           for x in (a, b, c)}) == 1)

run(8, "interaction", 0., True)
for terms, widths in [("main", (3, 16)), ("interaction", (3, 8))]:
    for p in widths:
        run(p, terms, 1., False)
```

### Probe 2 — Dose routes, fitted designs and bound

```python
import numpy as np
import pandas as pd
from sklearn.linear_model import LogisticRegression as LR
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import PolynomialFeatures as PF
from cleverly.estimators import TMLE
from cleverly.interventions import Shift
from cleverly.learners import density
from cleverly.sensitivity.omitted_variable import omitted_variable_bounds
from tests.studies import sensitivity_limit_laws as laws

fit, expand = LR.fit, density._long_expansion

def log(self, X, y, *a, **kw):
    result = fit(self, X, y, *a, **kw)
    rank = np.linalg.matrix_rank(np.c_[np.ones(len(y)), X]) - 1
    print(X.shape, rank, self.coef_.shape)
    return result

def table(*a, **kw):
    print("hazard table")
    return expand(*a, **kw)

LR.fit, density._long_expansion = log, table
g = np.random.default_rng(783)
n = 2000
f = pd.DataFrame(dict(
    W1=g.integers(2, size=n), W2=g.integers(2, size=n),
    Y=g.integers(2, size=n), A=g.integers(4, size=n)
)).astype(float)

def model():
    return make_pipeline(
        PF(2, interaction_only=True, include_bias=False),
        LR(C=1e8, max_iter=2000, solver="newton-cholesky"))

def run(f, bins, atoms, outcome, mechanism):
    est = TMLE(
        outcome_learner=outcome, treatment_learner=mechanism,
        cross_fit=False, simultaneous=False, g_bounds=(.01, .99),
        random_state=0, density_bins=bins,
        policies=[Shift(0., cap=3., name="natural course"),
                  Shift(1., cap=3., name="+1")])
    kw = {} if atoms is None else {"dose_atoms": tuple(atoms)}
    r = est.fit(f, outcome="Y", treatment="A",
                covariates=["W1", "W2"], **kw).single()
    b = omitted_variable_bounds(
        r, "ey_policy[+1]", cf_y=.3, cf_d=.2, level=.95)
    print(bins, b.ci_lower, b.ci_upper, b.limit_reading.licensed)

for bins in (4, 25):
    run(f, bins, range(4), model(), model())

# Separate variants restarted from the same initialized frame and RNG.
o5 = laws.sample(laws.shift_exact_frame(), n, g)
for bins in (4, 25):
    run(o5, bins, range(4), laws.saturated_classifier(),
        laws.saturated_classifier())

# 13-atom variant
atoms = np.linspace(0, 3, 13)
f["A"] = g.choice(atoms, n)
run(f, 13, atoms, LR(C=1e8, max_iter=2000), model())

# Continuous variant, which raised CapabilityError
f["A"] = g.uniform(0, 3, n)
run(f, 4, None, model(),
    LR(C=1e8, max_iter=2000, solver="newton-cholesky"))
```

### Probe 3 — Repeated panel fit and censoring fallback

```python
import numpy as np
from dataclasses import replace
from sklearn.linear_model import LogisticRegression, LinearRegression
from cleverly.longitudinal import LTMLE
from cleverly.survival import diagnostics
from cleverly.validation import _interpretation as I
from tests.studies import _longitudinal_calibration_laws as L

d = L.draw_ld(L.LD(), 2000, 532)
lr = LogisticRegression(C=np.inf, max_iter=2000)
r = LTMLE(
    {"never": 0, "always": 1},
    survival_model="hazard", targeting="one_step",
    outcome_learner=lr, treatment_learner=lr,
    pseudo_learner=LinearRegression(),
    n_folds=10, repeats=2, random_state=53
).fit(d.frame, **d.columns)

print(r.config.repeats, [
    r.data.history_design(t, include_current=True).shape[1] - 1
    for t in range(1, 7)])

for name, clock in diagnostics._path_clocks(r).items():
    a = I.path_calibration_configuration(r, clock, step=False)
    print(name, a.cross_fitting, a.observed_share,
          I.resolve("path_pit", name,
                    replace(a, fitted_columns=7)).licensed)
```

### Probe 4 — Continuous longitudinal model widths

```python
from tests.studies import _longitudinal_calibration_laws as L
from cleverly.survival.longitudinal import (
    ContinuousLongitudinalTMLE, ContinuousLongitudinalData, _Fit)
from cleverly.survival.cox import CoxHazard
from cleverly.validation import _interpretation as I

lib = [CoxHazard("interaction")]
est = ContinuousLongitudinalTMLE(
    [10., 20.], regimens={"always": 1, "never": 0},
    reference="never", cross_fit=True, n_folds=10,
    random_state=53, hazard_library=lib,
    censoring_library=lib, visit_library=lib)
f = L.draw_ct(L.CT(), 2000, 321).frame
d = ContinuousLongitudinalData.from_frame(
    f, causes=est.causes, **L.CT_COLUMNS)
q = _Fit(est, d)
h = q._cap_fits()[max(q.caps)]
for models in (sum(h.hazards, []), h.censoring, h.visit):
    print(len(models), {len(x.coef_) - 1 for x in models})
print([(r.instrument, r.rule) for r in I._path_calibration_rows()
       if "ContinuousLongitudinalTMLE" in r.scope.methods])
```

### Probe 5 — Gates, step-up, target times, width counting and slack

```python
import math
import numpy as np
from dataclasses import replace
from scipy.stats import binom, norm
from sklearn.linear_model import LogisticRegression
from sklearn.preprocessing import PolynomialFeatures
from sklearn.pipeline import make_pipeline
from cleverly._design_width import _countable
from tests.studies import _survival_calibration_laws as L

def wilson(k, n, z=norm.ppf(.975)):
    p = k / n
    h = z * np.sqrt(p*(1-p)/n + z*z/(4*n*n))
    return [(p + z*z/(2*n) + a*h)/(1+z*z/n)
            for a in (-1, 1)]

for n, p in [(3000, .075), (1000, .75), (1000, .075)]:
    lo, hi = wilson(np.arange(n+1), n)
    print(n, p, np.where(hi <= p)[0][-1],
          np.where(lo > p)[0][0])

s = lambda p: binom.cdf(196, 3000, p)
w = lambda p: binom.sf(776, 1000, p)
k = lambda p: binom.sf(91, 1000, p)
for a, b in [(0, .85), (2, .80)]:
    z = ([s(.05)]*(20-a) + [s(.055)]*a +
         [w(b)] + [w(.85)]*5 + [k(.15)]*2 + [k(.33)]*2)
    print(math.prod(z), 1-sum(1-j for j in z))

for p in (.80, .82, .84, .85):
    q = binom.sf(339, 400, p)
    print(p, q, 1-(1-q)**10, w(p))
print(k(.13), s(35/600), wilson(35, 600))

for name, size in [("CW", 1.3), ("CWc", 1.6)]:
    law = replace(L.LAWS[name], size=size)
    print(name, L.t80(law), L.shares(law))

for cap in (.128, .049, .0245, .0405):
    print(cap, [(d, n) for d in range(1, 115)
        for n in [round(d*d/cap)]
        if n <= 100000 and abs(d*d/n-cap) < 1e-14
        and d*d/n > cap])

for c, t in [(5,3), (2,0), (4,2), (8,1), (9,3)]:
    learner = make_pipeline(
        PolynomialFeatures(3 if c == 9 else 2,
                           interaction_only=True, include_bias=False),
        LogisticRegression())
    print(c, t, _countable(learner, c, t, indicators=True))
```

**Recommendation:** Correct the atomic mechanism route and failed-control decision first. Then retain the conservative panel cap, qualify the scaling argument and finish the power-study declaration before committing compute to the new study.