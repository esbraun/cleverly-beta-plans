# X99 study design review 2: the remediation of `study-design-review.md`

Reviewed 2026-11-30. This is a narrow re-review of the remediation, before the learned-cell
(N-sl) cloud pilots. Code: worktree `/home/user/x99-study`, branch `claude/x99-study-wt`, diff
`435da125..8f109395`, read only. Plan rev 6.5 (sections 5.3-5.6 and 6 as amended);
`progress.md` "2026-11-30 PR 4c" and its addendum; `guide/studies.md`.

Checks run:

- The design and run tests at `-n 2`: 78 passed in 61 s.
- The committed pilot outputs re-read: `extpilot-*`, `m4-*`, `paired-is*`, `v_cf-n16000-*`,
  `vcf16k-*` and `learned-bound.json`.
- The exact-EIF check of the V-cf addendum, applied to the other four fixed calibration cells on
  their 2,000 extended-pilot draws (mean SE and empirical SD over `laws.efficient_sd`/sqrt(n)).
- A count of `CellMeans` fallback predictions (a cell the fold never saw) on 10 fits each of
  V-cf at n = 4,000 and 16,000, and of Q-cf, P-cf and K-cf at n = 4,000.
- One law-N fit, to see which node fits `nuisance_errors` reads.
- The `n = 16,000` draw against the `n = 4,000` draw on the same seed.

**Verdict: fix first.** No blocker. One major, N-sl's nuisance columns, has to be fixed before
the cloud pilots: the fitted nuisances are not saved, so a column left out now can only be added
by refitting about 41 CPU-h. It is about an hour of work. The other two majors and the minors
gate the declaration, not the N-sl pilot. Once major 1 lands with a test, the N-sl pilot and
extended pilot can go to the cloud.

Counts: **0 blocker, 3 major, 7 minor, 3 nit.**

## What holds

- **B1 is fixed.** `PRIMARY_REPLICATES` and `R_SNM_P0` are 4,400.
  `test_the_whole_study_passes_at_its_design_values` (`test_blip_projection_design.py:493`)
  multiplies these readings:
  - 37 positive calibration rows and 6 joint rows;
  - 6 robustness rows, 17 positive bias rows and 5 primary estimands, each at zero bias;
  - 6 bias controls at their exact gaps, and C-later's 3 controls at their exact ratios.

  The product is 0.985. It leaves out the primary's coverage and SE-sanity legs
  (`performance.py:232`). At R = 4,400 those pass with probability close to 1, so leaving them
  out is harmless.
- **M2's split is right and tested.** The wrong nuisances are now intercept-only (`Constant`).
  - `test_each_robustness_row_is_witnessed_by_its_both_wrong_gap` builds the witnessed set from
    the both-wrong gaps at 0.3 SD. It asserts that set equals `WITNESSED` and equals the
    `double_robustness` readers, and that every other D-* row is a positive `bias` row.
  - The gaps are recomputed: Q and g give (-0.010, 0.108, -0.671, 0.267, 0.175) SD; pi and R
    give (-0.641, 0.029, 0.593, -0.002, 0.048) SD.
  - That gives 6 robustness rows and 14 bias rows. The single-wrong limits stay exact.
- **M3's learner changes are right.** `SquaresOfContinuous` squares only columns with more than
  two values. `EarlyStoppedCatBoost` holds out 20% (stratified for a classifier), with a
  30-round patience, `use_best_model`, one thread, and `random_state` reachable by
  `seed_unset`. Its test shows that it stops early and reaches the target. This follows Eric's
  guidance (early stopping, at most 300 trees).
- **M4's readings match the committed rows** (`m4-pilot-rows-read.csv`):
  - No positive row's bias is confirmed. The largest is D-pi `a3_1_intercept` at +0.098 SD.
  - C-pre reads -0.70/+0.64 SD, C-V -0.42 SD, and C-later 0.13-0.14.
  - C-untargeted's intercept reads -1.27 SD.
  - SNM-P0's paired rows pass with 0.994.
- **The P-is decision is not gaming.** P-is moves to reporting only together with a downgrade
  of the claim: the in-sample configuration ships `experimental`. So no gate gets easier to
  pass. The paired diagnostic (`paired-is.csv`) supports the cause it names.
