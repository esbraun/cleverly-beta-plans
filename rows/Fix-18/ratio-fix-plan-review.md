# Review: Fix-18 ratio-fix plan, rev 1

Reviewed: `rows/Fix-18/ratio-fix-plan.md` at plans `main` 3b41e70 (the merge of PR #1048; the plan
and `stage6/` are byte-identical to the PR head 5c704d43). Code read: cleverly-tmle
`claude/fix18-default` (b28b848), `claude/fix18-lawh` at 161647e, 39d4dfe and 19a0852. Evidence
read: `stage6/*`, `lawh/pilot/reading.json`, `lawh/remedy-pilot/reading.json`, `stage4/summary.log`,
`lawh-study.md`, `default-change-plan.md`, `docs/technical-reference/longitudinal-tmle.md`
("`variance="policy_weighted"`") and `docs/architecture-invariants.md`. I edited no file in either
repository. The one check I wrote, `/tmp/claude-0/s/so_check.py`, runs in about 10 s.

## Verdict: REVISE

Part A is correct, and its harness half has already landed. The algebra in section 3 is right for
a single plan's level. But the plan does not yet support what it would ship or decide:

- The contrast form of part B is wrong as written, and law H's readings are contrasts.
- S1's selection and go readings reward a ratio that overshoots. The probe data already show the
  plain reading picking a worse ratio.
- S3 leaves open whether σ̂²_so can gate reading 3. If it can, that reading could pass without the
  ratio getting any better.

Part C is identified, but it is not consistent across laws as specified. Its *selected* arm gives
up the oracle inequality. Fix the three blockers and the majors, then the plan can go to S1.

## Statistical assessment of section 3 (line by line)

Notation as in the plan: θ = E[r²S], S = E[e² | A, H], change of measure E[rφ(A,H)] = E[φ(A^d,H)].

1. **The identity.** E θ̂ = E[r̂²S] + 2E[r r̂ Ŝ] − 2E[r̂²Ŝ] needs r̂ and Ŝ fixed, and e the true
   residual. Expanding gives θ − Eθ̂ = E[(r − r̂)²S] + 2E[r̂(r − r̂)(S − Ŝ)]. **Correct.** I checked
   it by Monte Carlo (n = 4·10⁶, shift policy on a normal dose, heteroscedastic S,
   r̂ = r^0.8 renormalized):

   | Ŝ | plug-in/θ | θ̂/θ | θ − θ̂ | analytic remainder |
   | --- | --- | --- | --- | --- |
   | S | 0.861 | 0.985 | +0.0277 | +0.0275 |
   | 0.5 S | 0.861 | 0.923 | +0.1459 | +0.1460 |
   | 1 | 0.861 | 0.911 | +0.1681 | +0.1688 |

   With r̂ = r and Ŝ = 0.5 S, the bracket is −0.0002 (MC SD 0.0011).
2. **What θ̂ is.** θ̂ is the von Mises one-step estimator of the quadratic functional r ↦ E[r²S],
   with S treated as a nuisance. Its remainder is exactly the quadratic remainder. Calling it a
   "second-order curve" is loose. It is a first-order-corrected estimator with a second-order
   remainder.
3. **Sign of the remainder.** When Ŝ is near S, the remainder is E[(r − r̂)²S] ≥ 0. So θ̂ is still
   **biased low**, and the bias is the S-weighted MSE of the ratio. θ̂ is not conservative. In the
   probe (Ŝ ≡ S ≡ 1), E[Q_so] ≈ 1 − MSE/E[r²] up to noise. That gives K about 0.80 and J about 0.90,
   against observed medians of 0.86 and 0.95.
4. **Asymptotics.** θ̂ is consistent when r̂ → r in L²(S) and r̂Ŝ is suitably bounded. Those are the
   same conditions under which the plug-in is consistent. Part B therefore changes the **order of
   the finite-sample bias**, not the conditions for an asymptotically valid interval.
   - If r̂ does not converge at the working n (K: no improvement from 2,000 to 8,000), both
     estimators are inconsistent for var(D0), and θ̂ stays anticonservative by the MSE term.
   - In that regime the TMLE is not efficient either, so var(D0) is not the estimator's variance.
     With a nonparametric Q there is no √n theory for its variance at all.
