# X316 independent review of G51 at visit five

2026-12-24. Closed X91 technical evidence review, designated successor within
X316. Reviewed [the audit](visit-five-audit.md) and [revision 3](g51-revision.md)
at plans `e8d554df93df` against the archives below, library main `e3862e42889`
and branch `8f693ae556ce`. Read-only source and registered artifact checks.
No fit, probe, test, study or spending. This review decides technical attribution
only. It neither speaks for a former owner nor approves product scope or a run.

## Verdict

**Accept the historical measurements and the qualified shared attribution.
Correct the public claims and repeat statistical review before clearance.**
The audit's six coverage ranges check out. There is a separate scale error in
the evidence narrative. No evidence here overturns a registered verdict.

* `src/cleverly/_support.py:228–243` and `docs/user-guide/reading-output.md:241–263`
  describe applicable passing evidence for an estimate **in a similar setup**.
  Only the simulated configurations have measured frequencies. The label can
  reach other samples and learners. It makes an evidence-applicability claim,
  stronger than just recording that some simulation passed. It does not promise
  coverage on a user's law or certify a learner. See also
  `docs/architecture-invariants.md:53–64` and `guide/science.md:33–68`.
* At both library pins the registered `tests/canonical/survival_dr_tmle/`
  artifacts agree. Grouping `performance-tests.csv` by scenario family and
  estimand reproduces all six ranges in the audit. All 18 rows name the
  corrected subject, 6,000 replicates each, all passing. The three estimands
  share each cell's draws. The two ten-fold L-S designs, exact sizes and
  visit-five targets in the audit match `tests/studies/survival_dr_tmle.py:1–41`.
  Reversing the difference reflects the same evidence. No gate here covers
  visits 1–4. Keep the historical symmetric Wald qualification, level recheck
  and distinction from later scales in the evidence page's opening paragraph.
* The shared key is deliberate. See archived X276 `97b3092:rows/X276/plan.md:60–75`,
  branch `src/cleverly/longitudinal/drift.py:1925–2019` and
  `src/cleverly/_support_rows.py:8492–8558`. For the matching fully declared
  configuration the auxiliary corrections vanish and the two guards target the
  same bounded hazard score. Stopping differs. Native hazard LTMLE was paired
  on the same draws. That supports citing G51.declared as similar-configuration
  evidence for the empty guard. **No routing defect under that interpretation.**
  Neither identical intervals nor an independent coverage pass follows. If a
  label requires the exact algorithm to pass its own gates, the empty guard
  lacks that evidence on all three declared targets. Any estimated mechanism
  takes the empty guard to native evidence. Retain the other key restrictions.

## Findings to fix within X316

1. **Blocker on main, addressed in the branch theorem.** X91 at `3f90bc5`,
   `X91-F-design.md:238–249,289–307`, explicitly requires nonbinding for
   exact cancellation. Main `docs/technical-reference/dr-tmle/theorem.md:750–773`
   loses this condition. At (4,4) the randomized assignment-retention product
   at visit five is 0.5/(1+exp(1.5))^4 below .01 and remains so nearby. A
   same-sign interior hazard perturbation only there at five in one arm leaves
   the positive survival weight times hazard error times (1−p/.01) in the
   population risk remainder. It survives differencing and can be first order
   for root-n perturbations. This refutes universal cancellation without
   diagnosing the actual fitted bias. Preserve the branch qualifications at
   lines 750–813, including estimated reductions, clipping, rates and sampling.
2. **Major, both pins.** In `docs/technical-reference/method-evidence/survival-dr-tmle.md:38–44`
   the untargeted illustration confuses draw size with standardization.
   `3f90bc5:X91-F-study-review.md:105–119` reports one 200,000-unit draw
   expressed on the **16,000** scale (about −3.7 and −3.6 SD, +0.03 for the
   difference). Correct the scale or omit the numbers. The difference checks
   inference but barely challenges targeting. Attribute that challenge to the
   arms. Also say **absolute cell mean** paired differences. The maximum over
   nine known rows is below 1.565e−6 pooled SD by `paired-difference.csv`
   and `tests/studies/survival_dr_tmle.py:394–411`. This bounds neither
   individual differences nor changes in coverage.
3. **Major, branch limits and evidence page.** Put the exact three sizes,
   designs, visit, historical scales and guard distinction into the public
   limits and corresponding evidence text. Explain that fixed bounds can
   leave persistent drift with a wrong hazard and first-order error even
   with correct pre-bound models. No fitted bound establishes negligible
   error for the estimated row. Keep stopped fits in the readings. Point users
   to nuisance validation tools and state their responsibility. Remove the
   suggestion that theory alone covers arbitrary other fits. Keep learner
   choices descriptive. The internal row docstring cannot qualify a user's
   returned label by itself.

These corrections apply under either future label policy. Retain the history
under `guide/studies.md:266–291`. No rerun reason arose. Preserve the hold on
G51 work and label changes pending the scope decision and required reviews.
If validity is required, refer all six existing targets including reflected
contrasts as possible support defects. A finite-size screen cannot establish
root-n validity or waive a withholding rule. This review does not certify
that screen. All estimated visit-five targets remain unresolved under it.
