Needs another review. 1 blocker, 0 major, 0 minor, 0 nit.

## Verified, no finding

Static review of the treatment block, bounded search hooks and their two new unit files on codex/x314-treatment, 131d5f14775..3a4cb29c29c, against targeting-repair.md. The owner reported 25 step and 8 qualification cases passing. I did not replay tests or launch studies. The existing hold remains in force.

- With four treated of ten at .3, free Newton starts at zero, uses all retained singular directions, maps to original units and rebuilds the actual tilt. It tests the initial and last iterates and preserves zero increments. The tests check scaling, duplicates, two different group designs, label reversal, separation, exhaustion and the clipped overshoot veto.
- With a tiny constant column, a failed extra check on the apparent shortcut proceeds to recovery. Clipped warm and hybrid misses advance in order. Recovery checks the assembled coefficient. Unqualified calls preserve the original decisions, including the existing failure marker behavior. No shared test, allow-list, floor or exemption changed.
- Rank and certificate internals have separate review. No estimator calls this block at this commit. Dispatch, global and stratum checks, refusal propagation, carry gates and absence of reselection after a consumer veto still require integration evidence.

## B1. Blocker. Weighted underflow can pass the likelihood gate on a descending step

In src/cleverly/fluctuation/_treatment_step.py lines 218–247, compensation starts after multiplication by each weight. Gradual underflow can erase the change in both objectives and in the identity terms. The trial comparison at lines 69–73 and 165–181 has the same exposure.

Take a positive stratum with two groups of 200 rows, one treated in each. Give every row weight m = 2^-1074, offset probabilities (.02, .021), one column (1, -.75), bounds (.02, .99) and tolerance 1e-10. Global mean-one normalization permits this stratum with ordinary weights elsewhere (data/validate.py lines 608–632). Use the forced numeric coefficient

    e = -(logit(.025) - logit(.021)) / .75

The first group clips at .02 and the second reaches .025 up to rounding. The increment magnitude is at most .238. The score per group size and weight is -.015 + .75 × .020 = 0 to rounding, with negligible projected correction and strictly positive signed margins. The floating gradient also passes because control residual products round to zero and the two treated contributions round to m and -m. Balanced zero-column rows can be added with larger weights in the same stratum without changing the score or gain.

The actual gain divided by m is log(.025/.021) + 199 log(.975/.979), about -0.64039, far below the allowed negative slack in those units. Yet each treated log contribution rounds to -4m before and after, each control contribution to zero. KL and actual residual products round to zero too. Both comparisons pass with zero discrepancy and zero computed gain. This is a block-level false acceptance even if some later consumer would veto the transaction.

Use a common exact power-of-two rescaling on vulnerable blocks for the objective, identity, mass and slack comparisons, retaining the original reporting units. Refuse when accuracy cannot be established. Cover the trial comparison too. Add a forced endpoint test at ordinary and subnormal scales requiring refusal in both cases, independently of any downstream displacement rule. Keep the hold pending remediation and fresh review.

## Response

| Finding | Adoption |
| --- | --- |
| B1 | ddae4144fd1 guards tiny block likelihood calculations and refuses subnormal weights before active-row selection. Test the descent witness. |

After remediation 42 deterministic step and fit fixtures passed at adc96227eba
and 12 path fixtures at 18f5153dacd. No simulations or cloud launch.
