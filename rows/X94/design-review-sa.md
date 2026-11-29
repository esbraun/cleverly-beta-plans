# X94 S-a `torch-mlp-learners`: pre-queue design review

Declaration reviewed: commit 70c035f93 on `claude/project-thread-uaoq5d` (worktree /home/user/x94,
read only). Modules: `tests/studies/torch_mlp_learners.py`, `tests/studies/torch_mlp_learners_properties.py`,
`tests/studies/_torch_mlp_law.py`, `tests/unit/test_torch_mlp_learners_design.py`. No R runner, no
comparator. No earlier run.

## Verdict

**Queue after fixes.** The law, the truth, the efficiency bounds, the seeds, the main-terms control
and the derived controls are sound. Two blockers must be fixed before the run: the oracle gate can
force a redeclaration for a reason that has nothing to do with the method (B1), and the added primary
is a gated row with no declared red-cell reading and a bias gate that the MLP arm may plausibly miss
(B2). Both fixes change the declaration. The smoke does not need to be redone because of commit
2133d2cf6 (S2).

Counts: 2 blockers, 2 should-fix, 2 nits.

## Gated cells

R = 2,800 per property stream, n = 2,000, primary R = 1,200. "Pass at target" means the true SE ratio is 1
with Wald coverage (`repeated_sizing.calibration_pass`). "Plug-in" uses the 1,000-draw oracle
pilot below.

| cell | rule | pass at target | pass at plug-in | control power | smallest cell |
| --- | --- | --- | --- | --- | --- |
| complete__mlp | SE-ratio band and coverage band | 0.992 | no pilot (24-draw probe: ratio 1.01 ± 0.15) | n/a | 1,280 network-training rows per fold (320 validation) |
| missing__mlp | same | 0.992 | no pilot (24-draw probe: ratio 1.17 ± 0.17) | n/a | Q network about 1,010 train / 250 validation observed rows per fold (P(obs) = 0.79) |
| complete__oracle | same | 0.992 | 0.949 (ratio 1.013 ± 0.023) | n/a | 1,600 rows per fold, 5 to 6 parameters |
| missing__oracle | same | 0.992 | **0.879** (ratio 1.019 ± 0.023) | n/a | about 1,270 observed rows per fold |
| {complete,missing}__shrunken_se_control | 99% SE-ratio interval below 0.93 | ≈ 1 | ≈ 1 | ≈ 1 (true ratio 0.70) | as mlp |
| {complete,missing}__noise_control | same | ≈ 1 | ≈ 1 | ≈ 1 (true ratio ≈ 0.71) | as mlp |
| complete__main_terms | exact 99% upper coverage limit < 0.85 | > 0.999999 | same | > 0.999999 at 4.45 SD; ≥ 0.99 at the 2.5 SD floor | as mlp |
| missing__main_terms | same | > 0.999999 | same | > 0.999999 at 4.51 SD | as mlp |
| primary complete__mlp (R = 1,200) | bias equivalence at 0.25 SD, coverage floor 0.90, SE sanity [0.80, 1.20] | > 0.9999 at zero bias | 0.996 at bias 0.1 SD, **0.20 at 0.2 SD**, 8e-6 at 0.3 SD | n/a | as mlp |

Family-wise pass probability of the properties: 0.969 at target (design test, reproduced). With the
two oracle cells at their pilot plug-ins it falls to about 0.82 (0.969 / 0.992² × 0.949 × 0.879).
The design test already gives 0.628 at a common ratio of 0.98 and 0.553 at 1.02.

## Checks

1. **Law.** No finding. ψ0 = 0.5 is exact (E f = 0, E W5W6 = 0). My independent Monte Carlo
   (4,000,000 draws, seed 99) gives truth 0.50022, efficiency SD 1.29153 (complete) and 1.40236
   (missing), against the declared 1.291762 and 1.402642 (`torch_mlp_learners.py:60`). Positivity
   holds: g0 lies in [0.126, 0.914], and the smallest g·π is 0.067 on the missing law. The outcome
   support [−14/3, 19/3] lies inside q_bounds (−5, 6.5).
2. **Controls.** No finding. The main-terms arm misspecifies both Q and g along the shared f, which
   is the term the networks must learn, so the control sits on a term that matters. The 4·SE
   allowance in `predicted_bias_sd` (`test_torch_mlp_learners_design.py:235-242`) is conservative.
   In the smoke, the main-terms estimates were 0.66 to 0.81, against SEs of about 0.05. The derived
   controls leave the band with certainty.
3. **Ladder.** No finding. There is one rung at n = 2,000, and the smallest network fit trains on
   about 1,000 rows.
