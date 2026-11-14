# Fix-5 implementation review, stage 6 (registration, support labels, docs)

Reviewer: implementation-review subagent, 2026-11-14. I only read the code and ran checks; nothing
in cleverly-tmle was edited. Scope: the four stage-6 commits `852289f4`, `8dd26397`, `4be3087f`
and `540ab16b` on `claude/project-thread-rjlmr8`, plus the Fix-3 composition inside the merge
`b74a04b6` (read from `git show b74a04b6 --cc` on `src/cleverly` and `tests/unit/test_policy_variance.py`).
I excluded what the merges brought in from main.

Checks I ran (`.venv/bin/python`, `-n 2`):

- `tests/unit/test_policy_variance.py`, `test_sparse_influence.py`,
  `test_mtp_policy_variance_registration.py` and `test_mtp_policy_variance_design.py`: 155 passed.
- `tests/unit/test_support_rows.py` and `test_documentation_links.py`: 5,184 passed.
- `tests/unit/test_documentation_prose.py`: 25 passed. `python -m tests.prose` reports no new
  finding on the touched pages.
- I recomputed every number in `POLICY_NOTES`, `TAIL_NOTES`, the warning, and the hand-written doc
  text from `properties.csv`, `performance-tests.csv`, `coverage-controls.csv`,
  `tests/studies/mtp_policy_variance_screen.csv.gz` (the `tau3` screen, d5 under the max),
  `probe1.csv`, `probe4.csv` and `law_p_moments.csv`.
- I ran one live fit of the `policy_available` path with `simultaneous=True` and with
  `simultaneous=False` (see S1).
- I re-read the committed property rows on the shipped range-logit scale (see S3).

## Verdict

**APPROVE WITH FIXES.** Nothing blocks. Every licence matches plan 7.3 and the readings:

- `wald_policy` is licensed on `G39.*.tau2` (calibrated), `G39.*.tau5`, `G10.continuous` and
  `G24.mtp.in_sample` (conservative).
- No licence sits on a red or ungated cell. `G39.*.tau3` stays experimental for the option, and
  `G39.*.tau5` stays experimental for the default.

Each number quoted in the support notes and docs matches the artifacts at the precision printed,
with one exception (N1, a margin worded too strongly). The four shared-test and allow-list edits
are needed, and none of them weakens a validation gate. The Fix-3 composition is correct and
tested on both scales, with controls.

The fixes below are mostly accuracy and reach:

- the sparse-influence advice misses the default `simultaneous=True` fit;
- two items of plan 7.3 are missing from the support notes;
- three statements are stale or too strong after the logit merge;
- the user guide does not say which settings the option needs.

## Must-fix

None.

## Should-fix

**S1. The new advice never reaches a fit with the default `simultaneous=True`. That fit is still
told to refit with BCa.** `policy_available` (`src/cleverly/longitudinal/estimator.py:5612-5622`)
requires `not self._policy_variance_setting_conflicts()`, and that list includes
`("simultaneous", bool(self.simultaneous))` (`:4959`). `LTMLE` and `SDR` default to
`simultaneous=True` (`:7567`, `:7851`).

I checked this with a live fit: the pricing law at `tau = 5`, n = 1,500, seed 11, using
`tests/unit/test_policy_variance.py::_settings`.

- With `simultaneous=False` the warning names `variance='policy_weighted'`.
- With `simultaneous=True` (the default) the same fit's warning ends "Refit with
  n_bootstrap=199, bootstrap_interval='bca' for an interval that reads the skew".

Probe 1 measures BCa at 0.908 to 0.923 on these fits (`probe1.csv`), and plan 4.4 drops the BCa
advice for these fits whatever the option reads. The rule "only when the option would be
accepted" is implemented exactly, but an in-sample MTP fit left at its defaults is the common case,
and it gets the misleading advice.

Suggested fix: leave `simultaneous` out of the conflicts that `policy_available` reads, and have
the advice say "with simultaneous=False" when the fit has a band. Then add a test with
`simultaneous=True`. Today's two estimator-level tests (`tests/unit/test_policy_variance.py:391-416`)
both pass `simultaneous=False`, and their one control uses `n_bootstrap`. A design-conflict
control (weights or a cluster) would also cover the other half of the condition.

**S2. Two items of plan 7.3 are missing from the support rows.**

