# X6 part (b): implementation review of PR B (one cause and three causes)

Reviewer: independent implementation review, 2026-11-19. Code at `x6-part-b` =
`origin/claude/x6-part-b` `820bdc39`, diffed against main `8950d563`. Spec: plan rev 5, sections
2.2, 3.2, 4.2 and 5.3 with its 2026-11-19 amendment; `design-review-b.md` (the study design is
reviewed there and not redone here). I wrote nothing in the code repository. Probes live in the
session scratchpad (`probe_dir.py`, `probe_reason.py`, `probe_api*.py`, `probe_ev.py`,
`probe_mem.py`, `probe_grid.py`, and a modified copy of the causes test under `t/`).

**Verdict: merge after the should-fix items, none of which touches the declared run.** No blocker.
No J != 2 estimate can read supported today. The engine needs no change for one or three causes:
every path I probed handles J = 1 and J = 3 correctly, and the refusals that should exist do.
There are three should-fix findings. S1 is a degenerate exact law: with three causes the
all-cause hazard is constant, which hides the surviving `_direction` mutation. S2 is an
engine-level test that cannot fail. S3 covers support texts that a red or partial record would
make false. All three are test-, label- or doc-only. **None is result-determining.** The run at
`820bdc39` stays valid. The study modules record no support text, so label edits do not change
its artifacts.

## What I ran

- `pytest -n 4 tests/unit/test_continuous_survival*.py tests/unit/test_support_rows.py
  tests/unit/test_summary_coverage.py`: 980 passed (this includes
  `test_continuous_survival_causes.py`, `test_continuous_survival_causes_design.py` and
  `test_continuous_survival_memory.py`). `test_documentation_prose.py` and
  `test_study_provenance.py`: 195 passed. `ruff check .` and `ruff format --check .` are clean.
  `mypy src/cleverly/survival/result.py` is clean.
- `probe_grid.py`: 5,760 calls of `continuous_survival_support` over J in {1, 3, 4, 7}, shares
  0.3 to 0.9, n 300 to 5,000, 0 to 2 restricted horizons, restricted or not, each scale,
  in-sample or cross-fitted, and rel-SD None, 0.05 or 0.5. Every one reads `experimental` with
  evidence `("X6",)` and a causes limit. The two-cause path is unchanged: it is supported at
  n = 600 and names both studies.
- With `MEASURED_CAUSES` patched to {1, 2}, I read the post-record texts for J = 1 at n = 1,000
  and 400, and for J = 3 (see S3).
- API probes on J = 1 and J = 3 fits (n = 600, in-sample, Cox libraries, one restricted horizon).
  Each fit ran the engine, `curve` on both scales, `ratio` (rr, or, survival view), `contrast`,
  `rmtl` and `rmst` (with and without `versus`), `evalue`, `to_dict`, `to_frame`, `summary`,
  `plot`, `assess`, `validate`, every `diagnostics` member, `sensitivity`, and `save`/`load`.
- Memory spot check with the memory test's own `_measure` at n = 2,000 and small blocks: J = 1
  (influence-curve variance, three times, every block kept), J = 3 (switched, three times, none
  kept), J = 3 (factual tilt, two restricted horizons, every block kept) and J = 4 (none kept).
- Source mutations by monkeypatch, with the repo untouched (S1, S2).

## Item 1: support labels and refusal texts (`src/cleverly/survival/result.py`)

What checks out:

- **Today no J != 2 fit reads supported.** `MEASURED_CAUSES = frozenset({2})` (`:135`), and
  `_causes_reasons` (`:183-211`) returns a reason for every J outside it. The reason for J > 3
  (`:186-192`) holds whatever the record says. The grid probe confirms both. The band, ratio and
  contrast supports are experimental through `_experimental` and now carry the X6 tag
  (design review S4, done at `:176`).
- **Composition with the existing floors.** The causes reasons are appended after the share,
  rel-SD, ratio, horizon and size reasons and before the in-sample, library and settings
  reasons. Nothing is short-circuited, so every reason that applies is printed. Once J is
  measured:
  - `CAUSES_N` (1,000) applies only without restricted horizons. With them, `FUNCTIONALS_N`
    (also 1,000) and the "two causes only" reason cover it, so a measured J = 3 fit with a
    restricted horizon stays experimental, as the docs say.
  - The supported text drops "and measures it down to n = 500" for J != 2 (`:405-411`), which is
    true, because the floor that applies is 1,000.
  - The evidence is `(CAUSES_STUDY, VARIANCE_STUDY)` for a floored risk or difference, which the
    unit test pins.
