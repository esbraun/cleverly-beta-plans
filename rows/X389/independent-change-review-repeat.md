# X389 and X390 second reading of the change

Scripts and outputs: [evidence-review/repeat](evidence-review/repeat/). The report calls that folder `scratch`.

**Request changes · `5efe218dd60e79f9d239b0fd5249ca5e565eb52a` · 0 blockers, 2 major, 1 minor**

All seven in-scope findings closed. The remaining issues concern test coverage.

## First review

| Finding | Status | Original script on 5efe218d | Variation |
|---|---|---|---|
| Hidden sparse support | Closed | `loss.py` matched at 48 and 140 rows. Both copies kept F44 and ψ of 0.27936 and 0.19933 respectively. | `variants.py` got the same after save/load with the second floor raised to 58. |
| Discarded replay keys | Closed | `dangling.py` found zero dangling keys. Both curves ran. | Two repeats, floor 58 and save/load gave zero and two successful curves. |
| Incomplete declarations | Closed | `missing.py` hid g-formula for 44 missing units. Preview and fit refused. | Same for 77 missing and a 0.7 tilt. |
| Three-arm tilt | Closed | `vector.py` hid g-formula with and without declarations. Both calls refused. | Same with one cause and a 0.7 tilt on arm 1. |
| Report and hidden-row test | Closed | `mutation.py` passed both controls and stopped at the one-repeat rows mutant with `KeyError('G12')`. | `mutants.py` caught omitted rows, missing report components and wrong lookup at one repeat. Two repeats passed. The median has no components and the isolated row check runs only for one repeat. |
| Later held decision | Closed | `held.py` stopped at identification with the two-node capability error. | One cause with and without declarations gave `different_estimand`. |
| IPSI advice | Closed | `docs.py` got `api_redirection`. Time 2 alone failed, omitted horizons gave 1.802238. | After save/load, both (1,) and (1, 2) gave 1.802238. |

X394 excluded.

## Findings

**Major · New in the repairs · The mixed-visit refusal escapes the new tests.** Removing only the mixed-node branch at `src/cleverly/study.py:8076–8077` makes the listing offer an impossible fit. Both the new g-formula test and the updated level-reader audit still pass. The shipped guard works. Add a flag-and-dose visit with a joint policy to `tests/unit/test_causal_study.py` and assert the g-formula row is unavailable with the mixed-node refusal.

On the exported head, `guards.py` uses a joint dose policy and disables only the mixed-node guard. Condensed output follows.

```text
python -u scratch/guards.py
control   offer test pass   sites pass   offered False   preview CapabilityError   fit CapabilityError
mixed     offer test pass   sites pass   offered True    preview CapabilityError   fit CapabilityError
```

**Major · New in the repairs · The replay test misses name-only and label-only errors.** At `tests/unit/test_longitudinal_truncation_refit.py:766–777` the stale pair takes support from another bound. Names stay fixed and the evidence changes. Removing either the name or label comparison at `src/cleverly/longitudinal/estimator.py:16138` independently leaves all four cases green. Each mutant accepts a corrupted copy that the shipped comparator rejects. Add two negative assertions starting from an equal replay. Change just one component name, then just its label, preserving evidence.

`isolated.py` and `copies.py` gave these results for the contrast test and a separate corruption of an equal replay.

```text
python -u scratch/isolated.py
python -u scratch/copies.py
comparison omitted   test       original accepts   mutant accepts
name                 pass       False              True
label                pass       False              True
evidence             fail L777
```

**Minor · IPSI advice coverage predates the repairs.** At `tests/unit/test_causal_study.py:2717–2720` the expected alternative comes from the same constant as the actual message. `guards.py` restored the old advice and printed `adviceFalse pass` and `adviceTrue pass`. Assert the instruction to omit both horizon arguments independently.

## Sound checks