5. **Correct outcome regressions (law H).** When Q is right, the actual IC is D(Q, r̄) and its
   variance is E[r̄²S] + var(m^d). The plug-in tracks that, not var(D0).
   `lawh/pilot/reading.json` shows it:
   - H1 `scale`, 8,000: curve 0.613, efficiency 0.479, SE ratio 1.112, coverage 0.96.
   - H1 `up`, 8,000: SE ratio 1.024.

   The shipped interval does **not** under-cover on law H. On these arms σ̂²_so would push the SE
   ratio towards √(0.9/0.48) ≈ 1.37. The plan says this in "What it cannot fix", but section 9's
   recommendation does not take it into account.
6. **CLAUDE.md "Scientific changes".** σ̂²_so estimates the same quantity as the shipped curve,
   and the point estimate is unchanged. It is not a convenient approximation to a different
   estimand, so it is permitted. The single-plan bracket applied to a contrast (finding B1) *would*
   be a wrong estimator. Under "Theory and comparators", the derivation supports the claim "removes
   the first-order term in the ratio error". It does not support "asymptotically valid interval
   under ratio shrinkage". That claim has no theory, so it must not be made.
7. **Moments.** P_n[r̂²Ŝ] and P_n[r̂²e²] need E[r⁴S²] < ∞ to be √n-stable.
   - For `scale` by c on a Gaussian dose, E[r^k | h] < ∞ only for k < c²/(c² − 1) = 2.78 at c = 1.25.
     So E[r²] is finite, but the variance estimators have infinite variance.
   - My first MC run used that law, and its residuals did not match the analytic remainder.
   - Law H and the [0, 6]-truncated probe laws are bounded, so this is a finite-sample effect
     there. It is still why every per-draw Q range is so wide.

## Blockers

**B1. Section 3, "Form in the package", last sentence: the contrast correction is not derived and
the sentence is wrong.**

- *Issue.* For a contrast d1 − d2 at the moving node, the variance is E[(r1 − r2)²S] (with
  plan-specific residuals: E[r1²S11] − 2E[r1r2S12] + E[r2²S22]). The cross term needs a bracket in
  *both* ratio directions. "The residual product replaces e²" does not give that.
- *MC check, scale − natural.* The single-plan bracket reused on the contrast gives
  θ̂/θ = 1.105 (overshoot). The correct contrast bracket gives 0.938, and its residual equals
  E[(Δ − Δ̂)²S] (0.0277 against 0.0275).
- *Why it blocks.* Every law H curve and SE-ratio reading is on a contrast.
- *Fix.* Derive and state the bracket with Δ̂ = r̂1 − r̂2 and φ = Δ̂Ŝ:

      2{ P_n[φ(A^{d1},H)] − P_n[φ(A^{d2},H)] − P_n[Δ̂ φ(A,H)] }

  (with S12 in place of S for plan-specific residuals, symmetrized). It needs r̂2 predicted at
  A^{d1}, with plan 2's step columns at that dose, and the reverse. Extend it to every pair of
  levels the fit reports, so the covariance is defined. Add a fast-tier witness on a contrast with
  r̂ ≠ r, and a mutation that reuses the single-plan bracket.

**B2. S1 readings 1 and 3 (and section 2 reading 3): plug-in Q rewards overshoot and is not the
quantity that matters once part B applies. The probe data show the failure.**

- *Issue.* Reading 1 picks the setting by |log median Q| in the *selected* arm. The MSE no-harm
  rule covers only M and P. Go 3 asks that Q be "at least 0.05 above A0's". Q near 1 can come from
  overshoot in one region cancelling shrinkage in another.
- *The probe.* On K at 8,000, the 10-knot sieve has plug-in Q 1.00 and ratio MSE 1.47, against the
  stack's 0.76. Its Q_so is 0.77, worse than the stack's 0.86 (`final.log`, `members.log`).
  Reading 1 would choose it. Once part B is applied, the shortfall of σ̂²_so *is* the S-weighted
  ratio MSE (item 3 above), so the plain-Q objective points the wrong way.
