# Prototype at ab7b9df6
Run probes/check.py with no arguments for all pairs or with edges for targeted cases. A route name selects its ordinary cases. Numbers are wall seconds per side then maximum gap in baseline SE (absolute for points without SE and curves). A list reports categorical differences.

One defect, already open as X410 S3 (rare ninth-digit tie, silent narrowing). Minimal replay with probes on the import path:

    from check import node
    for o in (None,4):
        e=node(32,1.000000000468753,order=o)['risk_regimen[a @ t=2]']
        print(e.psi,e.std_error,e.ci,e.inference,e.support.label)

One of four permutations per recursion. Risk stays 1/6. Iterated SE .17219020 to .03142739, CI [.01730435,.69433515] to [.11375635,.23758913]. Hazard .14426197 to .03142739, [.02545086,.60500165] to the same narrow CI. Both influence_curve and experimental. See inference/node_variance.py:146,214. No repair.

Expected differences
- X381 at 16 spacings both DataError (constant score), at 17 both fit. Spread control 2.00001e-30 to 1.99999e-30 fits then refuses (arithmetic range, effect_curves.py:2116). Changing the score changes raw prediction risk, so test calibration slope only.
- Withheld on both sides includes ordered CTMLE, survival CTMLE and estimated AdaptiveIPTW. Compare point and refusal, never substitute a plug-in interval.
- Position folds without matching move ATE .15389340 to .15934886. Unstandardized logistic penalty moves ATE 1.61905813 to 1.61901490. Both disappear to rounding with the controls.
- Delete 117 zero rows and iterated SE .17181023 becomes .17181097, hazard .14380823 becomes .14380911. Both follow the sample correction below.

## Decisions
For U use standardized inputs before regularized logistic fitting and linear least squares. X356 changes only the declared basis. Its fixed tree sees the same orthonormal targets at BASE (estimators/reduced.py:676), the point of this witness. For S reverse subjects within each verified fold, never forge a plan. Else use one fold. See learners/crossfit.py:572,808,1331.
For zero deletion the influence curve scales by n/k on the k survivors in the padded fit. With mean zero, var(IC,ddof=1)/n therefore converts to the deleted variance by (n-1)k/[n(k-1)]. Keep the node variance fixed because loadings scale with n and divide by n squared. See inference/cluster.py:429 and inference/node_variance.py:309,378. Rebuild logit endpoints.

Eight ordinary permutations (23 through 30, same ordinary builder as S) gave 4.00e-15 to 8.22e-15 SE. Worst clean targeted gap was 5.75e-11 (X356). For at most 2000 rows the sequential sum factor n eps/(1-n eps) is below 4.45e-13. Allow for cancellation and solver variation by taking 10000 times the larger observed gap or sum factor and rounding up to a decade, 1e-6 SE. Empirical margin only, no cross-version guarantee.
X388 extra boundary check from test_projection_units.py:127. With 600 copies of (-1,1), intercept and u times (origin + sign), u=1,8, normalized reciprocal conditions 1.00004017e-10 at 49999 and 9.99960701e-11 at 50001. Both pass then both refuse. X381 uses 16 and 17 spacings (effect_curves.py:2075,2112). X410 uses the fourth permutation beside three stable ones.

## Isolated reversions
Copy src afresh, put that copy first on the import path and run check.py edges per edit. All exit 1. These restore the relevant old behavior, without reverting unrelated edits.
- X382 longitudinal/sequential.py:5510 set per_row = 1.0. deleteiterated_mean fails, corrected SE .02780852 against .17181097, 16.71 SE maximum gap.
- X388 msm.py:256 skip the normalized fallback in _check_rank. term fails, only the 1e-6 fit raises _UnidentifiedProjectionError.
- X356 estimators/reduced.py:676 leave terms raw and set transform = (np.eye(p), np.ones(p), np.arange(p)) for p = terms.shape[1]. basis fails by 5.719 SE. Identity preserves the term axis at :908. Simply dropping the transform loses that axis and was discarded.
