# X338: independent reading of the coefficient tests

This reading ran without the installed library.

## Verdict — The tests may stand as they are, with two minor findings.

**0 blockers · 0 majors · 2 minors**

Reviewed `92defa41` against `independent-review.md:16–28` and `plan.md:33–128,146–192`.

## 1. Independence of expected values

**Minor — the hazard replay shares production arithmetic.** The new expectation calls the same `omission_error` that computes the reported coefficient error. It independently supplies the requested bound, so it can detect incorrect routing. A defect inside the shared calculation can pass both sides.

All references in the following table are to `tests/unit/test_coefficient_bound.py`.

| Lines | Assertion | Source of expected value |
|---|---|---|
| 442–453 | Hazard omission error | Production `omission_error`, with independently assembled loadings, masses and explicit bound. See `_omission.py:379–382`. |
| 948 | Ratio changes by more than .01 | Original library fit and a hand-chosen separation threshold. |
| 949–950 | Replayed ratio and reach | Separate library fit at .30 using the existing `weighted` fixture, lines 95–123. |
| 959 | No `F28` evidence | Literal exclusion derived from the status rule. |
| 971 | Contrast withheld | Literal status from the precedence rule. |
| 972 | Both degrees of freedom absent | Literal `None` from `plan.md:176`. |
| 1034 | Two slots, two contrasts, eight names | Hand calculation from the design. |
| 1107 | First-order curve | Independent projection and residual calculation using fitted ingredients, lines 1035–1084. |
| 1108 | Omitted curve | Independently restored curve minus bounded curve, line 1085. |
| 1109–1113 | Ratio and reach | Independent cluster variance, clipping masses and suffix sums. Uses the existing study `_size`, `msm_cumulative_bound.py:218–230`. |
| 1114–1115 | Withheld status and no `F28` | Literal expectations from the rule. |
| 1118 | Eight distinct rounded ratios | Hand-chosen count applied to independently calculated ratios. |

The newly added `_several_blocks` generates input data. It supplies no expected diagnostic values. The blip calculation uses library-fitted quantities and `at_risk`, but does not call the production coefficient omission calculation.

**Two hand checks**

- **Hazard mass.** For \(W=0,A=0\), the treatment probability is .25 and first retention probability is .50 (`discrete_law_point_survival.py:45–53`). The raw product is .125. At .40 the missing fraction is \(1-.125/.40=.6875\). At the original automatic bound, at most .01 (`bounds.py:585–588`), it is zero. For this baseline stratum the first-step contribution is therefore \(.5\times.6875\times|L|=.34375|L|\), before outcome scaling. The changed bound genuinely matters.
- **Blip indexing.** Two horizons × two nonreference levels × two features gives eight coefficients. For zero-based index 6, division by two gives block 3, feature 0. Dividing block 3 by two gives slot 1, contrast 1. The requested outer horizon is 4, hence inner horizon \(4-2=2\). This requires the second active level and reference at inner horizon 2, exactly as selected at lines 1049–1054.

## 2. The six planted faults

| Fault | Assessment | Code trace |
|---|---|---|
| Every horizon reads the first horizon | **No finding** | `blip.py:702–713` selects by slot. The test independently selects by horizon at lines 1052–1054 and compares the resulting omission and diagnostics at 1108–1113. |
| Every level reads the first level | **No finding** | `blip.py:704,712–713` selects the active arm. The test selects by treatment label, so the second contrast exposes the substitution. |
| Withheld blip takes shown support | **No finding** | `blip.py:1991–1993,2014` uses the coefficient's own status. A shown few-cluster status introduces `F28`, rejected at line 1115. |
| Withheld working-model coefficient takes shown support | **No finding** | `estimator.py:7771–7787` selects support after truncation. Line 959 rejects the shown-status evidence for the 39-cluster fit. |
| Replay reads the original bound | **No finding** | `estimator.py:15998–16003` passes trial bounds into the diagnostic. `_omission.py:188–192` recomputes hazard probabilities using that argument. Line 453 checks .40 explicitly. Lines 948–950 also compare ordinary replay with a fresh .30 fit. |
| Contrast keeps a t reference | **No finding for the named guard removal** | `results.py:1046–1054` clears both fields. Removing the guard propagates the planted deciding df of 37 through `results.py:1290–1295`, failing line 972. |

