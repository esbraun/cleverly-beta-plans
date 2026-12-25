_Independent plan review, 2026-12-25 (UTC). Row X328, plan rev 3 at plans commit `a82262db1`, read against cleverly-tmle commit `eccc61e2`. The text below is unedited._

**Verdict — amend before implementation.**

**2 blockers, 4 major findings, 1 minor finding.**

The proposed caps would withdraw several demonstrably bad licenses. The evidence does not establish that the retained licenses satisfy the plan’s own feasibility criterion. I would keep the registry change, narrow its scientific claim, and amend the acceptance tests.

## Findings

### 1. Blocker — The proposed cap does not control the studied learner’s drift

**Sections 1, 2, 2a and 9 — `plan.md:64–65,82–90,111,176–178`**

The plan correctly identifies the problem with pairwise products, then treats the feasibility question as settled despite it.

For the tilt’s studied outcome design, including the intercept, \(d=(p+1)(p+2)/2\). I calculated the following using the proposed cap of .004.

| n | p | p²/n | d/√n | Observed drift, SE |
|---:|---:|---:|---:|---:|
| 1,000 | 2 | .004 | .190 | .0321 |
| 4,000 | 4 | .004 | .237 | .0417 |
| 50,000 | 14 | .00392 | .537 | .0955 |
| 100,000 | 20 | .004 | .730 | Unmeasured |
| 10,000,000 | 200 | .004 | 6.420 | Unmeasured |

The first and third drift estimates differ by .0634 SE, with approximate independent Monte Carlo error .0052 SE. The drift has already increased substantially inside the cap.

More fundamentally, the rows have no upper sample-size bound. Along their boundary, \(d/\sqrt n\) diverges. Even the study’s own learner eventually violates the claimed protection. The 100,000-row stopping horizon leaves this route open.

The oracle argument at `plan.md:90` does not resolve this. Oracle nuisances remove the error that generates the drift. They do not establish how much the proposed restriction removes while retaining the fitted learner and its safeguards.

**Confidence — high.**

**Smallest fix:** Add an `n_max` to rows whose studied design grows quadratically, or use a restriction that controls that design’s growth. Otherwise explicitly limit the claim to withdrawing selected licenses and remove the assertion that feasibility has been established for arbitrary sample sizes.

### 2. Blocker — The stopping rule cannot be evaluated from the available evidence

**Sections 2a, 4 and 5 — `plan.md:90,111,122–139`**

The plan says to stop if drift increases beyond Monte Carlo error for a proportional-width learner, or crosses specified thresholds for the studied pairwise learner. The supplied tables cannot make those decisions.

I filtered `evidence/drift.csv` using the proposed caps. The complete set of retained probe configurations is:

| Probe | Retained (n, p) |
|---|---|
| Optimal rule, main terms | (2,000, 2), (8,000, 4), (20,000, 6) |
| Tilt, pairwise | (1,000, 2), (4,000, 4), (50,000, 14) |
| Other OVB, pairwise | (20,000, 6) |

There is no retained main-terms tilt comparison, no retained in-sample OVB comparison, no pairwise OVB cell baseline, and no measurement at 100,000. Neither PIT instrument has a stopping criterion expressed in its own outcome, rejection probability.

Moreover, the optimal probe measures drift of the **point estimate**. Its upper-limit drift is explicitly replaced by missing values in `evidence/summarize.py:27–30`. The registered upper target includes the estimated scale, whose error is absent from that drift measurement.

The proposed unit tests can all pass even if the scientific stopping condition has already been met.

**Confidence — high.**

**Smallest fix:** Specify a pre-implementation evidence gate with matched cell and boundary configurations, the actual endpoint or test statistic, Monte Carlo uncertainty, and a decision for missing or inconclusive comparisons. Alternatively, remove the untested stopping claims and present the change as a conservative scope restriction.

### 3. Major — The margin assumption does not imply the stated quadratic regret bound

**Section 2 — `plan.md:73–77`**

Bounded density of the blip at zero by itself does not imply regret of order squared \(L_2\) prediction error.