- *Fix.*
  - Make the per-law primary reading the relative MSE E_n[(r̂ − r)²]/E_n[r²], or with S the
    S-weighted form. It is exactly the expected remaining shortfall of σ̂²_so and is computed
    without MC noise from the bracket. Keep Q_so as the secondary reading.
  - Apply the MSE no-harm rule (≤ 1.10 × A0) on every law and size, including K, J and L.
  - Write go 3 as "|log Q| closer to 0 by 0.05" (or as relative MSE), not "above".
  - Add an overshoot control r̂ = r^1.2 that must fail go 3.

**B3. S3 "which one gates is fixed by Eric's answer to question 1": the variance choice must not
be able to pass reading 3 by itself.**

- *Issue.* Law H's reading 3 (curve within 0.05 of the oracle's) is the declared detector of the
  *ratio* defect. If σ̂²_so gates it, the variance correction alone can move the curve into the
  margin while the ratio stays as shrunk as it is now. That would lower the detector without
  justification. It is the main way a reading in this plan could be gamed.
- *Fix.* Declare two claims and gate both.
  1. *The library change (part C, or b28b848):* readings 1 to 5 exactly as in `lawh-study.md`,
     with the plug-in σ̂²_IC.
  2. *The interval (part B):* σ̂²_so's SE-ratio 99% interval and coverage at 8,000. Over-coverage
     counts as a failure of the "calibrated" label, not as a pass.

  Reading 4 (efficiency) stays as written, since no variance choice moves it.

## Major

**M1. Sections 3, 9.1 and the docs list: claims about part B go beyond the theory.**

- *Issue.* Item 4 above: the asymptotic conditions are unchanged and the remaining bias is still
  anticonservative. The plan's "θ̂ is consistent under the conditions the shipped curve needs" is
  true, but section 9.1 sells σ̂²_so as fixing "what users hit".
- *Evidence.* There is a real narrow interval on the old default at the matched law
  (`stage4/summary.log`, Stage 3: SE ratio 0.894, coverage 0.928). b28b848 already fixes that case
  (4a: 0.987). On law H with correct Q, the shipped interval is not narrow (item 5). No committed
  evidence measures σ̂²_so's effect on coverage with learned outcome regressions: the H4 numbers
  are void.
- *Fix.* State in the plan and later in `longitudinal-tmle.md`: "removes the term first order in
  the ratio error; the remaining bias is −E[(r − r̂)²S]; asymptotic validity needs the same
  conditions as the shipped curve; not conservative". Drop the user-harm sentence from 9.1 until
  S2 and S3 measure coverage with learned Q.

**M2. Section 4, "Theory": the member is not a sieve in the history, so "consistent where … in the
sieve's span as the sieve grows" does not hold across laws.**

- *Issue.* log g = c(h) + b(a)ᵀΘz(h), with z(h) fixed at (1, h, h²) or additive 4-knot splines.
  Only b(a) grows. The a × h interaction is limited to the span of b(a) ⊗ z(h), with no
  interactions between history columns. That is a parametric-in-h model.
  - Even a heteroscedastic normal with a log-linear SD is outside it, since 1/σ²(h) is not
    quadratic in h.
  - So are law P (s = 0.25·exp(0.4 l2 − 0.2 w)), law K (expit mixing weights, sin(2 w2) location)
    and law H.
- *Consequences.* In the *member* arm the oracle inequality protects the ensemble, so this costs
  little. The *selected* arm replaces the ensemble with a misspecified model, chosen by
  availability rather than by data. The TMLE then leans on Q, and every variance, σ̂²_so
  included, inherits the ratio's bias.
- *The data agree.* On K the sieve's MSE is 1.14, 1.47 and 1.69 across its settings, against the
  stack's 0.76. The sieve is *less shrunk*, not *better*.
- *Fix.*
  - Remove the *selected* arm, or make it a CV-selected discrete choice. If kept, the oracle
    inequality must still be claimed and checked.
  - Let z grow with n (tensor or interaction terms with a declared growth rule) before claiming
    consistency. Otherwise state the member as a working model with no consistency claim.
  - In test 4 add an out-of-span witness: a law whose a × h interaction is not in span. Show that
    the member's error does not vanish there while the ensemble's does.

**M3. Parts B and C, scope: rounded or discrete doses make the problem ill-posed.**

