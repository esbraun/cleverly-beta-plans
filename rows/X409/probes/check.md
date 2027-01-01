BASE ab7b9df6ae9d323ca24831803b1a2ad1e06a211b

1. base.py reproduced DataError at effect_curves.py:2767 and OutcomeTailWarning.
   No paired value, interval or label. S alone returned experimental, rank 2.
2. rates.py, per 100 attempts with opposite binary scores on the difference scale.
   At event probability .4, 40 blocks of 12 and 40 matched pairs each gave
   100 experimental results. At .1, 100 pairs gave 100 experimental results.
   At .05, 40 pairs gave 91 experimental, 7 target refusals and 2 all-zero
   refusals. This is a thin but real design. No population usage rate inferred.
   S3 stands. The lost answer is documented and no bad number was returned.
3. oracle.py removes only the undefined test on known redundant inputs.
   The first balanced comparison supplies inference with SE 2.3361e-17.
   Concordant paired outcomes can have positive population discordance.
   A rounding-width Wald interval cannot be justified from the cancellation.
   The seven rare hits all already suppress inference for constant cells.
   Try a certified point only, preserving all existing withholdings.
4. Oracle with known dependence returns 56/58 on flat, gridcheck and redundant.
   The other two fail earlier (30 rows, seeds 5 and 8, log ratio). Of the 56,
   three do not drop a column and two have a usable reference SE. The first
   rule missed four zero-slope offsets by requiring standardized columns to
   agree exactly even when both fitted calibration slopes were zero. Removing
   that prerequisite for zero slopes recovered all 51 eligible fits. The
   prototype changes only admission and does not implement withholding.
5. Stop. order.py changes only the permutation inside each (k, shift).
   For (2, .125), permutations 0 and 2 yield a refusal and .009807150490885019.
   For (4, .5), 0 and 33 yield a refusal and -.011526042106201688.
   All four reached the BASE refusal. The standardized column discrepancy
   changes between zero and 2.22e-16 or 1.11e-15 respectively. Exact equality
   after centering is unstable. This violates scope condition 3.
   The supplied ties case refused all six permutations. sign was blocked
   at truth 1.3877787807814319e-16, direct 1.387836915e-16.
   above refused both sides of the cutoff. Keep BASE, no plan.

Run from the parent of both checkouts with tmle/src and tmle on PYTHONPATH.
Use the locked interpreter. Run base.py, rates.py, oracle.py, then
challenge.py flat gridcheck redundant sign above ties edge signalprobe
and order.py. The evidence scripts use a trailing slash on the checkout
argument to skip retired counters. challenge.py disables obsolete spies.
To replay the first rule, replace "(a[1] == 0 or np.array_equal" by
"(np.array_equal" in a scratch copy of cert.py before loading challenge.py
flat with that copy. No prototype is library code.
