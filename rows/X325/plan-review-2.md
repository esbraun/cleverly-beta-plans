implement

X325 rev 2 at plans `8311bdb8197213f42d18069e3b9cf7f9165af74a`,
library `b8da26d12e79ef2aeb272c4f4359bf7341aab83f`.
Reviewed the remediation of finding 1 and the affected scope since `a71b00cd7262`.

Counts by severity — blocker 0, major 0, minor 0, nit 0.

| Claim | Verdict |
| --- | --- |
| Widening conflict and scope | Resolved. The median is monotone and commutes with constant shifts, so the maximum absolute perturbation bounds the median shift even for ties and even counts. The witness below separates that protection from the headline residual margin. The scope explicitly permits explained refusal. No new inference claim. |
| Eligibility and compatibility | Pass. `inference/influence.py:2744-2760,3153,4593-4600,4723-4758` confirms central averaging, score offsets and any-draw widening. The proposed conjunction excludes single draws, learned split means (`sensitivity/omitted_variable.py:1471-1481`), pooled reports and unwidened repeats. The eligibility decision precedes any strength-dependent calculation of limits. |
| Reference and variance | Pass. `sensitivity/_limits.py:23ff` forwards the reference arguments. `inference/influence.py:3856-3866,3947-4002,4748-4758` supports keeping the central curve and headline reference df for ordinary repeats while replacing the endpoint and variance. The signed curve for one draw and transported MOVER multiples agree with that interface. |
| Roots and readings | Pass. In `sensitivity/omitted_variable.py:1562-1595,3663-3719,3797-3801,3941-3987,4951-5004`, clearing the combined limit curves and carrying the refusal preserves both point ends and the point root. Skipping both readings on the bound is necessary. The standalone mapping already returns before its reading. Per-draw elements and the point contour remain available. |
| Public output | Pass. The refusal reaches diagnostic and ordinary accessors and serialization (:3283-3448), summaries (`sensitivity/_summaries.py:436,548-601`) and combined report (`assessment.py:5813-5817`). Test the point marker with the robustness mapping on the existing contour (`plotting/_confounding.py:525-529,729-737`), which draws no confidence limit. |
| Tests, documentation and studies | Pass. The reordered witness, even and equal-margin cases, no-solver check and positive compatibility controls discriminate the proposed decision from a zero-only patch. The stale maximum rule in `_limit` (:3844-3848), public docstrings and both technical reference exceptions are covered. No X325 matches in docs or tests Markdown and Python. No new measured study path or learner. LogisticRegression remains a fixture for outcome and treatment. No open question. |

## Findings

None. Prior blocker 1 is closed at design review.

## Independent witness

From the plans root with the library environment activated and the pinned source
available in the temporary worktree. Output omits the binary outcome warning.
The columns after the headline are point, bias scale, absolute curve mean and
lower bound at unit strength. The first draw has the largest margin and becomes
central in the last column. The second draw was central in the first column.

```powershell
$env:PYTHONPATH="$env:TEMP/audit-6635lib/src;$env:TEMP/x325deps"
$env:OPENBLAS_NUM_THREADS="1"
@'
exec(open('rows/X325/reproduce.py').read().split('for clustered in')[0].replace(
    'cross_fit=True','cross_fit=True,repeats=3,step_bound=0.01,stopping="sample_size"'))
import cleverly.sensitivity.omitted_variable as ov
r=fit("ate",clustered=False)
e=r["ate"]
ds=ov._bound_draws(r,"ate","auto")
print(e.covariance_rule,e.rule_widened,e.residual_margin)
for d in ds:
    print(d.psi,d.elements.max_bias,abs(float(d.curve.mean())),d.psi-d.elements.max_bias)
'@ | python -B -
```

```text
fold_evaluated True 0.0019304529856770693
0.15402729222581735 0.9916162020627841 0.0028551958555525225 -0.8375889098369668
0.1356524533728883 0.9704709749375363 0.0019304529856770693 -0.834818521564648
0.1291470336285449 0.9719609823132656 0.0001235635059898497 -0.8428139486847206
```
