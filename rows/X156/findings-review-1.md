# X156 findings review 1

Fresh Opus (medium) reviewer, 2026-12-07. Library `4e57880a`, plans `663e5e84`. Disposition of each
item is in the last section.

## Verdicts

- X156-F1: confirmed, major. Not a duplicate (X180-F1 is the plot symptom only). Fix touches
  `study.py` (X147's hot file; X147 confirmed no overlap).
- X156-F2: confirmed, minor. `discrete_assignments` at `policy.py:3434`. `tmle.py` is X150's file.
- X156-F3: confirmed, minor (`policy.py:4556-4557`).
- X156-F4: confirmed, minor; shares F1's fix.
- X156-F5: confirmed, nit; add `interventions/policy.py:2707` (`check_continuous_policy`).
- X156-F6: confirmed; raise to major, class correctness, owner X146 (`learners/_fitting.py`). With a
  dead ratio (`DummyClassifier(strategy="prior")`, n = 4000, seeds 1-3) the classifier outcome
  learner gives 0.0324, 0.0318, 0.0325 (SE 0.0017) against truth 0.0167: about 9 SE off, labelled
  experimental. Siblings X172-F1, X163-F7.

## New finding

`max_memory_bytes=` is refused on a point fit with "A point-treatment fit runs no memory guard"
(`methods.py:1428-1449`, SR line 812), but the point density route runs one
(`learners/density.py:214-273`, `_refuse_unaffordable`), which refused X156's R0-den and R0-den40.
The text is false and the user cannot set that guard's budget.

## Coverage gaps

1. C5: no supported path checked. T-point-shift-learned-density (Gaussian Y, density, 40 bins,
   cross-fitted, `q_bounds`) reads supported, and so does `Scale(1.2)`, which the row's evidence
   (shifts only, `_support_rows.py:623-635`) never exercises.
2. C2: no smoke on a continuous outcome.
3. C2: the float32 case casts back to float64.
4. C2: no cross-fitted invariance with keyed folds.
5. T4: `check_policy_support` never compared with `diagnostics.support()`; policy maps not checked
   exactly at the cap and piece edges.
6. T4: the density-route tail ratio claim gives no true maximum.
7. C3 omissions (categorical, object, nullable, Arrow-backed covariates; held-out category; 1,000
   levels; non-string names; collinear; p > n; extreme weights; near-positivity violation).
8. C6: guard prediction vs measured peak at 17 bins.
9. C7: global state before and after a fit.

## Unsupported claims

p03 summary check prints False (probe used 3 dp); p05 truncated, so the 457 s observation has no
artifact; p07 prints no true maximum; tutorial runtimes have no log; the X142 profile split has no
committed output; p06 prints `to_frame type` before its case header; progress.md stale.

## Disposition

Required items 1-9 of the review are done in the follow-up commit (see progress.md log), except
where marked there. Optional items: see progress.md.