The support checks rely on `_support.py:4721–4729` and `_inference_status.py:1794–1797`, which associate `F28` with shown few-cluster inference.

**Which wrong version could still pass?** A narrower contrast defect that returns a stale `reference_df` alone from `_decided` while clearing `deciding_df`. `influence.py:5607` independently clears the reference on withheld estimates before the test observes it. The public result would still satisfy the rule. Similarly, the support assertions establish absence of `F28`, not complete correctness of every support field.

The ordinary replay comparison alone would also miss an obsolete bound passed solely into the hazard diagnostic. The additional hazard assertion covers that distinction.

## 3. Fragility

**Minor — `test_coefficient_bound.py:1116–1118`.** Eight distinct ratios after rounding to six decimal places are incidental to this sample. The rule does not require uniqueness. Moreover, `seen_readings` contains the test's own calculations, so a production indexing error cannot directly change that count. The preceding curve and diagnostic comparisons provide the substantive protection. Remove the uniqueness assertion or establish separation specifically between the competing cell calculations.

**No finding** on the structural count at line 1034. It follows from the declared design.

**No finding** on uncontrolled randomness. The fixtures use seeds 83 and 3, fixed fit seeds, one fold, and explicit learners (`test_coefficient_bound.py:95–109,977–984,1005–1016`). The hazard fixture uses an exact finite law (`test_hazard_msm.py:120–142`).

**No demonstrated tolerance finding.** The \(10^{-9}\) comparisons principally check arithmetic using common fitted ingredients. The curve comparisons include absolute tolerances. Cross-version stability remains unverified.

## 4. Tier assignment

**No finding.** `tests/tiers.py:508` correctly adds `coefficient_bound` to `EVERY_WITH_STUDY_IMPORTS`.

`docs/development/testing-strategy.md:190–198` explicitly assigns library behavior tests borrowing study helpers to that list. The module imports study calculations at lines 818 and 1001 and fits estimators. I independently evaluated `tier_of` and obtained `every`.

## Verification limits

Both requested commit hashes were verified. The review followed the source and formulas. Missing `pytest` and `narwhals` prevented execution of the test suite and mutation experiments. `statsmodels` was also unavailable. No dependencies were installed. The six fault assessments are consequently static conclusions. I did not verify numerical margins across dependency versions.

## Commands and tools

Used one persistent Bash session through the shell execution and session-input tools. Read the Cloud runtime guidance before setup. No application, repository connector, external web page, installation or push was used.

The complete shell command record follows, with the requested working directory represented by `$REVIEW` to omit local paths.

<details>
<summary>Command record</summary>