Consider \(b\sim U[-1,1]\), with \(\hat b=-b\) for \(|b|\leq\epsilon\) and \(\hat b=b\) elsewhere. The density is bounded and the true rule has no ties of positive probability.

Hand calculation gives

\[
R=E[|b|1\{\hat d\ne d_0\}]=\epsilon^2/2,
\qquad
\|\hat b-b\|_2^2=4\epsilon^3/3.
\]

At \(\epsilon=.01\), regret is .00005 and squared error is .000001333. Their ratio is 37.5 and diverges as \(\epsilon\) decreases.

The parametric probe can still exhibit the reported rate. The stated assumptions do not establish it generally.

**Confidence — high.**

**Smallest fix:** State an appropriate uniform or conditional prediction-error assumption near the decision boundary, together with the parametric regularity and overlap conditions. Restrict the \(d/n\) conclusion to those conditions.

### 4. Major — The PIT argument neither describes the implemented statistic nor demonstrates failure inside the old scope

**Sections 0, 1 and 2 — `plan.md:27,32,46–49,59,78`**

The old global censored PIT cap is .0015 (`src/cleverly/validation/_interpretation.py:2414–2415`). The two adverse probe configurations have

- \(45/2000=.0225\), fifteen times the existing cap.
- \(90/8000=.01125\), 7.5 times the existing cap.

Both already receive descriptive readings. The only probe inside the old scope is the original three-column cell. Thus these data establish a problem with unrestricted dimensionality, but do not establish an existing false license.

The theory also replaces the implemented test with an empirical CDF comparison. `src/cleverly/survival/_pit.py:3–29,246–290` uses interval masses, merged bins, null-centered covariance, a pseudoinverse and rank-based degrees of freedom. Path readings can aggregate gaps by unit. Cross-fitting alone does not make the first-order fitted-curve contribution vanish conditional on the training samples.

For example, the proposed restriction changes a censored PIT fit at \(n=20,000,p=30\) from eligible to descriptive. Its \(p^2/n=.045\), compared with 1.0125 in both adverse probes. The latter are 22.5 times farther out on the proposed axis.

**Confidence — high.**

**Smallest fix:** Describe the PIT restriction as precautionary unless a derivation for the implemented statistic or evidence inside the old scope supports the stronger claim. Give global PIT its own rejection-rate gate. Keep local and per-step exemptions conditional on evidence specific to those tests.

### 5. Major — The proposed boundary and end-to-end tests have conflicting or confounded expectations

**Section 4 — `plan.md:126–135`**

Three concrete problems emerged.

- **Continuous-time path cells.** The survival and censoring rows have `n_min` of 4,000 and 8,000 respectively (`src/cleverly/validation/_interpretation.py:2619–2629,2649–2658`). Their 2,000-row size cell cannot remain licensed. Its \(p^2/n=.0045\) also exceeds both proposed caps. The assertion that every cell stays licensed is impossible.
- **Robustness value.** Its default null is zero and it resolves the strength required to reach that null (`src/cleverly/sensitivity/omitted_variable.py:1878–1887,5001–5017,5148–5152`). I integrated the S7 law over 10,000 midpoint values of \(W_1\sim U[-1,1]\) and both equally likely values of \(W_2\). I obtained optimal value .57711, residual variance .22731, and learned-rule second moment 1.88419. At the largest studied multiplier \(\sqrt{.075}=.27386\), the lower-end shift is only .17923. The lower endpoint remains about .398 before its sampling margin. Default-null robustness is therefore already outside the strength license even with four covariates.
- **Tipping gamma.** Its default search is \([-8,8]\), while the licensed range is \([-1,2]\) (`src/cleverly/sensitivity/missingness.py:1883–1889,1943–1946`). A search returning no crossing already fails the range condition. A crossing at zero makes no nonzero tilt claim.

**Confidence — high.**

**Smallest fix:** Require preservation of previously licensed configurations, and test containment separately for size and power cells. Choose an explicit nearby robustness null and a bounded tipping search with a verified nonzero claim. Assert that each control is licensed before changing \(p\).

### 6. Major — Some exemption arguments are stronger than the evidence supports

**Sections 0 and 1 — `plan.md:25–26,53–61`**

