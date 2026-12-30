# Who sees the fault

The reproduction's seed 2 (witness.txt) has 102 treated, 2 without Y,
RR .992554, CI [.966482,1.019329], p .578643, supported (T02.binary).
OutcomeTailWarning on outcome type, no warning about this tail imbalance.
FutureWarning also emitted by the fitting stack. The user has to know to
check the event counts. Confirming run "rare" uses just the rr target.

Ordinary panel (baseline.txt). Eight equally weighted designs in laws.py,
300 iid data sets each. 2,396 of 2,400 show an interval, 2,301 supported,
95 experimental. 4 withheld. 2,396 OutcomeTailWarnings. All 2,396 would
be exposed to an unconditional replacement. Only 31 have |acceleration|
larger than the reported log SE, 141 larger than half the log SE.
This is exposure on an explicit grid, not a user-population estimate.

The s screens vary the expected treated non-event count and the odds of
treatment. "trial" randomizes exactly 50 of 4,000, uses a prior-only
classifier fitted on the training folds and a logistic outcome regression.
An initial attempt to use constant W was refused by the data checks.
The known-mechanism version uses the actual design probability instead.

After 12 minutes 20 seconds of searching, trial_15 reads .89146 among 2,985 supported intervals. The law fixes 50 treated, risks .99 and .936, 15 folds. S1 by the scope criterion. The known-mechanism screens gave no supported intervals. See search.txt, worst.txt. A second stream trial_15b checks the threshold separately.
