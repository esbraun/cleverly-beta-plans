Revision after the limit control. Unguarded normalization (trial.py without
the two normal-range conditions, limit.py without its assertion) allowed
a subnormal variance at 1e-160. The allowance vanished. Require normal
raw variance and squared spacing before changing either moment. Absolute
rounding of an even smaller addition is then at most one ulp of the variance.
Do not change which rows carry the curve. See limit.txt for the guarded run.
