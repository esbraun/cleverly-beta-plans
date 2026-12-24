Merge after fixes. 0 blockers, 0 majors, 1 minor, 0 nits.

# X314 predictive implementation review

Reviewed library `e8935ffeb594..0dafdaecabe2dc6bfa5e21c9693a8d80cdb9e270` against [sizing rev 2](sizing.md), [extension](extension.md) and [plan §5](plan.md) at plans `e30b3b1d05dc`. Static review only. I used no extension data and ran no tests or studies. Complete-record verification and D/Dprimary equivalence are separate prerequisites. This review clears neither registration nor the interpretation of actual pilots.

## Verified, no finding

- The CLI reads a digest-pinned summary with the fields produced by the extension driver, confirmation and metrics modules. Fresh D and W replace only their original counterparts. The pool and historical power projection stay out of the binding calculation. Serialization rejects nonfinite output and exclusive creation protects existing results.
- At 400 the yield set is empty. At 4,400 the subset starts at 4,373. For the test's 6,380 eligible W EY1 reports, the conditional coverage model uses 6,061 of 6,380 and the yield model uses 6,380 of 6,400. The same admitted denominator determines both tails of each coverage miss. The exact endpoint comparisons, strict negative control, direct predictive sums and fixed-rate tails match the design.
- The eight D/W pairs preserve the target, group and statistic. The pooled variance agrees with the posterior precision calculation in the tests. The floor applies to both pilot and future uncertainty, while only future sampling uncertainty scales the bootstrap critical value. Interior monotonicity, exterior enumeration, the two order sums and the fixed-boundary limit agree with rev 2.
- Primary means and biases use the original scale, with fresh D for binding predictions and the separate stream for plug-in and separate sensitivities. The fixed controls, conditional activation qualification, 47 legs and four resample charges survive aggregation. The ladder stops at the first simultaneous pass and retains the ceiling and both limits when none passes.
- The new `tests/tiers.py:133` entry belongs in ONCE because the tests check study design arithmetic. It leaves all library behavior checks and thresholds intact. The omitted-leg, denominator, scale, pairing, dispersion, grid and search witnesses exercise distinct failures. The actual-data minimum still needs pinning when inputs are available.
- The ceiling entails fewer than 5,150 admitted coverage denominators across all 50 steps since passing permits fewer than 1% nonlabels. Four distinct predictive subset streams therefore need at most about 412 million vectorized PMF evaluations before reuse, an intentionally loose upper bound. Caches reuse scalar tails and cutoffs across modes, with transient arrays of at most 20,001 entries per tail. The unit fixture shares identical counts and the forced ceiling test stubs projection. No runtime blocker is apparent. These are operation counts, without measured timings.

## Finding

**P1, minor.** `tests/studies/drtmle_sparse_support_predictive.py:582–659` and `tests/unit/test_drtmle_sparse_predictive.py:468`. Tests enter through `search` or lower helpers. A change to the raw digest check, summary block selection, diagnostics transfer or exclusive output mode could pass all of them. Add a small synthetic CLI round trip using a temporary summary with distinct original, fresh and pooled D/W values. Stub the costly search while asserting the selected inputs. Check the digest and flags in the written JSON, refusal on a wrong digest and preservation of an existing output.

## Remediation

| Finding | Fix |
| --- | --- |
| P1 | Library fc4b3f216c0 adds a synthetic CLI round trip with the search stubbed, including refusal on digest mismatch, fresh selection, diagnostic flags and overwrite protection. Static checks passed. Runtime pending on GCP. |

Separate prerequisite 05a2a45c604 compares D and Dprimary and the original reporting scale against the performance routine.
