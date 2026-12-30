# X310 review of the last commit

This review ran without the installed library: its conclusions rest on reading the source.

**May merge — the blocker and both outstanding major defects are resolved.**

**0 blockers · 0 majors · 1 minor**

Reviewed `12e57e76...563bd64b` against `rows/X310/independent-review-3.md`. Source references are relative to `src/cleverly/`.

## 1. Retarget support — no finding

`estimators/tmle.py:10014–10030` checks the realized fold count, applies the single-split refusal, then constructs the copy from the selected nuisance's folds.

| Original split source | 2–4 folds | 5 or more folds |
|---|---|---|
| Supplied `SplitPlan` | Refused | Experimental, supplied plan retained |
| `SplitPlan.from_folds` | Refused | Experimental, selected assignment retained |
| Declared assignment with valid provenance | Refused | Experimental, selected assignment retained |
| Frozen folds without a supplied plan | Refused | Ordinary single-split classification |
| Generated folds | Refused | Ordinary single-split classification |

These conclusions apply live and after current-version serialization. The existing fold-targeted and design-specific exceptions remain applicable (`estimators/tmle.py:8897–8916`).

- A declaration without valid generator records cannot produce the fit (`learners/crossfit.py:873–911,996–1007`).
- The copy has one repeat and one frozen assignment. `SplitPlan.from_folds` copies that draw's labels and generator record (`learners/crossfit.py:832–845`).
- `_support.py:2779–2794,2931–2933` drops `repeated` and retains `supplied_plan` exactly when the estimator has a plan. Passing the original conditions does not bypass classification (`estimators/tmle.py:10119–10133`).
- Different draws select their own assignments. The copy cannot retain another draw's plan or introduce a plan on an estimator that supplied none.

## 2. In-sample learner check — no finding

`validation/_learner_assessment.py:1234–1275` shallow-copies the estimator, removes the incompatible split configuration, disables fold evaluation, resets fold targeting and reduces repeats to one.

The learner configuration survives. The first repeat's seed is passed separately when available. The parent remains unchanged.

## 3. Longitudinal replay — no finding

| Consumer | Result | Evidence |
|---|---|---|
| Confounding surface | Reuses seedless and mixed frozen assignments | `sensitivity/_simulated_confounding_longitudinal.py:708–737,825–830` |
| Common-cause preview | Passes recorded assignments and seeds | `validation/_planned_refits.py:679–708` |
| Drift preview | Passes assignments even when seeds include `None` | `validation/_learner_cost.py:122–131,158–177` |
| Drift execution | Reuses every recorded assignment | `validation/_learner_assessment.py:702–708,1520–1559` |
| Common-cause execution | Passes the recorded assignments to noise refits | `validation/refute.py:7458–7482` |

An all-in-sample frozen fit reports `none`. A mixed `[1,5,5]` fit reports `original` under its own seed. The frozen assignments take precedence over seed generation.

Generated cross-fitted draws still replay from their seeds (`longitudinal/estimator.py:12997–13005,13025–13058`). The optional seed-spread comparison intentionally draws new splits.

I found no separate confounding-surface preview. The added preview test exercises `random_common_cause`.

## 4. Current-version persistence — no finding

Yes. Current saves and loads preserve the estimator, supplied plan, recorded folds, seeds and given-fold flag needed by these repairs.

`estimators/serialize.py:131,233–249`, `longitudinal/estimator.py:12008–12010`, `learners/crossfit.py:1604–1612`.

## 5. Regression tests and documentation

### Regression tests — no finding by source trace

| Test | Effect of removing its repair |
|---|---|
| `tests/unit/test_few_folds.py:288–301` | Dropping the plan restores the supported label and fails the experimental-label assertion. |
| `tests/unit/test_few_folds.py:304–311` | Retaining the plan causes the in-sample configuration refusal in all three cases. |
| `tests/unit/test_simulated_confounding_longitudinal.py:726–744` | Removing the earlier common-cause preview repair loses the captured assignments or triggers duplicate-seed refusal. |
| `tests/unit/test_simulated_confounding_longitudinal.py:747–765` | Restoring the old surface logic redraws folds, breaking the near-zero estimate or fold-status assertion. Restoring the old cost logic loses `frozen_folds`, breaking the direct options assertion. |