- (a) **The `G39.*.tau5` default shortfall.** Plan 7.3 says the `G39.*.tau5` `wald` shortfall
  sentence "gains the measured numbers and names the option". `SHORTFALLS[("G39.ltmle.tau5",
  "wald")]` and `[("G39.sdr.tau5", "wald")]` (`src/cleverly/_support_rows.py:2468-2475`) are
  unchanged. They still quote only the `mtp-pricing` numbers and cite the now-closed
  `mtp-pricing-calibration`. A default fit's `experimental` reason is this sentence, so it is the
  one place the user would learn that `variance="policy_weighted"` is supported on the same row.
  The `POLICY_NOTES` text is a limit and is not shown as the reason.
- (b) **The `G24.mtp.in_sample` X40 note.** Post-run S4 asks this note to quote both the
  n = 4,000 cell and the 104,400-row twin of the same configuration. The note
  (`_support_rows.py:2870-2884`) quotes `p4_sdr` at 4,000 (0.936, SE 0.920 (0.891 to 0.950)). It
  omits `p4_sdr_twin`, which reads SE 0.990 (0.963 to 1.020), coverage 0.946 (`properties.csv`,
  row `p4_sdr_twin__correctly_specified`). Without the twin, the note reads as an unexplained
  shortfall on a supported row.

**S3. "The default covers 0.911 to 0.929" describes the identity-scale interval. Since the logit
merge, that is no longer the default for the level rows.** The study ran at `a1c62db0`, before
Fix-3 PR 2. On the committed property rows, the shipped range-logit interval of
`pricing_*_tau5__ey__wald` covers 0.9225 (LTMLE) and 0.9367 (SDR), not 0.911 and 0.926. I
recomputed these with `interval_audit.logit_interval` on `property-replicates.parquet`; the
contrasts stay on the identity scale. The audit screen covers only positive cells, so it does not
see these Wald rows.

The text appears in three places:

- `src/cleverly/inference/sparse.py:418-424`: the warning a user of the shipped default reads;
- `docs/technical-reference/longitudinal-tmle.md:2350-2351`;
- the readings bullet of `mtp-policy-variance.md`, "The default Wald rows of the same fits cover
  0.911 to 0.929".

The roadmap owner row already gives the logit numbers for `mtp-pricing` (0.933, 0.935).

Suggested fix: say "the identity-scale Wald interval" on the evidence page, and in the warning and
the technical reference either do the same or quote the shipped interval (level rows about 0.92
to 0.94 on the logit scale, contrasts 0.919 to 0.929). The option rows move by at most 0.002 on
the logit scale (for example `pricing_ltmle_tau5__ey__option` goes from 0.9797 to 0.9815), so the
option's numbers stand.

**S4. "The percentile, BCa and bootstrap-t intervals do no better there" is too strong for
bootstrap-t** (`longitudinal-tmle.md:2353-2355`). In `probe1.csv` the equal-tailed bootstrap-t
interval covers 0.935 to 0.937 on `ey[price_down]`, against identity Wald 0.917 to 0.923. Its
99% interval reaches 0.955, and the symmetric form reads 0.923 to 0.929. On BCa (0.908 to 0.923)
and the percentile interval (0.917 to 0.924) the claim is right.

Suggested wording: "the percentile and BCa intervals do no better (BCa 0.908 to 0.923), and
bootstrap-t reaches at most 0.937 with lowest-quartile coverage of 0.76 to 0.81". Each number
should cite `probe1.csv`.

**S5. Several pages quote the option's coverage without the learned-ratio condition next to the
figure (amendment 3.1, item 4).**

- `mtp-pricing.md:73` ("`variance="policy_weighted"` covers 0.980 to 0.983");
- `mtp-boundaries.md:235-236` ("reads conservative with coverage of 0.965 to 0.972");
- the five readings bullets of `mtp-policy-variance.md` (the condition appears only in Limits);
- the "What it was validated against" paragraph of `longitudinal-tmle.md`. Its condition sits two
  paragraphs earlier, which is probably acceptable on that page.
- The warning text (S3) also quotes 0.980 to 0.983 with no condition. A warning is not a page, but
  the same reasoning applies.

Suggested fix: add "(with an exact or known ratio)" after each figure.

**S6. The user guide does not say which settings the option needs, and it uses an undefined term.**
`docs/user-guide/longitudinal.md:388-402`:

- The table row says only "Not combined with `n_bootstrap`". The option also refuses the defaults
  `n_folds=10` and `simultaneous=True`. A reader who adds only `variance="policy_weighted"` to a
  default fit gets a `CapabilityError` at the first conflict, which is `n_folds`. Name
  `n_folds=1` and `simultaneous=False` in the paragraph or the row. The linked technical section
  lists the refusals, but the main path should not depend on following the link.