- **The minors and nits marked fixed are fixed:**
  - `snm_s` and `p0_paired` are keys of their own on their source's stream;
  - `stage` is a column, and `(cell, replicate)` is refused when repeated;
  - `l_1000` is in `reported_scenarios`;
  - the stream test covers both records and `replicate_seed`.
- **The catboost extra follows `contributing.md`'s first route.** `uv.lock` adds catboost
  1.2.10 (with wheels for cp311-cp314), graphviz, plotly and six, and moves nothing else. mypy
  has `ignore_missing_imports` and does not check `tests/`. The design module is in `ONCE`
  (`tests/tiers.py:59`), so the catboost test runs once, on 3.13 locked. The CI cost is minor 3.

## Major

**1. N-sl's nuisance columns describe node 1's fit only: they miss node 2's nuisances, the
`sin(pi W1)` arm and stage B.** `nuisance_errors` (`tests/studies/blip_projection.py:452-475`)
reads `result.node_fits[0].repeats[0]` (`:457`) and, for the outcome, the time-2 step of node 1's
regimens (`:466`). On a law-N fit those regimens are `(0, 0)` and `(1, 0)`. Node 2's fit is
`node_fits[1]`, on the 1,580-row sub-panel with regimens `A2 = 0` and `A2 = 1`, and it is never
read. So:

- `rmse_outcome` is the outcome regression at `A2 = 0` only. In law N's `Y`, `sin(pi W1)` enters
  only through `A2(...)`. The column therefore measures the arm with no sine term, the arm the
  squared GLM nearly contains.
- `rmse_g2` is node 1's fit of `A2`, not the mechanism of node 2's own fit.
- No column measures the stage-B regressions (`prefix_fits[1]`). Stage B is where the sine
  enters through gamma_2 (`design_numbers.sine_miss`) and where the study says a learned stage B
  is exercised. Review 1's M3 fix asked for "the stage-B target"; plan 5.3 ("What N-sl
  records") and 5.5 ("Learned rows") say a red N-sl row is read against these columns.

Three of N-sl's five rows (node 2) therefore have no nuisance error recorded, which is exactly
where a learner miss is likeliest. `learned_bound`'s docstring (`:513`) calls `rmse_outcome`
"node 2's regression, the one that carries the remainder's product at both nodes", which is not
what it reads.

*Fix, before the cloud pilot.* Add these columns:

- node 2's own `g2` on its sub-panel;
- node 2's outcome regression at `A2 = 1` and at `A2 = 0` (truth `law_n.y(w1, w2, a1, l2, a)` on
  the rows at risk);
- the stage-B regression error at node 2. Its target is closed form: a two-term sum over `L2` of
  `law_n.l2` times the node-2 quantity it regresses.

Keep the node-1 columns and name each column by node and arm, for example
`rmse_outcome_n2_a1`. Add a design test that fits one cheap law-N fit (GLM learners, two folds,
as in the check above) and asserts that every column is finite and reads the node it names.
`learned_bound` can then take the node-2 outcome error for node-2 rows. The fitted nuisances are
not saved, so these columns cannot be added after the cloud pilot without refitting.

**2. Q-cf carries V-cf's signature at n = 4,000, and the declaration should decide it now.** The
exact-EIF check of the V-cf addendum, applied to the other four cells' extended-pilot draws,
gives:

| row | Q-cf SE / EIF SD | Q-cf SD / EIF SD | SE / SD |
| --- | --- | --- | --- |
| `a2_1_intercept` | 1.032 | 1.071 | 0.964 |
| `a2_1_l2` | 1.033 | 1.045 | 0.989 |
| `a2_1_a1` | 1.032 | 1.032 | 1.001 |
| node 1 and node 3 rows | 1.022-1.030 | 0.995-1.022 | |

