# X106 part K1 design review

Stage: **plan review** (procedure "Review the plan before implementation"). Reviewed:
`rows/X106/K1/comparison-plan.md` rev 1. Binding context: `rows/X106/plan.md` rev 3 sections 2
and 3.11 (not reopened here), `external-review/scaling-assessment-2026-11-14/review-procedure.md`,
the stage-0 scripts in `rows/X106/K1/evidence/2026-11-15/stage0/`. Code: cleverly-tmle main
`b2cc2573`, read in place. NumPy 2.5.4. Reviewer: Opus design review, 2026-11-15.

A plan-review READY permits implementing the reviewed proposal. It accepts no optimization claim.

## Verdicts

| component | verdict | gating findings |
| --- | --- | --- |
| K1a counterfactual designs built per fold | REVISE | 1, 2 |
| K1c Mammen fill from raw generator words | REVISE | 3, 4, 5 |
| Stage-0 dispositions (nuisances shared; score accumulation; no CDE guard) | accepted with the edits in 11 and 12 | none gating |

Both components are sound designs and both can stay mode E, bitwise. The REVISE verdicts are
for plan text: the K1a witness list misses callers that the change reaches, and its bitwise
argument gets the memory layout wrong. The K1c state witness would fail as written, nothing proves
that the fast route runs, and the expected gain is close to the threshold. All of these can be
fixed in a rev 2 without new design work. Implementation may start once findings 1 to 5 are
resolved in the plan text. Findings 6 to 14 must be fixed before any pilot run.

Counts: **blocker 0, major 5, minor 9, nit 4.**

## How the checks were made

The checks were small and ran on this container with thread variables at 1. The numbers are
diagnostic and count toward no pilot. Scripts are in the session scratchpad
(`/tmp/claude-0/-home-user/8eb84957-f30d-5900-9383-86b38250bf65/scratchpad/k1/`). Nothing in the
plan or the code was edited.

- **K1c equivalence.** `rng.integers(0, 2**32, size, dtype=np.uint32)` was compared with
  `rng.bit_generator.random_raw(count // 2).view('<u4').reshape(shape)` on `default_rng(5)`, three
  consecutive draws each, for shapes `(4, 7)`, `(8, 100_001)`, `(256, 3)` and `(40, 100_000)`.
  `tobytes()` matched on every draw. The next `integers(..., dtype=uint32)` draw, an
  `integers(0, 2**63)` draw and a `random()` draw after the fill also matched. **The full
  `bit_generator.state` dicts did not match.** `has_uint32` was 0 on both, but `uinteger` held
  the high half of the last word on the `integers` route (for example 3431418985) and kept its
  old value, 0, on the `random_raw` route (finding 3). After an odd count on the `integers`
  route, `has_uint32` was 1. With `random_raw` on other generators, `PCG64DXSM`, `Philox` and
  `SFC64` also matched, and `MT19937` did not.
- **K1c speed.** A 40 x 100k Mammen fill (threshold compare plus the two `np.copyto`), 50
  repetitions: 32.4 ms against 29.7 ms (two runs: 32.4/30.1, 32.8/29.3). The draw alone took
  8.1 ms against 4.2 ms. The matmul plus `abs`/`max` for 7 columns took 6.0 ms per block.
  Full `multiplier_critical_value` (10,000 Mammen replicates, 7 columns), six interleaved pairs
  with the fast route monkeypatched in: at 100k, 10.31 s median baseline against 9.27 s, median
  ratio **1.117**, log-ratio SD about 0.009, critical values identical. At 10k: 0.88 s against
  0.77 s, ratio 1.148.
- **K1a bitwise rows.** A prototype `_design_rows` (`hstack(treatment_block(value[rows]),
  covariates[rows], level column)`) was compared with `counterfactual_design(...)[rows]` for:
  a binary treatment with an intermediate at level 0, a three-arm code, three-arm per-row codes,
  and a continuous dose with a declared atom at 0 and per-row values. Rows were empty, one row,
  300 permuted, `arange(n)`, 334 sorted, and `None` (compared with the full design). Bytes,
  dtype, shape and **strides** matched in every case. `from_frame` stores covariates
  **F-ordered**, so the full binary design is F-contiguous and its fold slice is C-contiguous.
  The three-arm and dose designs are C-contiguous (finding 2).
