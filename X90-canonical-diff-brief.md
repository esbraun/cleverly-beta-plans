# X90 canonical comparison brief (local session)

Eric 2026-11-09: "make sure to review the paper and how the canonical method is implemented and
close differences". Cloud cannot read arXiv or the atmle repo, so this read runs on Eric's machine.
Model: Opus 5.5, effort medium. Read-only on code; write one file. Report to thread if3miw.

## Read

1. The paper: van der Laan, Qiu, Tarp, van der Laan, J. Causal Inference 14(1):20240025,
   doi 10.1515/jci-2024-0025 (journal PDF if reachable) and arXiv:2405.07186v2. Note where the
   journal text differs from v2 (this repo cites v2 locators).
2. The canonical implementation: R package atmle (github.com/tq21/atmle), at pinned commit
   845280889d2fb7d929adb494759b1588ab776f43 AND at current default-branch HEAD (note what changed
   since, incl. the `improve/convex-combo` branch).
3. Our implementation: esbraun/cleverly-tmle branch `claude/project-thread-if3miw` (HEAD 80a92e21
   or later): src/cleverly/estimators/atmle.py, _working_basis.py, atmle_result.py; plan and
   decisions in esbraun/cleverly-beta-plans branch claude/project-thread-if3miw: X90-plan.md,
   X90-progress.md, X90-sources.md (earlier reads; sections "Second read (6) atmle implementation").

## Produce `X90-canonical-diff.md` (plans repo, same branch; commit and push, never force)

A table, one row per algorithmic step, columns: step | paper (locator) | atmle @8452808 | atmle HEAD |
cleverly | differs? | effect (first order / second order / numerical / none) | recommendation
(close: match paper / match atmle / keep ours with reason).

Cover at least: data roles and fold roles in the CV form (App C) vs atmle's (atmle has no App C?);
nuisance estimation (theta, g, Pi, Q, pi; in-sample vs cross-fitted; bounds and clipping);
pseudo-outcomes and R-loss weights for tau_A and the bias tau_S / tau#; working-model dictionary
(HAL in paper/atmle vs our linear+hinge+products; which columns are unpenalized, `force_A`,
our arm-hierarchy rule); lambda choice (lambda.min vs 1se, relaxed refit vs one-step "tmle"
target_method, undersmoothing); targeting of the working-model coefficients (relaxed refit,
score equations solved); Pi targeting (clever covariate, one vs two epsilons, `target_gwt`,
stopping rule, max iterations); estimate assembly (Psi and Psi_2); variance / SE estimator in each
form (EIF used, centring, fold averaging; anything that would make CV-form SEs conservative with
flexible learners: our study cell s6_cv reads SE/empirical sd 1.16 with a SuperLearner,
n = 3,200, while the pooled form reads 0.96); missing outcomes (paper App B IPCW vs our AIPCW);
population="trial" (Psi_2) support; any defaults (n folds, grids, bounds).

End with: a ranked list of differences that change first-order behaviour or inference, and for
each the exact change cleverly should make, with the paper/atmle line it follows.

STOP after pushing; report the commit to thread if3miw via the coordinator.
