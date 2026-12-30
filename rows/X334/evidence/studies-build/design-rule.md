# Fixed before opening boundary outputs in the continuation

Use 2,000 bootstrap studies. For each independent fit set use numpy default_rng
with SeedSequence([33419401, *label.encode()]) and sample integer indices with
replacement in draw order from all pilot replicates sorted by rep, to the
registered count for each simulation. Keep all outputs of a fit together,
including bands, controls, missing outcomes, labels, flag, interval ends,
and SEs. Use independent labels for primary and calibration even for identical
laws. Require exactly replicates 0 through 999 for each conditional pilot.
Apply the unchanged study statistics, confidence bounds and controls of
revision 19 section 5 to each sample including the 2,000 minimum, counting
losses as misses on both tails and coverage, as successes for negative
coverage controls, and excluding them from conditional sets. Use surviving
pairs for length ratios. Check parts on the first 200 sampled fits.
No survivors or undefined required statistic fails. Divide each gate's
success count and the count of simulations passing every required gate by
2,000. Never multiply marginal probabilities. Print failures by gate if
joint < .90 and refer the design to the plan owner before running, preserving
all choices. Missing inputs leave the whole-study probability pending.
No extrapolation from a boundary prefix or substitution of committed draws.
The original runner printed first fits and progress. Prior inspection cannot
be excluded. This continuation has seen the supplied counts and plan only.
