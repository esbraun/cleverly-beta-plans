# X158-F6 fix plan: a dose-curve fluctuation whose plug-in needs only the EIF's moments

Rev 1, 2026-12-07. Status: draft, for plan review 1. Finding:
[X158-F6](../../../../external-review/library-audit-2026-12-06/findings/X158-F6.md). Evidence:
the declared A1 study (`../../studies/A1-plan.md` Rev 9, results `../../studies/a1/results/`) and
the pilot `pilots/p01_candidates.py` (reading `pilots/reading-p01.txt`). Pinned cleverly-tmle
`192fddd6`.

## Problem

`target_pair` (`src/cleverly/dose_response.py:579-642`) fits
`logit Q_eps(a, W) = logit Q(a, W) + eps H(a, W)`, `H = w(a) / g(a | W)`, on the observed rows and
reads the plug-in at the quadrature nodes. Expanding at `Q` (oracle nuisances, so the only error is
the targeting step), with `s2 = Q(1 - Q)`:

    psi_TMLE - psi_OS(Q) = eps * Pn{ E[H^2 s2 | W] - H(A, W)^2 s2(A, W) } + O(eps^2),
    eps = Pn[H (Y - Q)] / Pn[H^2 s2].

`E[H^2 s2 | W] = int w(a)^2 s2 / g(a | W) da` is what the nodes compute; `H(A)^2 s2` is what the
rows hold. Their centred difference has variance driven by `E[H^4] = E int w^4 s2^2 / g^3 da`. The
one-step needs only `E[H^2] = E int w^2 / g da` (the EIF variance). On the alarm law `E[H^4]` is
infinite while `E[H^2]` is finite, so the "second-order" term is not second order: the TMLE is not
asymptotically linear there, and the A1 gap persists as n doubles (G3). On the registered law
`E[H^4]` is finite but large at population Kish 30 to 75, which gives the 0.887 to 0.921 readings.

## The fix: the weighted fluctuation

Fit `logit Q_eps(a, W) = logit Q(a, W) + eps w(a)` with observation weights `omega_i / g(A_i | W_i)`
(the "weighted" or "IPW-in-the-weights" TMLE; Robins et al. 2007, Stitelman, De Gruttola and van
der Laan 2012, Rotnitzky et al. 2012; to be read first-hand, see Sources). Its score is
`Pn[omega (w(A) / g) (Y - Q_eps)] = 0`, the same EIF score, so it is a TMLE of the same parameter
with the same influence curve. Its plug-in shift at the nodes is `eps * w(a_k)`, bounded, and

    psi_wTMLE - psi_OS(Q) = eps~ * Pn{ E[(w^2 / g) s2 | W] - (w^2 / g)(A) s2(A) } + O(eps~^2),

whose centred term has variance `E int w^4 s2^2 / g da <= max(w)^2 E[H^2]`: finite whenever the EIF
variance is. So the weighted TMLE is asymptotically linear under exactly the one-step's moment
condition. The linear fluctuation (`fluctuation="linear"`, continuous outcome) gets the same
change: `Q + eps w(a)` with the same weights. Strata: covariate `w(a) 1{V = v}` per stratum, as now.

Pilot (`pilots/reading-p01.txt`; oracle `Q`, true `g`, 400 replicates per cell, the A1 seeds):

| cell | pair | current TMLE | one-step | weighted TMLE |
| --- | --- | --- | --- | --- |
| alarm, 2,000 | (0.8, 3.5) | 0.905 | 0.963 | 0.963 |
| alarm, 2,000 | (1.2, 3.5) | 0.877 | 0.930 | 0.927 |
| alarm, 2,000 | (0.8, 4.0) | 0.800 | 0.930 | 0.902 |
| alarm, 2,000 | (1.2, 4.0) | 0.775 | 0.917 | 0.895 |
| alarm, 4,000 | (0.8, 4.0) | 0.775 | 0.902 | 0.892 |
| registered, 2,000 | (0.5, 0.25) | 0.910 | 0.953 | 0.925 |
| registered, 2,000 | (1.0, 0.1) | 0.885 | 0.945 | 0.920 |
| registered, 2,000 | (0.4, 0.1) (Kish 32) | 0.835 | 0.938 | 0.887 |