- *Issue.* A scale policy on a dose recorded on a grid (mg steps, many exact zeros) moves mass off
  the support. The intervened law is then singular with respect to the observed one, so no ratio
  exists, Equation (3) fails, and the change of measure behind part B fails. The density member
  would return a smooth answer to an ill-posed question. Positivity, g(b_k(a) | h) > 0, is also
  assumed and never checked.
- *Fix.* Before the member is added or σ̂²_so is reported, run a tie or lattice diagnostic on the
  moving dose. Refuse with the reason above, or require a declared atom. Also refuse when the
  pre-image b_k(a) leaves the declared or quadrature support.

**M4. Section 3 "Scope" and S1 "Arms": Ŝ is unspecified, and S1 cannot see Ŝ errors.**

- *Issue.* S1 records Q_so with Ŝ ≡ 1 on laws where S ≡ 1, so the cross term
  2E[r̂(r − r̂)(S − Ŝ)] is zero by construction. In the MC, Ŝ = 0.5 S cuts the recovery from 0.985
  to 0.923. Ŝ must also be evaluated at the policy doses, which are the sparse tail where r is
  large. The learner, the non-negativity rule and the target (e² plus the carried term) are not
  declared.
- *Fix.*
  - Declare Ŝ: say the shipped depth-5 boosted regression on Σ_{s≥k} e_s², with a non-negative
    link or a floor.
  - Give S1 a heteroscedastic synthetic S, with e² ~ S·χ²₁ drawn on the probe laws, and fit Ŝ with
    the declared learner.
  - State that the cross-fitted residuals that train Ŝ in fold k come from Q fits that used fold
    k's units. That is a second-order departure from "held fixed", and it is measured in S2.

**M5. S2: 100 draws against Stage 4's 400 weakens checks 2 to 4, and the `up` threshold 0.93 has
no source.**

- *Issue.* Each check was designed and passed at 400 draws. At 100, the SE-ratio 99% interval is
  about twice as wide (easier to pass), and the curve-gap noise doubles (easier to false-stop).
  Together these lower the bar for the new library without justification. "σ̂²_so's SE ratio at
  least 0.93" on `up` matches nothing in Stage 4: 4c `up` reads 1.045, and check 6 failed it from
  above.
- *Fix.* Either run 400 draws (about 44 CPU-h), or declare paired non-inferiority readings
  (new − b28b848 on the same frames) with margins and a computed pass probability of at least 0.90.
  Derive the `up` bound from Stage 4 (for example the 4c interval), or drop it.

**M6. S1: selection and the go decision use the same draws.**

- *Issue.* Readings 1 and 2 pick a setting and an arm from four settings and two arms. Go 3 and
  go 4 are then read on those same draws, which inflates the pass chance (winner's curse).
- *Fix.* Split the seed root. Choose on replicates 1,000 to 1,023 and read the go rules on a
  disjoint confirmation block, then size R for the confirmation block only.

**M7. Sections 7, 8 and 9.1: the regeneration scope is wrong if σ̂²_so becomes the default.**

- *Issue.* `default-change-plan.md` regenerates only `mtp-density-tails`, because the other MTP
  studies pass explicit or oracle learners. Part C enters through `ratio_library`, so that
  argument covers it. Part B's scope is the *route* (single moving continuous node, classifier
  route), whatever the learner. As a default it moves classifier-route rows in `longitudinal-mtp`,
  `vector-mtp`, `mtp-pricing*`, `mtp-boundaries`, `policy-point-mtp` and others: every study that
  `git grep 'ratio="classifier"' tests/studies` finds and that fits a single continuous moving
  node. It also breaks the invariant "Option defaults keep the shipped code path" unless those
  studies are regenerated in the same change.
- *Fix.* List the moved study rows in section 7, with cost, before Eric answers question 1.

**M8. S1 readings and the S1 controls: medians compared with 1 are biased by skew.**

- *Issue.* A mean-unbiased variance estimator with a right-skewed per-draw distribution has a
  median below 1. Under the oracle ratio the median of Q_so will sit below 1 (Q_so ranges
  [0.34, 1.25] on K). The control "the oracle reads Q = 1 exactly" is a tautology, because the
  denominator is the same quantity.
