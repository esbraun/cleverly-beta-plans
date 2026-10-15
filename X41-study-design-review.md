# X41 `sequential-baselines`: pre-queue study design review

Reviewed tree: `/home/claude/x41-study` at `ba860f16` (on `eadf434c`). Pilot evidence:
`/tmp/claude-0/-home-claude/44609520-f6c1-558c-92f0-35550266fee3/scratchpad/` (`pilot/`, `mle/`,
`finalize.out`). My probes are in `.../scratchpad/review/` (about 14 CPU-minutes in total).

## Verdict

**Ready after listed fixes.** The laws, truths, seeds, sizing arithmetic and driver contract are
sound. The pilot ran at the declared sizes, and fresh draws confirm the weakest-looking pilot
cells. Three cheap pre-run changes are needed, because none can be made after the run starts:
a declared route for a property-phase fit failure (B1), a bias leg on the calibration cells (B2),
and a status guard on each fit (B3). No change moves a margin, a law or a seed.

## What I checked, with results

| check | result |
| --- | --- |
| registry and driver tests: `test_study_drivers.py`, `test_study_provenance.py`, `test_registry.py`, `test_sequential_baselines_design.py`, `-n 4` | 241 passed in 42.9 s, none skipped |
| provenance walk for this record (`_required_from`) | needs `canonical_sequential_baselines`, `sequential_baselines_laws`, `sequential_baselines_properties`. All are in `STUDY.modules`, so nothing is missing |
| truths independent of `cleverly` | `sequential_baselines_laws.py` imports only numpy, pandas and scipy. D2 truths are finite sums. I re-derived the G, X and GM closed forms (L3 loading 0.525, shift -0.2a1-0.4a2; GM policy mean shift -0.375) and they agree |
| pilot reproduces `PILOT` | recomputed from `pilot/*.csv`: every ratio, noise, bias and SD matches. D2C ran at n = 8,000, all other cells at 2,000 (declared sizes) |
| `draw_and_fit` returns `PhaseResult`; no R | yes (`canonical_sequential_baselines.py:512-523`, `reference=None`) |
| checkpointing | primary through `fit_primary`, properties through `fit_replicates(checkpoint="ambient")`, one label per fit set (`sequential_baselines_properties.py:493-503`). A restart loses only in-flight replicates if the resume key holds (see S7) |
| D2S `risk_h1`, pilot 0.942 to 0.944 on all three estimators (the plug-in pass chance at R = 8,800 is 0.18 to 0.25) | `review/h1.py`: at horizon 1 the ICE fit is the saturated plug-in. Its point matches a numpy closed form exactly, and its SE matches to 3e-4 relative. On 20,000 draws at n = 2,000, the closed form gives ratio 0.9998, coverage 0.950 and bias 0.0003 SD. The pilot value is noise (-1.65 sigma), not a deficit |
| G cells (pilot ICE `rule` 1.048, plug-in pass chance 0.59; IPW `treat_none` 0.966 to 0.978) | `review/gice.py` and `review/gipw.py`, 1,400 fresh draws at n = 2,000. ICE ratios are 0.987 to 1.011. Hajek is 0.969 to 1.003, HT 0.976 to 1.006 (each +/- 0.019). All coverages are 0.942 to 0.956 and \|bias\| <= 0.03 SD. The pilot G bias of 0.08 to 0.13 SD was noise, as expected, because ICE is exactly unbiased for linear Gaussian models. At these ratios every cell passes at 8,800 with probability >= 0.99 |
| candidates differ | SD(difference)/SD on the shared pilot draws: D2 ICE-Hajek 0.13 to 0.20 and ICE-HT 0.16 to 0.68; G 0.6 to 1.5. D2S `risk_h1` is the exception at 0.02 to 0.03, so its three cells are effectively one (N3) |
| K1 really red | pilot coverage 0.62 (ICE), 0.54 (Hajek), 0.50 (HT), bias 1.6 to 2.0 SD. Power is about 1 at any R >= 400 |
| b-term size on D2 (multinomial node) | `review/d2b.py`, 40 draws. The fixed-mechanism SE over the stacked SE is 1.005 to 1.016 for Hajek and 1.17 to 1.46 for HT (S2) |
| span check of D2's exactness test | `review/popw.py`: at population weights, `GLM()` main terms (no interactions) gives the exact truth for `static_12`, `static_00` and `rule` (error <= 2e-16). Only `policy` misses (+8.26e-3) (S3) |
| cumulative `g_bounds` on G | `review/gb.py`, 4e5 rows: the true cumulative `prod g c` along followers has min 0.0186 (`treat_all`), 0.0248 (`treat_none`) and 0.0188 (`rule`), with no follower mass below 0.01. On X the min is 0.001 (S4) |
| inference status | `result.inference_status` is `influence_curve` on D2, G, D2S, D2C and GM fits, and `adaptive_baseline_plugin` on K2. Neither the study nor the rows record it (B3) |

