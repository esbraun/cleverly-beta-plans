# Codex deep review: triage

- Findings: `external-review/codex-deep-review-findings.md` (plans #522, merged 2026-11-10)
- Reviewed commit: cleverly-tmle `c632a8b6` (also `main` at triage time)
- Triage: Opus thread "Fix the Codex review findings", 2026-11-10
- Remediation plan: `external-review/codex-deep-review-remediation-plan.md`

Every probe in the findings file was rerun first-hand on `c632a8b6` with the package's own venv
(Python 3.13). All seven reproduce to the printed digits. Each verdict below also rests on reading
the cited source, not on the probe alone.

| id | reviewer severity | verdict | triage severity | fix group | fixed by |
| --- | --- | --- | --- | --- | --- |
| CDR-001 | S1 | confirmed, and wider than reported (the tilted point estimate is an untargeted plug-in too) | S1 | A | A1 cleverly-tmle #603 (merged 2026-11-10: off-MAR intervals withheld, false claim removed); A2 cleverly-tmle #610 (merged 2026-11-11: targeted tilt TMLE with its own influence curve, intervals licensed by the registered study missingness-tilt-inference; other configurations read descriptive) |
| CDR-002 | S2 | confirmed | S3 | C | cleverly-tmle #605 |
| CDR-003 | S2 | confirmed | S2 | D | cleverly-tmle #602 (merged 2026-11-10) |
| CDR-004 | S2 | confirmed | S3 | C | cleverly-tmle #605 |
| CDR-005 | S2 | confirmed | S2 | B | cleverly-tmle #607 |
| CDR-006 | S3 | confirmed | S3 | C | cleverly-tmle #605 |
| CDR-007 | S3 | confirmed | S3 | C | cleverly-tmle #605 |
| Q1 | question | not a defect; the docstring is false and the independence should be tested | S4 | C | cleverly-tmle #605 |
| CDR-008 | S4 | confirmed by reading `transform_estimate` on main 3fa0ff10: its `make_estimate` call omits `support=`, so the transformed estimate reads unclassified (added 2026-11-11; it came with the recheck and missed this table) | S4 | Fix-1 (PRIORITIES.md) | cleverly-tmle #611 (merged 2026-11-11) |
| Q2 | question | a wording fault, not a defect: `how-to-read.md` states the replication monotonicity without its fixed-summary condition (added 2026-11-11) | S4 | Fix-1 (PRIORITIES.md) | cleverly-tmle #611 (merged 2026-11-11) |

No finding was rejected.

Every fix in this table shipped in cleverly 0.2.3 (tag `v0.2.3`, release commit dbe07b1c, 2026-11-11).

#611 also fixed a defect its implementation review found next to CDR-008: a repeated fit whose
draws differ in a parameter status (a constant node or a failed OAT arm stack in one draw) kept
each draw's own support record when the status was restamped, so under a row whose point and
Wald records differ the median refused the fit. Both precedent rules in
`cleverly.inference.influence` now restamp the record with the status.

## Release 0.2.2

Every confirmed defect is present in 0.2.0 and 0.2.1, so releasing 0.2.2 does not add one, and
holding it would protect no user. The coordinator was told this at triage start. The fixes ship
in 0.2.3.

## Per finding

### CDR-001: missingness-tilt intervals reuse the MAR standard error

Confirmed. `missingness.py:603-617` takes `estimate.plugin_std_error`, the MAR influence-curve
standard error, and centres a Wald interval on the tilted point at every gamma. The module
docstring (lines 52-57) and `vocabulary.py` `tilt_interval` say this "describes sampling
uncertainty at a fixed gamma". That claim is false: the tilted functional
`E_W[pi_a Q_a + (1 - pi_a) expit(logit Q_a + gamma)]` has its own influence function, whose
outcome residual is weighted by `kappa = pi + (1 - pi) h(1 - h) / (Q(1 - Q))` and which gains a
response-mechanism term `(Q - h)(Delta - pi)`. Both vanish or reduce to the MAR curve only at
gamma = 0.

Independent check, beyond the reviewer's delta-method algebra: a 200,000-replicate Monte Carlo of
the reviewer's law (n_a = 5000, q = 0.1, pi = 0.3, gamma = 2) gives a sampling SD of 0.01742 for
the shipped plug-in, against the delta-method 0.01739 and the reported 0.00775.

Wider than reported: the tilted point estimate is a plug-in of the MAR-targeted `Q*` and the
untargeted `pi`. `Q*` solves the MAR score, not the tilted one, and `pi` is never targeted, so
with data-adaptive learners the tilted point carries a first-order bias term
`P_0 D_gamma(Q*, pi_hat)` that does not vanish at gamma != 0. The fix therefore targets each
tilted parameter rather than only replacing its standard error.

`tipping_gamma(use_ci=True)` follows the same wrong limit, and the plot draws it with a
"95% confidence interval" legend. The stored outputs of `plots.ipynb` and
`survey-nonresponse.ipynb` repeat the claim. No registered study covers the tilt, so no study
artifact is wrong; there is simply no evidence row for these intervals.

The other targets (ratios, natural course, PAR, PAF, regime mean, MSM coefficient) already publish
`plugin_` diagnostic spreads off gamma = 0 and claim no interval. They are honest as published.

### CDR-002: SuperLearner refit keeps the multiclass state

Confirmed. `_fit_one_vs_rest` sets `one_vs_rest_` and `classes_by_fit_`; the binary branch never
clears them, and `is_multiclass` is `hasattr(self, "one_vs_rest_")`. Triage severity S3 rather
than S2: every nuisance fit goes through `fit_on_rows` -> `fit_learner`, which fits a clone by
default (`learners/_fitting.py`, `copy=True`), so no TMLE fit can reach the stale state. Only a
user who refits one public `SuperLearner` object across problems is affected, and the result is
silently wrong for them.

### CDR-003: full competing-risk cells lose the cause proportions

Confirmed. `HazardState.from_hazards` computes `log(lam) - log(1 - sum(lam))`; in a full cell the
reference is `log(0)`, every positive cause becomes `+inf`, and the clip sends all of them to the
same upper bound. `__post_init__` then splits the event equally among the causes. The one-step
walk converges from that wrong start to cause risks 0.32 and 0.68 where both truths are 0.5. A
single-cause full cell is unaffected (one cause takes the whole event whatever its logit), which
is why `tests/unit/test_hazard_full_cells.py` passes. Whether any registered competing-risk study
draw contains a multi-cause full cell is not yet known; the fix group measures it.

Fixed by cleverly-tmle #602 (merged 2026-11-10). Full cells and units with no event mass left
take the largest cause at the upper clip (`softmax_logits`); the `_newton` fallback reads full
cells over the causes; the upper clip shifts all of a unit's cause logits by one constant
(`clip_logits`, agreed with the planning thread as an addition to plan step D1). One cause is
unchanged bit for bit. A sampled shadow comparison of every hazard-model registered study (old
and new state on every `from_hazards`, `moved` and `_newton` call) found no changed hazard, so no
study was regenerated; the counts are in the PR body.

### CDR-004: `DoseResponseResult.estimate` matches by default `np.isclose`

Confirmed. Default `rtol=1e-5` lets any two doses or bandwidths within a relative 1e-5 match, and
the first declared pair wins. Triage severity S3: it needs doses or bandwidths within that
relative distance, which is unusual, but the wrong estimate comes back with no warning.

### CDR-005: nonlinear MSM solve accepts a non-global stationary point

Confirmed. `solve_projection` starts Newton at zero and stops on the relative score; the
least-squares objective under a logit or log link is not convex, and the reviewer's eight-arm
law has a converged stationary point whose loss (0.05336) exceeds that of an explicit competitor
(0.04414). The module and `msm-projections.md` define the target as the global argmin, so the
reported coefficient is not the declared estimand. Identity links are unaffected. The remedy
changes how a linked projection is defined, so it went to Eric as a decision (see the plan).

Fixed by cleverly-tmle #607 (merged 2026-11-11), on Eric's choice of the quasi-likelihood
projection. A linked projection now minimises the link's cumulant loss
$\sum_a h\{B(\eta) - \bar Q_a\eta\}$, which is strictly convex on a full-rank design
(Rosenblum and van der Laan 2010, eq. 14; Petersen et al. 2014, eq. 5; read first-hand in
`cdr-005-sources.md`). The clever covariate is $h\varphi/g$ under every link, so the
fluctuation and projection alternation is gone, and separation reports non-convergence.
`tests/unit/test_msm_quasi_likelihood.py` pins the reviewer's law. Three studies were
regenerated. The cross-fitted longitudinal MSM study passes 41/41 and SDR passes 57/59; its two
reds are unchanged and already owned. The stratified incremental MSM study passes 130/131:
`logit_v1_a` turned green with no gate changed, and `logit_v2_a` stays red under
`X8-logit-small-stratum`.

### CDR-006: missingness curve joins points in input order

Confirmed. Neither `_tilt_payload` nor `plotting/_sensitivity.py` sorts by gamma; `_points` joins
them in the order given.

### CDR-007: unconditional oracle claim for normalised NNLS

Confirmed. `_solve_nnls` solves NNLS without the sum-to-one constraint and then divides by the
sum, which is R's `method.NNLS` heuristic. On the reviewer's two-point law it puts all weight on
the candidate with CV risk 2.5 rather than the one with 0.005, and the gap does not shrink with
n. The module docstring promises the oracle property for the ensemble without qualification.
`nnloglik` is already solved on the simplex (SLSQP with the equality constraint), so it is not
affected, except that its failure fallback is the normalised NNLS.

### Q1: the dose-response truth module imports the shipped kernel

Not a defect in any number: the reviewer recomputed three truths independently to 7e-16. The
module docstring's sentence "The implementation never enters this module" is false, though, and
the truth instrument's independence is untested. Group C corrects the sentence and adds a unit
test that recomputes the committed truths with an independently written kernel.