- **Layout sensitivity.** `LinearRegression().predict` and `LogisticRegression().predict_proba`
  on the same 20,001 x 51 matrix in C and in F order were **not** bitwise equal (maximum
  difference 1.1e-14 for the linear model).
- **Where the K1a memory goes.** `tracemalloc` with `reset_peak` around each
  `cross_fit_companion` call, `ate`, bands off, the plan's binary fixture:

  | n, p | peak before the outcome call | peak inside the outcome call | peak after | counterfactual designs |
  | --- | ---: | ---: | ---: | ---: |
  | 1m, 4 | 209 MiB | 418 MiB | 293 MiB | 76 MiB |
  | 300k, 50 | 485 MiB | 899 MiB | 490 MiB | 233 MiB |
  | 20k, 50 | 34 MiB | 62 MiB | 35 MiB | 15.6 MiB |

  The fit's peak is inside the outcome call in all three cases. Removing the counterfactual
  designs leaves that phase above the others (342 > 293, 666 > 490, 46 > 35), so the predicted
  reductions are reachable and the M1, M2 and CI-guard limits have margin.
- **Sharing across targets.** At 20k, counting `cross_fit_companion` and `fit_on_rows` calls:
  `('ate',)` gave 2 and 6, and the ten targets `ate, att, atc, ey0, ey1, rr, or, par, paf,
  ey_obs` also gave 2 and 6. The nuisances are fitted once per draw whatever the target count.

## Findings

### 1. Major (K1a). The witnesses miss callers that the change reaches

The change replaces arrays in `designs` (`_nuisance.py:2692-2701`), in `_mechanism_designs`
(`:1990-2009`) and in `fit_inner_designs` (`:2965-2967`). The plan's witness list does not
cover every path that reads those objects:

- **Fold plug-in rule companions.** With `fold_plug_in_rules` and a pooled outcome,
  `companion_designs[_rule_key(arm, level)] = designs[_design_key(arm, level)]` (`:2716-2719`)
  aliases the same objects into the companion dict. They are read through `_companion_matrix`
  (`:1327-1331`), which treats anything that is not an `np.ndarray` as a per-fold sequence and
  indexes it with `design[fold]`. A lazy object must be routed by the helper there. Every fold
  then rebuilds the full `n x width` design for every `(arm, level)`. Today that costs nothing,
  because the arrays are shared references. The public entry is `TMLE` with a learned rule
  (`tmle.py:4641`, `_reads_fold_plug_in_rules`), with or without an intermediate.
- **Dose-response nodes and continuous MSM arms.** The `dose_nodes` keys (`:2681-2684`) and
  the `msm.continuous` keys (`:2677-2680`) are built in the same loop. The plan names the
  stacked branch, but no witness exercises `stack_predictions=True` (`DoseResponseTMLE`,
  `dose_response.py:663`). The shipped node guard `DoseResponseTMLE._preflight_memory`
  (`dose_response.py:735-746`, 4 GiB `NODE_MEMORY_BUDGET`) counts one design per node. If
  K1a makes those lazy, the guard over-predicts. Its refusals do not change, but its comment and
  its k factor do. Plan 2.1 R2 leaves that guard to its owner, which is part D's D3.
- **Probe keys** (`probe:{key}`, from `tuned.probe_doses`, `tmle.py:4629`) are in scope but
  have no nuisance witness.
- **`fit_fold_mechanisms`** (`:3198`) is a third caller of `_mechanism_designs`, reached by
  `AdaptiveIPTW` (`iptw.py:1237`). The plan names only the missingness and intermediate calls.
- **DR-TMLE companion slice.** `fit_inner_designs` builds
  `companion_designs={name: matrix[own] for name, matrix in designs.items()}` (`:3046`). That
  slice is a second read site beside `predict_designs`, and the dict also holds the
  materialized `"observed"` design.
- **Companion data designs** (`companion.counterfactual_design(arm)`, `:2705-2708`) are not
  mentioned. They are `m x width` and are passed whole to every fold.

Remediation:
- Add a table to the plan that lists every key family and read site: arm, `(arm, level)`,
  probe, policy shift (continuous and per-row categorical), MSM continuous, dose node,
  mechanism (arm and shift, including `fit_fold_mechanisms`), DR-TMLE foldwise
  (`predict_designs` and the companion slice), rule companions, and companion data. Mark each
  as lazy or materialized.
