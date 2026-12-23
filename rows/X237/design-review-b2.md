# X237 Part B design review 2: `in-sample-design-width-longitudinal`

Reviewed at cleverly-tmle `97c5cf905`, 2026-12-23, before the run. Scope: the changes since `edfb4590`. No repo file was edited.

**Verdict: queue as is.** 0 blockers, 0 should-fix, 6 nits. No nit changes the declared design. N1 is worth taking before the commit is pinned, because
a hash cannot be added to a manifest after the run.

## 1. The fix of B1 holds

I ran the real chain (`stamp`, `reconcile`, `summarize_properties`, `property_accounting`, `correct_properties`) on synthetic rows at the declared 8,000.
The bootstrap was cut to 200 replicates, which no label clause reads.

| case, `names_width/hazard_held_quarter` unless named | result |
| --- | --- |
| no lost fit | green, no accounting row |
| 20 lost there, 4 `uneven_wide`, 6 `rare_hazard_wide`, 3 `early_horizon_4k` | all green; floor slack .0057 at 20 lost |
| 57 lost | green, floor slack .00008 |
| 58 lost | red, "worst case fails", on the floor leg only |
| 81 lost | red, "bound exceeded", and `narrow_past_limit` of the design too |
| one completed fit without the label, none lost | red in the summary |
| the same with 20 lost | red, "complete case fails", on the leg "every completed fit" only |
| `early_horizon`: one miss and 2 lost | the same |

- **A completed fit without the label cannot pass.** The share of 0/1 values is exactly 1.0 only when all are 1. The summary (`in_sample_design_width_longitudinal_properties.py:265-269`)
  and the rule (`:381-383`) test the same equality.
- **Summary and rule agree.** `property_failures.differential` found 0 disagreements in each of the eight cases, and in all 61 perturbations of
  `property_differential.py` on the label and control families. With no loss, all 76 candidates equal the complete case.
- **The joint verdict follows.** A red cell turns `property_passed` red over its family and leaves the other cells' `passed` alone.
- **Lost fits barely move the other gate of the same design.** In the pilot rows of the two widened controls the largest SE is 1.11 to 1.14 times the mean, so a few lost fits move the worst-case ratio by about 1e-4.
- **"Every completed fit" is safe to demand.** Every control is far past its limit. `early_horizon_4k` reads 20 columns on about 1,900 rows at visit 1 (limit 38) and on 620 to 700 rows at the last visit
  (limit 14). All 7,997 completed pilot fits of the two widened controls, and my 2,797 fresh fits of three controls, name the width.

## 2. Pass probability: .925 by the declared rule

| reading | probability |
| --- | --- |
| the design test's rule (calibration pooled), sum of misses, primary included | **.925** |
| each cell's own predictive, product, committed pilot only | .896 |
| the same, with my fresh draws of the two event controls pooled in | about .904 |

The target of .90 is met by the declared rule. My own reading is stricter: it borrows nothing between cells and counts `inside_limit` and `label_supported` of `hazard_each_4k` as independent, though they share their draws.
Cells below .998 in it: `uneven_wide` .935, `censored_4k` .983, `rare_hazard_wide` .990, `by_row_100` .997, `hazard_each_4k` .9975, `closing_240` .998.
`names_width/hazard_held_quarter` is .9997, against less than .001 before.

| control | committed pilot (4,000) | my fresh draws, other seeds | pooled | passes |
| --- | --- | --- | --- | --- |
| `uneven_wide` | .912, 1 lost | .921 (1,200), 0 lost | .914 | .935 |
| `rare_hazard_wide` | .902, 2 lost | .858 (400), 0 lost | .898 | .998 |
| `hazard_held_quarter` | .850, 10 lost | .868 (1,200), 3 lost | .854 | >.999 |

The raw pilot rows of the two widened controls reproduce the CSV, and two refits at the declared commit match them exactly. The bootstrap error of both ratios is within 4% of `ratio / sqrt(2R)`.

## 3. Wording

The red reading in `regenerate.py` and both module docstrings match the code: the two causes of a red `names_width` or `early_horizon` are separate legs of the accounting file. See N3 and N4.

## 4. Record

`_required_from` of `test_study_provenance.py` returns six test modules, and all are in `STUDY.modules`. A clean import of the runner and the properties module loads the same six outside `evidence/`, plus `tests/parallel.py`,
which that test treats as framework. All 21 listed paths exist and reach the manifest. See N1 for the library side.

## 5. Smoke of the launcher path

The launcher's own smoke skips the property phase, so I drove `tests.canonical.regenerate.main` with patched budgets and scratch paths: 12 primary and 8 (then 6) property replications a design.

- Every table was written: rows, summary, performance, properties and manifest. The manifest holds the bound of .01 and 21 module hashes.
- `properties.csv` holds exactly the 139 declared cells, and `tolerance_reading` returns 11 pairs from the CSV as read back.
- With five forced separation errors, the failure, accounting and witness files were written too. Each record names every cell of its fit, and the witness is "largest absolute standardized value" in each.
- The run ended with "gates failed", as it must at this budget, after the manifest was written.
- The declared guard, `run.log` and the copy into the repo were read, not run. The declared sizes sum to 1,408,000 fits, as the brief says.

The 113 design tests pass.

## Nits

- **N1. Two engine modules are not in the record.** `canonical_in_sample_design_width_longitudinal.py:111-121`. `SequentialGComputation` and the working-model coefficient use `src/cleverly/longitudinal/baselines.py` and `msm.py`.
  No test asks for them. *Fix:* add both lines before the run. *Changes the record only.*
- **N2. `uneven_wide` is close to its ceiling.** At .912 to .914 it has a 6 to 7% chance to be red, just above the .91 at which the first review advised widening. The study reaches its target without a change, so I would leave it.
  A wider one needs another 4,000 draws, and may lose more fits to separation. *Only widening would change the declaration.*
- **N3. A red `inside_limit` is called a defect of the width reader without exception** (`regenerate.py:36-38`). It can also be red under its lost fits, or because more draws cross the limit than the pilot showed. Both are unlikely.
  *Fix:* extend the sentence on lost fits to it. *Changes the text only.*
- **N4.** The runner's docstring says "every fit" for `early_horizon` (`canonical_in_sample_design_width_longitudinal.py:24`). It should say "every completed fit". *No change.*
- **N5. For registration, not the run:** `tests/unit/test_method_evidence.py:1514` reads `declared.EVERY_DRAW` for `names_width`, which this module no longer has, so it will raise `AttributeError`.
  It must read `SHARE_FLOOR` and a share of one here, and `early_horizon` is not among its families. *No change.*
- **N6. For registration:** no perturbation makes "coverage floor" decide `names_width` or `early_horizon`, because a completed miss fails the stricter clause too. Add two rows
  `implied by: every completed fit` to `clause-binding-reasons.csv`. I found no refutation in the 61 kinds. *No change.*

## Remediation (2026-12-23, row thread)

| finding | fix |
| --- | --- |
| N1 | `baselines.py` and `msm.py` are in the record. |
| N2 | The two controls of events run 20,000 replications, not 8,000. The design is the one that was piloted. `uneven_wide` then passes with probability .991, and the misses of all gated cells sum to .015, not .072. |
| N3, N4 | Text corrected. |
| N5 | `test_method_evidence.py` reads the rule of either study. |
| N6 | At registration. |
