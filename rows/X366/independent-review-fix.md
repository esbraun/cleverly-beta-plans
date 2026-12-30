# X366 independent review of the follow-up commit

This review ran without the installed library. What it names as `scratch` was not kept: scripts that it does not print in full are not available.

# Verdict — Approve with one minor finding

**Blocker 0 · Major 0 · Minor 1**

## 1. Reachability — Minor

`ctmle.py:3272–3278` removes a branch that is unreachable under valid constructor settings, but reachable after ordinary attribute assignment.

`ctmle.py:2774,2860,3053–3058` rejects declared selection splits with `repeats > 1` during construction. `CTMLE` and `TMLE` are ordinary mutable classes (`ctmle.py:2198`, `tmle.py:1760`). Neither prevents subsequent assignment.

| Route | Result |
|---|---|
| Constructor | Rejects the combination. |
| `dataclasses.replace` | Inapplicable to the estimator itself. The frozen method configuration is separate (`methods.py:2281–2282`). |
| Copies and changed settings | Copies preserve state. Assignment after copying bypasses validation. Reconstruction through the constructor rejects it. |
| Bootstrap | A declared split already rejects bootstrap (`ctmle.py:3060–3065`). The replicate calls `_repeat_draws` directly (`tmle.py:12606`). |
| Jackknife | Copies the estimator and supplies one frozen draw (`tmle.py:6352–6368`). Selector strategies also refuse clustered data (`ctmle.py:2094–2096`). |
| Ordinary refits | Preserve existing repeat settings (`tmle.py:4592–4610`). |
| `retarget` | Checks existing nuisance folds directly (`tmle.py:10099`). |
| Saved and loaded fits | Pickling preserves estimator state without constructor validation (`serialize.py:131,233`). |
| Study preview | Constructs a fresh engine (`study.py:9295–9299,9689`). |

**Counterexample.** Using `d` and `labels` from `test_weightless_fold.py:373–379`, construct the estimator with the helper's usual settings, `selection_split=labels`, `selection_folds=5`, and `repeats=1`. Assign `estimator.repeats = 2` before fitting.

`tmle.py:10886,8753–8755` reads the changed repeat count. `ctmle.py:3424–3425` returns the same declared partition each time.

- Previously, the error reported `selection fold 0` once.
- Now, it reports `selection fold 0 of repeat 0` and `selection fold 0 of repeat 1`.

The refusal remains a `DataError`. The change duplicates work and changes diagnostics for an invalid configuration. I found no numerical regression on valid configurations.

Recommendation: retain the original branch if diagnostic compatibility matters, or enforce the invariant again before drawing folds.

## 2. Added checks

### Retargeted arm shares — No finding

`test_weightless_fold.py:138–146`

The test removes all weight from arm 1 in validation fold 1 while retaining positive weight elsewhere in that fold. It covers ATT and ATC under both fold targeting and pooled CV evaluation.

- **Smallest regression caught:** removing the replay check at `tmle.py:10099`, or skipping either evaluation mode.
- **Alternative refusal:** no other matching refusal found. The whole-fold refusal has different wording (`tmle.py:8870–8879`).
- **Regex:** sufficiently specific for this binary fixture. It could be tightened to `\[1(?:\.0)?\]` because it currently accepts any arm list beginning with `1`.

The all-ones replay also checks that unchanged weights reproduce the original estimate.

### Rounded share — No finding

`test_weightless_fold.py:172–176`

The tiny positive weight makes the other arm's share round to one. The validation must identify the tiny arm (`tmle.py:8854–8866`).

- **Smallest regression caught:** allowing `share <= 1.0` in the upper-bound check, or removing the rounded-share attribution at line 8861.
- **Alternative refusal:** the former `match="too small"` could accept unrelated errors. The new expression identifies the weighted arm-share diagnostic. `NEVER` also prevents a learner failure from passing (`test_projection_fold_rank.py:109–121`).
- **Regex:** narrow enough for this fixture. Including `validation fold 1` would additionally verify location.

### Outcome-adaptive strategy — No finding

`test_weightless_fold.py:383–387`

The reconstructed partition genuinely contains a zero-weight fold. `LABELS` uses five folds and seed zero (`test_weightless_fold.py:20`), matching the default selection count (`ctmle.py:2725`) and unstratified partition generation (`crossfit.py:1285–1288`).

- **Smallest regression caught:** removing the selector guard at `ctmle.py:3270`, making OAT reject the hypothetical weightless selection fold.
- **Alternative refusal:** none can satisfy this positive test. The fit must succeed and produce a finite estimate.
- **Route:** OAT skips selector preflight and dispatches to `_outcome_adaptive_nuisances` (`ctmle.py:3135–3156`). It does not actually score selection folds. The test reconstructs the hypothetical partition afterward, consistent with the comment.

