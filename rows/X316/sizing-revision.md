# X316 replication counts and cost by wave
Rev 4, 2026-12-24

Part of [§§5.3–5.4](plan.md). This specifies a design calculation. No pilot law,
replay frequency, replication count, probability of success or spend is certified.
See [studies, Sizing](../../guide/studies.md#sizing), [width §5](width-plan.md)
and the [Wave A roster](wave-a-nuisances.md). Library paths below are under
`tests/studies/` at `4332c5dfc772`. Reconcile the release base (currently
`2239d9229ed`) and pin actual code, gates and rosters before each design review.

## Fixed allocation before the first wave

Each entry bounds the probability of **any** required miss within its column,
including all sizes, variants, arms and controls together. The all-gates column
includes the calibration column. Do not add the two columns.

| Block | Calibration family | All gates |
| --- | ---: | ---: |
| A | .01250 | .0250 |
| B | .01250 | .0250 |
| C | .01250 | .0250 |
| D, G68 | .00625 | .0125 |
| D, G51, reserved while held | .00625 | .0125 |
| Total | .05000 | .1000 |

By the union bound these imply at least .95 and .90 respectively across
the planned program, irrespective of dependence, and at least .90 for every
included cell. These are conditional design guarantees under the specified
models, without a claim about unmodelled departures. An unfinished block has
a reservation only. Report the achieved bounds on completed blocks separately.
Never transfer unused shares, select later designs on earlier verdicts or
reopen a completed count. A may certify once its own dependencies, reviews
and design pass. No B–D pilot or sizing result is needed. Historical G14
remains a separate pending fixed census with its own release dependency.
No G51 work is released by this allocation.

## What one validation trial measures

Freeze an independent expected roster before pilots, reconcile the actual
declarations before validation and fail on any difference. A trial generates
one future block. In A sample the [paired data vectors](wave-a-nuisances.md#paired-sampling)
jointly across nuisance fits, preserving eight independent configurations.
All three saturated streams enter both intersections for their calibration
gates and all gates for their remaining obligations. Use whole fit vectors, jointly indexed through losses,
including paired variants, plans, endpoints, widths, warnings, failure
witnesses and discordances. Preserve every shared stream and use independent
streams where specified, including separate primary and property samples.
Index fresh noise by requested ID, including lost IDs. Never count a derived
control as another independent fit.

* Read §5.3 exactly, including its revised shifts. Evaluate the 99% Student
  bias rules with empirical SD and signed control, the primary exact .90
  coverage floor and [.80,1.20] SE check, point-only exceptions and independent
  bias properties. Use actual endpoints and critical values, exact integer
  Clopper–Pearson acceptance sets, and the actual failure clauses, including
  worst-case losses. Recompute observed coverage after displacement. Count the
  [.92,.98] coverage, [.93,1.07] SE ratio, both applicable efficiency intervals,
  and all calibration controls including displacement in **both** columns.
  Count every other required decision in all gates, including failure budgets,
  paired gains where claimed and any other owner obligations. Test control
  power under the controlled alternative, with the declared strict inequalities.
  Keep individual miss frequencies and joint trial indicators.
* Rebuild width candidates, eligibility, pruning and final exact-target matches
  on the trial, separately by required positive, phase, size, variant and arm.
  At least `R − floor(R/200)` requested draws must be fully answered. Count
  lost vectors and unanswerable event deficits (event units below four times
  columns) once in that same allowance. No design from a red or ineligible
  source, pooling or filtering the statistical sample. A required width miss
  counts in all gates even with green statistics. Record raw and answered
  shares, mandatory misses, holds and dependence on each answer. A diagnostic
  contributes no design even to pruning. First freeze the required-only
  answers, then score the [paired misses](wave-a-nuisances.md#companion-feasibility-at-4332c5dfc772)
  for every arm. Keep mandatory companion misses in all gates even when
  their performance positives are omitted. Verify invariance under deletion
  of diagnostic columns from the same trial before donor reconstruction.
  Check every pilot against exact
  history probabilities where available and stress rare losses, constant paths
  and unseen tails as required by width §5. For an independent mandatory loss
  probability p, Bin(R,p) CDF at floor(R/200) is only an **upper** bound on
  passing. Zero pilot losses do not establish a negligible tail. Resolve a
  material unexplained sensitivity before locking R.
* Keep a predicted real shortfall gated. Only prior independent approval of
  its diagnosis, precise cell and named owner permits omitting that miss from
  the applicable sizing minimum. Report the intersections with and without it
  on identical trials. Never assume that cell passes to supply another's
  width, remove its controls, waive mandatory width or excuse a defect.
  Preserve at-target checks for correctly functioning cells. Use §5.5 for
  every actual red, including the finite-sample criteria and holds.
* Include every required estimator and control gate. Size and report adaptive
  companions at the same R with full instruments, and also show results
  including their diagnostic misses. A solely diagnostic adaptive miss starts
  investigation under §5.5. It never automatically denies or earns a label.
  Unresolved estimator defects hold the claim. No gate reads learner error.
  Keep mandatory design integrity and width requirements. Separate ungated
  stresses from the intersections and plan their detection probability under
  their own reviewed design.

See `evidence/inference.py:113–183,218–225,269–302`,
`evidence/performance.py:150–205`, `evidence/properties.py:1078–1117,1198–1242`,
`evidence/property_verdicts.py:295–349,1043–1108,1515–1560,3118–3220`
and `curve_levels_properties.py:84–146,337–382`. Verify the live harness and
failure routes against the independent roster, including loss of an entire cell.

## Pilot laws and search

1. Use reviewed pilots disjoint from certification, 400 per fit stream
   (one pilot vector per paired data ID). Extend the whole vector to 1,600
   for any plug-in pass below .90, doubtful support or unstable dispersion.
   Diagnose departures before sizing. Record means, SDs, dependence, tails,
   losses, widths, pilot uncertainty and held-out nuisance diagnostics.
   Freeze controls and any disjoint pilot scales once. Extend further under
   review for inadequate support. Pilot observations never enter certification.
   In A tabulate M,B,C by target and phase before and after pruning, highlighting
   fractional Q discrepancies, asymmetric losses and ties near retained minima.
   Empirical resampling can repeat extreme units and hide companion misses.
   As a sensitivity check use reviewed fresh independent pilot batches of the
   candidate phase lengths for vulnerable designs. Fit whole paired vectors,
   rank once per batch with no duplicated sampling IDs and compare held-out
   miss counts, boundary gaps and tail overlap to the predictive distribution
   at that R. Before that check freeze batch counts, discrepancy tolerances
   and ability to detect a change that exhausts the projected block headroom.
   Account for every affected phase and cost. If tail behavior cannot be
   resolved or a mandatory share remains infeasible, hold for redesign.
   Never use an empirical zero or matching widths alone to clear A.
2. **Predictive** trials resample the pilot vectors to pilot size once per
   independent pilot per trial, then draw requested rows from that empirical
   population. Share that population across stages informed by the same pilot.
   **Ideal** trials use the pilot shape with valid errors centered and scaled
   to target spread (the efficiency SD divided by √n when required, otherwise
   mean SE), scaling reported SEs to the same mean. Rebuild endpoints by the
   actual rule. On whole valid vectors solve for positive minimum-relative-
   entropy weights matching zero mean error, target second moment, target mean
   SE and .95 coverage on each interval coordinate. Center point errors only.
   Keep loss-pattern probabilities fixed and balance valid moments conditional
   on availability. Preserve linked widths and derive controls afterwards.
   Check attainable moments, effective support, tail stability, paired
   identities and agreement on extended pilots. Infeasibility, broken
   identities or material instability require further design review before use.
3. Require both models. The guide's at-target fallback is confined to pilot
   uncertainty that prevents predictive calibration sizing. Before search
   document per arm the pilot SD of the population SE ratio against .07,
   the predictive mass outside the band even at infinite R, coverage and
   pilot-extension diagnosis. Near half the half-width (SD around .035)
   warrants this check, never automatic exclusion. Require independent review
   of evidence that uncertainty prevents sizing after required extensions.
   A confirmed departure uses the shortfall process. If fallback is approved,
   also validate a **mixed** model retaining predictive vectors elsewhere and
   idealizing only affected calibration coordinates, preserving losses,
   pairings and width obligations. Require ideal and mixed bounds and report
   unmodified predictive bounds too. Preserve predictive obligations on
   unaffected gates even within a shared vector. If the joint construction
   cannot do so, extend the pilot or redesign before proceeding.
4. Search pooled calibration R in steps of 400 from 400 through at least
   6,400 and extend without an arbitrary maximum. Start primary and separate
   point-property counts at 1,600 and increase in steps of 400 if binding.
   Use frozen search streams and 2,000 common-prefix trials per model for
   ordering and costing. A delta-method screen may prioritize replays and
   estimate costs here only. Search never qualifies a count. Validate candidates
   in increasing calibration R, retaining the first that establishes both
   bounds with sufficient primary counts. Record every smaller failure or
   rigorous exclusion. A necessary gate alone can exclude a count if even
   its exact-law upper pass bound is insufficient (for example the sum
   of Bin(R,.95) mass over accepted ideal coverage counts without losses
   when the frozen law has none). Never infer failure from a delta
   approximation or assume monotonicity across integer cutoffs. For ambiguous
   cases use larger fresh validation looks. Freeze the candidate, streams,
   models, exceptions and trial count before each look. No certification
   data enter this process.

## Resolving the actual paired bootstrap

The reference is full replay of the harness's 10,000 paired resamples and
linearly interpolated .005 and .995 quantiles, including common indices,
distinct seeds and all failure paths. Use independent resampling randomness
across validation trials, with the production sharing graph within each.
The design probability integrates over resampling randomness. Commit fresh
independent certification seeds before use. Never screen actual certification.

For validation only, a rigorous conditional bound can avoid most inner draws.
Allocate **δ = .0001 per trial** across all skipped decisions by a fixed
roster split. Charge the full δ to each reported miss bound. Conditional on
the outer vectors, skip only if the probability of **any** wrong skipped
decision is at most δ by summation. Decide what to replay before inspecting
any inner draws. Replay a whole linked group when any effect on eligibility,
loss accounting or shared summaries is unresolved.

For ordinary complete ratio cells let r be the resampled length, k=(r−1)/r,
Y the spread column minus its outer mean, Z the reported SE and z its outer
mean. For one paired resample write A=mean(Y²), M=mean(Y), H=mean(Z).
The variance is (A−M²)/k. For a positive ratio threshold t, define

    L = A − k (2 z H − z²) / t²
    D = L − M² − k (H−z)² / t².

Ratio ≥ t implies D ≤ 0 and ratio ≤ t implies D ≥ 0 for valid nonnegative
SEs and positive spread. Thus bound the former by the sum of probabilities
of |M| > a, |H−z| > b and L ≤ a² + k b²/t², the latter by P(L ≥ 0).
For empirical SD ≤ s use |M| > a or A ≤ k s² + a², for SD ≥ s use
A ≥ k s². Reported efficiency uses H directly. Convert efficiency margins
by the exact scale. For each linear mean tail P(mean(X) ≥ c), any λ ≥ 0
gives the upper bound `[mean_outer exp(λ(X−c))]^r` by independence and
Markov's inequality. Negate for the other tail. Choose a,b ≥ 0 and λ from
outer data only. Any evaluated bound suffices. Enclose arithmetic outwards
including production rounding and ties, or replay.

With one-resample bad-side probability bounded by q, a bad percentile needs
at least 50 bad values among 10,000 (zero-based lower index 49.995 and upper
9949.005). Charge the exact Bin(10000,q) tail from 50 per side. Separately
charge 10,000 times an upper bound on **any single-draw invalidity**, including
zero spread, as this can invalidate the whole calculation. Use the SD bound
above with a safe numerical floor. If no valid enclosure, if resamples are
not conditionally IID, for nonstandard statistics, or if the charge exceeds
its share, run full replay. No normal or delta endpoint qualifies a cell.
Check inequalities on enumerated small resamples, compare to real replay on
boundary, invalid and random fixtures, and independently review the arithmetic
and stream assumptions before enabling a skip. Until then price full replay.

## Validation precision and design test

For attempt j=1,2,… within a block spend one-sided tail
`α = .01 / (5 × 3 × 2 × 2 × 2^j)` per bound. This covers all blocks,
three models, both columns and two readings (full and applicable) over all
attempts, including changed counts or pilots. Use fresh independent trials
disjoint from search, past attempts and certification. For x trial misses
out of N use the exact one-sided binomial upper confidence limit U (1 at
x=N). Require **U + δ ≤ the allocated share** for each binding reading.
Indeed a trial's true miss can exceed its simulated miss only on a wrong
skip. Thus δ bounds the probability difference, while the summed .01
controls validation error conditional on the pilot models. Report counts,
U, δ, remaining headroom and pass lower bounds. No independence across
columns, cells, models or blocks is required.

Plan at least 8,192 trials for A–C and 16,384 for each half of D. Before
each look invert the exact binomial CDF at α and budget b = share − δ to
get the largest acceptable x. At the **search-projected** trial miss rates
compute the chance of clearing those integer cutoffs, summing failure
probabilities across binding readings. Require ≥.90 joint clearance at the
design alternative. Increase N for near-boundary feasible candidates. If
search predicts a miss above b, test it directly or exclude by a proved
necessary condition. Report the clearance curve including alternatives
near b. A design exactly at the confidence boundary cannot promise .90
clearance. Retain inconclusive results as such. For a candidate that cannot
qualify, stop **only for futility** as soon as any binding miss count exceeds
its final fixed-N cutoff even if every remaining trial passes. Evaluate cheap
clauses and likely failures first. Log the exact partial counts, IDs, skipped
work and reason. Never quote a stopped fraction as a probability or make an
early acceptance. Complete every validating trial for a selected count.

For example, at j=1 a projection ≤ .33 b in each binding reading has ample
margin at those trial counts. Here Nb ≥ 100.76. The lower binomial tail
at .57 Nb under b is at most exp[−Nb(1−.57+.57 log .57)] < 1/24,000 < α = 1/12,000.
Hence counts through floor(.57 Nb) qualify. Under .33 b the chance of
exceeding that cutoff is at most exp[−Nb(.57 log(.57/.33)−.57+.33)] < .001.
These exponential bounds follow by applying Markov to the binomial moment
generating function and using 1+u ≤ exp(u). Even twelve readings together
clear with probability above .988 there. This illustrates validation power,
without asserting pilot predictions or imposing .33 b as a design threshold.

Freeze all trial bitsets, conditional charges, pilot laws, hashes, counts,
stream graph, costs, exceptions and replay instructions for that block.
The design test reconstructs both intersections and bounds, detects missing
or duplicated draws, cells, dependencies, failed joins, altered endpoints,
improper width donors, skipped charges, seed collisions and omitted attempts.
Pin α at j=1 and 2 to 1/12,000 and 1/24,000. Recompute the geometric
sum over all 60 bounds per look, the example and the exact integer
cutoffs with the same formula. Reject skipped or reset attempt indices.
Require independent review before declaration and the final pre-run review.
No post-verdict top-ups or changing a gate.

## Cost before booking

Price each searched and validated count separately. For each fit stream use
(pilot + primary + properties + diagnostics) × measured CPU seconds per fit,
counting shared fits once. Add training, assessment, width and artifact work.
Wave A before variants has 19 fit streams and 155 positives per phase. At
400 + 1,600 + 6,400 this is 67,200 data draws and 159,600 fit calls.
At illustrative 5 s for fifteen small streams and 20 s for four large ones
it is 361.7 core-hours before adaptive overhead. Reprice extensions,
internal validation and variants. A full additional tail-check batch at
both phase sizes adds 152,000 calls or 344.4 illustrative core-hours.
Budget the actual number and scope of batches before approval.
For G68, 742.12 s for JI including training per draw at 8,400 draws is about
1,732 core-hours (`deep_ltmle_stack_pilot.py:110–128` and the first 40 draws
in `tests/canonical/deep_ltmle_stack/pilot/n2000/part-r000000.csv.gz`).
Measure actual sharing and extra
horizon work. Reserve no G51 hours while held.

For each model and candidate tally outer vector generation, width sorting,
joins, exact gates, bound computations and full replay. A replay pass costs
10,000 × r indexed draws. Count actual passes per seed and statistic group.
For scale, 3 models × 8,192 trials × 155 cells × 5 passes × 10,000 × 6,400
is 1,219.0 trillion indexed draws at full replay. At an illustrative 20 million
per CPU-second this is 16,930 core-hours, or 16.9 at .1% replay and 169.3 at
1%, **plus** the outer and screening work in every case. These are scenarios,
not achieved rates. Include all candidates, looks, disjoint checks and final
unscreened summaries. Measure throughput, replay fraction and conservative
upper costs on a reviewed representative shard per family before scaling.
If screening is ineffective, redesign the calculation under review or stage
full replay across months. Never lower R, omit a cell or assume a saving.

Stream one fit block and bootstrap batch per worker. At r=6,400 a 1,000-row
batch of int64 indices and two float64 columns alone occupies 153.6 MB.
Measure peak including scratch. Keep ≤3 GiB per worker at six workers or
reduce concurrency. Join shards on block, look, model and trial, checking
deterministic replay and complete IDs. Apply §5.4's live ledger, launcher,
review, checkpoint and recovery rules to sizing too. Include setup, storage,
upload, rounding, retries and preemption reserve before each reservation.
Block execution until there is a feasible measured shard and spending plan.