- **Design-review fixes S1 to S4 are in the code.**
  - S1: `SEED = 2026611563` (`tests/studies/continuous_survival_causes.py:74`).
    `test_the_streams_are_disjoint` reads every declared stream at its declared count
    (`test_continuous_survival_causes_design.py:71-102`).
  - S2: `ROBUSTNESS_REPLICATES = 1_600` (`continuous_survival_causes_properties.py:94`), pinned at
    design test `:34`, with the family pass read at `:183-185`.
  - S3: `_causes_limits` says "is declared to measure" until J is in `MEASURED_CAUSES`
    (`:153-164`). The comment names both record files (`:129-134`), and the support-rule test
    asserts the tense in both states.
  - S4: `_experimental` tags X6.

Findings are under S3 and the notes below.

## Item 2: no engine change for J = 1 and J = 3

Confirmed. The engine and result code already index over `len(causes)` and branch on
`_single()`. My probes found no silent degenerate path:

- **J = 1.** Names are `risk_regimen[...]` and `ate_regimen[...]` with no cause. `rmst + rmtl`
  equals tau exactly. `curve(scale="survival")` and `ratio(view="survival")` work and are the
  event-free survival, since risk = 1 − S. `rmtl(cause="c1")` is refused ("leave cause=None").
  The PV identity and the Gateaux identity hold on the exact law. `evalue` returns an E-value.
- **J = 3.** Names are `cif_regimen[arm, cause @ t]`. `curve(scale="survival")` and
  `ratio(view="survival")` refuse with `CapabilityError` (DIFFERENT_ESTIMAND), and the refusal
  points to `contrast()` of every cause. `contrast(lambda x: 1 - x.sum(), ...)` over the three
  incidences gives the event-free survival with an interval. `rmtl` without a cause is refused.
  `rmst + Σ_j rmtl_j` equals tau exactly. `evalue` works on a cause-3 pair.
- Diagnostics are the same for both:
  - `score_equations`, `influence`, `support`, `nuisance_models` (one hazard row per cause),
    `truncation_curve` (90 rows for J = 1, 240 for J = 3) and `run_all` all return.
  - `corrections` and `refute` refuse, as they do for J = 2.
  - `plot`, `assess`, `validate` and `save`/`load` all work.
- **Memory.** The memory test's fixtures already include J = 1 (two of them) and J = 3 (two of
  them). In my four spot checks every phase's peak stays below its prediction, and the walk and
  final phases sit within 0.0 to 3.5% of their peaks. See N4 for one very tight margin.

## Item 3: `tests/unit/test_continuous_survival_causes.py`

Real witnesses:

- The IC equals the complex-step Gateaux derivative (< 1e-12) at every support point for J = 1
  and J = 3.
- PV equals the population second moment (< 1e-10), with a cross block above 0.1 of the largest
  diagonal entry.
- Walking from the pooled-arm hazards reaches the truth (bias < 1e-3 of the initial). The
  initial bias exceeds 1e-3 on at least half the targets and on every cause.
- Incidences plus survival sum to one (1e-13).

These mutation controls fail correctly:

- cause-major target order;
- the survival over two causes, which breaks both the sum and the IC;
- the first moment over two causes in `_multinomial_moment`;
- removing the subtracted first-moment term for J = 1;
- freezing cause 3's tilt;
- the factual tilt.

**S1 (should-fix, test-only, not result-determining). The three-cause exact law has a constant
all-cause hazard, and that is why the `_direction` mutation survives. A J-generic path-derivative
witness catches it once the law is fixed.**
`tests/unit/test_continuous_survival_causes.py:61-63`, docstring `:8-10`.

- *Scenario.* `_hazard` is `(1 + (l + node + a + 2w) mod 3) / 8`. With J = 3, l runs over a full
  residue system mod 3, so Σ_l h_l = (1 + 2 + 3)/8 = 3/4 at every node and for every (a, w).
  - The pooled-arm "wrong" fit has the same total, so its survival is exactly right in every
    cell. Within each (a, w) cell the exact sample has Σ_i (dN_· − Y dΛ_·) = 0.
  - The shared term of the clever covariate, −Σ_j H_j / S, is common to every cause, so its
    first-order contribution to the score is shared × (dN_· − Y dΛ_·). That is zero at this law.
  - This is the CLAUDE.md case of a term that vanishes at the law under test. The design review
    (N7) called the surviving mutation "benign" and said no witness was owed. It is benign for
    validity, because the walk stops on `evaluate`'s correct score. But the test law cannot see
    the term at all.
  - It also means the J = 3 "walk reaches the truth" witness never exercises the survival part
    of the tilt.
