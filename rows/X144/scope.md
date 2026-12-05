# X144 Opt-in double cross-fitting for point TMLE: scope

Opened 2026-12-04 by thread "Assess paper for nuisance handling" from its assessment of McGrath
and Mukherjee, "Nuisance function tuning and sample splitting for optimally estimating a doubly
robust functional" (arXiv 2212.14857v4, read first-hand from Eric's upload: main text and
appendices A, B and K in full; proofs C to J skimmed). Eric chose to queue the row until the
no-new-rows pause (2026-12-03) lifts. Kind: code and statistical. TMLE estimators only.

## Why

- cleverly cross-fits by fitting `g` and `Qbar` on the same training folds (single splitting;
  `CrossFitting`, 10 folds). It has no double cross-fit option. `docs/development/method-benchmarking.md`
  rejects R `Crossfit` as a comparator for that reason.
- The paper (Theorems 1 and 2) finds that fitting both nuisances on the same rows adds a
  non-linearity bias of order `k_min / n`. Double splitting removes it. Under single splitting,
  the one-step reaches the minimax rate below `max(alpha, beta) = d/2` only if it undersmooths one
  nuisance and oversmooths the other (Corollary 6). Under double splitting, undersmoothing one is
  enough (Corollary 3).
- In the paper's cross-fit tables (appendix K, Tables 1, 2, 4 and 6), at prediction-optimal tuning,
  the double cross-fit one-step had lower MSE than the single cross-fit one in every regularity
  setting, at n = 300 and n = 30,000, mostly through bias. Those runs use d = 1 and Haar averaging
  learners. Whether the gain carries over to Super Learner, forest or boosted nuisances is unshown.

## What ships, if the derivation and the study pass

- An opt-in on `CrossFitting` for point TMLE (arm means and the ATE, binary or categorical arm):
  `g` and `Qbar` each fit on their own split, the targeting runs on a third, and the roles rotate
  and average. Recorded on the split plan and in provenance like the existing splits.
- Every other route refuses it and names what is missing (`IMPLEMENTATION_GAP`).
- Prediction-optimal tuning stays the default, and the user still chooses the nuisances (Eric,
  2026-11-30). Docs say that undersmoothing one nuisance is the user's lever and that its right
  degree depends on unknown smoothness.

## Gates, in order

1. Read McClean, Balakrishnan, Kennedy and Wasserman (arXiv 2403.15175) and Newey and Robins
   (arXiv 1801.09138) first-hand through the local research thread.
2. Derivation, reviewed before implementation: the TMLE targeting step, with `g` from one split
   and `Qbar` from another fitted on a third, keeps the double-split remainder and the
   influence-curve variance. If it fails, park the row with the reason.
3. Study: a law in the band where √n is achievable but prediction-tuned nuisances miss it (a
   nonzero non-linearity-bias witness), and a smooth law to measure what the smaller splits cost.
   Watch small n and rare treatment.

## Overlap

X133 (its test detects the bias this targets), X130 (learner sensitivity), CTMLE (targeted `g`
selection). Undersmoothed HAL stays out of scope (F26).
