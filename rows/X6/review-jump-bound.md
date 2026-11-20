# Review: the combined-jump refusal and option B (X6 PR D)

Reviewer: independent agent, 2026-11-20. Subject: `x6-part-d` at 7b4de224,
`tests/canonical/continuous_survival_bootstrap/pilot-diagnosis.md` and its probe
`tests/studies/continuous_survival_bootstrap_ties.py`. Read only; nothing in the worktree was changed.
Line numbers are at 7b4de224.

## Verdict

**Adopt option B, amended, after the project owner signs off.** B is a valid finite-sample bound on
the initial estimator. It keeps the estimand and the first-order theory, and it is the only option
on the table that keeps the bootstrap a bootstrap of the shipped estimator. As written, though, it
would be a silent change: a fit that refuses today would return an estimate that can read
`supported`. Three claims in the note are also wrong. B merges only with the accompaniments in
"Required accompaniments" below.

It needs sign-off because it reverses a recorded decision. Eric's 2026-11-12 decisions made "an
initial fit ... whose combined jump reaches one ... a recordable `DataError`"
(`X91-G-design.md:538-539`). The variance study's page says the refusal is "kept on purpose at 500
units" (`docs/technical-reference/method-evidence/continuous-survival-variance.md:126-131`).

## 1. The diagnosis

**It is right, and I reproduced it.** I reran `bootstrap_readings(45)` from the probe in 56 s. It
gave 3 of 200 refits failed, with largest-jump quantiles 50/90/99/max of 0.175, 0.338, 1.221 and
2.298. All three failures come from unit 961 at the treated arm, which is its counterfactual arm
(it is a control unit). The selected cause-2 member is `CoxHazard('interaction')`, with 5 tied
copies of one event unit. The unit's scores are 164.6, 205.5 and 308.1, the combined jumps are
1.218, 1.484 and 2.298, and the Breslow check reads 5.000. All of this matches the note's table.

The guard is at `engine.py:1350-1353` (`total = dlam.sum(axis=1)`, `combined |= any(total >= 1)`),
and it raises at `engine.py:1372-1378`. The jumps reach it through the single entry point
`InitialHazards.jumps` (`_chunked.py:1142-1165`), and the walk rebuilds them through that same
entry (`engine.py:1749`). A Cox jump is `scale * dbase` (`cox.py:392-417`).

**The note misses the larger cause: positivity.** I read the offending units of draws 45 and 38 in
their original samples (scratch script, not committed):

| draw, unit | X3 | rank of X3 in n = 1,000 | true π(1 given x) | lowest treated X3 | treated units in its factor level with X3 at or below it | original-fit treated-arm score, interaction / main | largest own-arm score, interaction / main |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 45, 961 | -3.28 | lowest | 0.014 | -2.12 | 0 | 21.7 / 8.8 | 18.2 / 19.1 |
| 38, 833 | -3.46 | lowest | 0.012 | -2.48 | 0 | 38.9 / 16.0 | 25.2 / 26.9 |

Each offending unit is the sample's most extreme covariate, outside the treated support. On the
original data the interaction member already extrapolates past every factual score. The bootstrap
then multiplies the noise in that member's interaction coefficients, raising the score to 159 to
428, and multiplies the baseline atom through the ties. The product π̂ S_c of these pairs at the
last time lies under the `auto` floor of 5/(√n log n) = 0.023 (`engine.py:811-815`), so
`last_time_floor_share` most likely already counts them. I used the true π, not π̂.

For a Breslow fit with continuous times, there is also a structural fact worth stating in the
code. A unit at risk at its received arm has jump s_i d/Σ_R. With d = 1 that is below 1, because
s_i is one term of Σ_R. So on an original sample the bound can act only on a cell outside the risk
set: the counterfactual arm, or a time after the unit leaves follow-up. In other words, it acts only
on extrapolated predictions. Under bootstrap ties (d > 1), an at-risk unit can trip in principle
when its own score dominates the risk set. That is rare: here it would need about 5 × 28/515 ≥ 1.

**The probe finding that changes the note's study list.** `continuous-time-survival`'s reported
cell `positivity_4k` (Hage S2, n = 4,000) lost replicates 283 and 292 to `DataError`
(`tests/canonical/continuous_survival/reported-replicates.csv`, 2 of 400). I reran both with the
probe's instrumentation:

- r292 is this guard: combined jump 6.83, cause 1, unit 843 at the control arm.
- r283 is the survival-underflow guard (`engine.py:1355`, largest jump 0.977). B does not move it.

So B moves `continuous-time-survival` too, and the note's claim that it "stay[s] bit for bit"
(`pilot-diagnosis.md:92`) is wrong. That cell is the positivity-violation law. This confirms that
the guard is mostly a positivity signal.

**Message and published text are wrong today, whatever is decided.** The refusal says "A Breslow
jump can exceed one where few units are at risk" (`engine.py:1375-1377`). The variance page and
its pilot diagnosis repeat "at a late time with few units at risk"
(`continuous-survival-variance.md:127-128`; `tests/canonical/continuous_survival_variance/pilot-diagnosis.md:76-80`,
which admits it "does not record which arm trips it"). The probe shows mid-follow-up times with 255
to 353 units at risk and a counterfactual-arm extrapolation. The 8 `v3_half_n` failures were never
read. Read at least two of them with the probe before writing their cause into any page.

## 2. Is B a valid estimator change?

| property | judgement | why |
| --- | --- | --- |
| estimand | kept | B changes the initial hazard estimate only; ψ_a = E F_j(τ given a, X) is the same functional. On a tripped fit the product limit is not a probability, so there is no current value to preserve |
| consistency and rate | kept | Under the default library, with finite coefficients, the Breslow atom is O_p(1/n). Even with normal X3 the largest exp(β x) grows like exp(c√(2 log n)), and the largest bootstrap tie count like log n / log log n, so P(bound acts) → 0, at the original and at each replicate. Bounding initial estimates into the parameter space is standard TMLE practice (bounding Q̄ to (δ, 1 - δ)) |
| score equation and EIC | kept | The walk solves P_n D* = 0 from whatever initial hazards it gets, and `tilt_jumps` keeps each cell's sum below one (`_targeting.py:415-444`). At a bounded counterfactual cell the factual score is untouched. Only the plug-in term F(τ given a, x_i) moves, by at most k/n for k copies |
| bootstrap validity | kept, if B is applied in every fit | A replicate must be the shipped estimator (plan T-d2). The kink of B sits where the true law never is (largest atom → 0), so it does not affect the Hadamard differentiability that the delta method needs. A rule that bounds replicates only would not be a bootstrap of the shipped fit |
| continuity | good | Scaling to 1 - δ is continuous at the threshold (survival factor → δ). A per-cell switch to exp(-ΣdΛ) would jump from 0 to e^{-1} at 1 |
| walk behaviour | **changed; the note is wrong** | See blocking concern 2 |
| silent? | **yes, as written** | See blocking concern 1 |

So B passes CLAUDE.md's "Scientific changes" on the estimand: it is not an approximation to a
different estimand. It fails on silence. The repo precedent for bounding is recorded bounding.
Discrete-time hazard cells at an all-cause hazard of one are held and tagged `constant_node_plugin`
(`docs/architecture-invariants.md:879-884`). The censoring jumps are already clipped to [0, 1]
(`engine.py:1358-1360`), and their effect surfaces in `bounded_share` and `last_time_floor_share`.

**Original samples: refusal or bound?** A refusal is not more honest here. The engine already
returns an estimate, with a recorded floor, for pairs below the positivity floor, which are the
same pairs. Refusing on the hazard extreme while bounding the weight extreme is inconsistent, and
today's refusal blames the wrong cause. The honest behaviour is to bound, record, warn, and label
the fit experimental with a reason that names counterfactual extrapolation. Treating replicates
differently is not available: refusing originals and bounding replicates bootstraps a different
estimator.

## Blocking concerns

1. **Silence.** As specified, B returns an estimate from a fit that refuses today. That fit could
   be cross-fitted with defaults at n ≥ 500 (`MEASURED_N`, `result.py:47`), so it would read
   `supported`, although no registered study gated a fit in which the bound acted (every such fit
   was a failure). The required record, warning and label are listed under "Required
   accompaniments".