A 2,000-draw SD has a Monte Carlo SE of about 1.6%, so node 2's intercept SD sits about 4.4 SE
above the exact efficient SD while its SE carries 3% of the excess. That is V-cf's pattern
(V-cf's SD / EIF 1.032-1.078 against SE / EIF 1.031-1.044). Q-cf's joint row covered 0.9325
(not confirmed at the step-3 level). The cell's extended-pilot `plug_in_with_joint` is 0.343
(`extpilot-cells.csv`).

At its reading:

- the `a2_1_intercept` row passes R = 4,400 with about 0.76;
- the joint row passes with about 0.77, since the 99% Clopper-Pearson lower end clears 0.92 only
  when the estimate is at least 0.930.

P-cf, K-cf and S-cf show no such excess: their SD / EIF is within noise of their SE / EIF.

Plan 5.4 lets Q-cf proceed, because no leg is confirmed. But the mechanism behind V-cf's stop has
now been diagnosed, and Q-cf shows it on the same instrument. The cause is finite-sample
variance in sparse saturated cells that the first-order variance does not carry; Q-cf's version
comes from 80% node-1 retention and stage B. Declaring Q-cf at n = 4,000 accepts roughly a
one-in-three chance that a gated row the study already understands turns red. Under 5.5 that red
would read as an anti-conservative defect suspect.

*Fix, before the declaration.* Run `--size-diagnostic q_cf 16000 2000` on the `vdiag` stream.
At about 8 CPU-s a fit that is about 4.4 CPU-h; 8,000 is a cheaper middle point. Then decide Q-cf
by the same rule as V-cf and write the rule once in plan 5.3: a calibration cell whose
exact-EIF check shows an SD excess its SE does not carry runs at the n where that excess closes.
Pricing Q-cf at 16,000 adds about 9.8 CPU-h at R = 4,400, inside the 198 CPU-h budget. If Q-cf
stays at 4,000, write its designed pass at the extended-pilot reading (about 0.6) into the brief
and the declaration, so the red is not a surprise.

**3. The n = 16,000 move is sound on the defect question. The claim must still carry the
n = 4,000 reading.** The diagnosis holds:

- At n = 4,000 the reported SE is above the exact efficient SD on every row.
- At n = 16,000 both the SE (1.007-1.010) and the SD (0.977-1.030) converge to the efficient SD.
- The correlations agree to 0.03.

So this is a second-order term, not a bug. "Raise n, not R" matches plan 5.4's exit (a design
change under a fresh declaration; raising R is refused) and `guide/studies.md` "Red cells".
Plan 5.4 step 5 now lists "a size" among the design changes, a word added after this pilot was
seen (see minor 6).

The move does make the gated cell easier to pass. The guide's "Never game" rule forbids changes
whose *effect* is to make a test less meaningful, and the move is defensible only because the
claim reports what was found at 4,000. Neither plan 6 nor plan 7 says it:

- 6 names only "G66.survival (V-cf at n = 16,000, with no adaptive claim)";
- 7 has nothing on V-cf.

A user fitting survival at n = 4,000 with comparable node-3 sparsity gets joint coverage near
0.927, with two coefficient SEs about 3% low.

*Fix, before the declaration.* Plan 6 and the docs plan of 7 should give G66.survival's `limits`
(and the method-evidence page) these facts:

- the interval evidence is at n = 16,000;
- at n = 4,000, with about 1,700 units at risk at node 3 over 64 saturated history cells, the
  joint Wald coverage was 0.927 and the SE ratios 0.968-1.012, on 2,000 draws;
- the shortfall closes with n.

If Q-cf moves too (major 2), G66.pre_node_censoring gets the same sentence.

## Minor

1. **N-sl's red reading is diagnosable only qualitatively.** The restored bound
   (`learned_bound`, `blip_projection.py:513-563`) divides by the worst-case product
   min(g1·pi·g2) = 0.020 (`_law_n_positivity`, `:498`). The 43-87 SD it reports is therefore a
   property of the Cauchy-Schwarz form and says nothing about N-sl. Recording that it "does not
   hold" is honest, but the record then holds no number linking nuisance RMSEs to bias or SE in
   SD units. Even with major 1 fixed, a red N-sl row reads against error magnitudes alone.

   *Fix (can follow the cloud pilot).* Add a paired oracle diagnostic like M1's. Fit N-sl's
   extended-pilot draws on the same folds seed with law N's exact `g`, `pi` and `Q` (and the
   closed-form stage-B target) as fixed learners, and report the paired SE ratio, SD ratio and
   bias. The draws and folds can be reproduced from their seeds, so this runs locally afterwards
   at GLM cost. Then a red learned row with a green oracle row is a learner miss. An oracle here
   is a diagnostic, not a gated cell, so the guide's "substituting an oracle" rule does not
   apply. Alternatively, compute the exact remainder per fit from the closed forms.
