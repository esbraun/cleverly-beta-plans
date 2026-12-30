### Confidence intervals for policy differences

For a bounded difference of two estimated means, shared observations or correlation
above 0.3 can make intervals built from the two means misleading. These differences
now use a skew-widened t interval based on the difference's own influence curve.
When no observation distinguishes the policies, the fit keeps MOVER and marks
the difference `experimental`.

When the people who carry most weight all show the same outcome, the fit can add
variance for outcomes the sample may have missed. With one treatment decision it
adds that variance without changing the label. With several decisions it adds it
only when the standard error would increase by more than 30%, and then marks the
difference `experimental`. A median over repeated splits can carry that flag but
gets no added variance. Its interval can be far too short. Point estimates and
influence curves are unchanged.