- *Fix.* Read Q_so against the oracle arm's own median, as `lawh-study.md` does for the curve.
  Also report a lower per-draw quantile (the 10th percentile), since coverage depends on per-draw
  shortfalls, not on medians. Replace the tautological control with oracle-ratio Q_so within MC
  error of the oracle's mean.

## Minor

1. **Section 3 "Scope", fallback.**
   - *Issue.* A non-positive σ̂²_so falls back silently to the curve that is known to be biased.
   - *Fix.* Warn when it happens, record the fallback rate in every study row, and gate S1 to S3 on
     a fallback rate of at most 1%. Say in the plan why σ̂²_so is not combined with the IC curve by
     max(), as `policy_weighted` is: a max would hide an overshooting ratio.
2. **Section 5, test 2: the law choice.**
   - *Issue.* A scale policy on a normal law gives θ̂ infinite variance (item 7 above), so "within
     Monte Carlo error" is undefined. The plan's witnesses also never make both remainder terms
     nonzero at once.
   - *Fix.*
     - Use a shift policy or a truncated dose.
     - Assert θ − θ̂ = E[(r − r̂)²S] + 2E[r̂(r − r̂)(S − Ŝ)] within MC error, with r̂ ≠ r and
       Ŝ ≠ S together (my script reproduces this to 4 decimals).
     - Add mutations: r̂ in place of r̂² in the second mean; drop the carried term.
     - Add a two-node witness where the moving node is node 1 and node 2's residual variance is
       nonzero, so that the carried term matters.
3. **Part A, guard and test.**
   - *Issue.* The guard checks the name only. A fit that names `groups` and then drops it passes,
     which is the case the `accepts_groups` docstring warns about. The test landed at 19a0852
     calls `SuperLearner.fit` directly, not through `classifier_ratio`. `grouped: groups is not
     None` would accept `np.arange(2n)`.
   - *Fix.*
     - Have `SuperLearner` record `diagnostics_.grouped` (its folds respect the codes), and have
       the route assert it after fitting.
     - In the harness, check that the codes pair the stacked copies (n/2 unique codes).
     - Add the route-level H2 smoke test the plan promises.
     - Warn when a user learner has inner CV but no `groups` (`LogisticRegressionCV`,
       `GridSearchCV`, `CalibratedClassifierCV`).
4. **Evidence that cannot be reproduced.**
   - *Issue.* `final.py`, `post.py` and `meta.py` read `*.npz` files that are not committed. The
     "Q second-order" column, the isotonic and logit-scale claims, and the P row
     ("stacked-loss sieve 0.018") cannot be recomputed. The "[probe] same signature on two
     stand-in laws when groups are withheld" claim has no file.
   - *Fix.* Commit the npz files (they are small) or per-draw summaries, and cite the source of
     each claim.
5. **Section 2, reading 1: "On B, G, L and P every stack is within a few percent of 1".**
   - *Issue.* B at 8,000 reads 0.925 to 0.931.
   - *Fix.* Say "within 8%".
6. **S1 laws.**
   - *Issue.* K, J and L are one family at three settings, and B and G (in the probe) are dropped.
   - *Fix.* Add B and G to every no-harm rule, and add the out-of-span law from M2.
7. **S3 seeds.**
   - *Issue.* Pilot replicates 0 to 3 at 8,000 were already fitted and read under the grouped
     harness (`stage6/h`).
   - *Fix.* Disclose this in `lawh-study.md`, or run S3 on fresh pilot replicates 50 to 99, which
     the phase-1 seed tree allows.
8. **Part C, tails.**
   - *Issue.* Beyond the 1% and 99% quantiles the log density is the linear spline extension plus
     the global quadratic, a parametric tail assumption. That is where `scale`'s large ratios
     live, and K's left-Gumbel component has a double-exponential upper tail that this assumption
     misses.
   - *Fix.* Report the ratio MSE in the top 5% of r separately in S1.
9. **Part C, cost.**
   - *Issue.* The probe sieve costs 150 to 535 CPU-s per draw at 8,000, while the whole H2 LTMLE
     fit costs 303 s. S1's 20 CPU-h assumes solver gains not yet shown.
   - *Fix.* Make the smoke test's 1.5× budget a declared stop before S1, and re-cost S1 from it.