## Blockers

**B1. The property phase cannot honour `FAILURE_BOUND`, and no route is declared for a stop.**
`sequential_baselines_properties.py:504-508` raises on any failed replicate. `require_complete`
(`tests/studies/evidence/properties.py:471-524`) refuses a cell that lost one.
`canonical_sequential_baselines.py:42-44` and `:85` declare a 0.01 bound that is inoperative
until RM39b2 lands. RM39b2 is in progress and not on `origin/main` (`65464964`). The MLE probe
(`test_sequential_baselines_design.py:40-50`) saw 0 of 2,000 draws at each declared size. That
bounds p at 1.5e-3 per draw (95%), which allows about 13 expected failures in one 8,800-draw
fit set. Two inputs feed the property phase:

- The probe's own decay gives the second input. D2C's rate was 2,000: 0.114 and 4,000: 0.0065,
  a factor of 17.5 for each 2,000 rows. Extrapolated, that is about 2e-5 at 8,000, or about 17%
  for at least one failure in 8,800 draws. That is a lower bound if a slower-decaying event
  exists.
- D2S at 2,000 has no decay pair. Its node-2 followers are fewer than D2's, and D2 went from
  0.55% at 1,000 to 0 of 2,000 at 2,000.

A stop forces one of two outcomes. The first is a design change after the declared run started.
The second is a rerun under a new HEAD, which gives a new resume key and a full refit of about
15 CPU-h. **Fix (before queueing):** declare the route in the two docstrings and in
`X41-progress.md` now. An example: "a recordable `DataError` in the property phase stops it; the
phase reruns unchanged (laws, n, R, seeds) once RM39b2 makes the declared 0.01 bound operative,
with the failures accounted under its worst-case rule; no size or law moves." The alternative is
to wait for RM39b2. Optionally run a counts-only separation screen at D2C 8,000 and D2S 2,000
with 1e5 multinomial draws. Do not probe on the `property_sample` stream.

**B2. The calibration cells gate no bias, so the survival, competing, MTP and weights claims
rest on coverage alone.** The positive verdict is the SE-ratio leg and the coverage leg only
(`property_verdicts.py:359-362`, `946-949`, called from
`sequential_baselines_properties.py:592-600`). At R = 8,800, a standardized bias of 0.3 SD
gives coverage 0.937 with a 99% interval of [0.930, 0.944], so the cell passes. A defect that
biases D2S, D2C, GM or D2W by up to about 0.3 to 0.4 SD therefore passes. Only D2 and G have a
bias gate, through the primary and ladder cells. The plan's family is "bias and calibration"
(plan 5.2). **Fix:** in `summarize_properties`, AND the existing `bias_equivalent` column
(99% interval inside `Margins().standardized_bias` = 0.25) into every `__correctly_specified`
verdict. Its power is about 1: the SE of the bias is 0.011 SD at 8,800, the pilot \|bias\| is
<= 0.10, and fresh G draws give <= 0.03. Leave K1 on the calibration rule; it is red either way.

**B3. A silently degraded fit status would make a calibration cell test the diagnostic SE.**
`replicate_row` reads `reported_inference`, which reads `plugin_std_error` under any status
(`tests/studies/evidence/schema.py:46-60`). The rows do not record the status, so the problem
cannot be repaired after the run. A parameter that takes `constant_node_plugin` (M8, a rare
event at a D2S or D2C node), or a learner that the curve does not recognize, would be
calibrated on the wrong curve without notice. **Fix:** in `fit_set_rows`
(`sequential_baselines_properties.py:300-388`) and `_replicate` (`canonical_...py:502-509`),
assert three things. First, `result.inference_status == "influence_curve"` and each read
parameter is inferential for positive, ladder and K1 fits. Second, the K2 fit status is
`"adaptive_baseline_plugin"`. Third, a mismatch raises a non-recordable error, which stops the
run.

## Should-fix