## 3. Other issues — No finding

`git diff --check` passed. No additional issue identified in the changed lines.

## Limitations

Static review only, as requested. I did not execute Python, run tests, exercise serialization, or reproduce the counterexample at runtime.

## Commands and tools

One interactive Bash session through `exec_command` and `write_stdin`. Shell utilities used were `mkdir`, `cd`, `git`, `grep`, `nl`, `sed`, `head`, `tail`, and `exit`. The working directory is represented by `$REVIEW` below. Repository-relative filenames are retained for reproducibility.

<details>
<summary>Complete command log</summary>

```bash
bash --noprofile --norc -i
mkdir -p "$REVIEW" && cd "$REVIEW" && git clone -q --filter=blob:none --no-checkout https://github.com/esbraun/cleverly-tmle tmle && git -C tmle sparse-checkout set --no-cone '/*' '!/tests/canonical/' && git -C tmle checkout -q cf5ca9e6faf2ce21f6b183de079a31e9e5f28c49
cd tmle && git --no-pager diff 0a4e337e...cf5ca9e6
C=src/cleverly; T=$C/estimators/ctmle.py; F=tests/unit/test_weightless_fold.py
grep -nE 'dataclass|selection_split|repeat|strategy|def ' $T
grep -rnE '_repeat_draws\(|def (retarget|preview|.*clone.*|load_fit|.*refit.*)\(' $C
M=$C/estimators/tmle.py
grep -nE 'class (C?TMLE\b)|__setattr__|_validate_ctmle_settings|_with_settings|self.repeats =|def fit\(|def _validate_settings|copy\(self|_configured_for_refit\(' $T $M
nl -ba $M | sed -n '8735,8788p;6508,6540p'
nl -ba $T | sed -n '3270,3289p;4610,4634p'
nl -ba $F | sed -n '1,177p;345,$p'
grep -nE '_validate_settings\(|repeats=|\.repeats =|def crossfit_plan|_draw_preflight\(|bootstrap.*copy|jackknife.*refit|arm_share|fold_support' $M
grep -rnE '_validate_ctmle_settings\(|gives arm\(s\)|class CollaborativeTMLEMethod|def load_result|def load\(' $C | head -50
nl -ba $T | sed -n '2720,2729p;3050,3065p;3135,3159p;3423,3433p'
nl -ba $M | sed -n '1756,1761p;4590,4615p;8790,8812p'
nl -ba $M | sed -n '8813,8884p;12602,12618p'
grep -nE 'estimator|pickle|CTMLE' $C/estimators/serialize.py | head -40
grep -nE 'CTMLE\(|selection_split|class CollaborativeTMLEMethod|_planned_fits\(' $C/methods.py | head -40
grep -rnE '\.repeats = |\.selection_split = |def with_settings|def .*clone_with' $C | head -50
grep -nE '_refuse_folds_without_a_value|_preflight_fit_configuration|bootstrap.*refit|self.refit\(|_refit_estimator\(' $M
grep -nE 'CTMLE|engine_class|_engine\(|estimator_class|_estimator\(' $C/methods.py | head -45
grep -rnE 'def weightless_folds|def seeds\(|def random_partition\(|def make_folds\(' $C/learners
nl -ba $M | sed -n '6350,6369p;10875,10891p;10090,10103p'
grep -nE 'def frame|^N |NEVER|random|A"' tests/unit/test_projection_fold_rank.py | head -16
grep -nE '_planned_fits\(|\.engine\(|\.estimator\(' $C/{study,_planned_fits}.py | head -24
grep -nE 'CTMLE|_point_estimator' $C/study.py | tail -25
nl -ba $C/learners/crossfit.py | sed -n '1294,1312p;1342,1358p;1660,1677p'
nl -ba $C/study.py | sed -n '9295,9300p'
grep -rn 'def weightless_folds' $C
nl -ba $T | sed -n '2772,2779p;3264,3271p;4578,4588p'
nl -ba $C/methods.py | sed -n '2280,2283p;2496,2511p'
grep -nE 'def _fold_strata|stratify.*: .* =|targeting_scheme: .* =|cv_evaluation: .* =' $M
nl -ba $C/learners/crossfit.py | sed -n '1282,1294p'
nl -ba tests/unit/test_projection_fold_rank.py | sed -n '65,75p;106,121p'
nl -ba $M | sed -n '13273,13295p'
grep -nA27 '^def arm_share' $C/data/causal_data.py
nl -ba $M | sed -n '13249,13266p;10824,10836p'
nl -ba $C/data/causal_data.py | sed -n '230,241p'
grep -nE 'clone|set_params|__getstate__|__setstate__|__copy__|__deepcopy__|setattr\(' $M $T | head -25
git --no-pager diff --check 0a4e337e...cf5ca9e6
exit
```

</details>