The retarget test checks only draw zero. A mutation that always selects draw zero could survive it. The implementation itself selects the correct draw.

### Minor — explicit-seed documentation is too broad

`docs/technical-reference/validation-methods.md:2845–2848` says an explicit different seed redraws the splits.

For a frozen all-in-sample fit, `_frozen_seeds` returns the seedless list before comparing root seeds (`sensitivity/_simulated_confounding_longitudinal.py:729–737`). The assignment remains frozen and the surface reports `none`. Qualify the redraw statement accordingly.

The zero-strength cell also copies the original estimate directly (`sensitivity/_simulated_confounding_longitudinal.py:791–805`). Its equality alone cannot establish successful replay.

The other changed documentation agrees with the implementation, including the exceptions listed immediately after the new retarget explanation.

- `docs/technical-reference/cv-tmle.md:1078–1097`
- `docs/technical-reference/longitudinal-tmle.md:3441–3444`
- `docs/technical-reference/msm-projections.md:405`
- `docs/technical-reference/validation-methods.md:379–381`
- `sensitivity/positivity.py:1748–1777`
- `estimators/tmle.py:10199`

## 6. Other changed lines — no finding

No additional correctness defect identified. `git diff --check` passed.

## Verification limits

Python was available. `pytest` and `narwhals` were missing. The focused test invocation failed before collection. I could not execute mutation tests, numerical comparisons or serialization round trips. The conclusions above are source-review findings.

## Commands and tools

One persistent Bash session. Tools used were `exec_command` and `write_stdin`, with shell-output polling and command-log retrieval. No installation or repository modification.

The complete shell command record follows. `$REVIEW` denotes the requested working directory.

<details>
<summary>Command record</summary>

