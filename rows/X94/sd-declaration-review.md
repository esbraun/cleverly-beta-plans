# Review of the S-d declaration (`sd-declaration.md` rev 1)

Opus design review, 2026-12-04. Read against plan-d section 5, the 1,597-draw pilot report, the
stage A reading, `guide/studies.md`, the S-d pilot code and S-c's properties and regenerate code
(cleverly-tmle `claude/project-thread-icanou` at 2a0cedeca).

**Verdict: NOT READY.** The core design is sound: the law, R = 3,600, the gated controls, the seed
streams and the table phase. No new pilot is needed. But two things would make the 820 CPU-h run
unreadable as declared. First, the bias reading's second condition is mis-specified and fails by
chance about half the time. Second, the run's machinery computes no bias verdict. A merge refuses
any commit other than the shards' commit, so neither can be fixed after the shards run. Fix 1 to
7 before the runner brief.

## What I recomputed (and it matches)

These were recomputed from `sd-pilot-1600-report.json` with the pilot's own `cell_pass`,
`conservative_pass` and `bias_pass`, with C_FIT 1.069 and sigma 0.0126 at R = 3,600.

- **JS reading table.** P(calibrated) is 0.22 / 0.99 / 0.99 / 0.015 / 0.996 / 0.68. P(conservative)
  is 0.88 / 0.02 / 0.03 / 0.993 / 0.002 / 0.48. Both are as declared.
- **True 1.10 read as conservative.** 0.577.
- **JS defect_suspect from the SE ratio.** About 0.005 in total. Most of it comes from
  risk_never_t5's low side (0.0035) and risk_always_t5's interval above 1.07 (0.0014). This
  supports "under 0.01".
- **Calibration family at ratio 1.** Per cell 0.997, so the 12-row family is 0.966.
- **JS bias.** Pass chance at ate_t5 is 0.198 (red 0.80). At risk_always_t5 it is 0.947 (red
  0.053). The other four are 1.0.
- **XS1.** Coverage 0 to 0.011, coverage-pass 1.0 on all six targets. Its shift is gated in sign +1.
- **XS2.** Gated at risk_always_t3, risk_never_t3 and risk_never_t5 in sign +1 (power 1.0, 1.0,
  0.9997). It stays ungated at ate_t5 (power 0.983 < 0.99) and at risk_always_t5 (sign −1, power
  0.005).
- **XS3.** Gated on all six targets in signs + − + + − +.
- **Seed streams.**
  - The property streams are `stream_seed(STUDY, "property_sample"|"property_fit", r)`, with
    SeedSequence entropy SEED and a spawn key from a label hash.
  - The table's sample is `replicate_seed`, with entropy SEED and spawn key (0, r).
  - The table's fit is `SeedSequence((SEED, 1, r))`.
  - The pilot and screen streams use other labels, and S-c uses another SEED.
  - All of these are disjoint.
- **The law.** S-c's law, with its truths, is unchanged. KS (true g) is unbiased within 0.022 SD
  and its SE ratio is 0.989 to 1.003, so the law and the targeting behave.

## Findings

1. **Blocker: the bias reading's second condition tests the wrong thing and fails by chance.**
   - On the common draws, `JS bias − mean(JS − KS) = KS bias` exactly. The pilot shows it: at
     risk_always_t3, 0.000885 − 0.001131 = −0.000246, which is KS's bias.
   - So "JS − KS agrees with JS's bias within 3 paired MCSE" really tests
     `|KS mean error| ≤ 3 × sd(JS − KS)/√R`. The paired SD is 3 to 5 times smaller than KS's own
     spread, so a perfectly unbiased KS fails the check often.
   - At R = 3,600 the condition passes with probability 0.62 at ate_t5, 0.54 at risk_always_t5
     and 0.48 at risk_always_t3 when KS is exactly unbiased. At the pilot's KS plug-in bias it
     passes with probability 0.38, 0.47 and 0.23.
   - Even in the pilot, risk_always_t3 already fails it (difference 0.000246 against 3 MCSE =
     0.00018).
   - As declared, the ate_t5 red (probability 0.80) would read `defect_suspect` with probability
     about 0.5 to 0.6.
   - **Fix:** replace condition 2 with a test that measures the remainder and the KS term
     separately:
     - KS's bias row passes, so its 99% interval lies inside ±0.25 SD (this is condition 1 as now
       written);
     - and the paired JS − KS mean has a 99% interval wholly on the side of JS's bias, so a
       remainder is present.
   - JS's bias is then the remainder plus a KS term that sits inside the margin. Compute both on
     the draws that JS and KS share. State the new condition's designed chance in the
     declaration: it is about 1 at the pilot's values, since JS − KS at ate_t5 is 0.0051 against
     an MCSE of 0.00012.