The plan exempts several rows because a product of nuisance errors supposedly has mean zero under correct parametric specification. Correct specification alone does not imply that identity. For two centered estimation errors \(U,V\), \(E[UV]=\operatorname{Cov}(U,V)\). If both equal a common error with variance \(p/n\), their product has mean \(p/n\).

The marginal-bound exemption has a separate evidentiary problem. `tests/studies/marginal_bound_coverage.py:47–50` attributes the recorded outward bias to estimation of a quantile. It compares two sample sizes with a fixed 20-column design (`tests/studies/marginal_bound_law.py:3–5`). It does not establish the sign of every growing-dimensional remainder.

The existing reassignment theory already recognizes that a valid pipeline’s product error can grow in standard-error units (`src/cleverly/validation/_interpretation.py:3584–3588`).

**Confidence — high on the missing justification, medium on whether an additional row needs a cap.**

**Smallest fix:** Distinguish proven cancellation, empirical evidence, and unassessed cases in the exemption table. Supply the needed conditional orthogonality argument for each claimed cancellation. Leave existing labels unchanged where the evidence is inconclusive, with the uncertainty recorded.

### 7. Minor — The descriptive-note change needs additional reporting routes

**Sections 2a, 3 and 6 — `plan.md:92–106,118,145–151`**

A new mismatch comparison will propagate the license decision, but the proposed human-readable explanation has separate consumers that the implementation list does not identify.

- `src/cleverly/sensitivity/_summaries.py:1423–1439` groups all absent `studied` entries into a generic note.
- `src/cleverly/assessment.py:6073–6081,6128–6139` independently supplies a generic tipping qualification.
- `src/cleverly/plotting/_sensitivity.py:77–83` subsets stored evidence by estimand.
- `src/cleverly/assessment.py:6017–6070` summarizes the tilt’s point movements without displaying its interval qualification.
- `src/cleverly/survival/diagnostics.py:614–645` exposes global PIT through `nuisance_report().calibration` as well as the direct PIT API.

For the proposed \(n=5,000,p=10\) tilt witness, `studied_tilts` returns `None`. That value alone cannot distinguish the new cause from unsupported folds, weighting or another scope mismatch.

**Confidence — high.**

**Smallest fix:** Preserve a structured covariate-only mismatch through the stored tilt and tipping claim. Test the summary, selected-estimand plot, combined assessment and nested PIT report. Check that multiple simultaneous mismatches do not receive a misleading covariate-only explanation.

## Checks with no finding

- **Cap arithmetic and rounding.** The table’s principal integer limits are correct. Python confirms `(3/2000)**2*2000` is `0.0045000000000000005`. Relative slack is justified.
- **Optimal-rule target.** The probe uses the true optimal value and the known-mechanism supremum for the upper endpoint, consistent with `tests/studies/_learned_rule_ovb_limits_law.py:309–316,781–789`.
- **Tilt influence curve and curvature.** The sign of the leading squared-error term agrees with the supplied influence curve for the stated arm mean. The reported gamma-2 drifts and coverage figures match the CSV.
- **Coverage arithmetic.** Normal displacement of .3 SE gives two-sided coverage .93963. Displacement of .0955 gives .94895. The observed .9276 at 428 draws is concerning but insufficient by itself to declare failure. The exact nominal binomial probability of at least 31 misses is .0266.
- **Registry routing.** The existing scope machinery carries the comparison through stacked and fold-evaluated fits, split means, supported contrasts, weighted tilt rows, and the bound and standalone robustness readings. Cluster exclusions, unsupported repeats, missing inference, unreadable configurations and refit-variance refusals remain upstream safeguards. I found no additional numerical estimator change required.
- **Study preservation.** A strictly narrowing label change can leave registered numerical results untouched. I found no basis for requiring a rerun of registered studies solely because of that change.

## What I could not check

No implementation exists to verify serialization, actual printed notes, floating-point identity of before-and-after estimates, or live refusal behavior. The supplied summaries lack raw draws, paired Monte Carlo covariance, and several boundary comparisons needed for the stopping rule.

I used only the permitted local material and short standard-library calculations. I ran no test suite or study, made no changes, and encountered no sandbox refusal.