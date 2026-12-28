### Confidence intervals for policy differences

Bounded differences of two means now use the skew-widened t interval when the
means share observations or their correlation exceeds 0.3. Combining two arm
intervals could give limits that were too short on one side or much too long
overall. A variance supplement can widen intervals when few events distinguish
the policies, even at low correlation. Point estimates stay the same. When no
sample row distinguishes the policies, the fit keeps MOVER and reports experimental
support. With fewer than about 25 distinguishing rows or many bounded treatment
probabilities, the interval can still be too short.