- "density ratio" (`:391`) is not defined on this data-scientist page. Explain it the first time
  it appears, for example "how much more or less likely each dose is under the policy than in the
  data".
- The BCa figure (`:383-386`) links the pricing study page, which does not report a BCa interval.
  The number comes from `tests/diagnostics/fix5_heavy_ratios/probe1.csv`. Link the technical
  section that cites it. Also, "the bootstrap does not help there" is a general claim made from
  one law; "did not help in the pricing study" is accurate.

**S7. The support-note numbers are typed by hand, and no test ties them to the artifacts.**
Nothing under `tests/` references `POLICY_NOTES`, `TAIL_NOTES` or `POLICY_CELLS`. Today every
number matches. The `mtp-policy-variance` regime contrast has a pinning test
(`test_mtp_policy_variance_registration.py`); the 20-odd numbers in the notes do not. Add a small
test that rebuilds each quoted range (point, interval ends, coverage) from `properties.csv` and
`performance-tests.csv` at three decimals, with one deliberate-mutation control. A
`tests/studies/support_cases.py` entry checks that the fit reaches the row; it does not check the
text.

## Nits

- **N1.** "The five-node `price_up` rows are gated at 5,000 by a margin of 72 rows"
  (`mtp-pricing.md:77`, `_support_rows.py:2860`). In `law_p_moments.csv`, 72 is the margin of the
  `property`-learner `ate[price_up]` row (2 n_kappa = 4,928). The primary rows have 2 n_kappa of
  4,868 and 4,874, a margin of 126 to 132. Say "by at least 72 rows", or name the row.
- **N2.** The refusal list in `longitudinal-tmle.md:2399-2402` omits "a treatment held from
  baseline" (`POLICY_VARIANCE_REFUSALS["held"]`).
- **N3.** "A contrast reads the same recursion on the product of the two plans' residuals"
  (`longitudinal-tmle.md`, heavy-ratio section) leaves out that the cross term carries one plan's
  ratio evaluated at the other's policy dose (plan 3.2, "Contrasts"). Add a clause.
- **N4.** The composition paragraph covers only the range-logit case. Either state amendment 3.2's
  Student-t case, `max(t_df SE_IC, z SE_pw)`, which `PolicyVariance.interval` implements and
  `test_a_t_reference_applies_only_to_the_influence_curve_half_width` pins, or say that no
  unclustered option fit reads a t reference today.
- **N5.** "A Wald interval with the Monte Carlo SD in place of the reported one would cover about
  0.95" (`longitudinal-tmle.md:2352-2353`) has no source on the page. The number is plan 2.1's
  `oracle_sd.py` reading (0.952 to 0.957). Cite a committed artifact or drop the sentence.
- **N6.** The validation-grid row (`validation-grid.md:117`) says "each with coverage-floor and
  inflated-SE controls". Only the `tau5` cells and the two `p4_*` calibration cells carry an
  inflated-SE control; `tau2` and `boundaries_*_p4` do not (`properties.csv`). The row also lists
  plan `p5` among the option's settings, but on `p5` the option only reports.
- **N7.** User-guide wording. "A few extreme rows no longer make it too narrow" (`:390`) inverts
  the mechanism: the default runs narrow in samples that miss the rare high-weight rows. Try "the
  interval no longer runs too narrow when a sample happens to miss the rare rows with extreme
  weights". Also, "Its coverage holds" is stronger than the guarantee, which is "at least the
  default's, and nominal in large samples wherever the default is".
- **N8.** "Fix 3 closed both owners" (`docs/roadmap.md:469`) and the two comments in
  `tests/studies/evidence/red_cells.py:725` and `:753` use the roadmap's own fix number (row 3,
  heavy inverse weights). In the same owner row, "the owner of fix 3 agreed", inherited from main,
  refers to the logit interval, so the paragraph uses "fix 3" for two different fixes. Say "the
  heavy-weight fix" in the new text.
