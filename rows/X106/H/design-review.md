# X106 H design review: support decision (M12) and comparison plan

Reviewer: independent Opus subagent, 2026-11-21. Inputs: `rows/X106/H/support-decision.md` rev 1,
`rows/X106/H/comparison-plan.md` rev 1, plan sections 2.1, 2.2, 2.4, 3.7 and 3.8, the assessment,
and the review procedure. Code is cited at main `cb17f08f`. The working tree of
`claude/project-thread-swo2lb` already holds uncommitted H implementation work
(`_sampled_refute.py` and edits to `refute.py`). I did not review that code, and line numbers below
are main's.

## Verdict: READY AFTER FIXES

Counts: 0 blocker, 3 major, 9 minor, 2 nit.

D3's core argument holds. A data-independent subset of i.i.d. units is i.i.d., and the procedure on
S depends only on S and seeds that are independent of the data. So unconditionally the sampled
verdict has the law of the m-unit verdict. D4 is correct and complete. The plan reads plan 3.8 in a
defensible way: it licenses at m through the existing registry and never inherits the n-rule's
verdict. The assessment's condition ("not without evidence for the sampling design") is met by the
theorem plus the registered study. Three things need fixing before implementation and declaration:
the exactness claim has an unstated condition, the split-plan refusal is not permanent, and the
study's size gates cannot reach their own pass probabilities at 400 trials.

## Findings

### H1 (major): D3's "exactly" holds only when S keeps the full data's preparation metadata

Evidence: the sampled data is built with `CausalData.subset` (`causal_data.py:1563-1607`), which
indexes rows but keeps every quantity `from_frame` resolved on all n rows:

- `covariate_names` after `check_covariates` dropped constant or duplicated columns
  (`causal_data.py:870`, `data/validate.py:579-614`);
- `encodings`, `treatment_levels`, `strata_levels` (strata codes are not re-derived), and `family`.

The m-unit procedure that the registry calibrates (X82 fits from a frame, `refuter_calibration_point.py:529-549`)
resolves these on its own m rows. So the sampled procedure is a function of S *and* the full data
whenever S makes a column constant or duplicated, loses a category, a treatment arm or a stratum,
or changes the family detection. On the X82 law (20 continuous covariates, binary A) this never
happens, so the study and W9 cannot see it. A user fit with rare binary covariates or a rare arm
can hit it. D3 as written ("exactly, not approximately") is then false, and the technical-reference
page will carry the claim.

Fix (smallest): state the condition in D3: the identity is exact for the procedure "refit on
prepared data with the fit's column set, encodings and levels". It equals the frame-level m-unit
procedure when S shows every treatment level, stratum and encoded level, and no retained column
is constant or duplicated in S. Then either (a) refuse before the baseline refit when S loses a
treatment level or stratum, and name a column that becomes constant in the report, or (b) record
it in `RefutationSample` and withhold the verdict in that case. Add a W1 case on continuous
covariates that compares with `estimator.fit(frame.iloc[S], ...)` (user level). Add a fixture where
S drops a level, pinned to the chosen behaviour.

### H2 (major): the split-plan refusal is not permanent, and its reason is wrong

