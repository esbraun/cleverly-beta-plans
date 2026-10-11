# X23 implementation review

Reviewer: implementation reviewer (high effort). Branch `agent/beta-x23`, X23's own diff
`git diff agent/beta-f4...HEAD` (3641da08, 57c0d36a, dba18c09, 09bccf11, 801bdb85). Study declared,
not run. No file in the worktree was edited. Probes live in the plans dir (`_x23_rev_probe1.py`,
`_x23_rev_probe2.py`, `_x23_rev_probe3.py`, `_x23_rev_dbg.py`), all monkeypatch-only and
single-process.

## Verdict

The construction is correct and well witnessed. No blocker. Two major findings must be settled
before the declared run (2: refusal wording that misstates identification; 3: the plan's Q14
exit-reason record). The rest are minor fixes to tests, messages and docs.

What I verified directly:

- `pytest -n 2` on `test_composite_missing_data.py`, `test_refusals_before_the_nuisance_fit.py`,
  `test_drtmle_missing.py`, `test_causal_data.py`: 408 passed.
- C_a and the three-factor g_c (`composite.py`): `composite_view` masks by
  `treatment_recorded & observed` directly (not by NaN coding), `composite_mechanism` multiplies
  the separately bounded factors in the shipped order, and `composite_bounds` is the product
  floor. The identification argument and the law-of-total-probability chain are correct.
- Every construction site branches on the route: `_retarget_detailed` (TMLE and DRTMLE
  targeting, retarget, truncation curve), `DRTMLE._nuisances`/`_fit_reduced`/`_check_drtmle`,
  `correction_check` (through `targeting_inputs`), the positivity score load
  (`_group_submodel`), nuisance diagnostics (recorded-row masks), refuters (placebo within the
  recorded rows). The remaining raw `data.treatment` readers in `src/` (assessment
  regime/shift/incremental support, msm, shift, simulated confounding, omitted-variable) are
  unreachable on a composite fit because the gate or a fit-wide rule refuses first.
- Gate: one check in `TMLE._preflight_fit_configuration`, reached by `TMLE`, `CTMLE`, `DRTMLE`,
  `CausalStudy` fits and replay. Only those three estimator classes exist, so the generic M0g
  message is reachable only by a subclass (tested). LTMLE keeps its own container (tested).
  Cross-fit, CV-TMLE, fold targeting and `cv_evaluation` all need `cross_fit=True`, which the gate
  refuses with the F21 reason.
- "Shipped numbers unchanged": the route pins in `test_composite_missing_data.py` reproduce the
  baseline `float.hex` literals of `_x23_baseline_pins.log`; E13/E14 prove the forced composite
  equals the shipped complete-data K = 3 DR-TMLE and the shipped missing-outcome TMLE bit for bit;
  the carrier edits (`ndim == 1`, `complement_form`, `_propensity_from(simplex=)`) leave every
  `simplex=True` mechanism on its old branch. The replay log covers four studies (F4's has no
  artifacts yet).
- Mutation probes (monkeypatch, serial): training the response mechanism on every row fails E11
  at all four cells; training the outcome regression on every observed row (dropping the
  `Delta_A` mask) fails E11 at all four cells; the treatment-factor mask is E8's own mutation.
  So the three `fit_mask` edits each have a witness, though only E8 is direct.
- Study module list: `_required(STUDY) - STUDY.modules` is empty (the provenance test itself
  cannot run until a manifest exists). Seeds 20262301/20262302 are unused elsewhere. The design
  numbers recompute: complete-case bias -0.0432, EIF SD 1.8078, planned power 0.738 at n = 500 and
  0.957 at n = 1,000, minimum composites 0.12 / 0.0825 / 0.07.
- The stale `_x23_doctests.log` shows `test_every_nonsemantic_example_runs[data-design.md]`
  failing; it passes on HEAD.

## Findings

### 1. Deviation judgements (info)