2. **Blocker: the declared run's code computes no bias verdict, and nothing can be added after
   the shards run.**
   - S-c's `summarize_properties` runs only `apply_shared_verdicts` and `calibration_verdicts`.
     Its `passed` is the calibration rule.
   - `bias_equivalent` appears only as a column, with no verdict, no reading and no failure-rule
     clause. A copy of S-c's module would publish no bias rows, so the declared JS and KS bias
     gates would silently disappear.
   - S-c also never ran a declared property run: its `DECLARED_REPLICATES` is still `None`. Its
     regenerate, merge and summarize path is unexercised at scale.
   - `merge_refusals` refuses shards that ran at another commit. `run_key` includes the tree and
     `python_versions()`. So summarize code that is missing at the shard commit means a rerun.
   - **Fix:** the declaration must list what the run's summary writes, all of it in the shard
     commit:
     - the 12 bias rows: a `bias` family or kind with `standardized_bias_verdict`, a ±0.25 SD
       margin and 99% intervals, plus their failure-accounting rule;
     - `calibration_reading` on JS's six rows: `calibration_reading_verdicts` with JS's kind as
       the single `positive_suffix`, so KS and JS need distinct cell kinds;
     - a `bias_reading` on JS's rows (`limit` / `defect_suspect`) that evaluates finding 1's
       conditions;
     - XS1's kind in `COVERAGE_CONTROLS`, with XS2 and XS3 as diagnostic calibration cells;
     - the `shift_failures` design test over `SHIFT_GATED`.
   - Then smoke a two-shard run, merge it and summarize it at small n and budget. Check that
     every one of these columns and verdicts appears.

3. **Major: J is still in the run.**
   - `deep_ltmle_stack.ARMS` contains J, and S-c's `fit_draw` loops over `study.ARMS`.
   - Copied as is, the run trains J's canonical network on every draw: about 161 s × 3,600 ≈
     161 CPU-h, against the declaration's "J is not in the run".
   - **Fix:** give the properties module a run-arms tuple without J. Have the design test assert
     it, and assert that the table phase fits JS, not S-c's J (S-c's `_replicate` calls
     `fit_arm("J", …)`).

4. **Major: the cost is understated by about 15%.**
   - The pilot report's mean seconds per draw are JI 737.6 (which carries the ensemble networks)
     plus about 4 s for the stack arms. That makes about 741 s per draw, against the 640 s of the
     single-draw timing.
   - Property phase: 3,600 × 741 s ≈ 741 CPU-h. Table phase: 1,000 × 741 s ≈ 206 CPU-h. Total
     about 950 CPU-h, or about 1,110 CPU-h if finding 3 is not fixed.
   - **Fix:** restate the cost from the pilot's loaded timing. State the shard count: about ten
     4-core runner-days at 96 CPU-h each, unless each shard stays inside the runner limit or
     resumes.

