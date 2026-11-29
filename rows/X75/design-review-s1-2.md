# X75 S1 `mtp-tuning-extensions`: design review 2 (repeat)

Reviewed `git diff d6c5650 d21baa0` on branch `claude/project-thread-x4yn9u`, read only. My
recomputation is in `/tmp/claude-0/s1/review2/sizing_check.py`. It uses the repository's own
`mtp_study_tools`, and the first review's probes in `/tmp/claude-0/s1/review` supply the numbers.
No study phase was run.

## Verdict: queue after fixes

The B1 fix holds. The code implements the guide's at-target branch correctly, and R = 3,600 is the
right count. The fix still leaves the extension step undeclared, and at 800 draws that step is
almost certain to run, so the declaration needs it before the pilot. I count no blocker, three
should-fix items (SF1 to SF3) and three nits. The first review's N1 (CPU) and N2 were not changed.
That is expected, and N1 stays with the row owner. Fixing the extension step adds pilot CPU.

## Fix B1: the at-target sizing

**Code against the guide (`guide/studies.md` "Sizing"): no finding.**

- Target and floor. `at_target_count` requires `cell >= CELL_TARGET (0.90)` and
  `cell**7 >= FAMILY_TARGET (0.95)`, using `cell_pass` at rho = 1 and `C_FIT = 1.0692`. That is the
  guide's "pass probability at SE ratio 1 and nominal coverage, family product at least 0.95". The
  coverage half is about 1 at this R, which the first review accepted.
- Smallest R. The family product is 0.8671 at R = 2,800, 0.9468 at R = 3,200 and 0.9800 at
  R = 3,600, where each cell passes with 0.99711. So 3,600 is the smallest multiple of 400, and it
  equals `PROVISIONAL_REPLICATES`.
- Extension list. `extend` lists each arm whose `cell_pass(pilot ratio, 3600)` is below 0.90. That
  is the guide's plug-in rule. The threshold is |rho - 1| >= 0.0214, which the evidence page
  rounds to "about 0.02". That rounding is acceptable. The first review's 0.019 was approximate.
- Branch order. In 200 simulated pilots of seven perfectly calibrated arms at 800 draws,
  `sizing` took the at-target branch every time. The arm-pooled branch cannot fire at the
  declared pilot size, so no rule is picked after the pilot.
- The design test `test_the_pilot_sizing_falls_back_to_the_at_target_count` checks the count,
  the branch, an empty extend list at rho = 1, and one listed arm at 1.04. That is adequate. The
  1.04 arm is the nonzero witness for the extension list.

**What the pilot output gives the declaration commit.** For the 800-draw pass it gives `R`, `rule`,
`plug_in` per arm, `extend`, `arm_pooled` (screen, pooled mean, suspect flag) and each arm's
`noise_sd`. That is enough to set `DECLARED_REPLICATES`. It is not enough for the step that
follows (SF1, SF2).

### SF1 (should-fix, changes the declaration, not R): the extension step has no declared size or confirmation criterion, and it will almost surely run

At 800 draws the pilot SD of one arm's ratio is 0.0267. A perfectly calibrated arm falls outside
±0.0214 with probability **0.42**, so at least one of the seven is listed with probability
**0.98**, and about three are listed on average. P3, at its expected 1.013, is listed with
probability 0.48. Nothing declares how far a listed arm's pilot is extended. Nothing declares
what counts as a "confirmed departure" that must be diagnosed. Reapplying the plug-in rule does not
settle the question. At 1,600 draws a perfect arm is still listed with probability 0.26, and at
2,400 draws with 0.17. Left open, the declaration commit chooses the extension size and the
confirmation test after it has seen the pilot. That is the same shape as B1, but here it only
decides which arms get a diagnosis, not R.

Earlier rows have declared both:

- R1 plan line 907: extend by 1,200 draws.
- X81 plan 5.1 (adopted in `rows/X81/plan-review-4.md`): a confirmed departure is a pilot whose
  99% interval z_j ± 2.576 σ_P excludes 1.

Smallest fix, before the pilot: declare the extension size, for example to 2,000 draws per listed
arm. Declare the confirmation criterion, for example a 99% interval at the extended size that
excludes 1. State that R stays at 3,600 whatever the extension shows. Do this in the module
docstring, on the evidence page and in the `sizing` docstring. Add the extension CPU to the brief's
budget (N1): about three arms × 1,200 draws × 2 to 5 s.