(The registered law's first 400 contrast seeds cover worse than the full 4,000 for every
estimator; the A1 one-step on the same seeds reads the same numbers, checked fit by fit.)

The weighted fluctuation closes the gap at Kish about 175 to 350 (dose 3.5) and most of it on the
registered law, and it removes the bias (dose 4.0: +0.007 to +0.0008). Two shortfalls stay:

1. **At low Kish the weighted TMLE still trails the one-step by 0.01 to 0.05.** Its SE is 2% to 6%
   below the one-step's there (the IC at `Q*` has smaller residuals in the heavy rows). Using the
   IC at the initial `Q` for the variance recovers most of it (wTMLE point with the one-step SE:
   0.92, 0.91, 0.935 at the three rows above). This is a design question for review 1, not a
   decision: the IC at `Q*` is the textbook choice, the IC at `Q` is the conservative one, and both
   are consistent.
2. **Under the alarm tail the one-step itself under-covers at dose 4.0** (0.90 at n = 4,000; spread
   1.3 to 1.4 times its SE). That is the influence curve's sample variance under a heavy-tailed `H`,
   not the targeting step. No Wald interval is calibrated there, so the label has to say so.

## The label part

`supported` stays tied to the registered study's measured configuration (dose-response.md
"Support label"), and the Kish floor (`support_from`, floor 50 on the sample Kish) stays. A1 shows the
sample Kish of `H` overstates support under a heavy tail and that a node-Kish floor at 50 does not
fix coverage. Candidates for review 1 to choose between, each to be piloted on the A1 cells before
it is declared:

- (L1) a tail-index check on `H` at the observed doses (Hill estimator on the top `k` of `|H|`; read
  `experimental` when the fourth moment is estimated infinite), the textbook statement of the
  failure;
- (L2) a Kish ratio: sample Kish of `H` against the Kish computed at the nodes from the fitted `g`
  (`node_kish`, already in A1); a large ratio means the rows have missed the tail;
- (L3) raise the floor for the default configuration only as far as A1 and the pilot show
  coverage at least 0.93 (a measured floor, not a guess), and keep L1 or L2 as the tail guard.

The pick must be read on all four alarm pairs and the registered pairs, at n = 2,000 and 4,000,
with the fitted (not the oracle) density, and its control must show it fails when the guard is off.

## Scope and parts

- **Part A (estimator):** weighted fluctuation in `target_pair` / `solve_fluctuation` for both
  fluctuations and strata; the variance choice from item 1; docstrings, `dose-response.md`
  ("The estimator", "Support label"), and the theory note above in the technical reference with
  its sources. The registered `dose_response` study moves (every cell), so part A regenerates it
  and its R comparator lane follows later. Tests: a witness that the old covariate fails on a
  heavy-tailed toy where `E[H^4]` is infinite (the row-vs-node term exceeds a bound) and the new
  one passes; score equation solved to tolerance; strata and linear paths.
- **Part B (label):** the chosen tail guard, its pilot, and its declaration.
- **Acceptance study (declared before it runs, Opus design review first):** the A1 driver at the
  fix commit on A1's cells and seeds (alarm n = 2,000 and 4,000, dial, contrast, the B arm with the
  registered hazard learner), with G1's rule (supported-conditional coverage at least 0.93, read
  against 0.92 for a finding) and the interior C-check; the registered study's regeneration as
  the grid evidence.
- **Not in scope, checked:** the continuous MSM (X158-F2) uses the same unbounded covariate at its
  grid nodes. Its calibration study runs on a light-tailed law at n = 8,000 and reads calibrated
  with the true density; part A's probe runs the MSM on the alarm law to see whether it needs the
  same change, and if it does it joins part A rather than a new row.

## Sources (first-hand, before part A's docs)

Robins, Sued, Lei-Gomez and Rotnitzky (2007) Stat Sci 22(4) (weighted regression in the
fluctuation); Stitelman, De Gruttola and van der Laan (2012) Int J Biostat 8(1) (weighted
targeting); Kennedy, Ma, McHugh and Small (2017) JRSS-B 79(4) (continuous dose EIF). If blocked in
the cloud, the coordinator routes them to the local reading thread.

## Open questions for review 1

1. Variance: IC at `Q*` or at `Q`?
2. Label guard: L1, L2 or L3?
3. Is there a reason to keep the unweighted covariate as an option (no: one TMLE, no aliases)?