```bash
bash --noprofile --norc

mkdir -p "$REVIEW" && cd "$REVIEW" && git clone -q --filter=blob:none --no-checkout https://github.com/esbraun/cleverly-tmle tmle && git -C tmle sparse-checkout set --no-cone '/*' '!/tests/canonical/' && git -C tmle checkout -q 92defa41c485490a0d04240d2ab94554a81d209d && git clone -q --filter=blob:none --no-checkout https://github.com/esbraun/cleverly-beta-plans plans && git -C plans sparse-checkout set --no-cone '/rows/X338/plan.md' '/rows/X338/*.md' && git -C plans checkout -q baa68f18b69a272f0026564f398b68e7baf843b6

pwd; ls
p=plans/rows/X338
nl -ba "$p/independent-review.md"
grep -n '^## ' "$p/plan.md"
cd tmle
git --no-pager show --format= 92defa41
nl -ba ../$p/plan.md | sed -n '33,128p;146,192p'
t=tests/unit/test_coefficient_bound.py
grep -nE 'def weighted|^def |^ *assert ' "$t" | tail -52
grep -nA24 'def _size' tests/studies/msm_cumulative_bound.py
ls
python -B -c 'import numpy,pandas,scipy,pytest,sklearn,statsmodels'
l=src/cleverly/longitudinal
grep -nA35 '^def weighted' "$t"
grep -nE 'omission_error\(|def .*omission|def .*size' $l/_omission.py
grep -nE 'def (_fit|_msm)|seed|random|bound' tests/unit/test_hazard_msm.py
head -55 "$t"
python -B -c 'import sklearn,statsmodels'
which pytest
PYTHONPATH=src python -B -c 'import cleverly'
nl -ba $l/_omission.py | sed -n '352,393p'
nl -ba "$t" | sed -n '440,455p;1048,1059p;1104,1118p'
sed -n '42,155p' tests/unit/test_hazard_msm.py
grep -nE 'pytest|^from|^import' tests/studies/msm_cumulative_bound.py | head -30
python -V
sed -n '58,94p' "$t"
grep -nE 'def _blip_omissions|def _estimates|support=|own_status|node.contrasts|node.slots' $l/blip.py
grep -nE 'def _msm_estimates|def _refit_bound|_msm_estimates\(|own_status|support=' $l/estimator.py | tail -45
r=src/cleverly/inference/results.py
grep -nE 'def _decided|_decided\(|reference_df|truncated_cumulative_plugin' "$r" | head -45
grep -rn '"F28"' src/cleverly | head -20
nl -ba $l/blip.py | sed -n '631,650p;693,747p;1980,2034p'
nl -ba $l/estimator.py | sed -n '7732,7797p;15993,16020p'
nl -ba "$r" | sed -n '1043,1061p;1222,1257p'
nl -ba src/cleverly/_support.py | sed -n '4651,4681p'
nl -ba $l/_omission.py | sed -n '89,151p'
nl -ba $l/_omission.py | sed -n '177,247p'
grep -nE 'def _support_of|def support_for|F28|def _reference_df' $l/{estimator,blip}.py
grep -nE 'def minimum_reference_df|reference_df=|deciding_df=' src/cleverly/inference/influence.py | tail -28
grep -nE 'study|every interpreter|tier' docs/development/testing-strategy.md | head -40
grep -nE 'EVERY_WITH_STUDY_IMPORTS|coefficient_bound|^def ' tests/tiers.py | tail -25
grep -nE 'from tests.studies|weighted\(' "$t"
nl -ba $l/estimator.py | sed -n '6046,6057p;6903,6933p'
nl -ba src/cleverly/inference/influence.py | sed -n '1632,1651p;5600,5624p'
nl -ba "$t" | sed -n '465,490p'
grep -nE 'F28|def support_for|few_cluster_plugin' src/cleverly/_support.py | tail -25
grep -nEi 'every|interpreter|once' docs/development/testing-strategy.md | tail -24
head -26 tests/tiers.py
sed -n '630,652p' tests/tiers.py
grep -nE 'support_for|_support_of' $l/blip.py
nl -ba src/cleverly/_support.py | sed -n '4704,4756p'
nl -ba "$r" | sed -n '1273,1306p'
nl -ba docs/development/testing-strategy.md | sed -n '171,207p'
grep -nE 'def .*cluster|support_of\(' src/cleverly/inference/influence.py | head -25
grep -nE 'def |REGIMENS|PointLaw' tests/unit/test_hazard_msm.py | head -16
grep -n 'class PointLaw' tests/unit/*.py
python -B -c 'from pathlib import Path; from tests.tiers import tier_of; print(tier_of(Path("tests/unit/test_coefficient_bound.py")))'
nl -ba docs/development/testing-strategy.md | sed -n '140,173p'
nl -ba tests/discrete_law_point_survival.py | head -118
nl -ba src/cleverly/inference/influence.py | sed -n '1355,1395p'
grep -n 'few_cluster_plugin' src/cleverly/_inference_status.py | head
grep -n 'g_bounds:.*=' $l/estimator.py | head
grep -nE 'class GLM|random_state' src/cleverly/learners/glm.py | head
grep -nE 'auto_bound|auto_g_bound|resolve.*bound|default.*bound' $l/estimator.py | head -18
grep -nE '_retained\(|for w in|0.5 \* G' tests/discrete_law_point_survival.py
nl -ba src/cleverly/_inference_status.py | sed -n '1744,1758p;1792,1797p'
nl -ba "$t" | sed -n '137,161p'
grep -n 'bounds' $l/estimator.py | grep '^159'
grep -rnA30 '^def resolve_cumulative_g_bounds' src/cleverly | head -33
nl -ba "$t" | sed -n '975,1001p;1035,1047p;1060,1104p'
grep -nE 'def |solver|random_state' src/cleverly/learners/glm.py | head -24
git rev-parse HEAD
git -C ../plans rev-parse HEAD
history
```

</details>