Support decision lines 115-120 and option table row "any fit given `split_plan=`" say the refusal
is permanent with no roadmap id because the sampled baseline "would refit a split the fit never
ran". That reason applies to every sampled analysis, because the baseline always runs a split the
n-fit never ran, so it does not single out plans. A fit accepts only a plan with a generator record
(`learners/crossfit.py:526-565`; `FoldOrigin` at `:366-392` holds scheme, requested folds and seed).
Every accepted plan is `random_partition` of a seed and the cluster labels, so it is
data-independent. Two routes keep D3: draw the baseline's split on S from the plan's record
(`random_partition` of S's units with the recorded scheme, fold count and seed), or refit S
without the plan at the plan's seed. Plan 3.8 requires either support or a refusal with a reason
code and a roadmap id. "Permanent" is the only thing that excuses the missing id, and here it is
not true.

Fix: support it through the generator record (W1 case on a plan fit). Otherwise keep the refusal
with a correct reason ("this option does not yet draw the plan's split on the sampled units") and
a roadmap id.

### H3 (major): the study's size gates cannot meet their own pass probabilities at 400 trials

Computed (`scipy.stats.binom`, 200,000-draw simulation for the TOST):

| gate | requirement | at 400 trials |
| --- | --- | --- |
| absolute size, K of 400 | P(pass at size 0.05) >= 0.999 per reading | needs K >= 35 (K = 34 gives 0.9989) |
| | P(fail at size 0.10) >= 0.9 | K = 35 fails a size-0.10 rule with probability 0.77, K = 34 with 0.82. **No K meets both.** |
| relative size, TOST ±0.05 at 0.05 per side, vs the `-F` cell | P(pass at equal rates) >= 0.95 per reading | 0.888 at p = 0.05 (0.816 at p = 0.06); 15 readings (I2-H, I2-T, I1-T, C-H, C-T × 3 rules) pass together with probability **0.17** |

So the family false-red probability of the declared study is about 0.83. That is above any
acceptable level, and every red would come from the design, not the code. The plan states no
family-wise target across gates.

The cost estimate is also about 10x high. A probe on this machine (`/tmp/claude-0/h-review/probe.py`, output
`probe.out`; X82 T1 law, threads 1) took 0.07 s to fit at n = 2,000 and 0.13 s at n = 20,000. The
`refute(placebo, subset, negative_control_outcome, n_replicates=20)` call took 1.13 s. A size trial
is therefore about 1.3 s, not 18 s. 3,200 size trials come to about 1.2 CPU-hours, and the whole
study is under about 3 CPU-hours, not 20.

Fix: declare one family-wise false-red target (for example at most 0.05 across every gated
reading) and size from it. The budget allows it: TOST at ±0.05 passes 0.996 per reading at 800 per
arm and 0.9999 at 1,200 (family of 15: 0.94 and 0.999). Pick trials so the absolute rule's three
conditions are jointly feasible, or drop the size-0.10 power clause for sampled cells where the
relative gate does that job. Correct the cost paragraph from a pilot.

### H4 (minor): the negative-control half of the mutation control and of W3 is ill-defined

The NC `z` reads the control refit's own SE (`refute.py:6139-6143`, `control_se =
refitted[estimand].plugin_std_error`), not the baseline's SE and not the original estimate. W3's
clause "the negative-control `z` uses the baseline's SE" is therefore false for correct code. The
study's "control `z` recomputed with the full fit's estimate, SE and unit count" is not what a
sliced implementation would read. The quoted 0.54 null rate assumes the control's SE rescaled by
sqrt(m/n), which is no implementation's reference. The subset half is sound: with the full SE and
unit count, rho is multiplied by about sqrt(0.4286 / (1/0.7 - m/n)) = 0.568 at m/n = 0.1, and the
two-sided chi-squared(19) rule then rejects about 0.9 of null trials.

Also, the mutated readings are computed after the run, so their count is fixed by algebra. The
control shows its failure only if it goes through the same gate code.

Fix: drop NC from the mutation control and W3 (or redefine W3's NC clause as "the control is
refitted on S's rows", with a misaligned-control witness, which W4 already has). Feed the mutated
subset readings through the declared size-gate function and require that it returns red.

### H5 (minor): the `-F` cells and W1 must use the sampled path's seed structure

The sampled path refits the baseline at the root seed s and runs every refit at s (plan step 5,
`refute.py:5851-5856` uses `random_state=seed`). X82, which the `-F` cells copy, fits at
`property_fit` and refutes at a different `refute_size` seed
(`refuter_calibration_point.py:623-643`). With GLM learners this changes no reading's law, but the
`-F` cell is then not the exact twin that the relative gate assumes. With a randomized learner,
original and refits sharing a seed does change the subset scatter. Fix: in the `-F` cells fit at
seed s and call `refute(random_state=s)` (equivalently `None`). Say in D3 that the twin is "the
estimator fitted at s and refuted at s". That is the default `random_state=None` form a user runs.

### H6 (minor): W1 can be tautological about the baseline, and misses fixtures that D1 claims

If W1's reference baseline is built with the same helpers as the implementation (`_bandless`,
the internal draw), W1 cannot see a wrong substitution. `_bandless` drops the band. G5's
justification ("passed every gate the band has, on the same repeats") was made at n and does not
carry to a refit on S. The numbers are unaffected, but a band refusal at m would not appear.

Fix: build W1's reference independently. Draw rows with `default_rng(child).choice(N, m,
replace=False)` sorted, use `CausalData.subset` or the frame (H1), and refit with
`result.estimator.refit` on a `simultaneous=True` fixture. Add W1 fixtures for a weighted fit, a
known-treatment fit (X82 D1 style), a stratified fit and a band-rank placebo. The band-rank
placebo also pins that the inner call builds a fresh `_RefuteRequest`, since `placebo_bands` caches
full-data bands. Add one check that the full result is unchanged after a sampled call (an
unsampled `refute` before and after is bitwise equal).

### H7 (minor): I1 absolute size is gated outside the registry

I1-F and I1-T (n = 1,000, 20 covariates, so 0.02 covariates per row) sit below the point rows'
`n_min = 2,000` and above `covariates_per_row_max = 0.01` (`_interpretation.py:1190-1191`). A red
I1-F says nothing about H or the registered X82 rule, yet as written it blocks registration.
Fix: make I1 absolute size reporting-only and keep I1's relative gate.

### H8 (minor): the power comparison at moderate n cannot show what sampling costs

The defects are sized for per-trial power of at least 0.95 at m = 2,000, so the full rule at
4,000 and 20,000 has power near 1. P-4k and P-20k then show 0.95 against 1.0, which is not the
comparison plan 3.8 asks for. Fix: add one weaker level of each defect (power about 0.5 at
m = 2,000, computed in the design test), read in the sampled and P cells. Also report the clustered
cells' absolute size (no gate); the plan currently leaves it unstated.

### H9 (minor): W4's per-unit inclusion band will fail correct code about 5% of the time

Fifty units each tested against a 99.9% binomial band fail together with probability about
50 × 0.001 = 0.05. Fixed seeds make that deterministic rather than flaky, but a failure invites
seed shopping. D3 needs data independence, which W1's exact rows already pin, not uniform
marginals. Fix: use a Bonferroni band (0.001/50) or one chi-squared uniformity test. Optionally
add "same seed, same N, permuted outcome and treatment gives the same S".

### H10 (minor): a resumed sampled call does not check its reference

`request_parts` keys the full result's estimates (plan section 3, "Checkpoints"). The sampled
call's reference is the baseline, which is refitted on each call and is not in the digest. If the
baseline refit moves between interrupt and resume (library float change, thread nondeterminism),
the stored draws mix with a new reference without notice. Fix: after the baseline refit, record its
estimate and SE in the session and refuse a resume whose baseline differs. Keep it out of the
digest so the preview can still open the session.

### H11 (minor): state the plan-3.8 reading where the plan lives

Plan 3.8 says the result "carries no full-data calibrated verdict". D3 reads that as "no verdict
of the n-rule; a verdict at m where the registry covers m". The reading is sound, but it now lives
only in the row file. Fix: add one line to plan 3.8, or record it in the row log for Eric, so later
reviews do not read 3.8 as "never print a verdict".

### H12 (minor): variable-importance "same S" depends on a shared root seed

`CandidateDiagnostics.refute` passes the same kwargs (`_importance_assessment.py:291-308`), but
`resolve_assessment_seed` (`utils/random.py:71-83`) resolves `None` from each candidate's estimator
seed. On an unseeded fit it draws fresh entropy per candidate. The candidates then read different
samples. Fix: state the condition in W8 and the docstring (explicit `random_state=` or a seeded
fit), or resolve one root seed in the fan-out before calling the candidates.

### H13 (nit): P2 has no sizing rule

P2 should use plan 2.2's formula on its own pilot: at least 7 pairs, REVISE above 30.

### H14 (nit): set the `sample_limit` floor at the fit's minimum

`sample_limit >= 2` admits values below `MIN_OBSERVATIONS`, which `subset` then refuses with a
`DataError`. Validate against the fit's minimum, in units or clusters, in the malformed-argument
step.

## Checks with no finding

- D4 (outer-sample reference): correct and complete. `subset_reference_sd` uses the baseline's SE
  and the drawn units of S (`_readings.py:166-193`). The spread is the SD of the refits, so no
  full-data quantity enters. Bootstrap tests resample S and compare with the baseline. Generated
  laws and the learned-rule reference read the baseline's data.
- State carried from the full fit: weights are renormalised the same way `from_frame` does. Known
  mechanisms, intermediate (a user-declared level), clusters (re-coded), panel cluster labels and
  unit ids are subset. Learned rules are relearned on S and frozen from the baseline. Fold counts,
  learner switches and `fit_configuration` resolve at m. The continuous-survival
  `_for_estimate_refits` drops only the bootstrap, which sits beside the Wald interval and leaves
  `inference` unchanged. `_refit_split` reuses a prior plan only at equal size. The DRTMLE
  `evaluation=` companion is inert. Augmented-trial data (`source`) is refused before sampling.
  Remaining caveats are H1 and H5.
- Refusal order, non-binding `m >= N`, `sampling=` semantics, the child seed stream, the checkpoint
  part, `planned_refits` pricing and facade cache keying are sound as planned, apart from H2, H10
  and H12. Full-data request rules that refuse what the m procedure would admit are conservative
  and acceptable.
- Option table: complete for the families `refute` admits, given the sweep over `KINDS`. The only
  gap is H2.
- Performance: P1 (lower bound of at least log 5, blocked G1 pairs) and M1 are the right claims.
  The expected ratio is about 15, since 60 refits at 300k are replaced by 61 at 20k plus an O(n)
  subset. N1 is acceptable because the default path's arithmetic is unchanged.
