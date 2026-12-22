**Verdict: amend then implement.** The design stands. The amendments are text only, so no code in the plan needs to change.

# X229 plan review

Plan Rev 1, read at plans commit `1c3c1947` (plan added in `83891b7e`). Code read at cleverly-tmle `4b1b2f40`.

Counts: blocker 0, major 0, minor 4, nit 2.

Method: a scratch export of `4b1b2f40`, run with the library's venv. "Fixed" means the same export with the draft's `multiplier.py` (`d2a659fc`), used only as an instance of the plan's section 3. Scripts are in `/tmp/x229-plan-review/scripts`; each ran as `PYTHONPATH=<export>/src:<export> .venv/bin/python <script>`.

## Verified claims

| claim | result |
| --- | --- |
| `multiplier.py` :206, :451-453, :1208, :1220, :1715, :1725 | correct |
| `_support.py:4915-5019`, `estimator.py:10986-11021`, `structural.py:2708-2749`, `tmle.py:5198-5225`, `study.py:4408-4432`, `band_rerun.py:381`, `inference.md` about :1468 and :1526 | all point at the named code or text. The `band_support` claim is partly wrong (finding 2) |
| the defect exists under both references | `probe.py`, base: five members, all `('G44.law_d.tmle', 'supported')`. Helper reads `supported` under `t` and `normal`. The fit reads `experimental` under `t` and `supported` under `normal` |
| no number moves | `probe.py`, base: for both references, the rebuilt band equals the fit's band in every field except `support` (`True`, `True`) |
| other settings also read `supported` from the helper | `probe.py`, base: Rademacher, normal multiplier, identity scale, 50 draws, `alpha=0.2` and a two-member subset all print `supported` |
| callers of `median_bands` in `src/` | four: `tmle.py:5199`, `estimator.py:10987`, `structural.py:2725`, `study.py:4408`. Each applies `replace(..., support=...)` before it returns. `_t_bands` has two callers (:975, :1705), and only :1705 passes `support` |
| no fit's label changes | `engines.py`, base against fixed: identical md5 of `(bands, support)` for a repeated projection `2a622eb578`, repeated structural fit `9f60654c29`, narrowed study `7a1142f93b`, LTMLE normal `546bc41169`, LTMLE t `4b049842ab` |
| readers of `SimultaneousBands.support` | summaries, plots, `survival/result.py:2251` and `study.py:4432`. In `src/`, all receive the fit's label. Only `bands_summary` and `bands_repr` also serve a direct call (finding 1) |
| the test can fail | `pytest tests/unit/test_longitudinal_repeats.py -k direct_median_band`: base fails for both references, fixed `2 passed`, and a t-only exclusion gives `1 failed, 1 passed` (the `normal` case) |
| existing band tests | fixed: `test_projection_band_support`, `test_repeated_band_support`, `test_structural_support`, `test_band_reference`: `122 passed` |
| no study reads the label of a direct call | `git grep -rl median_bands -- tests/studies tests/canonical` returns only `band_rerun.py`. The `.support.label` reads in `tests/studies` are on estimates (`_learned_rule_ovb_limits_law.py`) |
| no overlap with X151 | X151's change to `multiplier.py` is one hunk at :1690. `git merge-tree d2a659fc origin/claude/x151-f18-pr` auto-merges `multiplier.py` and `inference.md`. Its conflicts are in files X229 does not touch |

## Check results

- **Reasoning.** `UNCLASSIFIED` is the right answer. A guard on the reference alone leaves the six cases above. Passing in a classification repeats what each engine does. There is also a stronger case than the plan gives: on a repeated point fit (`T05.binary`, three repeats) `TMLE` publishes no band (`simultaneous` is `None`), yet the base helper returns a band reading `supported` on `T05.binary` (`point.py`).
- **Acceptance criteria.** Both are met. The first allows a weaker label when context is incomplete. The second is covered by the paired t and normal test on one family, with equality of all other fields.
- **Rerun classification.** The conclusion is right: no run, no `recorded-before.md` row. The list of studies is incomplete (finding 4).
- **Blocker or major findings.** No finding.

## Findings

### 1. Minor: the change drops the outcome-assumption note from a direct band, and the plan does not say so

`combine_support` also carried the outcome conditions of the members. `bands_summary` prints them (`_summaries.py:656`). `point.py`, a direct `median_bands` on a repeated point fit with a binary outcome, and again with a continuous outcome and `q_bounds`:

| code | label | `summary().note_codes` |
| --- | --- | --- |
| base | `supported` | `('simultaneous_bands', 'outcome_assumption')` |
| fixed | `experimental` | `('simultaneous_bands',)` |

The lost text says when not to rely on the interval ("If other values are possible, do not rely on this interval"). A member's own experimental reason and limits go the same way. This is not a wrong label: every estimate keeps its record, and `simultaneous_bands` already prints no such note.

**Remediation.** State the loss and why it is accepted in section 2 and in the pull request: parity with `simultaneous_bands`, and the note stays on each estimate. No code change is needed. If the note should survive, `combine_support([UNCLASSIFIED, *supports])` keeps it: it reads `experimental`, with no evidence and no row. Apply that to both helpers in a separate change.

### 2. Minor: section 2 credits `band_support` with checks it does not make

The plan lists what a supported label needs, then says `band_support` "checks all of them", and it gives another `alpha` as a defect.

- `band_support` has no `alpha` argument. `probe.py`: the fit itself reads `supported` on `G44.law_d.tmle` with `alpha_sig=0.2`. So the `alpha` case does not separate the helper from the fit.
- `shape` is read only for a t band (`_support.py`, docstring and the `options[2] == "t"` test).
- A member subset is not checked there either. `CausalStudy._narrow_bands` adds that reason itself.

The other examples hold: the fit reads `experimental` for Rademacher, the identity scale and 50 draws.

**Remediation.** Drop `alpha` from the examples. Say that `band_support` checks the row, band kind, option triple and draws, and the shape for a t band, and that narrowing is labelled in `study.py`. Do not repeat "checks all of them" in a docstring or in the docs. Whether a fit's label should depend on `alpha` is a separate question for the fitted path.

### 3. Minor: one more docs sentence is false for a direct call

`docs/technical-reference/inference.md:666-668` says of any simultaneous band: "The band carries `support`, which combines the estimates' support with the `band` kind of the matching row." That is true only of a fit's band. It is the sentence that describes the removed behaviour, and section 7 does not list it. The other hits for `median_bands` in `docs/` are about construction, scale or refusals and stay true. `docs/user-guide/inference.md:298` speaks of `result.simultaneous`, so it also stays true. `tests.docs_impact` passes on the draft, but it checks that the page changed, not this sentence.

**Remediation.** Change it to "The band of a fit carries `support`, ...", and add that a direct call carries none, or link to the new paragraph at about :1468.

### 4. Minor: the rerun classification leaves studies unnamed

The rule asks the pull request to classify each registered study on the changed path. Section 5 names `longitudinal_repeated_crossfit` and "any that fits a repeated projection". It omits the repeated structural fit, which reaches `median_bands` through `structural.py:2725` and has the registered study `structural-nested-mean-repeated` (row `G42.repeated`). It leaves the projection studies unnamed.

**Remediation.** Name `projection_evidence`, `projection_compositions` and `structural_nested_mean_repeated` as unaffected, with one reason for all: numbers are unchanged, and the fit's label is identical before and after.

### 5. Nit: `median_bands` has three returns, not two

The replicate-weight path returns through `_replicate_bands` with no `support`, so it is already unclassified. Section 3 says "both returns".

**Remediation.** Say the third path already conforms. One assertion of `support == UNCLASSIFIED` in `test_t17_median_bands_draw_each_split_from_its_replicate_covariance` would hold all three.

### 6. Nit: the fixture's defaults are not the library's

Test 3 asks for "a default-option fit". The helper `support.ltmle` in `_longitudinal_repeats_support.py` defaults to Rademacher, identity and 2,000 draws, which reads `experimental`.

**Remediation.** Say in section 4 that the test passes `multiplier_kind="mammen"`, `band_scale="logit"`, `band_reference="normal"` and `n_multiplier=10_000` explicitly.

## Remediation, 2026-12-22 (plan rev 2)

| finding | answer | changed |
| --- | --- | --- |
| 1 | adopted | section 2, PR body |
| 2 | adopted | section 2, `support` docstring, docs paragraph |
| 3 | adopted | section 7, `inference.md` |
| 4 | adopted | section 5, PR body |
| 5 | adopted | sections 3 and 4, assertion in the replicate-weight test |
| 6 | adopted | section 4 |