- Add a nuisance-equality witness through the materialized test switch for each lazy family:
  a learned-rule fit with a pooled outcome, at one level and at both levels of an intermediate;
  a small `DoseResponseTMLE` with `cross_fit=True` and one with `cross_fit=False` (the stacked
  path with `rows=None`); a continuous-MSM fit; a probe-dose fit; and `fit_fold_mechanisms`
  with missing outcomes.
- For the rule companions, either keep them materialized (no gain on that path and no added
  work) or accept the rebuild and add a timing cell (finding 9).
- If dose nodes are lazy, leave `_preflight_memory` unchanged under R2, say so in the plan, and
  tell part D that the prediction now overstates the designs.

### 2. Major (K1a). The bitwise argument gets the layout wrong

The plan says that both routes give the same dtype and C order, and the bytes witness checks
"bytes, dtype, C order". On the default public path, `CausalData.from_frame` stores covariates
F-ordered. The full binary counterfactual design (`np.hstack` of an `(n, 1)` block and F-ordered
covariates) is then **F-contiguous**. Its fold slice `design[test]` is C-contiguous. Multi-arm
and dose designs are C-contiguous. The layout matters: the same matrix in C and in F order gave
non-bitwise predictions from `LinearRegression` and `LogisticRegression`. The prototype keeps
the layout in every case checked, because the per-fold `hstack` of row slices gives C and
`rows=None` repeats today's `hstack`. An implementation that follows the plan's wording and
forces C order on the `rows=None` route would break the single-fold, rule-companion and stacked
`rows=None` paths in the last bits.

Remediation:
- Rewrite the "Why bitwise" paragraph to say that the slice route and today's
  `counterfactual_design(...)[rows]` both give C-contiguous arrays, and that `rows=None` must
  run the same `np.hstack` as `counterfactual_design`, with no `ascontiguousarray` or copy.
- In the bytes witness, compare `strides`, `flags.c_contiguous` and `flags.f_contiguous`
  against today's array, not against "C order". Build the data with `from_frame` (F-ordered
  covariates) and also with C-ordered `from_arrays` input.
- The switch that rebuilds the materialized route should call `data.counterfactual_design`
  itself, not `_design_rows(obj, None)`, so that the in-process comparison is against today's
  code.

### 3. Major (K1c). The state witness fails as written

The plan says the generator's state after the fill is bitwise equal. It is not. On the
`integers` route, PCG64's `next_uint32` writes the high half of each word into `uinteger` and
then clears `has_uint32`. `random_raw` uses `next_raw` and never touches either field. After an
even count, both routes have `has_uint32 == 0`, but `uinteger` differs (checked on four shapes).
The difference has no effect on any later draw, because `uinteger` is read only when
`has_uint32 == 1`, and it is always rewritten before that happens. A witness written as
`state_after_old == state_after_new` would still fail.

Remediation:
- State the contract as: identical output, and identical future draws. In the state dict, all
  fields except `uinteger` are equal, and `has_uint32 == 0` on both routes.
- Add a check that both generators then produce the same next draws: a `uint32` draw of odd
  length (which sets the buffered half), then a `uint32` draw of even length, an `integers(0,
  2**63)` draw and a `random()` draw.
- Write the same explanation into the `_fill_multipliers` comment, so the next reader does not
  "fix" it.

### 4. Major (K1c). Nothing proves that the fast route runs

Every K1c witness compares the new fill with the frozen old fill. If the guard condition is
wrong, the witnesses still pass but the fast route never fires: for example, a misspelled state
key, an `isinstance` check against the wrong class, or a parity test on the wrong count. The
speed claim would then fail only in the pilot. The reverse error goes unseen as well. If the
fast route fires with a buffered half, the witness with a buffered half catches it only if that
case actually reaches the fast branch. CLAUDE.md asks for a nonzero witness wherever a guard can
make a component disappear.

Remediation:
- Add a spy on `PCG64.random_raw`, or a counter on a module-level helper, that asserts the fast
  route is taken for PCG64 with an even count and `has_uint32 == 0`, including every block of a
  `(10_000, 10_000)` `multiplier_critical_value` call. It must not be taken for a buffered half,
  an odd count or `MT19937`.
- Add a mutation control that swaps the half order (view as `'>u4'`, or byte-swap) or drops the
  `has_uint32` check, and must fail the buffer-equality witness.

