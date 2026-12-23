# X325 Two fold-evaluated paths that read another rule or mass

Follow-ups of X187 part B (cleverly-tmle #1279, merged in #1285 as `6a08da3d`) · S3 · method. Both predate
X187 and both were read from the code, not measured.

## Findings

1. **Omitted-variable limits.** With `cv_evaluation=True` and no learned rule, the estimate reports the
   fold-wise variance (`cross_validated_variance`), and the limits of its omitted-variable bound read the
   pooled centred rule on the weights. So at zero strength the limits are not the estimate's own interval,
   also with equal clusters. The function in `sensitivity/omitted_variable.py` that computes the standard
   error of a bias-adjusted bound states the exception in its docstring.
2. **Refusal of unequal masses.** `fold_evaluated_cluster_refusal` in `estimators/tmle.py` compares arm
   masses for `att`. A known-score ATT averages over the declared propensity, `w g0`, so its denominator
   mass is that. The refusal can then fire on equal masses or miss unequal ones.

## First step

Reproduce each on current main with a small clustered draw. For 1, compare the zero-strength limits with
the interval. For 2, build one draw with equal arm masses and unequal `w g0` masses, and the reverse.

## Acceptance criteria

- At zero strength the limits equal the interval of a fold-evaluated estimate, clustered or not, or the
  bound refuses its limits and says why.
- The refusal reads the mass the estimate divides by, with a witness that fails on the arm mass.
- The docstring and any docs page that state the exception change with it.
