# X335 independent plan review, repeat: check

Checked 2026-12-28 against plan rev 4 (6a4c9b72): the [report](independent-plan-review-repeat.md) read section 5 and the changed sentences of section 2. All four findings are factually right. **After the check: 0 blockers, 0 majors, 4 minors. No hold, and no further plan review.**

| # | finding | reported | checked |
| --- | --- | --- | --- |
| 1 | a cell can pass while every pair falls back | major | minor |
| 2 | R1's spread of .83 is an absolute number and is used as a relative one | minor | minor |
| 3 | exchangeable learner randomness does not make the product nonnegative | minor | minor |
| 4 | the sizing has no end for a cell that cannot reach its share | minor | minor |

## 1. Fallbacks

The plan counts fallbacks in the denominator and reports them, but no rule reads the count. P1 could therefore pass without one corrected fit, as the report's example shows. It is a gap in the rules and not in the evidence for the method, for two reasons. A failure in all pairs of the two-node or three-node route also reaches U1 to U3 and U6, whose laws cover about .88 without the term, so those cells turn red. And no pair fell back in 800 pilot samples. A partial failure, or one that belongs to a single cell, would still go unseen.

**Change:** add to "Fits without an ordinary interval": "A gated cell in which a pair fell back in more than 2% of the intervals waits for a diagnosis, whatever its coverage." Add fallbacks to the last-but-one row of the red-cell table.

## 2. The spread

`evidence-review/r1.py` prints the bootstrap SD of the ratio times the square root of n, which is an absolute spread. `chances.py` multiplies it by the ratio. With .83 / .952 = .872 in `READ`, the script gives R1 .992 in place of .995, and the misses sum to .064 in place of .061. The limit of .10 holds.

**Change:** write .872 as R1's relative spread in `chances.py`, and correct the two numbers. The sizing pilot must divide its measured spread by its ratio as well.

## 3. The sign of the product

The report's example is right: with m_vu = aZ and m_uv = -aZ for a shared random sign Z, both have one law and the product has mean -a^2. The step needs the two to be independent given the rows outside u and v. Folds draw their learner randomness from separate seeds, and the rows are independent, so the claim itself stands for the package's fits.

**Change:** "and, at equal fold sizes and with learner randomness that is independent over folds, both are independent with one law, so E[m_vu m_uv] is a mean of squares".

## 4. An end for the sizing

A true coverage of .920 or a true ratio of .930 cannot reach the share at any size. The rule for a pilot below .927 covers coverage and not the ratio.

**Change:** "A cell that cannot reach its share at 64,000 sizing draws gets no more. It is declared with the chance it has, or the gate is raised with the owner before the declaration. No limit moves."

## What the report confirmed

It recomputed the declared chances by quadrature (.995457 and .060878 by the plan's own convention). It found the one outcome for O1 to O3 right, and the choice of size from separate sizing draws sound. The gates stop no term, half of C, twice C and squares at R1. The plan already says that they do not stop the fold's own mechanism.