2. **One pre-node row has no nonzero witness asserted.** `test_the_both_wrong_gaps`
   (`test_blip_projection_design.py:279-287`) checks the gaps at `atol=5e-3` SD:
   - the pi-and-R node-3 intercept reads -0.002 SD, so a gap of exactly zero would pass;
   - the Q-and-g node-1 intercept reads -0.010 SD, only twice the tolerance.

   These rows are now `bias` positives. Their double-robustness evidence is the exact-law
   single-wrong check (to 1e-8), which CLAUDE.md says needs a nonzero witness. The prefix unit
   tests (B11, `test_blip_projection_prefix.py:300-330`) assert exactness at every node but
   witness only node 1's retention. *Fix:* for every D-* row, assert that the both-wrong gap
   exceeds a floor far above `EXACT` (for example 1e-3 SD in absolute value). Make node 3's
   pre-node witness nonzero with a wrong node-2 retention, or state in G66.pre_node_censoring's
   limits that node 3's pre-node double robustness has no witness.
3. **The catboost extra caps the "latest" CI jobs and is a published, undocumented extra.**
   catboost 1.2.10 requires `numpy<3.0` and `pandas<4.0`. In `dev`, it therefore caps the 3.13
   `resolution: latest` test jobs (`ci.yml:112-115`). Those jobs exist so that CI sees a new
   numpy or pandas "the day it ships", and they would silently stop doing that.

   Each `dev` install also gains about 268 MB for catboost and 39 MB for plotly, across about 19
   CI jobs and every cloud session. The catboost test runs in one of them.

   `study` is also a public PyPI extra (`pyproject.toml:59`) missing from the extras table of
   `docs/getting-started/installation.md`.

   *Fix (before the PR, not the pilot):* either record the cap as accepted in
   `guide/decisions.md`, or take the torch route. On that route the extra stays out of `dev`,
   and the once-tier job installs `study` and runs with a require-env variable. Either way,
   document the extra in `installation.md` or mark it internal; `docs_impact` will ask.
4. **The positive bias family is unresolved at the pilot's size.** The M4 pilot's 400 draws give
   each bias an SE of 0.05 SD, so its plug-ins (robustness 0.78, bias positives 1.3e-4) cannot
   be read. That much was expected. The nuisances are now intercept-only, though, which makes a
   finite-sample remainder more plausible than under the main-terms nuisances that 5.4's "R not
   sized from the pilots" was written for. At a true bias of 0.03 SD the 17 positive rows pass
   together with about 0.7.

   *Fix:* pilot D-Q, D-g, D-pi and D-R at 2,000 draws on `extpilot`, reported only, as
   calibration's step 2 does. That is 2,000 × (0.48 + 0.74 + 1.62 + 0.79) s, about 2 CPU-h,
   local. Read D-pi's `a3_1_intercept` (+0.098 SD now) and D-Q's `a2_1_l2` (+0.073) there.
