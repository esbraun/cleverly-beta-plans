# G · Fixed scope check for the band-rank placebo

**One deterministic comparison on each of two samples.** This is separate from [the proposed calibration study](../G-band-plan.md). It authorizes no pilot, size or power simulation, registered runner or follow-on seed. The coordinator controls dispatch and the plans revision. Use `e42b72ba6b8aea7dde178f4c02ab8eb85654a62e` read-only, including its test fixtures, and [band_fixed.py](../probes/G/band_fixed.py). The full source environment must expose `tests.studies.refuter_calibration_band`.

## Mechanical command

Use one fresh eight-vCPU, 32 GiB, one-hour private GCP worker via the budget launcher. Check the reviewed pin, fleet and unused prefix. From the audit directory in the clean detached plans revision REV, run `bash briefs/short.sh g-band-fixed "$REV"`. The locked dev checkout includes tests/studies and its parent. The dispatcher's 3 GiB free-memory cutoff exceeds the minimum below. Preserve the environment packet plus the fixed results and check both archive hashes and all records. Keep foreground checks active every few minutes until both worker and disk are removed. The coordinator pushes all partial and final records after verification. Check remote receipts before recovery and resume only unstarted work.

From `external-review/external-follow-up-audit` with absolute `LIB` pointing at the pinned checkout root and `PY` at the source environment's Python, run once under the existing timed evidence wrapper. Set the wrapper's working directory, timeout and paths to match the following equivalent launch. Refuse to overwrite existing records.

~~~bash
set -eu
: "${LIB:?pinned library checkout}" "${PY:?source Python}"
export PYTHONPATH="$LIB:$LIB/src" PYTHONDONTWRITEBYTECODE=1
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1
export NUMEXPR_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1
base=runs/evidence/g-band-fixed
mkdir -p runs/evidence
for ext in jsonl stderr time status; do test ! -e "$base.$ext"; done
rc=0
/usr/bin/time -v -o "$base.time" timeout --foreground -k 10 900 \
  "$PY" -u -B probes/G/band_fixed.py >"$base.jsonl" 2>"$base.stderr" || rc=$?
printf '%s\n' "$rc" >"$base.status"
exit "$rc"
~~~

Verify checkout, imported source, plans SHA, versions and machine in the enclosing evidence record. Keep one worker, 2 GiB free, foreground polling until completion, and preserve all four outputs even on failure. On an interruption preserve the partial evidence and report the last completed case to the coordinator. No retry to change an outcome. No cache or file changes in the library. The coordinator handles transfer, verification and Git.

## Fixed inputs and contrasts

Use sample seed 7, estimator seed 8 and refutation seed 11, following the [existing point control](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/tests/unit/test_refuter_calibration_band_registry.py). PJ1 uses 2,000 rows of law P. LJ1 uses 3,000 rows of law L to make its minimum event count of 688 unlikely to bind. This larger panel is within the declared scope and differs from the registered size. Use the study's data generators and declarations only. Fit from scratch with warnings visible on a fresh copy per variant. Preserve five folds, declared support, Gaussian OLS or binomial GLMs, the capped shifts, no simultaneous band and the named contrasts, following `tests/studies/refuter_calibration_band.py:436–605`.

| Variant | Ratio | Treatment learner | Expected on 20 default placebo refits |
| --- | --- | --- | --- |
| published | classifier | study quadratic logistic with the two break indicators | Eligible L2 with a pass or fail, contingent on matching the realized axes |
| user | classifier | LogisticRegression(max_iter=2000) | Competing descriptions. Validation methods predicts descriptive output. The study page allows conditional eligibility. |
| density | density | Same user logistic | The study page explicitly predicts descriptive output. Compare this with the user-classifier case. |

For all six fits, repeat the public call at four refits. Expect descriptive output and `passed=None` there. Also call PJ1's published classifier with 20 refits and `placebo_mode="draw"`. Its `band_draw` differs from the licensed `band_permute` and should likewise be descriptive. The [scope](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/src/cleverly/validation/_interpretation.py#L1660-L1735) and [draw resolution](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/src/cleverly/validation/refute.py#L7003-L7013) govern those controls.

## Interpretation after return

With all calls completing, expect 13 JSON lines, six original fits and 164 requested refits. A fit exception replaces that fit's calls with one failure record. Exit zero alone establishes no success. Require the correct actual ratio route, target, five folds, continuous treatment, no coarsening or known mechanism, matching covariate counts and LJ1 event floor. Inspect actual inference status and support independently. For each public report require the requested finite refit count, no failed draws, the band-mapping detail and the expected scope controls. Compare `passed`, `verdict`, `rung`, evidence, conditions and reported t/p to the call. The diagnostic registry lookup after each call uses the expected draw name. It only explains the public reading. Preserve any refusal, warning, missing label, other mismatch or incomplete comparison with its actual cause. Never count predicted eligibility as observed.

The comparison isolates the conflicting learner statements at [validation methods lines 4035–38](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/docs/technical-reference/validation-methods.md#L4035-L4038) and [study limitations lines 149–52](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/docs/technical-reference/method-evidence/refuter-calibration-band.md#L149-L152). An issued L2 on confirmed density with successful controls conflicts with the stated density exclusion. A different learner producing L2 alone establishes a wording inconsistency with the validation reference. Neither outcome measures false-alarm probability, power, learner rates, coverage or a user's causal validity.