5. **Major: the conservative SE reading is adopted although plan-d's pre-stated trigger is not
   met, and section 1 says nothing changes.**
   - Plan-d section 5 stated the trigger before the pilot: every JS ratio above 1, among other
     clauses. The report has `conservative_trigger: false`, because risk_never_t5 is at 0.997.
   - Without the conservative reading, risk_always_t5 (95% interval of the ratio about 1.03 to
     1.10, excluding 1) reads `defect_suspect` with probability about 0.99. So this choice decides
     the result. Adopting it after the pilot, against a rule written before the pilot, needs to be
     explicit.
   - It is not gaming on the guide's own terms:
     - the guide's condition holds, because the pilot diagnosis places the departure on the
       conservative side with no defect found (JS0 with the same network g shows the same excess,
       KS shows none, and JS coverage is 0.944 to 0.964);
     - the reading applies to all six JS rows alike;
     - `calibrated` is tried before `conservative`.
   - **Fix:** in section 1, list it as a change from plan-d with this reason, and note that the
     failing clause concerns a row that reads calibrated with probability 0.996. Get Eric's OK on
     record before the run: the decision card covered "bias as a limit", not the SE reading.

6. **Major: a multi-day sharded run on floating library versions can lock itself out.**
   - The resume key holds `python_versions()`. A rebuilt runner VM that installs a newer
     torch, numpy or scikit-learn has two consequences: the shard refuses to resume into its
     `--output` ("another resume key"), and the merge refuses the set.
   - **Fix:** the declaration or brief fixes one environment for every shard and every restart.
     For example, take a `pip freeze` lock from the smoke and install it as a constraint on each
     runner. Have the brief check the versions before each resume.

7. **Major: say what the bias limit names and what registers.**
   - The declaration names the learner as "the stacked initial with the harness library". But
     the stacked initial is the construction under validation, not a learner.
   - The measured remainder (JS − KS) comes from the network's g multiplied by the Q̃ weighted
     towards the network (w about 0.7 at node 5). JS0, with the same g, is unbiased.
   - The learner to name is `TDTransformer.full_path_ensemble()`, the cleverly preset. It is
     selected by the stack's cross-validated risk, with the poly2 S, at n = 2,000 on this law.
   - **Fix:**
     - Name it that way.
     - State what each outcome registers:
       - whether a JS ate_t5 bias limit still lets `joint_initial="stack"` leave `experimental`
         with a row that carries the limit;
       - what a KS red or a JS `defect_suspect` blocks.
     - `guide/studies.md` "Red cells" has no bias-limit reading. Cite Eric's 2026-12-04 decision
       (`decisions.md`) as its authority so the reading is on record, not ad hoc. The JS bias
       row's verdict stays red, and no green bias row is published for that target. Say so.

8. **Minor: the KS family figure.** "About 0.98" is the family at a true ratio of 1. At the
   pilot's KS plug-in ratios, the six calibration cells give 0.949, and the bias cells give 1.0.
   **Fix:** report 0.95 at plug-in and 0.98 at ratio 1.

9. **Minor: the gates are set by hand, so a design test must recompute them.**
   - The pilot's `declare()` returns `diagnose`, so the report carries no `declared_replicates`,
     `shift_gated` or `x_gated`.
   - **Fix:** the declaration commit sets `DECLARED_REPLICATES = 3600`, `SHIFT_GATED` and
     `X_GATED`. A design test then recomputes them from the committed pilot rows with
     `select_gates(rows, 3600)` and asserts that they are equal. Plan-d also asks for a test that
     recomputes the declared pass probabilities, including the reading table, finding 1's
     designed chance and the KS family. The declaration does not mention that test, so add it.