**S1. K2 and K3 are read against 1, not against the calibration band, and their power is a
plug-in.** `_own_verdicts` (`sequential_baselines_properties.py:581-587`) passes K2 when the
ratio's lower bound exceeds 1 and K3 when its upper bound is below 1. That reading confirms
Lunceford and Davidian's direction, but it does not show that the calibration instrument would
catch a dropped `b` term (M6) or a dropped chain (M7). Add a necessity reading that uses
`se_ratio_leaves_band`. Mark K3 "below 0.93" (pilot 0.035 to 0.24, so powered). Mark K2 "above
1.07" where it is powered (`hajek_g_contrast` 1.18, `ht_g_treat_none` 1.38, `ht_g_contrast`
1.38). Say in the page that K3 is a property of the law, not of the estimator: it cannot fail
for a broken estimator. `_direction_power` (`test_sequential_baselines_design.py:702-710`) treats
the pilot point as the truth. Make it predictive (add the pilot variance) or read the paired
`fixed/stacked` SE ratio. With the fresh Hajek `treat_none` ratio of 0.969, K2 is about 1.05,
so the gate holds, but the rule should say so.

**S2. The study cannot see the multinomial `b` term for Hajek.** K2 runs on G only (binary nodes,
`sequential_baselines_properties.py:368-383`). On D2, Hajek's whole mechanism term moves the SE
by only 0.5% to 1.6% (`review/d2b.py`). A sign flip there (M10) gives a ratio of about 1.04,
which is inside the band. HT's term is large (1.17 to 1.46), so HT's D2 cells carry the
multinomial evidence. Add `fixed_mechanism_se` cells on D2 (HT and Hajek; `static_12`, `policy`,
`rule`) on the calibration draws, reported, with HT gated by S1's rule. One extra IPW fit per
draw costs about 15 CPU-minutes. State the Hajek limit in the page.

**S3. Exactness test (a) overstates what it shows on D2.** The docstrings at
`sequential_baselines_laws.py:31-37` and `test_sequential_baselines_design.py:430-436` say that
the population fit shows "every outcome regression ... is correctly specified". The node-1
follower weight `P(A1, C1 | L1)` is a function of binary `L1`, which the design spans. A
quasi-binomial ICE with an intercept is then exact at the population for any node-1
specification. `GLM()` main terms is exact to 2e-16 for `static_12`, `static_00` and `rule`
(`review/popw.py`). Only the policy node discriminates (+8.26e-3). This is the memory lesson
about binary baselines: the D2 cells never test a non-saturated logistic node-1 regression or its
`m'` (in `M_1`, `m'` cancels for a saturated fit). G is Gaussian, so `m' = 1` there. **Fix:** add
the policy-node `GLM()` miss as a negative witness, with a floor such as > 1e-3, in
`test_every_discrete_cell_is_exact_at_population_weights`. Add an IPW witness with one omitted
mechanism term. Correct both docstrings. List "non-saturated binomial ICE node 1" as a blind spot
that the fast tier covers (W6 and W10 run on normal-W laws).

**S4. The `g_bounds` claim tests the wrong quantity.** `canonical_...py:32-33` says that the
design test shows `(0.01, 1)` never binds on D2 or G. The test (`:547-557`) checks per-node
probabilities above 0.02, but the bound acts on the cumulative prefix (`sequential.py:329-378`).
The true cumulative minimum on G is about 0.016 to 0.019 (my 4e5-row min is 0.0186; an analytic
corner gives about 0.0155), a margin of 1.5 to 1.9. Fitted prefixes at n = 2,000 can cross 0.01
on corner rows. **Fix:** test the cumulative product of the true factors over the support or a
large draw. Report the share of pilot fits with any bounded follower from
`cumulative_with_unbounded`. Soften "never" to the measured share.

**S5. The arm-pooled rule's tau is 0 here because of shared draws, not because the cells are
alike.** Within-arm s^2 is 0.00076, below the mean pilot noise variance of 0.00126
(`test_sequential_baselines_design.py:653-655`). Cells of one law share draws, so their pilot
errors co-move and compress s^2. The rule then assumes that every cell sits at its arm mean, and
it cannot see a cell-specific deficit. R = 8,800 still stands: the cells with low plug-in pass
chances (D2S `h1`, G `rule`, G `treat_none`) read 0.969 to 1.011 at the declared size on fresh
draws (table above). **Fix:** pin these confirmatory reads in the design test, or estimate tau
from law-level means. Do not change R.

**S6. The pilot provenance is ephemeral.** The pilot, MLE-probe, sizing and finalize scripts and
their outputs live only in the session scratchpad. The design test cites `mle_probe.py` with no
location (`:39`) and says that the scripts are "named beside each table" (`:6-7`). Copy
`pilot.py`, `mle_probe.py`, `sizing.py`, `finalize.py`, `adaptive_cost.py`, `pilot/`, `mle/` and
`finalize.out` to `cleverly-beta-plans/reviews/x41/design-pilot/`, and cite the paths there.

