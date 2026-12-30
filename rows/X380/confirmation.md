# X380: the test of the cap on fresh designs

Written on 2026-12-30 before any of these draws was read. The rule under test is the new root with a cap of
`d = .04` ([proto.py](probes/proto.py)). It was chosen on seven designs ([sweep.sh](probes/sweep.sh)).

**Designs** ([confirm.sh](probes/confirm.sh)): six that the choice did not use, 2,000 draws each, draw numbers from 20,000.

**Clauses**, each read in every design against the fits of today's `main`:

1. The coverage of each coefficient falls by at most .005.
2. At most 1% of the intervals shown today are withheld by the new rule.
3. In the identity-link designs no standard error passes 10 times its median.
4. In every design, no more standard errors pass 30 times their median than on `main`.

## Result

Not read yet.