- **Ordinary fits and equal replays — no finding.** Compared every serialized result field and warning category, text and order against `3e2fe8ff` for 21 fits. For both survival and competing risks, I ran TMLE means and contrasts with one and two repeats, full and narrowed horizons across those cases, plus SDR, IPSI, IPW and g-computation. Five held fits covered repeated static arms, declared and estimated mechanisms, one and two causes, and parametric g-formula with a tilt or a static arm. No valid fit was lost. Reported estimates, intervals, curves, labels and warnings agreed. Differences traced to creation time, unordered set serialization, draw serialization or removal of unused draw records. Every retained draw of the 16 panel fits matched its fitted-bound replay before and after save/load.
- **Other mutations — no finding.** Removing hidden levels, fitted support lookup, the entire component comparison, either key filter, held-plan validation, the g-formula listing or fit check, missing-declaration handling or the categorical guard broke the relevant test. The one-repeat test caught copy and restoration removal. Both controls passed at floor 58. The mediation, restricted IPSI and known baseline tests caught their respective reversions. Either Markov check suffices. Removing both failed the listing assertion at line 2740.
- **Documentation — no finding.** The IPSI horizon condition in `docs/technical-reference/scope-and-refusals.md:942` agrees with the observed RMST sums. The cited test files cover the refusal rows. The continuous mediation addition at `docs/user-guide/settings.md:104` held for interventional, natural and incremental mediation. Preview and fit required bounds with either split setting and ran with bounds. Binary controls ran without bounds.

## Limits

I ran individual tests and small synthetic fits only. I did not run a suite or study, check absent study data, or independently establish inference coverage.

## Commands

- PowerShell used `Get-Content`, `Get-ChildItem`, `Select-Object`, `Select-String`, `Get-Date`, `Get-Process`, `New-Item`, .NET file I/O and `rg`.
- `git -C tmle rev-parse HEAD`, `git -C tmle log --oneline df3c1b3d..HEAD -8`, `git -C tmle diff df3c1b3d...5efe218d`, `git -C tmle diff 3e2fe8ff...HEAD -- docs`, `git -C <tree> --no-optional-locks status --short`.
- `git -C tmle archive -o <archive> <revision> src tests/unit`, then `tar -xf <archive> -C <copy>` for base and head. Also archived the head Python helpers from `tests`, `tests/studies` and `tests/studies/evidence` for imports.
- Python 3.13 ran serially with bytecode disabled, one BLAS/OpenMP thread and the selected tree’s absolute `src` and root first on `PYTHONPATH`. Scripts checked the import location. Original scripts are in `plans/rows/X389/evidence-review/change`. New scripts are in `scratch`.
- `python -u rerun.py tmle loss dangling missing vector docs held`, `python -u mutation.py head`, `python -u variants.py tmle`, `python -u medfast.py tmle`.
- `python -u whole.py <tree>` and `python -u heldfits.py <tree>` for `base` then `tmle`, with `PYTHONHASHSEED=1` for held fits. `python -u details.py tmle`.
- `python -u <script>.py` for `mutants`, `guards`, `isolated`, `copies`, `extra` and `markov` on the exported head. Each mutation used a fresh monkeypatch context.

## Answers, 2026-12-30

All three are adopted at `bd66c1b0`, which changes tests only. Each assertion was run with its check taken out of the library code.

| finding | test | taken out | result |
| --- | --- | --- | --- |
| major, mixed visit | `test_the_gformula_is_not_offered_for_a_visit_with_a_flag_and_a_dose` | the mixed-visit branch of `_design_methods` | fails |
| major, compared fields of a copy | `test_a_replay_labels_the_levels_that_the_study_report_drops`, three altered copies | the name, the label, the evidence, one at a time | fails each time |
| minor, the IPSI advice | `test_restricted_means_leave_ipsi_out` leaves out the settings that the advice names, fits and calls `rmst()` | `horizons=` in the advice | fails |

With the library code intact, all pass.