### 5. Major (K1c). The expected gain is close to the threshold

The plan expects about 1.2x on the band stage, from a stage-0 fill of 34.8 ms against 28.3 ms.
Here the fill improved only from 32.4 ms to 29.7 ms (8%), because the threshold compare and the
two `copyto` passes dominate, and the draw saves about 4 ms per block. The end-to-end
`multiplier_critical_value` ratio at 100k with seven columns was 1.117 (SD of log ratios about
0.009). The plan 2.2 formula against the 1.10 limit then needs about 15 to 20 pairs. If the
assessment machine shows a ratio of 1.10 or less, there is no n and the claim is REVISE. The fit
limit K1c-F (at least 1.05) should hold: the band is about 96% of that fit, and 1.117 on the band
gives about 1.10 on the fit.

Remediation:
- Change the expected effect to about 1.10 to 1.15 on the band stage, and attribute the gain to
  the draw only.
- Before the pilot, record what happens if K1c-A has no n or needs more than 30 pairs. The
  procedure-consistent answer, as for A3b in part A, is that K1c is withdrawn and recorded as
  "assessed, below practical threshold", not re-thresholded afterwards. If the owner judges
  that a smaller band gain is still useful, the threshold may be changed now, with the reason
  written down, but not after the pilot.

### 6. Minor (K1a). The refusal witness contradicts today's order

The refusal witness says that refusals are "raised before any learner is fitted". Today the
outcome designs are built after the treatment, observation, missingness and intermediate
mechanisms have been fitted (`:2441-2637`, then `:2692`). Each mechanism design is built
just before its own learner runs. The change paragraph says, correctly, "at the same point and in
the same order as today". If the witness is implemented as written, it either fails or moves the
validation earlier, which would change which refusal wins when a mechanism also refuses.

Remediation: assert the same class and message, and the same learner calls before the refusal
(counted with a spy on `fit_on_rows`), on the lazy route and on today's route.

### 7. Minor (K1a). Vector treatments, and existing source-text mutation tests

The plan leaves vector treatments to the implementer. `component_design` refuses any array whose
shape is not `(self.n, d)` (`causal_data.py:1290-1294`), so a row subset cannot reuse it without
a new internal function. Several existing mutation controls depend on the current text and on
array designs:

- `test_point_vector_mutations.py:113-125` (M4) edits `code: policy_set.shifted[:, index]` in
  `fit_nuisances`.
- `test_point_vector_coarsened.py:198-258` (MC1 and MC2) index `_mechanism_designs` values as
  arrays (`value[:, 1:]`, `np.delete(value, 1, axis=1)`). MC3 edits the line
  `designs[_arm_key(code)] = data.counterfactual_design(policy_set.shifted[:, index])`.

Remediation: decide now. The simplest choice is that vector treatments stay materialized. List
the tests above as constraints that must keep passing unchanged, and add a witness that the
vector route still receives `np.ndarray` designs.

### 8. Minor (K1a). The CI guard depends on a recorded number

The guard asserts that the peak is below the baseline's measured peak minus
`0.6 x 2 x n x 51 x 8`, with the baseline's value recorded in the evidence. A peak measured once
drifts with NumPy and scikit-learn versions, which float under CLAUDE.md. The test already has
the materialized switch. The measured margin is adequate: at 20k, p = 50, the outcome phase
peaks at 62 MiB and the rest of the fit at 35 MiB, against a required 9.4 MiB.

Remediation: measure both routes in the same test, and assert
`peak(lazy) <= peak(materialized) - 0.6 x counterfactual bytes`.

### 9. Minor (K1a). No timing cell covers the paths where K1a adds work

The added work comes from rebuilding full designs. On the rule-companion path that is `folds x
arms x levels` builds per fit (finding 1). On the single-fold path it is one full build per key
at prediction. T1 and T2 cover neither path.

Remediation: either keep the rule companions materialized, or add K1a-T3: a learned-rule fit at
100k, p = 20, three folds, with an upper bound of at most 1.10. Put a single-fold
(`cross_fit=False`) case beside it, as a descriptive cell or under the same limit.

### 10. Minor (K1a). The memory metric and the run rule

Plan 2.2 asks a memory-focused component to state a peak-RSS reduction. The M cells use the
`tracemalloc` peak, which is the right deterministic instrument, but the plan does not say that
it differs from 2.2. It also does not say how three runs per arm are combined.

