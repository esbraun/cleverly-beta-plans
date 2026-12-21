X199 checks that treatment variation identifies the declared blip contrasts under either binary coding. Start with `src/cleverly/longitudinal/structural.py`. The estimator keeps the supplied columns for fitting and reporting.

The original 4,000-row example now refuses both codings at zero and three untreated observations in the subgroup. With 200, both give slope 0.572939 and SE 0.083805. These checks test the support decision and coefficient mapping. They do not measure coverage.

The shared structural test module adds regression cases for support, training splits, weighted information, products and mapped estimates. No thresholds or exemptions changed.

Evidence assessment in progress for structural nested means, repeated splits, SNMM cell floor and few folds, blip projection and longitudinal refuter calibration.

Docs-waiver: docs/technical-reference/index.md: The structural row already lists the 21 paired comparisons and both reporting studies. The support checks change no reference, comparator result or study link in this index.