- **N9.** The plan 7.4 tutorial branch is moot. The notebook prints `support.reason` ("Row
  G39.ltmle.tau3 covers this configuration."), which does not include the new first limit, and
  `tests/unit/tutorial_semantics/sequential_pricing.py:424,620` asserts that exact reason. So no
  refit is needed. Record this in `progress.md` so the skipped refit is visibly a decision.
- **N10.** `G39.ltmle.tau3_revenue` has no `POLICY_NOTES` entry. Its option fits are experimental
  with the generic "licenses no ..." reason. That is correct, but unlike `tau3` there is no screen
  sentence.
- **N11.** The `TestNegativeControls` skip comment (`tests/unit/test_method_evidence.py:2289-2297`)
  says the truth rows' "SE calibration is the study's interval-calibration twins". That holds for
  the `p4` and atom twins (`p4_twin`, `p5_twin` and their SDR forms). It does not hold for
  `pricing_*_tau3_tail` and `pricing_*_tau5_tail`, whose SE ratio is published and gated nowhere.
  This was declared in plan 6.0, so it is correct, but the comment should say so.

## Item-by-item

### (1) Numbers

All match, except N1.

- **`POLICY_NOTES`**
  - `tau5`, LTMLE: SE 1.113 to 1.117 (1.086 to 1.144), coverage 0.980 to 0.981; learned 0.970 to
    0.972 and 1.063 to 1.071.
  - `tau5`, SDR: 1.143 to 1.145 (1.117 to 1.173), coverage 0.983; learned 0.977 to 0.981 and 1.092
    to 1.098.
  - `tau2`: 1.001 to 1.019 and 0.952 to 0.954 (LTMLE); 0.992 to 0.995 and 0.945 to 0.952 (SDR).
  - `tau3` screen, recomputed from the screen file with d5 under the max: LTMLE 1.079 to 1.085 and
    0.965 to 0.968; SDR 1.081 to 1.087 and 0.965 to 0.973.
  - `G10`: 1.054 to 1.084, 0.965 to 0.972.
  - `G24`: 1.047 to 1.062, 0.965 to 0.969; SuperLearner option 0.969.
- **`TAIL_NOTES`**
  - `tau3` twins: LTMLE 0.952 to 0.955 and 1.023 to 1.029; SDR 0.945 to 0.947 and 0.983 to 1.003.
  - `up_oracle_tau5_twin`: 0.944, 0.984 (0.962 to 1.006). `up_learned_classifier_tau5_twin`:
    0.941, 0.978.
  - `p5` twins: 0.947, 1.009 and 1.001 (0.972 to 1.032); SDR 0.951 and 0.947, 0.991 and 0.993
    (0.966 to 1.024).
  - X40: 0.936, 0.920 (0.891 to 0.950). SuperLearner: 0.944 (0.925 to 0.960), 0.948 (0.905 to
    0.996).
- **The warning.** Option 0.980 to 0.983, Wald 0.911 to 0.929 (identity scale; see S3), BCa 0.908
  to 0.923 (`probe1.csv`).
- **The docs.**
  - `longitudinal-tmle.md`: q1 0.69 to 0.76 and 0.953 to 0.958; `p4` 1.047 to 1.084 and 0.965 to
    0.972; `tau2` 0.992 to 1.019 and "about 1%" wider (measured 1.2 to 1.4%); probe 4 0.982, 0.950,
    0.799 and 0.904.
  - `mtp-boundaries.md` twins: 0.945 to 0.953 and 0.972 to 1.013; 0.995 and 0.990, 0.950 and 0.946;
    0.947 and 0.951, 1.009 and 0.991; 1.001 and 0.993.
  - `mtp-pricing.md`: 0.929 to 0.945; 5,324; 0.945 to 0.955 and 0.983 to 1.029.
  - `mtp-policy-variance.md`: the regime contrast is pinned by test; floor factors 0.60 and 0.65;
    inflated 1.40 (for example 1.5635 / 1.1168); learned Wald 0.902 to 0.929; the expected range
    1.10 to 1.50 matches `learned_label`; "5% to 15% wider" matches 1.047 to 1.145.
  - Roadmap owner rows: 1.113 to 1.145, 0.980 to 0.983, 0.911 to 0.929, twins 0.929 to 0.945,
    "only the LTMLE mean shows a measured gain" (regime contrast); X40: 1.047, 0.968, 0.944 (0.925
    to 0.960).

### (2) Licences

All match plan 7.3 and the readings.

- `POLICY_CELLS` (`_support_rows.py:2771-2790`) names only gated option positives that read
  calibrated or conservative.
- `tau3` is absent. The witness `test_the_option_reads_its_own_kind_from_the_licensing_rows` checks
  that `tau3` option fits read experimental while the default stays supported.
- `G39.*.tau5` `wald` stays experimental through the unchanged `SHORTFALLS`.
- `bootstrap_bca` is not licensed.
- Every licence note carries `_POLICY_CONDITION`.
- Amendment 3.1.2's "about 1.4" is replaced by the measured learned reading, as post-run S5
  requires.
- Each new row has a `support_cases.py` case that runs the study's own option fit to the
  classifier.

### (3) `policy_available`

- **Correctness.** The flag is set only when the option would be accepted. The setting and design
  conflict lists are now shared with the refusal path, so the two cannot drift. Both refactors
  keep the refusal order, and the refusal tests pass. The estimator gate
  `self._estimator in ("tmle", "sdr")` excludes g-computation and IPW.
- **Tests.** The unit tests of the text, each with a cross-fitted control and a no-flag control
  (`test_sparse_influence.py:166-184`), are meaningful.
- **Reach.** This is where the gap is: see S1.

### (4) Shared-test and allow-list edits

Each is needed, and none games a gate.

- **The SE-mutation skip** (`test_method_evidence.py:2289-2297`). The skip is keyed on
  `se_ratio_sanity == UNION_MODEL_SE_BAND`, and only `mtp-policy-variance` declares that band
  (`canonical_mtp_policy_variance.py:892`, `TWIN_SE_SCREEN`). A 2x SE inflation keeps the ratio
  inside (0.1, 10) and raises coverage, so the twins' declared verdict (bias, floor, screen),
  declared before the run (plan 6.0), cannot fail it. The bias and coverage mutations still run on
  these cells. A future study that declares the union band would also skip, and that is correct
  for the same reason. N11 covers the comment's wording.
- **`KINDS`** (`test_support_rows.py:59-60`). This mirrors the new member of `_support.Kind`;
  without it the kind-set test fails.
- **`declared_cells` renamed to `declared_cell_names`**
  (`mtp_policy_variance_properties.py:380`). The shared tests duck-type `declared_cells()` as a
  list of `PropertyCell` objects (`test_method_evidence.py:2507-2514`, `:2707`, `:4252`). The
  module's function returned a dict of names, so the old name made those tests crash; it did not
  make them pass. After the rename the study is outside `TRUTH_BOUND` and the stream-collision
  test, which are opt-in.
  - The truth-binding check is required only for studies on `bounded_cv_laws.py`, and this study
    is not one.
  - Stream independence holds by construction: each property seed is
    `stream_seed(STUDY, "property_sample", family, label, replicate)` (`:393-394`).
  - The design test still checks the renamed function against `PROPERTY_CELLS`.
  - Acceptable. A real `declared_cells()` would be the stronger fix, but nothing requires one.
- **NaN in `summarize_properties`** (`:769-774`). This only maps `None` to `NaN` in two text
  columns, so a recomputed table compares equal to the CSV read-back. The bytes, every verdict and
  every reading are unchanged. Post-run review section 2 already treated `None` and `NaN` as
  equal. The edit changes no Python-module hash that any test gates.

### (5) Statistical and plain-language accuracy

- **Technical reference, accurate.**
  - The change-of-measure lemma, the diagonal recursion, its condition (conditional-mean-zero
    residuals), and the nesting guarantee with its learned-ratio condition.
  - "What the max buys is measured, not proved", the refusal list (N2) and the downstream refusals.
  - The SDR caveat (unprojected pseudo learners, probe 4, the `sdr_default_pseudo` interval). It
    does not call the default pseudo learner calibrated, as post-run N3 requires.
  - The `pricing_ltmle_tau5_tail` contrast twin's coverage interval below 0.95. The evidence page
    gives the number and draws no conclusion, as post-run S2 requires.
- **Technical reference, to fix.** S3, S4, N3, N4, N5.
- **User guide.** See S6 and N7.

### (6) Missing from plan 7.x

- 7.3: the `G39.*.tau5` default shortfall sentence (S2a) and the `G24` twin reading (S2b).
- 7.4: the tutorial branch is moot (N9). I did not run `nox -s docs` or the reader review. The
  hand-off should state both.

### Fix-3 composition (`b74a04b6`)

Correct.

- **Interval.** `ParameterEstimate._half_width_interval` passes the range-logit slope and the
  stopping-rule margin to `PolicyVariance.interval`. That method forms
  `max(t_df * slope * SE_IC, z * slope * SE_pw) + margin` as the union of the two intervals, so
  the option's interval contains the default on every scale, and the policy half-width never reads
  the df.
- **Test.** `PolicyVariance.test` takes the larger p-value, which rejects exactly when the null is
  outside the union.
- **Unit tests.** They pin the logit half-width at a pw variance multiple below and above 1 (below
  1 the option interval equals the default) and the t case at multiples on both sides of
  `(t_5/z)^2`. The bounded test sweeps 41 nulls and checks that the test inverts the interval.
- **Fit-level witness.** `test_the_test_interval_and_frame_read_the_stored_variance` checks the
  logit and identity forms on a real fit.
- **`to_dict`.** It documents that both SEs are on the outcome's scale.