| deviation | judgement |
| --- | --- |
| E18 guard split (`("Q",)` under the outcome drift, `("g",)` under the mechanism drift) | **Accept.** Each correction path is checked against the independent reference once, with live tilts asserted. Probe `both_guard_reference`: at `guard=("Q","g")` under both drifts (the only regime where both covariates are live) the package solves every equation, but the solution is not unique. The three-arm `low` arm converges in 24 rounds in the reference (0.39328) and in under 10 rounds in the package (0.38252). Both are stable fixed points, 0.011 apart. Arm `high` cycles in both up to 400 rounds, and the two-arm `ey1` cycles in the reference. So no well-posed both-guard reference exists, and the evidence.md "cannot see" cell is honest. Add one sentence to the E18 docstring: the primary `("Q","g")` composition has no per-arm reference, and both-wrong fixed points are not unique. |
| `with_treatment` accepts NaN on unrecorded rows | **Accept.** A full-length replacement has to carry the unrecorded rows. A finite value there is set to NaN, which matches the container rule. NaN on a recorded row is refused. |
| outcome drift `Q = 0.5` | **Accept.** It was declared before any property verdict. The positive cells use the same drift, so the choice does not buy a pass. The stated rationale is wrong, though (finding 6). |
| three-arm `low` contrast without a both-wrong control | **Accept only with disclosure** (finding 6). |
| power cell at n = 1,000 | **Accept.** The plan's own rule ("else declare n before the run") covers it, and the numbers recompute. Pin the planned power in a design test (finding 9). |

### 2. Major: refusal wording misstates identification for `msm=`, `interventions=` and `learned_rule=`

