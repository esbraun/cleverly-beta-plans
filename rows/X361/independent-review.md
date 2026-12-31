# X361 independent review of the build

Reviewed 2026-12-31: cleverly-tmle `codex/x361` at 833c0e0c (one commit on 810f4aeb), and the same change merged
with main 828d34e3, against [rev 2 of the plan](plan.md) and [the build report](build-report.md). The
reviewer wrote none of the change.

**Verdict: ready to merge. 0 blockers, 0 majors, 0 minors, 2 notes that need no repair.** The code follows the
plan's rule on every route tried. No library, test or study code was written in this review.

## The builder's three points

1. **Keep the detailed `CapabilityError`.** On a truncation curve, a changed guard, reduction or effective fold
   setting names the setting that changed and the fitted one. The generic `DataError` of plan §3 says less. Both refuse
   before any solve, and `retarget` gives the generic one for the same changes. Every changed setting in 48
   attempts (3 fits, 8 changes, 2 routes) was refused. This departs from the letter of §3 and not from its purpose.
2. **The shared assertion was rightly changed.** It counted a forest that the fit no longer trains. The new version
   still requires the adaptive reading where a forest is read (estimated probabilities, and an explicit
   empty guard), and adds the effective guard. It loses no check.
3. **The 15 changed rows are the intended ones.** Each is in sample or pooled with a flexible helper, on fits outside the
   foldwise exemption. An own comparison of 37 fits gives the same split (below).

## What was checked

| Check | Result |
| --- | --- |
| Own TMLE with own influence curve against the declared fallback: 2 and 3 arms; plain, zero weights, clusters, strong confounding | largest gap 9e-14 in an estimate, 4e-12 in a curve; the SE is 0.5 to 12 percent above the plain formula, from the library's usual corrections |
| 37 fits, base against build ([output](independent-review/build_compare.txt)) | the 28 outside the rule are identical in estimate, interval, SE, curve and label; the 9 flexible in-sample or pooled fits warn once each; with declared probabilities the in-sample ones equal `guard=()`, and the pooled ones do in the dedicated tests |
| Three fits with estimated probabilities under the rule | estimate, SE and curve bit-identical to the base; only label and warning change |
| Bootstrap of 20 draws, declared fallback | the interval equals that of `guard=()` |
| Coverage of the declared fallback, n=500, 300 draws, two laws, 20 pieces | ATE .943 to .950, arm means .920 to .953 |
| Reused fits: other declared values, observed-only fit given arm targets, plain TMLE given these nuisances | all refused |
| The builder's 14 mutations, rerun | each fails its test, then passes when restored |
| Eight mutations of the reviewer's own | seven fail a test: limit 5 for 4, no record check, no check of declared values, label read from skipped helpers, zero weights counted as rows, observed-only check, inherited declarations accepted. The eighth, dropping `lower_bound`, changes nothing: only a class without a width declaration sets it, and that class is refused earlier |
| Theory text in `theorem.md` | the mean identity, the expansion, the ratio curves and the quadratic remainder rederived; all right, with their conditions |
| Numbers in the documentation | agree with the committed draws and the two plan reviews |
| Thresholds, seeds, gates, floors | none moved. `test_no_registered_study_label_moves` passes |

After the merge with main: static tier 12,353 passed; 107 of 107 dedicated tests; 26 nearest test files pass,
except two tests that need `polars`, which the review machine lacks (they fail there on main too); Ruff clean; the
documentation builds with `-W`. mypy crashed on an untouched file on that machine, so CI decides it, as it does
`test_method_evidence.py`, which was too long to finish here.

## Notes

1. `DRTMLE(guard=(), cross_fit=False)` with a flexible helper it never trains reads `experimental`, while the
   fallback gives the same numbers and reads `supported`. Plan §3 keeps the explicit request as it was. The label errs on the
   careful side and was so before.
2. Plain `TMLE.retarget` on nuisances of a `DRTMLE(guard=())` fit worked before and now asks for a new fit. Plan §3 requires it.

## Study declaration

No study is rerun and none is new. The registered cells keep their guards: helpers there have at most four
coefficients or are trained fold by fold.

## Rerun

Set `TMLE` and `PYTHONPATH` to the checkout. `independent-review/build_own.py` (own TMLE), `build_compare.py` (37 fits),
`build_probes.py` (reused fits and changed settings), `build_mutate.sh` (one mutation per call), and
`crossfit.py out.csv t20,q20 k 500 5000 5300 [strong]` (coverage).