```bash
bash --noprofile --norc -i
unset HISTFILE
export GIT_PAGER=cat PYTHONDONTWRITEBYTECODE=1

mkdir -p "$REVIEW" && cd "$REVIEW" &&
git clone -q --filter=blob:none --no-checkout https://github.com/esbraun/cleverly-tmle tmle &&
git -C tmle sparse-checkout set --no-cone '/*' '!/tests/canonical/' &&
git -C tmle checkout -q 563bd64b8f54288fe438c21d4afdae6451d51ee0 &&
git clone -q --depth 1 -b claude/x310-independent-3 --filter=blob:none --no-checkout https://github.com/esbraun/cleverly-beta-plans plans &&
git -C plans sparse-checkout set --no-cone '/rows/X310/' &&
git -C plans checkout -q

pwd
ls
cd tmle && git diff --stat 12e57e76483450c4261c1260acef03268e754045...563bd64b
d=12e57e76483450c4261c1260acef03268e754045...563bd64b
git diff "$d"
grep -inA6 Compatibility CLAUDE.md
python -c 'import numpy,pandas,scipy,sklearn,pytest'
cat ../plans/rows/X310/independent-review-3.md
cd src/cleverly
grep -nE 'split_plan|_realized_splits|conditions =|frozen_folds' estimators/tmle.py
grep -rnE 'def given_splits|class SplitPlan|def _repeat_options' --include='*.py'
sed -n '36,50p' ../../../plans/rows/X310/independent-review-3.md
t=estimators/tmle.py
c=learners/crossfit.py
sed -n '8734,8750p;8825,8875p;10012,10095p;11010,11030p' $t
grep -nE 'supplied_plan|split_plan|realized_splits' _support.py
grep -nE 'def |assignment' $c | awk -F: '$1>=572&&$1<=900'
which python pytest
PYTHONPATH=.. python -c 'import cleverly; from cleverly.estimators import TMLE'
sed -n '683,690p;1604,1614p' $c
sed -n '2776,2796p;2928,2944p' _support.py
sed -n '8880,8918p' $t
grep -rnE 'SplitPlan\(|split_plan=' --include='*.py' | grep -v '>>>' | head -45
sed -n '52,62p' ../../../plans/rows/X310/independent-review-3.md
sed -n '1234,1288p' validation/_learner_assessment.py
head -75 ../../tests/unit/test_few_folds.py
grep -nE 'pickle|estimator|dumps|loads' estimators/serialize.py | tail -36
grep -nE 'split_plan|assignment' methods.py | head -26
sed -n '4606,4628p' $t
grep -nE 'def _retarget_classification|classify_|support_key' $t | tail -18
l=longitudinal/estimator.py
s=sensitivity/_simulated_confounding_longitudinal.py
grep -nE 'frozen|given_splits|root_seed|refit_folds' $s
grep -nE '_ran_given_folds|frozen_seeds|frozen_folds' $l | tail -48
sed -n '1060,1098p' ../../docs/technical-reference/cv-tmle.md
sed -n '873,911p' $c
sed -n '10116,10142p' $t
sed -n '718,740p' $s
grep -rnE 'given_splits\(|_frozen_seeds\(|_refit_folds\(' validation sensitivity --include='*.py' | grep -E 'given_splits|confound|planned'
sed -n '12970,13021p' $l
grep -nE 'split_plan|provenance' $c | tail -24
grep -rnE 'longitudinal_surface|_frozen_seeds|_planned_refit\(' sensitivity --include='*.py' | grep -E 'confound|plan'
sed -n '690,723p' validation/_learner_assessment.py
sed -n '675,703p' validation/_planned_refits.py
sed -n '7450,7490p' validation/refute.py
sed -n '154,185p' validation/_learner_cost.py
sed -n '680,730p' ../../tests/unit/test_simulated_confounding_longitudinal.py
grep -nE 'def .*preview|plan_only|_planned_refit' $s
git rev-parse HEAD
grep -rnE 'simulated_confounding|longitudinal_request' --include='*.py' | grep -E 'plan|preview|cost|assessment|prepare' | head -45
grep -nE 'drift|frozen_folds|_repeat_options' validation/_learner_assessment.py | head -45
grep -nE 'preview|plan_only|refit_folds' sensitivity/simulated_confounding.py
sed -n '805,838p' $s
sed -n '11997,12015p' $l
sed -n '832,846p' $c
grep -n 'def _ltmle' -A19 ../../tests/unit/test_simulated_confounding_longitudinal.py
grep -rn 'simulated_confounding' --include='*.py' | grep -E 'preview|cost|plan|budget|workload'
sed -n '1504,1565p' validation/_learner_assessment.py
sed -n '697,737p' validation/_planned_refits.py
sed -n '7490,7530p' validation/refute.py
sed -n '385,401p;2091,2104p' sensitivity/simulated_confounding.py
grep -nE 'def _folds|_fold_strata' $l
grep -nE 'def .*plan|_preview|planned' sensitivity/_simulated_confounding_request.py
python -m pytest ../../tests/unit/{test_few_folds,test_simulated_confounding_longitudinal}.py -k 'supplied_split or supplied_plan or replays_of'
sed -n '13025,13062p' $l
grep -nE 'LongitudinalRepeat\(|seed=seed|folds.is_single' $l | tail -32
sed -n '779,808p' $s
git diff "$d" -- "$s"
grep -nE 'preview|plan_only|planned' ../../tests/unit/test_simulated_confounding_longitudinal.py
grep -nE 'retarget|combine' sensitivity/positivity.py | tail -20
grep -nE 'refuse_.*projection|declaration|validate_.*msm' $t | tail -22
sed -n '10173,10200p' $t
sed -n '12080,12098p;12111,12143p;9283,9304p' $l
sed -n '394,407p' ../../docs/technical-reference/msm-projections.md
grep -nE 'split_plan|_frozen' ../../tests/unit/test_few_folds.py | head -24
grep -nE 'def _preview|_planned_refit\(' validation/_planned_refits.py
grep -nE 'def _priced|_planned_refit|_repeat_options' validation/_learner_cost.py
sed -n '2818,2851p' ../../docs/technical-reference/validation-methods.md
sed -n '317,345p' validation/_learner_cost.py
sed -n '990,1009p' $c
grep -nE 'def _is_in_sample|_point_gap_estimator\(' validation/_learner_assessment.py
sed -n '229,250p' estimators/serialize.py
grep -n 'def _.*seed\|def resolve_assessment_seed' _assessment_cache.py
git diff --check "$d"
exit
```

</details>