- *Evidence* (`probe_dir.py`).
  - On the shipped law, the check-4 identity of `test_continuous_survival.py` holds even under
    the mutation. That identity says the path derivative of the multinomial log-likelihood along
    `_direction(Σ⁻¹ P_n D / ‖·‖)` equals the score norm. I re-run it for J = 3 on
    `_problem(3, wrong=True)`: 0.0905119 under the mutation against 0.0905119.
  - After a one-term change to the law (add 1/8 to cause 1's hazard when w = 1, for J > 1 only)
    the identity holds for the shipped code (0.0906021 against 0.0906021, rel 1e-9). Under the
    mutation it misses by a relative 4.4e-3 (0.0910007), far outside `rel=1e-6`.
  - Under the changed law all 17 exact-law tests of the file still pass (`t/test_mod_causes.py`).
    The IC error stays at 9e-16 and the walk converges in 12 steps to a bias of 2e-8. Every
    probability is still a multiple of 1/2048.
- *Why not a step count.* The mutated walk took 10 steps against 8 on the shipped law. On the
  changed law it took 10 against 12, so the count moves in either direction. A step-count check
  would pin an incidental path length and break under harmless changes to the step rule. The
  path-derivative identity is exact and is the property the direction is defined by.
- *Fix.*
  - In `_hazard`, break the residue symmetry for J > 1:
    `Fraction(1 + (l + node + a + 2 * w) % 3 + (1 if J > 1 and l == 0 and w == 1 else 0), 8)`.
    Keep J = 1 unchanged, because applying the bump at J = 1 removes the initial-bias witness of
    `test_targeting_wrong_hazards_reaches_the_truth[1]`.
  - Add a witness that the total hazard varies with W for J = 3.
  - Add `test_the_path_derivative_of_the_log_likelihood_is_the_score_norm` parametrized over
    J ∈ {1, 3} on `_problem(J, wrong=True)`, by copying the body of
    `test_continuous_survival.py:390-418`.
  - Add the `_direction` shared-term mutation as its control (cause 3 dropped from `shared`; the
    derivative must miss by more than `MUTATION`).
  - Correct the docstring's claim that every cause's share of the clever covariate is far from
    zero.
  - Amend plan 4.2's mutation text (design review N7 asked for this; it is not done yet).

**S2 (should-fix, test-only, not result-determining). The engine-level causes-reason test cannot
fail.** `tests/unit/test_continuous_survival_causes.py:412-416`.

- *Scenario.* The test asserts `"causes" in reason or "cause." in reason`. The fixture fit has
  n = 300 and is in-sample with Cox libraries, so its reason always contains the n-floor sentence
  "...fewer events of each arm and cause." With `_causes_reasons` replaced by `lambda *a: []`,
  the test passes for J = 1, 3 and 4 (`probe_reason.py`). A regression that dropped the causes
  reason from fitted estimates, for example `continuous_survival_support` receiving the wrong
  `causes`, would go unseen. The unit-level support-rule test does not cover the engine's
  plumbing of `J = len(initial.causes)` (`engine.py:1378-1386`).
- *Fix.* Assert the causes sentence itself: `f"The fit has {noun}" in reason` with
  `noun = "one cause" if J == 1 else f"{J} causes"`. Also assert that the last limit starts with
  "No study has measured". Optionally narrow `pytest.raises(Exception, ...)` at `:407` to
  `CapabilityError`.

**S3 (should-fix, label/doc-only, not result-determining). Three support texts become false in
a state the design allows (one law passes and the other is red), and one docstring already
claims a registered measurement.** `src/cleverly/survival/result.py:160`, `:162-163`, `:196`,
`:232-234`.

- *Scenario A (`:162`).* For J not in `MEASURED_CAUSES` the limit begins "No study has measured
  3 causes." Suppose the declared run comes back with L3 red, which the red-cell reading accepts
  as a result, and `MEASURED_CAUSES` becomes {1, 2}. A three-cause estimate then tells the user
  that no study measured three causes, when the committed record measured them and they failed.
  This was checked with the set patched to {1, 2}.
- *Scenario B (`:160`).* In the measured branch, a supported one-cause estimate's limit reads
  "One cause is measured on the registered law with its cause-2 hazard removed (one cause) or
  with a third constant hazard added (three causes) ... target times at each law's event-time
  quartiles". It describes both laws for one number of causes. It does not name the study. It
  says "quartiles", but the first quartile is reported and not gated (amendment: median and
  upper quartile). J = 3 renders as "3 causes are measured" next to "one cause".
- *Scenario C (`:196`).* Before any record exists the reason says "its record does not show
  every gated row and property cell ... passing". That is vacuously true but implies a record
  exists.
- *Scenario D (`:232-234`).* The `continuous_survival_support` docstring says the number of
  causes in `MEASURED_CAUSES` is the one "which the registered `continuous-survival-causes`
  study measures with one and three". This is the S3 problem of the design review, in the
  docstring, which renders in the API docs today.
- *Fix.*
  - A: when the record exists and J is not in the set, say "The {CAUSES_STUDY} study measured
    {noun}, and not every gated row and property cell passed". Before that, say "No committed
    record of {CAUSES_STUDY} yet". The simplest form is one tense-neutral sentence: "{noun} is
    not in the measured set: ...".
  - B: name the study, keep only the matching law, say "gated at its median and upper quartile",
    and spell "three causes".
  - C: say "has no committed record yet, or its record does not show ...".
  - D: say "is declared to measure".
  - Update the phrases asserted by `test_the_causes_condition_of_the_support_rule`. None of these
    texts is written by the study modules (`continuous_survival_causes*.py` record no support
    field), so the run's artifacts are unaffected.

## Item 4: docs

`docs/technical-reference/continuous-time-survival.md:460-461, 505-521, 533-539` and
`docs/roadmap.md:707`:

- Both say the study is declared, the pilot committed, and the run not yet made. They claim no
  result.
- The counts match the code: 6 and 18 gated rows, 1,600 robustness draws, 7,200 and 3,200
  replicates. "Every gated row and property cell" is aligned between the roadmap and the page
  (design review N9, done).
- The condition statements match `result.py`: `CAUSES_N` 1,000, the restricted-horizon
  exclusion, and four or more causes always experimental.
- The prose ledger test passes.

Small items, as notes:

- `:511` "(6 rows and 18)" reads as a fragment; "6 rows for one cause and 18 for three" is
  clearer.
- `:537-539` lists "reorder the targets" among the mutations, but that test re-reads the IC in
  another order rather than mutating code (design review N7). "Each fails" should be "each breaks
  its identity".
- After S1, the sentence on the walk should say the three-cause law's all-cause hazard varies
  with the covariate.

## Notes

**N1 (pre-existing, outside this diff; label-only).** The continuous-time E-value note
(`src/cleverly/sensitivity/evalue.py:148-153`) says "an event of the reported cause ... which a
competing cause can prevent". It prints that on a one-cause fit too, where there is no competing
cause and the risk is 1 − S (`probe_ev.py`). Branch the first sentence on `_single()`. Route it to
X6 (b) or (c). This does not block this PR.

**N2.** For a measured J below 500 units, the reason prints two size sentences (variance floor
500, causes floor 1,000; `:206-210` after `:363-368`). Both are true. Printing only the binding
one would be shorter.

**N3.** `test_dropping_the_square_breaks_the_one_cause_variance` (`:315`) removes the subtracted
first-moment term, (c dΛ)², which is what the docs call "the one-cause square dΛ²". Its comment
calls the square "the (1 − dΛ) factor". Both describe the same term, so this is consistent. The
test name would be clearer as "dropping the dΛ² term".

**N4 (memory, pre-existing model).** On J = 3 with the factual tilt, two restricted horizons and
every block kept, the final phase's prediction exceeds the traced peak by 0.026% (516,588,768
against 516,456,053 bytes). The other walk/final ratios are 1.002 to 1.035. The bound holds, but a
NumPy temporary-allocation change could cross it on this configuration. The fixtures do not cover
this configuration (J = 3 with two restricted horizons). Nothing to change in this PR.

**N5.** Plan 4.2 still states the mutation "drop cause 3 from the tilt, the sum fails", which
cannot fail as written (design review N7). It needs a one-line amendment to match the
implemented freeze-bias control and, after S1, the path-derivative control.

## Effect of each fix on the declared run at `820bdc39`

| finding | files | changes study results? |
| --- | --- | --- |
| S1 | `tests/unit/test_continuous_survival_causes.py`, plan 4.2 | no (the fast-tier exact law only) |
| S2 | `tests/unit/test_continuous_survival_causes.py` | no |
| S3 | `src/cleverly/survival/result.py` texts, its unit test | no (label text; the study records no support field; declare it result-neutral in `tests/canonical/provenance-revisions.md` if the study's module list includes `result.py`) |
| docs notes, N1 to N5 | docs, `evalue.py` text, plan | no |
