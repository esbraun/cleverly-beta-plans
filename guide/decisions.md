# Standing decisions

Eric's decisions about the library and its studies that bind more than one row, newest first, with
the reason where it helps. A decision that became a working rule is stated in
[rules.md](rules.md) or the guide file for its subject, not here. One that applies to a single row
lives in that row's plan. When Eric changes a decision, edit its line and delete the old one in the
same plans PR.

| date | decision |
| --- | --- |
| 2026-12-21 | A study reruns only when a change is meant to fix it, or on strong reason to believe its passing result is false ("we dont rerun just if a change might move it"). In doubt, the result stands. A seeding-only change is the usual case of one that stands. Rule: [studies](studies.md#when-a-study-reruns). |
| 2026-12-21 | Compute: hosted cloud sessions first ("cloud compute > gcp"); when they take too long, the local queue, or Google Spot VMs where local would finish much later. Google is limited to USD 50 a month of real spend, and Eric is asked before any spend over it. Rules: [placement](studies.md#where-a-study-runs), [VM guide](study-vm.md#access-and-cost). |
| 2026-12-20 | Do not pay twice for a study: when several open fixes move the same study, it runs once, after they have all landed. |
| 2026-12-15 | Cluster support is strict. A clustered support row covers only fits with at least the fewest clusters its licensing cells measured, and with cluster imbalance (largest over mean, by rows and by weight, to two decimals) no greater than those cells measured. Beyond either, the label is experimental. No tolerance is argued from theory; a later study can widen a row. The library-wide floor of 40 clusters stays beneath this. |
| 2026-12-07 | The user decides how many nuisances train at once and how many CPUs each gets, and often trains one at a time on every CPU. Never assume a parallel configuration in a default, a cost statement or a benchmark. Memory that grows with a chosen `n_jobs` is a documented cost, not a defect (2026-12-15). |
| 2026-12-03 | X132's inverse-weight check reports CTMLE's collaboratively selected propensity with numbers only, no finding, as the calibration slope does; the selection reads every row's treatment and outcome, so no test level holds. CTMLE's other mechanisms are tested normally (Eric, decision card in thread "Deliver roadmap row X132"). |
| 2026-12-03 | X132's tested balance prints a null band and an exact redraw p-value for each `covariate_balance` row, not a confidence interval around the SMD (Eric, decision card in thread "Deliver roadmap row X132"): the delta-method interval rejected 6.7% of correct fits at nominal 5% at n = 2,000. |
| 2026-12-02 | X130's learner checks report a confident fail or nothing, for every outcome type: `passed` is False or None, never True, and no check prints that a nuisance pipeline is adequate. A check can show a problem; it cannot prove a nuisance valid (Eric, decision card "Show fails, never a pass" in thread "Continue X130 after part A"; supersedes the same day's "readings only for yes/no outcomes"). Docs quote the measured yes/no detection rates. |
| 2026-11-30 | Nuisance validation tools (X130 to X133) cover TMLE estimators only: `TMLE` and its presets, `CTMLE`, `DRTMLE`, `LTMLE`, `SDR`, `IPSI`, the continuous-time TMLEs, ATMLE and `MediationTMLE` (X5, once it merges). On a non-TMLE fit (`AdaptiveIPTW`, the SNMM, sequential g-computation, IPW) they refuse with `API_REDIRECTION` to a TMLE method, applying the 2026-11-14 line to these tools (Eric, decision card in thread "Plan and build nuisance validation tools"). The parametric g-formula takes only fixed nuisances, so the tools have nothing to read there. |
| 2026-11-30 | Nuisance estimators belong to the user: "bring your own nuisance estimator, own the validation of your nuisance estimator, and provide the user tools needed for validation". The library does not track, certify, pin or maintain nuisance learners. The working standard, with what may still read a learner, is [the nuisance standard](science.md#the-nuisance-standard); the study side is [nuisances in estimator studies](studies.md#nuisances-in-estimator-studies). Analysis behind it: `git show a1bbc9b8:guide/x129-assessment.md` and `:guide/x129-plan.md`. |
| 2026-11-30 | X130's learned plasmode is withdrawn from Part A: a pilot read a misspecified pipeline as adequate on a binary-outcome law. Part A ships the other tools; the redesign is Part A3, which must pass a separating pilot before any study ([X130 plan](learner-assessment/plan.md), rev 27). |
| 2026-11-29 | PyTorch learners expose the torch object at two levels: high-level parameters for initialization, training and inference, and low-level access to the module, optimizer and training loop. |
| 2026-11-26 | Every new tutorial joins one topic page under `docs/examples/topics/` and that topic's list in `docs/examples/index.md` (topic navigation, cleverly-tmle #864); `tests/unit/test_examples_navigation.py` enforces it. |
| 2026-11-25 | Example notebooks keep the main-path word limit (2,000 words; 2,600 for the four multi-analysis pages). A notebook over it is trimmed, and new checks and analyses go after its "Go deeper" heading (decision card in thread "Audit docs and add priority roadmap rows"). |
| 2026-11-14 | No new work extends a non-TMLE estimator (sequential g-computation, IPW, the parametric g-formula, the structural nested mean model) unless a TMLE row needs it as an auxiliary: "we dont need non tmle methods to add". X71, X72, X73, X74, F35 and F36 left the roadmap; their refusals redirect to `LTMLE`, `SDR` or `IPSI`. |
| 2026-11-12 | Pointwise Wald intervals for every unclustered binary-outcome mean and difference default to the range-logit scale (the default band's map), library-wide, not only in small strata (Fix-3 decision E1; `git show 6019021:rows/Fix-3/plan.md` 8.9). |
| 2026-11-11 | From the causaltune review (X97): adopt none of its selection scores (energy distance, CODEC, Frobenius, BITE, policy risk; ERUPT, Qini and the R-score are already covered by TMLE forms), and do not add cross-validated selection of CATE learners by a DR or EP risk: no published theorem covers it and benchmarks find it unreliable (`rows/X97/sources.md`, now archived: see `archive/INDEX.md`). |
| 2026-11-09 | One thread per new tutorial. New tutorials follow "Which checks a page runs" in `docs/development/example-notebooks.md`. |
| 2026-11-08 | CI must stay under 1.5 hours, and its checks must stay meaningful. |
| 2026-11-07 | Deep-learning methods use PyTorch through the optional extra `cleverly[torch]`, imported lazily; no lightning, pycox or optuna. |
| 2026-11-05 | HAL is out of scope for this repo. No basis-learner row; the `hapc` requirement is dropped. |
| 2026-11-05 | Eric does not want a local copy of the JCI PDF; do not ask again. |
| 2026-11-04 | No "alpha" or "beta" wording in README or docs; the 0.x version is enough. Releases are v0.2.N. |
| 2026-10-30 | Example titles read "<plain subject>: <method>", under their sidebar section. |
| 2026-10-23 | Notebooks run their refit cells in the slow test tier. |
| 2026-10-15 | Every estimate carries a support label, supported or experimental, with no opt-in. The standard is `SupportRows` in `src/cleverly/_support_rows.py`. |
| standing | Keep the tag `rm18-slopes-declaration`; it marks the RM18 slopes pre-registration. |