Remediation:
- State that `tracemalloc` is the primary metric and why (deterministic, and it isolates
  NumPy allocations). Report whole-process peak RSS from separate untraced runs beside each M
  cell.
- Define the run rule: judge on the candidate's largest peak against the baseline's smallest,
  and record the spread if the three runs differ by more than 1 MiB.

### 11. Minor (K1). Dropping the CDE guard is justified, but the reason given is incomplete

Plan 3.11 asks for a 2.1 guard on the arm-by-level design. The comparison plan drops it on the
grounds that after K1a the full designs are no longer allocated. That is true. The stronger
reason is that the level count is bounded. `check_level` (`direct_effect.py:308-323`) admits
only 0.0 and 1.0, and `TMLE.fit` with an intermediate always uses `levels = (0.0, 1.0)`
(`tmle.py:1840`). So the arm-by-level count is at most `2K`, the same order as a multi-arm fit,
which carries no guard. The remaining per-level cost is `2K` prediction vectors, which are the
result itself. The rule-companion path also predicts `2K` vectors per fold before reducing them
to int8 (`_pooled_rule_arm`), which is the same order.

Remediation: cite the binary-level bound as the reason, and record the deviation from plan 3.11
in `plan.md` (or the part's decision record) for the plan owner. Plan review of this file does
not amend plan.md.

### 12. Minor (stage 0). The raw records are missing, and the score-accumulation threshold is unnamed

`stage0/` holds the four scripts but none of their outputs and no environment record. The
scripts inline the fixture rather than importing `estimators/probe.py`, as the plan says they
do. The figures in the plan's table therefore cannot be traced to records. Score accumulation is
called "below practical threshold" with no threshold named. Targeting took 0.07 s of a 0.38 s
single-target fit at 100k, 18% of that fit. At 1m, ten targets add 0.93 s over one, about 20%
of the 4.70 s fit, which includes targeting for each target.

Remediation: rerun the stage-0 scripts and keep their outputs with `environment.json`, or say
which numbers are unrecorded. Correct the fixture wording. Name the threshold, for example that
targeting is at most about 0.1 s per target at 1m and that no library or native route could save
more than that share, and cite the 1m ten-target figure.

### 13. Minor (harness). Some stage wrappers cannot be patched, and the arms are not isolated per component

- `predict_all` is a closure inside `cross_fit_companion`, so the harness cannot wrap it. Wrap
  `_nuisance.fit_on_rows`, `_nuisance.predict_mean` and `_nuisance.predict_probabilities`
  instead.
- `simultaneous_bands` is imported by name into `estimators/tmle.py:227`, so patch
  `cleverly.estimators.tmle.simultaneous_bands`.
- The candidate is the branch head with both components, so the K1c cells also carry K1a.
  K1a is probably neutral on the p = 4 binary fixture, but its effect is folded into K1c-F.
  Either commit K1a first and use that commit as K1c's baseline (with the sentinel rule
  unchanged), or say why the mix is acceptable.

### 14. Minor (all). Entry points and consumers are not listed

The procedure asks for the public entry points and supported configurations.

- K1a reaches `TMLE.fit` (arms, shifts, intermediates, learned rules, probes, MSM),
  `DoseResponseTMLE`, DR-TMLE foldwise (`fit_inner_designs`) and `AdaptiveIPTW`
  (`fit_fold_mechanisms`).
- K1c reaches every Mammen band: TMLE `simultaneous_bands`, `effect_curves.py:416`, dose
  response, conditional contrasts, and every other caller of `multiplier_critical_value`.

Remediation: list both sets, with the excluded routes (vector treatments, CTMLE's own designs at
`ctmle.py:3409` and `:4767`, longitudinal, density and sensitivity).

### 15. Nit (K1c). Gate on the platform and the exact type

Gate the fast route on `sys.byteorder == "little"` and view as native `np.uint32`.
Check `type(rng.bit_generator) is np.random.PCG64` exactly, not with `isinstance`, so that a
subclass that overrides `next_raw` falls back.

### 16. Nit (K1c). "Every block" holds only for even counts

A block of `size x rows` elements is odd when `n_replicates` is odd and `rows` is odd, or when
`n_replicates` is below 4. The last block then takes the old route, which is harmless. Say "every
block of a default band", and make sure the witnesses keep the odd case.