4. **Pass probability.** See B1, B2 and S1.
5. **Something to measure.** No finding. No regression is saturated (W is continuous), the
   mechanisms vary (g in [0.13, 0.91], π in [0.52, 0.95]), and the control's contrast is not zero
   by construction. The linear-remainder verdict in plan 2.5 is none, which is right for this
   estimator: no regression is fitted on an estimated index. So the study needs no estimated-index
   cell.
6. **Comparator.** None, which is accepted. The positive-control role falls to the oracle, and
   that is where B1 sits.
7. **Declaration.** The calibration red-cell reading is in code (`red_cell_reading`,
   `torch_mlp_learners_properties.py:277-291`) and the policy is `gated`. The reading for the primary
   is missing (B2).

## Findings

### B1 (blocker): the oracle is gated, but its red reading has no finite-sample clause and its size has no pilot

Evidence: `torch_mlp_learners_properties.py:47-49` declares that "a red oracle ... is a design or
harness defect: diagnose, fix and redeclare." `CALIBRATION_CELLS` (`torch_mlp_learners.py:66-75`)
gates both oracle cells. `family_pass_probability` (`test_torch_mlp_learners_design.py:292-322`)
sizes them at a ratio of exactly 1 with τ = 0, and says so: "no pilot exists". Oracle fits cost
0.05 s, yet no pilot was run. I ran 1,000 draws per law on fresh seeds (replicates 5,000 to 5,999 of
the declared streams, outside the declared range; `/tmp/claude-0/x94-sa-design/pilot_oracle.csv`):

- complete: bias −0.0004 (MC SE 0.0009), SE ratio 1.013 ± 0.023, coverage 0.955
- missing: bias +0.0002 (MC SE 0.0010), SE ratio 1.019 ± 0.023, coverage 0.957

Both are consistent with 1. At these plug-ins and R = 2,800, the oracle cells pass with probability
0.949 and 0.879. The missing cell is below the 0.90 at which guide/studies.md "Sizing" says to
extend the pilot. So the oracle cells alone carry about a 17% chance of a red. Under the declared
reading, that red forces a redeclaration and a rerun, even with a correct method and harness.

On deviation (1): gating the oracle on both laws is defensible only if this risk is sized. As
declared, the 0.969 family figure rests on an assumption the cheap pilot does not support. The 0.628
and 0.553 figures at 0.98 and 1.02 show how fragile the four-positive family is to a 2% offset. That
is inherent to the [0.93, 1.07] band at this R, and the rule accepts it for the method's own cells
because their red reading has a finite-sample exit. The oracle cells have no such exit.

Smallest fix (changes the declaration), either of:

- (a) Extend the oracle pilot to about 3,000 to 4,000 draws per law (minutes of CPU). Size R by the
  arm-pooled predictive rule with the pilot ratios (`sizing.calibration_replicates` /
  `calibration_size` and its τ), instead of at target. Give the oracle the standard finite-sample
  clause of guide/studies.md "Red cells". At ratio 1.019, a single cell passes with probability 0.92
  at R = 3,200 and 0.95 at R = 3,600, so expect R to rise.
- (b) Keep the oracle as the plan states it, a precondition read before any M reading, under the
  standard red-cell rule, but not in the gated family. R then returns to the rule's value for the two
  M cells plus controls (about 2,400 at target).

Either way, record the pilot in the design test. Option (b) is closer to the plan and cheaper.

### B2 (blocker): the added primary is a gated row with no declared red reading, and its bias gate is untested against the arm's finite-sample bias

Evidence: the primary (`torch_mlp_learners.py:13-17, 48`; deviation 3) runs the framework's primary
gates, which include bias equivalence at `standardized_bias = 0.25` SD. At R = 1,200 that gate
passes with probability 0.996 at a true bias of 0.1 SD, 0.20 at 0.2 SD and about 0 at 0.3 SD
(`sizing.bias_equivalent_probability`). The design test sizes the primary only at zero bias
(`test_torch_mlp_learners_design.py:354-369`).

A 24-draw MLP probe (replicates 3,000 to 3,023 of the declared streams;
`/tmp/claude-0/x94-sa-design/pilot_mlp.csv`) gives:

- complete: bias −0.0097 ± 0.0063, which is −0.31 ± 0.20 SD
- missing: bias +0.29 ± 0.20 SD
- untargeted plug-in bias on complete: −0.028

This is not conclusive, but a 0.2 to 0.3 SD finite-sample bias for network nuisances at n = 2,000 is
plausible, and at that bias the primary is red while both calibration cells can stay green. The
declared red-cell reading (`torch_mlp_learners_properties.py:42-50`) and plan 5 "Common rules"
cover only M, H and J calibration rows. A red primary therefore has no declared reading, and its
outcome would be decided after the run, which guide/studies.md "Red cells" forbids.