### SF2 (should-fix, tooling, no change to R): the pilot tooling cannot record an extension

- A listed arm is extended with `--labels <arm> --draws N`. The 800-draw parts are reused, and the
  seeds depend only on the replicate, so the first 800 fits are the same draws. Because the label
  set is partial, `calibration_pilot` computes no `sizing`.
- `main` then writes `calibration-pilot.json` again, and the new file holds only the extended arms.
  The committed 800-draw sizing record is lost.
- The only way to get one complete file is to rerun every arm at the larger `--draws`. That reruns
  `tools.replicates_from_pilot` at the new size. At 1,600 draws with every ratio 1, `sizing`
  switches to the arm-pooled branch and returns R = 11,200 (computed). So the obvious path silently
  changes the rule and R.

Fix:

- Keep the 800-draw sizing fixed: make `sizing` always use `PILOT_DRAWS`, or refuse other sizes.
- Write an extension to its own file, for example `calibration-pilot-extension.json`. Give it the
  extended ratio, its 99% interval and the SF1 verdict per arm.

### SF3 (should-fix on the S1 fix, changes the red-cell reading text): P3's declared drift cannot end as a finite-sample red at R = 3,600

The P3 statement is accurate against the first review's probes:

- Atom term +3.7% and +4.4% over 240 fits at n = 2,000.
- Reported SE × √n 0.4963 against sd(D_Ψ) 0.4898, which is +1.3% ± 0.6%.
- Pass probability 0.974, which I recompute.

It still leaves the expected case unclassified. At R = 3,600 the SE-ratio interval's half-width is
2.576 × 1.069 / √7200 = 0.0325, less than half the band (0.035). For the interval to leave
[0.93, 1.07] above, the point estimate must exceed 1.0375, and then the lower end is at least
1.005. So no SE-ratio red at this R can have an interval that contains 1. Under the declared rule
(guide "Red cells"), every SE-ratio red is a defect suspect. That includes the 2.6% chance that P3
goes red at its known drift. The new text calls such a reading "expected". It does not say how a
diagnosis classifies it, or whether it reopens the declaration. A P3 red at the drift would then
take the "fix in code under a fresh declaration" path, which is a repeat run.

Smallest fix: declare in the red-cell reading what P3's diagnosis reads. For example, take the
atom-term bias and the SE mean against sd(D_Ψ) on the committed replicates, and compare them with
the 240-fit probe. Declare that a red explained by that O(1/n) drift, with nominal coverage, is
recorded for the owner without a code change. That is the guide's "diagnosis finds no defect"
outcome. The text must also say that the 99% interval cannot contain 1 at this R. Also state the
family pass probability with the drift, 0.9971^6 × 0.974 = **0.957**, next to the 0.980 at
SE ratio 1.

## Fix S2: P6 as a no-harm check

The page and the module docstring now call P6 a no-harm check and say the cell cannot tell an
applied rule from a skipped one. That is accurate. No finding on the substance.

- **N-a (nit).** "Moves the estimate by at most 0.09 SE" comes from three probe fits (0.015,
  0.087, -0.025 SE). Write "by at most 0.09 SE in three probe fits". The fix also dropped half of
  the first review's suggestion: it does not name where the rule's correctness is carried. The
  fast tier's per-fold threshold test in `tests/unit/test_mtp_tuned_caps.py` (around line 386) and
  the `ltmle_fold_average_stopping` sweep kind in `tests/unit/_tuned_sweep_kinds.py` carry it, and
  the evidence page should link them.

## Other new text

- **N-b (nit).** Line 45 of `tests/studies/canonical_mtp_tuning_extensions.py` is 108 characters,
  over the 100 limit. Ruff does not flag it in a docstring, but the paragraph should be re-wrapped.
- **N-c (nit).** The comment on `PROVISIONAL_REPLICATES` says the pilot "replaces it through the
  arm-pooled rule if that rule can size the family". At the declared 800 draws it never can. Say
  so, or drop the clause, so that nobody reads it as an option to enlarge the pilot (see SF2).
- The evidence page's red-cell paragraph correctly drops P6 from the defect list. Its
  "Two cells carry a known expectation" paragraph is accurate apart from SF3 and N-a.

## Checks run

- `ruff check` and `ruff format --check` on the three Python files: clean.
- `pytest tests/unit/test_mtp_tuning_extensions_design.py`: 47 passed.
- `python -m tests.prose` (read only): exit 0; its one finding on the page (a 51-word sentence at line 81) is in text the fix did not touch.