5. **The cause is misattributed to the `CellMeans` fallback.** Plan 5.3 ("a fold often misses
   one") and the progress addendum (item 2, "That is the second-order term") name review 1's
   nit 3 as the mechanism. Counted over 10 fits each:

   | cell, n | fallback predictions per fit (of about 370,000) |
   | --- | --- |
   | V-cf, 4,000 | 20 |
   | V-cf, 16,000 | 0 |
   | Q-cf, 4,000 | 0 |
   | P-cf, 4,000 | 0 |
   | K-cf, 4,000 | 0 |

   Q-cf shows the same SD excess with no fallback at all (major 2). The mechanism is
   small-cell variance of the saturated fits under large inverse weights, which the
   first-order variance does not carry. The fallback is at most a contributor. *Fix:* restate
   the cause in plan 5.3, at `N_V`'s comment (`blip_projection.py:124-131` is already neutral)
   and in the limits text of major 3.
6. **"One n per record" and the post-hoc exit wording.** `guide/studies.md:157-158` says "A
   study record holds one n for all rows". The code is consistent with that if the sentence
   means the record's primary: `StudyRecord.n` is the primary's, property rows carry their own
   `n`, and `canonical_adaptive_iptw.py:742` has precedent at N_VL. The sentence reads more
   broadly, though. Plan 5.4 step 5 also gained "a size" after this pilot. *Fix:* add a
   `guide/decisions.md` line that a property cell may declare its own n, the record n being
   the primary's. State in 5.4 that "a size" was added on 2026-11-30 with V-cf's stop, and that
   the size change was made before the declaration on fresh `property` streams.
7. **P-is's experimental configuration has no owner.** The in-sample curve under-reads its SE by
   3.0-3.5% at n = 4,000 in a shipped, if experimental, configuration. Plan 5.3 says that a
   degrees-of-freedom-corrected curve "would need its own theory, tests and fresh pilot streams"
   but opens no item for it. *Fix:* add a roadmap line (an owner) for the in-sample variance
   correction, and name it in G66.end_of_study's limits, so the experimental label has an exit.

## Nit

1. The n = 16,000 pilots reuse the `v_cf` labels on the `pilot` and `extpilot` streams.
   `laws.draw` takes a prefix of the same `choice` stream, so each 16,000-draw begins with the
   4,000 rows of the draw whose reading prompted the change (checked on extpilot replicate 7).
   This harms nothing: the declared run is on the unseen `property` stream, and `vdiag` is the
   independent confirmation. Say so in the addendum. As written, "two independent 2,000-draw
   runs" is true only of `vdiag` against `vcf16k-extpilot`.
2. C-untargeted's L2 and A1 rows are degenerate: own SD about 0.4% of the efficient SD,
   standardized bias 115 and 181. They pass trivially, which plan 5.3 says. The design test's
   power assertion standardizes them by the efficient SD, which is not what the reading does.
   Harmless, but the intercept row is the only one that witnesses the targeting step.
3. `EarlyStoppedCatBoost` stratifies the held-out split by class, and `train_test_split` refuses
   a class with one member. That cannot happen on law N at n >= 1,000 with five folds. A guard
   (fall back to an unstratified split) would keep a ladder replicate from failing on a rare
   fold.

## Order

1. Before the cloud pilot: major 1, with its design test. Then run the cloud 5-fold timing
   smoke and the N-sl pilot and extended pilot.
2. Before the declaration:
   - major 2 (Q-cf size diagnostic and decision);
   - major 3 (limits text);
   - minor 4 (D-* extended pilot, local);
   - minors 2, 5, 6 and 7;
   - minor 1's oracle pairing on N-sl's extended-pilot draws.
3. Before the PR: minor 3.

## Remediation

These fixes are on `claude/x99-study-wt`, pushed step by step with no PR. Plan rev 6.6 (`plan.md`) carries the design changes. `progress.md` "2026-11-30 PR 4d" has the details and the state for resuming.

| finding | status | what changed |
| --- | --- | --- |
| major 1 | fixed (2c42102f) | `NUISANCE_COLUMNS` are named by node and arm: node 1's `g1`, `g2`, retention and time-2 outcome at `A2 = 0`; node 2's own `g2` and outcome at `A2 = 1` and `A2 = 0` on its sub-panel; stage B's `b` and `M` parts at node 2 against the closed-form `stage_b_target`. Two design tests cover them. The target's moments reproduce node 2's Gram matrix and truth to 1e-12. Cheap GLM law-N fits, each with one nuisance swapped for `Constant`, show that every column moves with its own nuisance only. `learned_bound` reads each node's own errors. With the smoke rerun, it is 43-47 SD at node 1 and 70-77 SD at node 2, and it still does not hold. The node-2 outcome errors are 0.049 at `A2 = 1` and 0.055 at `A2 = 0`; stage B's `b` part is 0.063. |
| major 2 | fixed, decided (700999f2, 1e329bae, 4fa6f104) | One written rule, `size_rule`. A row is flagged when its SD exceeds the exact efficient SD by more than 3 Monte Carlo SEs while its SE ratio is below 0.98. A cell with a flagged row runs at the smallest n at which a 2,000-draw `vdiag` diagnostic flags none. On the extended pilot it flags only Q-cf (node-2 intercept, 4.2 MC SE, SE ratio 0.964) and V-cf. P-cf, K-cf and S-cf reach at most 2.46 MC SE. Q-cf at 16,000 flags nothing (SE/EIF 1.006-1.009, SD/EIF 0.992-1.022, joint coverage 0.9385, plug-in with joint 0.941 against 0.343). `N_LARGE = 16_000` and `LARGE_SCENES = ("q_cf", "v_cf")`. A design test recomputes the flags from the committed rows. Price: Q-cf costs 6.7 CPU-s a fit, which adds 5.8 CPU-h at R = 4,400. The budget is 206 CPU-h with 25% contingency. Q-cf's pilots at 16,000 are committed. The plain pilot (`qcf16k-pilot-*`) reads joint 0.945. The extended pilot (`qcf16k-extpilot-*`, e4f05a65) reads SE ratios 0.992-1.031 and joint 0.9505, with no leg confirmed and no stop. |
| major 3 | plan text | Plan 6 gives G66.survival's `limits` the n = 4,000 reading: about 1,700 at risk at node 3 over 64 cells, joint coverage 0.927, SE ratios 0.968-1.012 on 2,000 draws, closing with n. G66.pre_node_censoring gets the same sentence for Q-cf (joint 0.9325, SE ratios 0.964-1.032). Plan 7 puts both on the technical page and the evidence page. |
| minor 1 | planned | Plan 5.5 adds N-sl's paired oracle diagnostic. It is a local step after the extended pilot: the same draws and folds, law N's exact `g`, `pi` and `Q` and the closed-form stage-B target as fixed learners. It is priced at 1.1 CPU-h. |
| minor 2 | fixed (baee30fd) | Every D-* both-wrong gap clears a 1e-3 SD floor, with the recorded gaps checked at 5e-4. Node 3 has its own pre-node witness: with every retention intercept-only, a wrong stage B moves node 3 by 0.021 and 0.075 SD, and a right one keeps it exact. |
| minor 3 | fixed (37924ed5, 39463cf9) | The torch route. `study` is out of `dev`. It has a `study` marker, `_study_support.py`, `CLEVERLY_REQUIRE_STUDY` and a `study-tests` job in the tests verdict, and a design test pins this. It is documented in installation.md, contributing.md, testing-strategy.md and pull-requests.md. The drivers refuse to start without catboost and name `uv sync --extra dev --extra study`. |
| minor 4 | fixed, run (6357883e, 4d51e11f) | The D-* extended pilot ran 2,000 draws each, reported only, with no bias confirmed. The largest are D-pi's node-2 intercept at -0.050 SD and D-R's at +0.043 SD. D-pi `a3_1_intercept` reads +0.033 and D-Q `a2_1_l2` reads -0.017. It ran at -n 2 beside the Q-cf diagnostic, not at -n 3. |
| minor 5 | fixed (plan, code comment) | Plan 5.3, the `N_LARGE` comment and the limits text name the cause as small-cell variance of the saturated fits under large inverse weights. The `CellMeans` fallback is at most a contributor (your counts). |
| minor 6 | plan text, guide line proposed | Plan 5.4: "one n per record" is the primary's n, and a property cell declares its own, with `N_VL` as precedent. Step 5 states that "a size" joined the exits on 2026-11-30 with V-cf's stop, before the declaration, on fresh `property` streams. A `guide/decisions.md` line goes to the coordinator. |
| minor 7 | recorded | "P-is in-sample variance" is a roadmap follow-up candidate in `progress.md`, for the coordinator to route. G66.end_of_study's limits name it. |
| nit 1 | recorded | The prefix sharing of the 16,000 pilots (V-cf's and now Q-cf's) is stated in plan 5.4 step 5 and in `progress.md`. |
| nit 2 | not done | Harmless, as the review says. |
| nit 3 | fixed (2c42102f, 6357883e) | A one-member class falls back to an unstratified split and stays in training. |

Also: `--pilot STAGE --replicates FIRST STOP` (fb559b83) splits a pilot across runners. `rows/X99/runner-brief-nsl-pilot.md` is the brief for N-sl's cloud smoke, pilot and extended pilot on three runners.