**S7. Resume practicalities in the cloud.** The resume key includes HEAD and the tree state
(`regenerate.py:321-330`). Any commit or edit in the run's worktree during the run gives a new
cache, and the run then refits from zero. Run with `--cache` on a path that survives a container
restart, not `~/.cache`. Do not touch the worktree until the run ends. After a restart, check
that `_lock` does not name a recycled PID. Record both cache paths in `X41-progress.md`.

**S8. The adaptive cell no longer does what the plan says, and it costs a third of the budget.**
Plan 5.2 cell A asks for "LTMLE beside it" and "bias against sqrt(n)". The code fits ICE and
Hajek at one size with 100 draws (`canonical_...py:73-75`, `sequential_baselines_properties.py:
318-337`). That is about 5 CPU-h at 180 CPU-s per draw. LTMLE was dropped at 922 CPU-s per draw
(`adaptive_cost.log`), and this deviation is not recorded in `X41-progress.md`. Record the
deviation and say what one size at 100 draws reports: bias in SD units, +/- 0.1. The other
option is to drop the cell and keep the 5 CPU-h.

**S9. The K2 wrapper's equivalence is not tested.** `FixedMechanismGLM`
(`canonical_...py:179-205`) claims a bit-identical point. The pilot agrees, because K2 and
calibration bias are equal on every G cell. Add a design-test assertion on one G draw that `psi`
equals the `GLM()` fit's `psi` exactly and that the status is `adaptive_baseline_plugin`.

## Nits

- N1. K1 uses `CALIBRATION_REPLICATES` = 8,800 (`sequential_baselines_properties.py:232`). At a
  pilot coverage of 0.50 to 0.62, 1,000 draws give a power of about 1, which saves about 1.5
  CPU-h. This is optional; keeping 8,800 is not gaming.
- N2. The G and GM residual check uses tolerance 1e-3 against a Monte Carlo SE of about 6e-4 per
  moment (`test_sequential_baselines_design.py:34`, `467-520`), so it detects only gross
  misspecification. The linearity is analytic: state it, or compute the moments exactly.
- N3. The three D2S `risk_h1` cells are nearly one estimator (SD(difference)/SD 0.02 to 0.03).
  This is harmless, but the page should not count them as three independent confirmations.
- N4. `sequential_baselines_properties.py:40-41` says that the design test "lists only cells
  whose direction is powered". All nine are listed. Say so.
- N5. Limitations for the evidence page, because no cell reaches them: a binding `g_bounds` or
  Gaussian clip, `rr`/`or`, `rmst`/`rmtl`, bands, the bootstrap, clusters, MTP under IPW (refused
  by design), and HT on weighted data.
- N6. The D2C n = 8,000 choice is sound and pre-run. It follows from the MLE probe on its own
  stream (227/2,000 at 2,000, 13/2,000 at 4,000, 0/2,000 at 8,000), not from a verdict. The
  noise scale is consistent: `NOISE_SD` is the 8,000 SD times sqrt(2,000), and `calibration_n` is
  2,000. It costs 3.3 CPU-h. A less sparse second cause (`SECOND_CAUSE_OFFSET`) could fit at
  2,000, but that is not required.
- N7. The study is not yet in `registry.registered()`, so the registry and seed-uniqueness tests
  pass without seeing it. That is expected until the artifacts land. Run them again after you
  register it.

## Mutation reach of the gated cells (summary)

| mutation | caught by a gated study cell? |
| --- | --- |
| M1 censoring factor, M2 Hajek denominator, M5 `(1 - Y_t)`, M8 arm column, M9 HT survival `R_t` | yes, through bias. B2 is needed on D2S and D2C |
| M6 drop `b` | G: yes (K2 1.06 to 1.38 means calibration fails). D2: HT yes, Hajek no (S2) |
| M10 flip `b` | G: yes (about 1.2). D2 Hajek: no (about 1.04) |
| M7 drop the `N_t` chain | G: yes (K3 0.03 to 0.24). D2 node 1: partly (span, S3) |
| M3 carry a fluctuated prediction | no. It gives a consistent LTMLE-like point, so the fast tier owns it |
| M4 uniform policy weights | D2 `policy`: yes, through bias |
| HT scale offset, `g_bounds` and clip branches | no cell binds or moves them, so the fast tier owns them (S1 and S4 tests in `test_sequential_baselines.py`) |