2. **The walk floor is global, so the bounded pair resets it.** `survival_floor =
   min(WALK_SURVIVAL_FLOOR, lowest)` takes the minimum over every unit's initial survival at the
   grid's end (`_chunked.py:696-699`). A bounded pair's survival at the grid's end is
   δ × ∏(later factors), below 1e-8. So in every bounded fit, the bounded pair sets the floor for
   all 2n pairs, and every other pair may walk below 1e-8 without being held. The note's sentence
   "the walk then holds the pair as it does now" (`pilot-diagnosis.md:92`) is false. The pair is
   not held; it lowers the bar. The effect is probably small (1e-8 to about 1e-9 or 1e-10), but it
   is a change to the walk's behaviour in exactly the fits B adds. Either:
   - accept it, document it in the targeting docstring (`_targeting.py:56-59`), and pin it with a
     test; or
   - give bounded pairs their own floor (their initial survival) and keep `lowest` over the
     untouched pairs. That leaves every other fit bit for bit, because their floor stays at 1e-8.

   Pick one and test it. Do not leave the note's claim standing.
3. **The witness is blind to the share.** In all 10 failures the cause-1 jump is 0
   (`pilot-diagnosis.md:25`). A witness built on that shape cannot catch a B that drops "keeping
   each cause's share", and the note's own "dropping the share breaks the split" mutation would
   pass vacuously. The witness needs two nonzero causes at the bounded cell, as CLAUDE.md requires
   ("a nonzero witness").
4. **The list of moved studies is incomplete.** Add `continuous-time-survival` `positivity_4k`
   (r292). Then prove that nothing else moves with the A/B replay at `--rtol 0`
   (`docs/architecture-invariants.md:62-75`), not with the failure files alone. B must leave
   arrays untouched (no rescale, no copy arithmetic) when no cell reaches 1 - δ.
5. **Owner sign-off** on reversing the 2026-11-12 decision (`X91-G-design.md:538-539`).

## Required accompaniments

- **Placement.** Apply B inside `InitialHazards.jumps` (`_chunked.py:1142-1165`), the one source
  of the guard's jumps, the walk's rebuilt jumps (`engine.py:1749`) and the replay check
  (`engine.py:1331-1349`). Applying it at the guard alone would let the walk read unbounded
  hazards. Keep a hard refusal for a cell whose sum is NaN or infinite.
- **Record.** Add a `ContinuousSurvivalRecord` field next to `bounded_share`,
  `last_time_floor_share` and `frozen_share` (`engine.py:149-160`), say `jump_bound_share`. It is
  the share of (unit, arm) pairs with at least one bounded cell, split by whether the cell was at
  risk at the received arm. Add a `mean_jump_bound_share` column to every continuous study's
  `targeting-readings.csv`. In the bootstrap, record per fit how many replicates the bound acted
  in, and add that column to the declared study's readings.
- **Warning.** Emit one warning per fit in which the bound acted. Name the cause, the arm, the
  number of pairs, and that their predicted risk score exceeds the whole risk set's, meaning the
  hazard model extrapolates to covariates the arm does not cover. Give remedies: check the
  treatment probabilities, use a library without the arm interaction, or use earlier target
  times. Inside replicates, aggregate into the bootstrap's record rather than warning 200 times.
- **Support label.** A fit with `jump_bound_share > 0` reads `experimental` with a reason
  (`result.py:323-411`). The reason states that the hazard fit put a combined jump of one or more
  at a counterfactual arm for k pairs, which the engine bounded, and that the registered studies
  gate no such fit. A bootstrap interval's label is already experimental; add the replicate count
  to its reason when nonzero.
- **Refusal-table and reader text.** Remove the combined-jump refusal from the continuous-time
  refusal list in the technical reference. Add the bound, with its δ and its record field, to the
  continuous-time survival technical page. Correct `continuous-survival-variance.md:126-131`,
  `continuous-survival-functionals.md:76-78` and `docs/roadmap.md:711` after regeneration. Follow
  the prose-ledger procedure in CLAUDE.md.
