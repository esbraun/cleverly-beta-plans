amend then implement

X325 rev 1 at plans main `a71b00cd72623c74345b12600e2adf566f19d364`
(plan unchanged from `494d6b2954d08eaa31203f4e6445bc3c7bd23346`),
library `b8da26d12e79ef2aeb272c4f4359bf7341aab83f`. No accepted exceptions.

Counts by severity — blocker 1, major 0, minor 0, nit 0.

| Claim | Verdict |
| --- | --- |
| Code and sources | Checked cited code, tests and doc passages. The headline rule distinguishes pooled diagnostics from fold reports. The builder and restamp justify mass recovery. Retaining widening fails below. |
| Theory | No finding on the conditional curve, ratio expansion or delta calculation under the stated weighted law. Differentiating the outcome mean gives the residual term, and the conditional denominator gives the centred contrast. The declared mechanism fixes its arm probabilities. No reduced regression on a fitted index is introduced. Preserve plug-in and point-only restrictions. |
| Fold variance | No finding. Full-sample scaling cancels fold size factors on both summands. Use the combined curve's read set. Ordinary repeats need separate partitions and displacement. Learned repeats use one averaged curve including known comparators (interventions/learned.py:1649-1699). Compare standalone regimes under matching single splits. |
| Conditional mass | No finding. Form, law check, conditioning codes, weights and positive-total mask agree with estimators/base.py:2740ff and estimators/tmle.py:11534-11578. Partial all-target filtering is testable on multiple arms with fixed reference probability and varying other columns. Binary equal totals force the conditional spreads to agree. |
| Tests | Nonzero signed-scale, mass, leverage, repeat and route controls are appropriate. Add the widening control below. |
| Studies | No finding. Checked cited builders and searched tests/studies Python sources for omitted_variable, robustness_value, known_score and ovb_limit. Ordinary bound studies use in-sample or stacked fits. The learned inventory (_learned_rule_ovb_limits_law.py:464-470,561-583) measures learned values and contrasts in S6, no standalone known value. The known-score law has no clustered fold report. few_cluster_point_estimands.py:246-253,617-635 and few_cluster_floor_tmle.py:540-589 retain the arm form. No measured change or new gate needing power calculations. Recheck the implementation base as planned. |
| Scope, plots, assessment, docs, questions | No new support axis or reader. The limit and root must propagate through displays. No X325 hit in docs or tests Markdown and Python. The stale exception list is appropriate subject to the stopping contract below. No further open question. |
| Nuisances | No finding on all four science.md points. LogisticRegression supplies outcome and treatment in reproduce.py only. Saturated oracle regressions are test fixtures. No learner shipped, selected by class, certified or recommended. |

## 1. Blocker — repeated fits with a declared stopping rule can still miss both endpoints

Plan §§1, 3.5 and 4 require matched limits and retain widening.
In sensitivity/omitted_variable.py:3844-3848,3891-3911 the bound widens by
the largest absolute draw mean. In inference/influence.py:2744-2760,3153,4723-4734,4757-4758
the estimate takes the absolute score of the central draw or averaged central pair.
These can differ even with successful targeting. A variance-only fix cannot reconcile them.

Tiny in-memory check from the plans root replacing only the standard error with the
proposed independent-row formula (library worktree in $l, activate its environment). No studies run.

```powershell
$env:PYTHONPATH="$l/src;$env:TEMP/x325deps";$env:OPENBLAS_NUM_THREADS="1"; @'
s=open('rows/X325/reproduce.py').read().split('for clustered in')[0]
exec(s.replace('cross_fit=True','cross_fit=True,repeats=3,step_bound=0.01,stopping="sample_size"'))
import cleverly.sensitivity.omitted_variable as ov
r=fit('ate',clustered=False)
e=r['ate']
d=ov._bound_draws(r,'ate','auto')
ov._bound_std_error=lambda a,b,*args: np.linalg.norm(a+b)/len(a)
z=omitted_variable_bounds(r,'ate',cf_y=0,cf_d=0,level=.975)
print(e.residual_margin, max(abs(x.curve.mean()) for x in d))
print(e.ci,z.ci_lower,z.ci_upper)
'@ | & python -B -
```

Observed numeric output, excluding the binary outcome warning

```text
0.0019304529856770693 0.0028551958555525225
(0.0058273738164787425, 0.2654775329292979) 0.004902630946603315 0.2664022757991733
```

Resolve the widening contract before implementation. Preserve protection against
draw reordering as strength changes. Simply substituting the original central
draw's score at every strength lacks that justification. If compatible widening
cannot be justified, use the scope's explicit refusal option for affected repeated
fold limits, explaining the conflicting rules and preserving point bounds. Specify
the corresponding limit robustness, report and documentation behavior, including
the _limit docstring. Test the witness above and a positive strength with changing
draw order. Keep single draws and ordinary repeats without widening working.
Avoid a discontinuous zero-only patch.

## Remediation for rev 2

| Finding | Decision | Sections changed | Reason |
| --- | --- | --- | --- |
| 1 (blocker) | Adopted | §§1–2, 3.5–3.7, 4–7, 9 | The maximum draw margin exceeds the central score in the witness and its maximizing draw becomes central at positive strength. Withhold ordinary repeated fold limits under declared stopping throughout, preserve points, and pin the reference, solver and report behavior. |