10. **Minor: XS2 and XS3 have no verdict row.**
    - Their cells are diagnostic in the calibration family. Their only gate is the
      parquet-reading shift test (S-c's pattern).
    - **Fix:** say so. State that a failing shift gate is a defect suspect in the selection and
      blocks registration, as S-c's regenerate docstring does for its controls.

11. **Minor: the finite_sample reading.** The guide requires a diagnosis that finds no defect
    before a finite-sample red registers. **Fix:** name that diagnosis: the pilot's JS0, KS and JI
    comparison, or a stated check on fresh seeds.

12. **Minor: KS has no control.**
    - S-c hosted XK1 and XK2 on K. S-d has no control on KS, so a KS green is not witnessed.
    - With the true g, a stacking or shifted-read error may be invisible by design (plan-d,
      finding 6).
    - **Fix:** do one of the following:
      - state that KS's rows are deliberately unwitnessed for stacking errors and serve as the
        calibration of the targeting and as the reference for the remainder;
      - or add a KS-hosted shifted read (under 1 s per draw), gated only if a short check shows
        it can miss.

13. **Minor: the table phase.**
    - It is needed by the record rule (primaries of 1,000 or more). It is correctly sized and on
      its own streams.
    - It is about 22% of the cost and gates nothing.
    - **Fix:** in section 6, write that the table's sample stream is `replicate_seed(STUDY,
      SCENARIO, r)`, not only the fit's SeedSequence, and that it fits JS.

## Resolutions (rev 2)

| finding | resolution |
| --- | --- |
| 1 bias condition | paired 99% interval wholly on JS's bias side; `bias_reading` column; designed chance ~1 |
| 2 no bias verdict | `standardized_bias` family + `bias_role_rule`; JS-only `calibration_reading`; JS `bias_reading`; tests (cleverly-tmle 042c98cec1) |
| 3 J in the run | `RUN_ARMS` without J; table phase fits JS; test |
| 4 cost | 741 s/draw, ~950 CPU-h, twelve shards |
| 5 conservative reading | listed as a change from plan-d with its reason; Eric's card 2026-12-04 |
| 6 floating versions | one `uv sync --frozen` environment for every shard (brief) |
| 7 limit and outcome | names the network; section 4a states what registers and what blocks |
| 8 KS family | 0.949 at plug-in stated |
| 9 recompute | design test recomputes R, SHIFT_GATED, X_GATED from the committed pilot |
| 10 XS2, XS3 | failing shift blocks registration (4a) |
| 11 finite_sample | diagnosis named |
| 12 KS control | unwitnessed by design, stated |
| 13 table phase | stream and arm named |

## Re-review (rev 2, cleverly-tmle 042c98cec1)

**Verdict: READY WITH FIXES.** Findings 1 to 13 are resolved. One new finding (R1) must be fixed
before any shard starts, because both fields it touches enter the declaration hash and so the
resume key. The rest are minor. All 41 S-d design tests pass here (1 skip: the run's shift test,
which waits for the run's rows). `test_study_provenance.py` also passes.

**Findings 1 to 13**
- **1.** `remainder_agreement` takes the paired 99% interval on the shared draws, and the side
  follows JS's bias. `bias_readings` gives `within`, `remainder_limit` or `defect_suspect`.
  Tested both ways.
- **2.** The new `standardized_bias` family covers JS and KS, positive, read by
  `bias_role_verdicts`, with `bias_role_rule` in `PROPERTY_RULES`. `calibration_reading` runs
  only on `__stacked_initial`, and KS's `stacked_declared` does not match it.
- **3.** `RUN_ARMS` leaves J out, and the table phase fits JS. Both are tested.
- **4, 8, 11, 12, 13.** Stated in the declaration.
- **5, 7.** Listed as changes from plan-d. Section 4a states what registers and what blocks.
- **6.** One `uv sync --frozen` environment for every shard. `uv.lock` and the `torch` extra
  exist.
- **9.** A test recomputes R = 3,600, `SHIFT_GATED` and `X_GATED` from the committed pilot. The
  values match the pilot report.
- **10.** Covered by 4a.

**The two questions you asked**
- **Diagnostic kinds** (`network_initial`, `recursion_only`, `main_terms_library`,
  `previous_node_library`, and XS2/XS3 at every target). They never reach a kind lookup:
  - `calibration_verdicts` sets a diagnostic row's `passed` before it reads the kind.
  - `property_failures.property_accounting` scores only rows whose role is not diagnostic.
  - `_calibration_kind` therefore sees only JS and KS (as `positive`) and XS1 (as
    `shifted_read_control`, which is in `COVERAGE_CONTROLS`).
  - Nothing raises, and no row goes unaccounted.
- **`bias_role_rule` on the duplicated JS and KS rows.**
  - The rows are keyed by `(property, cell)`, so `standardized_bias/<target>__stacked_initial` is
    a separate cell from the calibration row of the same name.
  - Its role is positive, so the "bias equivalent" clause applies.
  - `_cells_of` records a failed arm against both families' cells, so lost draws count per cell
    and once per family.
  - The rule applies correctly.

**R1 (major, fix before the shards start): the `StudyRecord` names the wrong properties module
and an incomplete module list.**
- **The wrong module.** `deep_ltmle_stack.STUDY` sets no `properties_module`, so it defaults to
  `tests.studies.canonical_properties`. S-c sets its own.
  - The declared run itself is unaffected: the regenerate script passes the properties module
    explicitly.
  - After the run, `record.properties()` serves `claims.py`, `verification.py` and
    `band_rerun.py`, so the fast suite would read S-d's committed artifacts with the canonical
    module's cells and rules.
- **The incomplete list.** `STUDY.modules` lacks `deep_ltmle_stack_properties.py` and the modules
  it imports. These include `canonical_ltmle.py` and `canonical_ltmle_survival.py`, which the
  table phase imports.
  - `test_the_manifest_names_every_study_specific_module` would fail at registration.
  - Its remedy is "add the modules and regenerate": a 950 CPU-h rerun. These modules can move
    results, so a ledger waiver is not honest.
- **Why it must be fixed now.** `declaration_hash` hashes the whole record, so fixing either
  field after the shards start breaks resume and merge.
- **Fix:**
  - Set `properties_module="tests.studies.deep_ltmle_stack_properties"`.
  - Set `modules` to at least `_required_from(STUDY.runner_module, STUDY.properties_module)` as
    computed after that change. Keep the pilot modules.
  - Add the design-test assertion that the required set is a subset of `STUDY.modules`, as other
    design tests do.

**R2 (minor): `bias_reading` is written before the failure accounting.**
- `summarize_properties` computes the reading from the complete-case `passed`. The driver then
  runs `correct_properties`, which can turn a row red.
- A JS bias row turned red by lost draws would keep the reading `within`. A KS row turned red
  would leave a stale `remainder_limit`.
- **Fix:** in 4a, read a JS bias row's final `passed` together with its reading. A red row whose
  reading is `within`, or whose KS row ended red, is a defect suspect. Alternatively, recompute
  the reading after correction.

**R3 (minor): `shift_failures` does not filter by family.**
- On the run's rows, the host JS has two rows per replicate: calibration and bias. The
  subtraction then pairs 2R values and lowers the floor by √2 (checked).
- The run test filters to `interval_calibration` first, so the gate as wired is right, but the
  function is fragile.
- **Fix:** filter to `FAMILY` inside `shift_failures`.

**R4 (minor): the remainder test has no case where only the paired condition fails.**
`test_the_remainder_check_fails_a_bias_ks_does_not_share` biases KS too, so KS's bias row also
fails and condition 1 alone already reads `defect_suspect`. **Fix:** add a case where KS is
unbiased and JS is red, but JS − KS is centred at 0 or has the wrong sign. It must read
`defect_suspect`.

**R5 (minor): the per-shard cost disagrees.** The regenerate script's `SHARDS` comment says about
68 CPU-h per shard; the declaration says 79 (950 / 12). **Fix:** make them agree.

### Re-review resolutions

| finding | resolution |
| --- | --- |
| R1 record | `properties_module`, full `modules`, `property_cells`; design test of the module list (cleverly-tmle 15d90db5c5) |
| R2 reading order | section 4a: the published verdict wins; stale readings read as defect suspects |
| R3 shift pairing | `shift_failures` filters to the calibration family |
| R4 paired condition | test of `bias_readings` with only the paired condition changed, and a centred paired interval |
| R5 per-shard cost | 79 CPU-h in both places |
