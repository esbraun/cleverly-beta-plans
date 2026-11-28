# X125 reading brief: multiplicity control across dependent candidate fits

For the local research thread ("Read papers locally"). Write the verdicts to
`rows/X125/sources.md` in cleverly-beta-plans, one section per question below, each with the
source, the exact theorem or proposition number, its conditions, and whether those conditions hold
for the procedure described here. Mark anything not read first-hand as such.

## What the code does (cleverly-tmle main, `src/cleverly/variable_importance.py`)

`variable_importance(data, outcome=, candidates=, covariates=, estimand="ate", ...)` refits a
point-treatment TMLE once per candidate column. Each candidate in turn is the treatment, and it is
binary or discrete with a few levels. By default (`adjust_for_other_candidates=True`) the other
candidates join the shared baseline covariates. Each fit gives a Wald test on its estimand's
native null: zero for a difference, one for a ratio. The test is two-sided, uses the fit's
influence-curve standard error, and is normal. The m p-values are then adjusted by
Benjamini-Hochberg (BH) step-up (`_bh_adjust`), and the result reports the adjusted p-values.
All m fits use the same n rows, so the m test statistics are asymptotically jointly normal, with
a correlation set by the covariance of the m influence curves. That correlation can have either
sign.

The page claim at stake is that the adjusted p-values control the false-discovery rate (FDR) at
the nominal level. Today it has no theorem behind it for this setting, so it reads experimental.

## Questions

1. **BH under this dependence.** Does BH control FDR for two-sided tests whose statistics are
   jointly normal with an arbitrary correlation matrix (entries of either sign)?
   - Benjamini and Yekutieli (2001) prove control under PRDS. Is a vector of two-sided Gaussian
     p-values PRDS when correlations are mixed in sign? If not, what is known?
   - Read the later results on two-sided Gaussian tests: Sarkar (2002, 2008), Reiner-Benaim
     (2007), and any recent proof or counterexample. Report the worst known FDR inflation and the
     conditions under which BH stays within level.
2. **Estimated statistics.** Our p-values come from estimated influence-curve standard errors
   and asymptotic normality, not exact Gaussian statistics. What result gives asymptotic FDR
   control from asymptotically normal statistics with an estimated correlation, when m is fixed
   and n grows? Candidates to read:
   - Dudoit and van der Laan (2008), *Multiple Testing Procedures with Applications to Genomics*;
   - van der Laan, Dudoit and Pollard (2004) on augmentation and joint null distributions;
   - Fan, Han and Gu (2012) on the false-discovery proportion under arbitrary covariance.
3. **Alternatives that use the joint influence curve.** The procedure already holds all m
   influence curves on the same rows. What do the sources say about each option, its theorem and
   its cost?
   - (a) Benjamini-Yekutieli (BY), which is valid under any dependence;
   - (b) a step-down max-T or multiplier-bootstrap procedure built from the joint influence-curve
     covariance (FWER control, which implies FDR control);
   - (c) a BH variant that estimates the dependence.
   Which would make the claim `supported` with a theorem whose conditions hold here?
4. **The per-candidate estimand and its influence curve.**
   - With the other candidates in the adjustment set, is each candidate's parameter the usual
     adjusted ATE (or its ratio) for that candidate, with the standard efficient influence curve?
   - What do the variable-importance sources say about interpreting it when candidates are
     correlated, and about positivity?
     - Williamson, Gilbert, Carone and Simon (2021, *Biometrics*; 2023, *JASA*) on nonparametric
       variable importance;
     - Hubbard, Kherad-Pajouh and van der Laan (2016) and the `tmle3_vim` documentation.
   - Is there a known issue with the null hypothesis of zero importance being on the boundary for
     these parameters? Is it on the boundary for an ATE, or only for a variance-based importance?
5. **What a simulation study must cover.** Say what the sources imply for the declared study
   (X125 step 2):
   - which correlation structures can break BH (for example, negatively correlated two-sided
     nulls, or a block of correlated nulls beside strong non-nulls);
   - how many candidates m;
   - what FDR inflation would count as a failure, and its Monte Carlo margin.

## What comes back

- `rows/X125/sources.md`: verdicts for questions 1 to 5, with theorem numbers and conditions.
- One line per question: does a theorem cover the shipped BH claim as stated? If none does,
  recommend one of three: keep BH and label the FDR claim experimental; switch to BY; or add a
  joint-IC step-down procedure. Give the theorem each choice rests on.