10. **Section 0, missing sources.**
    - *Issue.* No citation backs the one-step form of part B.
    - *Fix.* Cite the classical von Mises (one-step) expansion of a quadratic functional, for
      example Robins, Li, Tchetgen Tchetgen and van der Vaart (2008) on higher-order influence
      functions, and Chernozhukov, Newey and Singh on automatic debiasing for Riesz-representer
      functionals. Both must be checked locally before they are cited. The derivation stands
      without them, and it checks out.

## Nits

- Rename "second-order curve" to "one-step (ratio-corrected) curve" in the plan, and later in
  `variance_source`.
- Section 3: write S as the recursion's S_k (e_k² plus the carried terms), as in
  `longitudinal-tmle.md`, rather than E[e² | A, H].
- Section 3, "What it cannot fix": "spread below the efficiency bound" means below the
  nonparametric bound, which is possible only because the oracle Q is a correct low-dimensional
  model. Say so.
- Section 1: "0.19 to 0.48 below the oracle" are per-replicate gaps; the declared margin is on
  medians. Say "per-draw".
- S1 go 4: the 0.10 margin is new and looser than law H's 0.05. State that it is a screen margin
  and that S3's margin is the binding one.

## What is right

- Part A's diagnosis is correct. The 161647e wrapper hid `groups` from `accepts_groups`. 39d4dfe
  and 19a0852 fix the logger and refuse ungrouped node-2 ensembles. The `stage6/h` table matches
  the files: grouped curves 0.685, 0.580, 0.646 and 0.707 against the oracle's 0.876, 1.063, 0.995
  and 0.946.
- No other `SuperLearner.fit` patch hides groups. The class-wide `fit` wrappers in the planner
  tests wrap scikit-learn final estimators only.
- The section 3 identity, the one-node scope and the refusal for several moving nodes are
  correct. A two-node product needs its own cross terms.
- Law H stays blind to parts B and C until the freeze, and the plan says so.

## Recommended answers to section 9

1. **σ̂²_so as the default or an option. Recommend: an option, recorded beside the default in
   every study fit. Not the default in this row.**
   - Its theory is a finite-sample bias reduction with the same asymptotic conditions and a
     remaining anticonservative bias (M1).
   - On law H with correct Q the shipped interval already over-covers slightly, and σ̂²_so would
     widen it to about 1.37 times the estimator's spread.
   - As a default it moves many registered studies (M7).
   - Revisit making it the default only if all three hold: S2 and S3 show σ̂²_so's SE ratio and
     coverage pass *with learned outcome regressions*; the contrast and covariance form (B1) is
     implemented and tested; the moved studies are listed and costed.
   - Whatever the answer, answer B3 first: the plug-in curve keeps gating law H's reading 3, and
     σ̂²_so gates only the interval claim.
2. **Part C passing only in the *selected* arm. Recommend: decline.**
   - The member is a parametric-in-h working model (M2). Selecting it by availability gives up the
     oracle inequality, and on K its MSE is 1.5 to 2.2 times the stack's.
   - If only *selected* passes, part C does not ship in this row. Record it as a candidate for a
     structured density route that has a growing history basis and its own theory.
3. **If S1 stops both parts. Recommend: agree, state the limit.**
   - Keep `scale` intervals on the classifier route `experimental` where the fitted ratio's
     effective sample size is low or its maximum is near the bound, and warn from those
     diagnostics.
   - Record in the docs that with correct outcome regressions the shipped interval was not narrow
     on law H, and that the shortfall is in efficiency.
   - Fund the structured density route only with a theory plan (rates for a conditional
     log-density sieve with a growing history basis) written before any study.
4. **Questions to add for Eric.**
   - Accept the two-claim gating of B3.
   - Accept S1's primary reading moving from Q to relative ratio MSE (B2).
   - Accept S2 at 400 draws or a paired non-inferiority design (M5).


## Note from the row's thread (after the review)

Finding 5 cites `lawh/pilot/reading.json` for H1 (SE ratio 1.11, coverage 0.96). H1's numbers there are **void**: the same logger hid H1's groups (`lawh/pilot/VOID.md`). What the old default does on law H with grouped folds is not measured, so that finding's evidence does not stand, and plan rev 2 should not lean on it. Finding 10's Q3 ("on law H the shortfall is in efficiency, not under-coverage") rests on the same void numbers.