### 17. Nit (K1a). The process-pool claim

joblib memmaps argument arrays above 1 MB. Today each design is dumped to a memmap file rather
than pickled into every job. The change shrinks that dump to the covariates and the per-row
values. Either measure worker memory with `n_jobs=2`, or say that the claim is not measured.

### 18. Nit (all). Cold and warm runs

Neither path has a cache. Say so, so the procedure's cold and warm item is answered visibly.

## Verified claims

| claim | check | status |
| --- | --- | --- |
| Nuisances are shared across targets | 1 and 10 targets: 2 `cross_fit_companion` calls and 6 `fit_on_rows` calls each, at 20k | holds |
| The simultaneous band dominates multi-target fits | 7-column `multiplier_critical_value` at 100k: 10.3 s, against a single-target fit of about 0.4 s in stage 0 | holds |
| The counterfactual designs are live at the fit's peak | peak inside the outcome call at 1m/4, 300k/50 and 20k/50, with the designs held | holds |
| K1a reductions: about 233 MiB at 300k/50 and about 76 MiB at 1m/4 | design bytes match. The phase left after removal stays the peak (666 > 490, 342 > 293) | holds (predicted) |
| `treatment_block` is row-wise | `arm_indicators`, `atom_block` and the binary column (`validate.py:315-387`) are elementwise. The prototype matched for binary+Z, 3-arm, per-row 3-arm, and dose with an atom | holds |
| `hstack` of row slices equals the row slice of `hstack`, "same C order" | bytes and strides match, but the full binary design is F-ordered on `from_frame` | holds for bytes; the layout wording is wrong (finding 2) |
| Validation runs at the same point as today | the plan's change text says so; its witness says "before any learner" | inconsistent (finding 6) |
| Every caller of the changed designs is covered | rule companions, dose nodes, MSM, probes, `fit_fold_mechanisms`, DR-TMLE companion slice, companion data | incomplete (finding 1) |
| PCG64 `integers(0, 2**32, uint32)` equals `random_raw` viewed as little-endian `uint32` | four shapes, three consecutive draws, NumPy 2.5.4 | holds |
| The generator state is identical after the fill | `uinteger` differs; `has_uint32` and all future draws agree | false as stated; functionally equivalent (finding 3) |
| The whole band is bitwise | per call, the fast route is used only when the state makes both routes equivalent, and the old route leaves the state that the next call checks. 100k and 10k critical values identical | holds |
| About 1.2x on the band stage | measured 1.117 at 100k and 1.148 at 10k | overstated (finding 5) |
| A lookup gather is slower; folding the affine form into the matmul is not bitwise | not rerun. The argument (column sums of `centred` are not exactly zero) is sound | accepted |
| The arm-by-level design needs no guard after K1a | levels are restricted to {0, 1} (`check_level`), so at most `2K` designs | holds, with the better reason (finding 11) |
| Score accumulation is not material | 0.07 s of 0.38 s at 100k, from stage 0; not rerun | plausible; threshold unnamed (finding 12) |

## Checks with no finding

- The `outcome_by_arm` branch builds the designs and never reads them (comment at `:2733`).
  Making them lazy saves their memory and changes nothing else, as long as construction still
  runs the validation.
- No code outside `cross_fit_companion` and the sites in finding 1 reads `designs`. It is local
  to `fit_nuisances`, and the result reads predictions only. No test reads the outcome
  `predict_designs` as arrays except the vector mutation controls in finding 7. The longitudinal
  tests that inspect `kwargs["predict_designs"]` are on routes K1a does not touch.
- The single-fold `predict_all(model, None)` builds the predictions one design at a time in a
  dict comprehension, so a lazy `rows=None` build holds at most one full design.
- The stacked branch (`:1199-1216`) slices each design and then calls `vstack`. Per-design lazy
  slices give the same bytes.
- `_block_size` returns a multiple of four whenever `n_replicates >= 4`. A whole-band witness
  over 10,000 replicates exercises the fast route on every block.
- K1c changes no RNG consumption: the same 64-bit words are drawn in the same order.
- Study impact, the library decision and rollback are complete for a bitwise E part (plan
  2.4). Thresholds are fixed before runs, the pilot and n rules follow plan 2.2, budgets and the
  RSS guard are declared, and every attempt is kept.