Smallest fix (changes the declaration): declare the primary's red reading before the run. For
example, a primary bias red with green calibration rows reads as a finite-sample bias shortfall with
an owner row, provided the bias's 99% interval is within the band of a declared finite-sample
allowance; anything else is a defect suspect. Also compute the primary's pass probability at the
pilot bias (S1). If the harness permits, a primary whose gates the plan never asked for could instead
carry a reported role. Check `StudyRecord` before choosing that.

### S1 (should-fix): no pilot of the MLP arm

guide/studies.md "Sizing" sizes at target only after a pilot, and it extends the pilot of any arm
whose plug-in pass probability is below 0.90. The declaration has no MLP pilot. The 24-draw probe
cannot tell a ratio of 1.17 from 1 on the missing law (± 0.17). In the smoke and the probe, the MLP
SE on the missing law (0.034) sits above the efficiency SD / √n (0.0314) and above the probe's
empirical SD (0.029). A conservative SE above 1.07 would read as a defect suspect, because its
interval would exclude 1.

Fix: an MLP pilot of about 400 draws per law, on seeds outside the declared range. It costs about
1.8 CPU-h, about 30 minutes wall-clock on 4 vCPU. It pins the SE ratio to ± 0.035 and the bias to
± 0.05 SD, and it feeds both the B1 sizing and the B2 primary probability. The fix changes the
declaration only if the pilot moves R.

### S2 (should-fix, small): re-record the smoke on the declared commit; no rerun is forced by 2133d2cf6

What changed: commit 2133d2cf6 (`src/cleverly/learners/torch/_core.py:338-383`) changes three things:

- the per-batch normalizer, now mean weight × batch rows
- the skip of all-zero-weight batches
- the early-stopping test, from `current < best - 1e-12` to `current < best`

Why outputs do not move: the ATE path passes no sample weights to the learners (no `sample_weight`
in the point-treatment TMLE fit), so the weights are all ones and the new normalizer equals the old
`w.sum()` exactly. No all-ones batch is ever skipped. Validation losses are float32 values near
0.1 to 1, where distinct values differ by far more than 1e-12, so the early-stopping change alters
only exact ties, and it treats them the same way as before.

What the declaration pins: nothing pins an MLP output. `SMOKE_SECONDS` and the 11.8 CPU-h
projection (`torch_mlp_learners_properties.py:131-141`; `test_torch_mlp_learners_design.py:375-382`)
are the only smoke-derived constants.

My rerun of the declared smoke on 70c035f93 (3 replicates, seeds 2,800 to 2,802, one thread;
`/tmp/claude-0/x94-sa-design/smoke.csv`) gives:

- `smoke_gate` passed
- complete mlp 7.67 s mean (max 10.2 s), against the pinned 6.60 s (max 8.7 s)
- missing mlp 8.52 s (max 9.6 s), against 8.44 s
- the parametric arms are unchanged
- projection 12.7 CPU-h for the properties, against the pinned 11.8

Individual MLP fits range from 6.0 to 10.2 s, so the gap is within three-replicate noise. The smoke
need not be redone for correctness. Because the declaration states that its smoke was run, and the
timestamps (05:22 fix, 05:28 declaration) do not show which code it ran on, either re-pin
`SMOKE_SECONDS` from a smoke on the final declared commit or state in the docstring that it ran
after 2133d2cf6. This changes declared constants only.

### N1 (nit)

`test_the_streams_are_distinct_and_the_oracle_draws_its_own_samples` checks the primary's fold
seeds but not its sample seeds (`replicate_seed`) against the property streams. I checked: there
is no overlap across 1,200 × 11,200 seeds. Add the assertion.

### N2 (nit)

The cost line is fine: about 12 to 14 CPU-h in total, about 3.5 h wall-clock on 4 vCPU. Deviations
(2) and (4) are accepted:

- (2): 2,800 comes from the shared rule, and the plan's 3,200 was an estimate. B1 will move R
  anyway.
- (4): the exact 99% upper limit below 0.85 is stricter than the plan's point reading and keeps
  power ≥ 0.99 at the 2.5 SD floor.

## Probes

All probes are under `/tmp/claude-0/x94-sa-design/`: `smoke.py` and `smoke.csv`, `pilot.py`,
`pilot_oracle.csv` (2 × 1,000 oracle fits) and `pilot_mlp.csv` (2 × 24 MLP fits). All seeds are
outside the declared ranges (declared replicates 0 to 2,799).
