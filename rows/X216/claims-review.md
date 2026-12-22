# X216 statistical-claim review

**Pass.** 0 blockers, 0 majors, 0 minors, 1 optional nit. Separate review under
guide/step-prompts.md §11 item 3, against scope.md and plan rev 2, library
e016075d85e...8c56abdf06c. I reviewed the five changed technical-reference pages
and support messages, grouped the committed performance-tests.csv and properties.csv
by arm, parameter, role, count and verdict, and inspected the declarations and CI
checks. No studies or pytest runs.

## Evidence and scope

* **T21.** In tests/canonical/lmtp_shift, each of Python and R passed 5/5 primary
  checks at 800 draws. The outputs are the natural mean, +0.25 uncapped and +0.5
  capped at 3 means, and each shift minus natural. Python used the known density
  in sample on 320 bins at n = 2,000. The conditional mean with curvature 0.15
  is in the span of both outcome designs, including squared dose. See
  tests/studies/canonical_shift_policies.py:32–51,111–136,221–246,
  tests/canonical/lmtp_shift/run_study.R:13–34 and datasets/synthetic.py
  shift_dgp. Only the capped contrast had separate interval calibration, one
  positive and one control at 4,000 draws, both passing their own rules.
  The both-correct fit uses 20 bins. Dropping the cap is a separate wrong-policy
  control, giving no interval assurance for +0.5 uncapped on T21. See
  tests/studies/shift_policy_properties.py:59–60,89–112,190–200,273–279.
* **Learned density.** In tests/canonical/point_shift_learned_density,
  crossfit_learned passed 7/7 primaries at 1,200 draws. Natural, +0.5 and +1
  uncapped and +0.5 capped at 5 give four means and three natural-reference
  differences. Only those differences enter calibration, with three positives
  and six controls (shrunken SE and added noise per difference), all passing at
  19,600 draws. See tests/studies/_point_shift_learned_density_law.py:69–180
  and point_shift_learned_density_properties.py:1–8,106–127,189–216.
  The quadratic outcome, regularized booster, three folds, declared bounds and
  n = 3,000 describe the study. In-sample learned +1 contrast coverage 0.8967
  and SE ratio 0.8025 fail the overall primary check. Cross-fitted values are
  0.9583 and 1.0382. The 3.91 default-booster ratio belongs to a separate
  60-seed probe (reviews/notebook-review/probes/iv-n3/summary_ic.log and
  investigations/iv-n3.md under the same review). No learner certification.
* **CI.** tests/unit/test_method_evidence.py checks manifest hashes and recomputes
  published summaries and failure accounting. test_point_shift_learned_density_design.py
  checks arm, cells, reading, bins and registration. test_policy_map_label.py
  compares the pair record to declarations and exercises changed caps, near misses,
  two folds, mixed maps, means alone, references, warnings and fit-wide status.
  These checks address different questions. No measured result changes or rerun
  trigger arose from the classification edits.

## Theory and boundaries

A capped shift retains A when A + delta exceeds the cap. Its inverse branches
have unit absolute Jacobian, but changing the cap can change the branches that
contribute to the induced density. No interpolation or raw-dose threshold follows.
See point-treatment-tmle.md under Modified treatment policies and the learned law
module lines 35–43. In src/cleverly/targets/builtin.py:690–708,932–939 reversing
a comparison negates the estimate and influence curve. The same Wald SE then
gives the reflected interval with identical pointwise coverage. This needs no
new study. Two identities have zero difference and zero curve. Two active means
do not supply coverage evidence for their difference.

src/cleverly/_support_rows.py:707–759,773–814,3293–3396 and _support.py:4603–4651
agree with the docs. T21 has no 320-bin gate. The learned row requires 40 core
bins and stacked cross-fitting, with no three-fold gate. Existing outcome and
bounds conditions remain. Only these two rows receive fixed pairs. The six
tuning and two two-phase shift rows retain their map restrictions, including
inspection of returned fitted maps where applicable. T22 exercises the other
map types (tests/studies/canonical_policy_point_mtp.py:175–190). A single gap
affects the whole fit while retaining its row. Extrapolation is checked separately
in interventions/policy.py:5902–5939. No finding on these claims.

## Optional wording

Nit at docs/technical-reference/point-treatment-tmle.md:3239–3241. The retained
phrase ending “in sample 0.9570” follows both coverage and SE ratio. Naming it
“the in-sample exact-density SE ratio was 0.9570” would remove ambiguity.
The oracle +1 contrast coverage was 0.9442. The ratio itself is correct.