Evidence: `composite.py` `missing_treatment_refusal` raises "When the missingness of A may depend on
A, P(A = a | W) is not identified ... msm= reads P(A | W)". For `interventions=` and
`learned_rule=` it raises "evaluates a rule at each row's recorded treatment, which an unrecorded
row lacks". `missing_treatment_design_refusal` gives the same reasons by axis. The theorem page
("That covers att, ..., incremental=, shifts= and msm=") and scope-and-refusals ("the first eight
read it") repeat the claim.

- An MSM in this package has a **known** projection weight `h(a, V)`, and an estimated `h` is
  refused (`msm.py` lines 15-34 and 319). So `beta_0 = M^{-1} E[sum_a h phi Qbar(a, W)]` reads only
  `Qbar(a, W) = E(Y | A=a, Delta_A=1, Delta=1, W)` and the law of `W`. Under the stated conditions
  it is identified. It does not read `P(A | W)`.
- A static or `W`-dynamic regime `d(W)` has `E[Y(d)] = E[Qbar(d(W), W)]`, which is identified in
  the same way. Its clever covariate needs `1{A = d(W)}` only where the treatment is recorded,
  exactly as an arm mean needs `1{A = a}`. "An unrecorded row lacks the recorded treatment" is
  just as true of `ey[a]`, so it is not a reason. The same holds for a learned rule of `W`.
- `att`, `atc`, `ey_obs`, `par`, `paf`, `incremental=` and a discrete `shifts=` (a policy of the
  natural `A`) do read `P(A | W)`, so their wording is correct. `intermediate=` needs a further
  condition on `Z` and the recording, which no one has stated. Reword it as "no derivation of the
  composite for a controlled direct effect, and the condition on Z is not stated", not as
  "lacks".

Required fix: these are well-posed, identified compositions. CLAUDE.md requires the refusal to
explain what is missing. Reword the `msm=`, `interventions=` and `learned_rule=` reasons (gate,
design refusal, theorem page, supported-estimands and scope tables) to "identified under the
composite conditions; no composite derivation for this axis is written here". Then either add a
roadmap row that owns them, or ask the orchestrator whether the generous-extension policy lifts
known-`h` MSMs and static/`W`-dynamic regimes now. The indicator reduction `C_d = Delta_A Delta
1{A = d(W)}` is the same standard step.

### 3. Major: the plan's Q14 (exit reasons) is not delivered, and capped fits occur in positive cells

Evidence: plan Q14 says "measure in the smoke run; report the exit_reason shares; do not raise
`max_outer` after results". `X23-progress.md` reports no shares. No property or primary row records
`reduction.exit_reason`. The rows are built by `replicate_row` and `primary_rows`, and
`grep exit_reason tests/studies` finds nothing. The implementer's own `_x23_limits4.log` at
n = 100,000 shows a `cap` exit (101 rounds at `max_outer=100`) in positive cells: three-arm
`outcome_drift` at both seeds, and binary `mechanism_drift` at seed 7. All both-wrong cells
except the binary one cap as well. Probe `pkg_path`: on the three-arm both-wrong law, arm `high`
never reaches tolerance at any cap up to 400.

Required fix, before the declaration is final:

- add `exit_reason` (and rounds) to the replicate rows of every DR-TMLE cell, or run a declared
  pre-verdict smoke with ~50 replicates per drift cell and record the cap shares in the record;
- state on the method page how a capped fit counts. It counts as is when its scores pass, as
  today.

Do not change `max_outer`. Without this a red drift cell cannot be diagnosed under the red-cell
policy.

### 4. Minor: "1e-6 at the defaults" is wrong

Evidence: the default `g_bounds` is `"auto"`, so `resolve_g_bounds` gives `5 / (sqrt(n) ln n)`.
That is 0.0177 at n = 1,500 (probe summary line "propensity truncated to [0.01765, 0.9823]") and
5.4e-3 at n = 10,000. The composite floor at the defaults is therefore `g_lo(n) * 1e-4`, not
`1e-6`. The claim appears in `theorem.md` ("At the defaults with both indicators it is
0.01 · 0.01² = 1e−6"), the method page Limits ("[10^{-6}, 0.99] at the defaults"),
`validation-methods.md` ("1e-6 at the defaults"), and the `composite_bounds` docstring. Required
fix: say "at `g_bounds=(0.01, 0.99)` and the default `nuisance_bound=0.01`", which is the study's
configuration, or state the n-dependent formula.

### 5. Minor: DR-TMLE default targets with a missing treatment get a remedy that is also refused

Evidence (probe 2): `DRTMLE().fit(..., treatment_delta=...)` with default or `"all"` targets raises
"DRTMLE does not support estimand(s) ['att', 'atc'] ... Request them from a plain TMLE". A plain
TMLE refuses `att` with a missing treatment. The default list is resolved again in
`_check_drtmle` from `self.estimands`, after the preflight has dropped the unidentified targets.
`TMLE()` drops them silently. Required fix: on a missing treatment, make `_check_drtmle` read the
preflight's resolved list. The DR-TMLE default then behaves as TMLE's does, and the refusal stays
for an explicit request. Otherwise, give that refusal a remedy that holds on this data.

### 6. Minor: the drift rationale contradicts its own log, and the dropped control is not disclosed

Evidence: the `composite_drtmle_properties.py` docstring says a search "found no pair that moves
both three-arm contrasts by 0.02". `_x23_limits3.log` has `armroll armroll wrong {'ate[low vs
high]': 0.0229, 'ate[mid vs high]': 0.025} tolerance`, and `half uniform wrong` moves `low` by
0.0201. Those are single-frame values against the truth at n = 40k, so they are noisy. Still, the
sentence is false as written. The method page and `evidence.md` do not say that `ate[low vs high]`
has no both-wrong control. The page says "The both-wrong control must clear a declared floor"
without exception.

Required fix, before the run:

- (a) correct the docstring;
- (b) state on the method page and in the evidence table that the `low` contrast has no
  both-wrong control, and why;
- (c) preferably, add one control cell for `low` with a contrast-specific drift (for example
  `armroll`/`armroll`/wrong), measured as a same-frame difference at two seeds as
  `_x23_limits4.py` does, with a floor set before any verdict. It costs about 800 three-arm
  fits (about 0.5 CPU-h).

### 7. Minor: admitted compositions without tests, despite "each row has evidence"

Evidence: `supported-estimands.md` says of the composite composition table "Each row has evidence
in `tests/unit/test_composite_missing_data.py`". That file has no test of:

- `strata=` on the composite TMLE (probe 3: it runs, with `ate[S=0]` and `ate[S=1]`);
- `screen_treatment=True` (screening on the recorded rows);
- the `tmle(..., DeltaA=)` wrapper.

Plan R1 makes each lifted composition a defect risk to cover. Required fix: add an exact-law
stratum test (stratify on `W` of the discrete law; each stratum's `ate` equals the stratum truth
to 1e-12). Add a spy test that `screen_by_correlation` sees only the recorded rows. Add a
`tmle(DeltaA=)` route test. Otherwise, remove "each row has evidence".

### 8. Minor: no positivity warning on the treatment observation factor

Evidence: `TMLE._warn_on_positivity` checks `g` against `g_bounds`, and checks
`P(Delta = 1 | A, W)` and `P(Z | A, W)` against `nuisance_bound`. Its candidate list omits
`nuisance.treatment_observation`. That factor divides the composite covariate just as
`P(Delta=1|A,W)` does, so a fit with many `P(Delta_A=1|W) < nuisance_bound` rows warns nothing.
Required fix: add `("P(Delta_A = 1 | W)", nuisance.treatment_observation)` to the candidates, with
a unit test.

### 9. Minor: design numbers the plan asked the design test to pin are not pinned

Evidence: plan 3.4 says "The design test checks a planned power >= 0.95" and "recomputes every
number, including the complete-case biases". `test_simultaneous_cell_design.py` pins only the band
numbers. Required fix: assert that the planned power at `POWER_N` is >= 0.95 (0.957), and that
`COMPLETE_CASE_BIAS` is about -0.0432 and resolves from zero.

### 10. Minor: messages that point at a keyword the caller cannot use

Evidence:

- an undeclared NaN in a label (object) treatment column still meets `_reject_null_labels` ("Impute
  them, drop those rows, or encode the column yourself"), which does not name `treatment_delta=`.
  `supported-estimands.md` documents this rather than fixing it;
- `variable_importance` has no `treatment_delta=` keyword, but a NaN candidate exposure gets M1,
  which tells the caller to declare `treatment_delta=`.

Required fix: add the declaration to the null-label message when `role == "treatment"`. Either
give `variable_importance` a refusal that names its own limit, or document that it takes no
missing treatment.

### 11. Minor: new refusals with no owning roadmap item; one message omits a factor

Evidence: `validation-methods.md` now says the simulated-confounding stops carry roadmap items
"except the missing-treatment stop". The omitted-variable missing-treatment refusal also has no
owner. Its text names the mechanism "P(A = a, Delta_A = 1 | W)" even when `delta=` adds the
`Delta` factor. Required fix: give both stops a roadmap owner (for example, extend F12 and the
omitted-variable row's item) at the roadmap step. Write the mechanism as
`P(A = a, Delta_A = 1[, Delta = 1] | W)`.

### 12. Info: smaller documentation accuracy points

- `theorem.md`: "The shared preflight refuses each one by name, and the refusals cite this
  paragraph." The messages repeat the sentence but do not link or cite the page. Say "repeat this
  statement".
- Method page, first line: "This study validates the composite-indicator construction" is
  written before any result. Say "tests".
- `test_e5_to_e7_the_mutated_dr_tmle_misses` asserts `gap > 5e-4` against a measured minimum of
  1.1e-3. The guarded mutation witness is weak, though the unguarded E5-E7 cells land on
  import-computed limits with margin 0.02. Consider asserting the guarded gaps against a
  computed limit, or keep it and record the margin.

### 13. Info: remaining steps are correctly listed as pending

The roadmap row deletion, the F5 and F21 edits, the X18 verdict page, the `#x23-` link sweep, the
validation-grid row and the study run are deferred until X18 and F4 merge (`X23-progress.md`,
remaining steps 1-7). Until the run, the fast suite is red on this study's artifacts, provenance
and grid rows, as expected. Do not open the PR before the run and those edits.

## Study design check (before compute)

| item | status |
| --- | --- |
| truths | from the law tables (`laws.truths`), with the composite identity in the docstrings; the sharp null and complete-case bias recompute |
| replications and MC error | 800 / 1,200 / 2,400 as planned; 99% half-widths 0.020 / 0.016 / 0.011 at 0.95 |
| pass rules | shared rules, plus the robustness, ordinary-targeting, complete-case and correction-necessity rules in `summarize_properties`. The both-wrong rule requires the whole bias interval at least the floor from zero |
| comparator pairing | R `drtmle` 1.1.2 at `538a3a2`; `A` is `NA` on unrecorded rows with the default `DeltaA`; oracle `Qn` and the oracle composite `gn` (`estimateG` skipped, `tolg` non-binding at a 0.07 minimum); `out$drtmle` against the composite DR-TMLE; `out$tmle` against the composite TMLE (`tmle_ate`, `tmle_ate_mid`). The smoke paired differences are <= 6e-4, and the `key=c("scenario","replicate")` collect is correct |
| budget | declared at about 25 CPU-h, inside the plan's 2x tolerance; R `drtmle` dominates (about 15.5 CPU-h) |
| seeds | 20262301 / 20262302, unused elsewhere |
| red-cell policy | `reporting`, declared in the record docstring and on the page before the run |
| gaps | exit reasons (finding 3); the `low` both-wrong control (finding 6); design pins (finding 9) |