- **Tests.**
  - Repurpose `test_continuous_survival.py:921-935` and `test_continuous_survival_blocks.py:1309-1318`.
    The uniform 0.5 case should now bound and then fail on underflow, or fit. Assert which.
  - Nonzero witness (user learner, one unit, counterfactual arm, two causes 0.9 and 0.6 at one
    time). Fits; the cell sums to exactly 1 - δ; shares are 0.6 and 0.4 to 1e-15; the warning
    fires; the label reads experimental; `jump_bound_share = 1/(2n)`.
  - Mutation controls:
    - threshold 0.5 breaks the anchored bit-for-bit fit;
    - dropping the share breaks the witness's split;
    - bounding only at the guard (not in `InitialHazards.jumps`) breaks the identity between the
      walk's `initial_psi` and a hand plug-in from the bounded jumps;
    - δ = 0 makes `conditional_risk` divide by zero (`_targeting.py:220`), which the witness must
      catch.
  - A floor test for blocking concern 2, whichever design is chosen.
  - A witness at a factual at-risk cell (user learner), so the record's split is exercised.
  - An A/B replay at `--rtol 0` over the committed continuous studies.
  - The pilot draws 38 and 45 refit with no failure, and their bounded-replicate counts are
    recorded.

## 3. The other options, and ones the note missed

| option | verdict |
| --- | --- |
| A, Efron ties | rejected correctly; it raises the atom |
| C, jitter or smoothed bootstrap | not the shipped estimator's bootstrap; it leaves original-sample refusals; rejected |
| D, counting or tolerating these refits in C6 | **rejected, more strongly than the note says.** The failures are not missing at random: they are the replicates that duplicate a tail unit and its event, so they sit in one tail of the treated cause-2 risk. Dropping them biases the percentile interval in a known direction, and raising the tolerance hides draw 38's 3.5% |
| E, exp(-ΔΛ) everywhere | valid but moves every fit; no reason to pay that |
| F, clipping counterfactual scores | moves every extrapolating fit, not only the failing ones; rejected |
| refuse at fit time with a clear message, and let C6 count the replicates | honest for originals, but it leaves the bootstrap study unrunnable without D, and D is biased. Ship the message correction regardless of the decision; on its own it is not a solution |
| S, selection-aware (the selector drops a member whose predictions trip the guard) | viable and principled for the default library: in draws 38 and 45 the main member does not extrapolate (8.8 and 16.0 against own-arm maxima of 19.1 and 26.9). It moves only fits that refuse today. But the guard reads the sum over causes while selection is per cause. A one-member or user library still trips, so B or the refusal remains as a backstop. Cross-fitting would have to read held-out covariates during selection. And it changes a cause's whole hazard where B changes one cell. Keep it in reserve; it is not needed now |
| treating the excess as Monte Carlo negligible | not available: a tripped refit has no value to count, and the failures cluster (3.5% in draw 38) and correlate with the estimate |

## 4. Studies each viable option moves

| option | moved registered results | unregistered |
| --- | --- | --- |
| B (amended) | `continuous-survival-variance`: 8 `v3_half_n` fits (`failures.csv`). `continuous-survival-functionals`: 1, `functionals_cf_1k` r10023 (an n = 1,000 cross-fitted cell, `failures.csv`). `continuous-time-survival`: `positivity_4k` r292 (reported cell, `reported-replicates.csv`). `continuous-survival-causes`: none recorded. Each must be confirmed by A/B replay; a regeneration also refreshes every `targeting-readings.csv` for the new column. If the floor redesign changes `lowest` for untouched fits, which it should not, every study moves | the bootstrap pilot (draws 38 and 45 and the extension), and the pending `refuter_calibration_continuous_survival` |
| S | the same fits, if the fallback member rescues them, with different values | same |
| status quo with a corrected message | none; the declared bootstrap run stays refused | the bootstrap study needs a redesigned failure rule |

On the verdict claim: 10 added fits out of 6,000, 14,800 and 400 are unlikely to move any gated
verdict. `positivity_4k` is reported, not gated. As the note says, that claim needs the
regenerations to confirm it.

## Evidence I produced

- `bootstrap_readings(45)` rerun: 3/200 failures, matching the note.
- An original-sample read of units 961 and 833: covariates, true π, and Cox scores by member.
- `positivity_4k` r283 and r292 rerun to the checks: r292 trips this guard (jump 6.83), and r283
  trips the underflow guard.

The scripts are in the session scratchpad, uncommitted. The probe itself was run unchanged against
`x6-d/src`.
