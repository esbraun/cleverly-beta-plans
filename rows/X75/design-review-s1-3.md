# X75 S1 `mtp-tuning-extensions`: design review 3 (fixes in 523d210)

I reviewed `git diff d21baa0 523d210` on branch `claude/project-thread-x4yn9u` without editing
anything. The recomputation is `/tmp/claude-0/s1/review2/ext_check.py`, which uses the
repository's `mtp_study_tools`. I ran no study phase.

## Verdict: queue as is

SF1 to SF3 and the three nits from review 2 are all fixed. The fixes leave no blocker or
should-fix. I found four new nits. None of them moves R, a gate or a band, and the declaration
commit can take them or leave them.

## The fixes

| review-2 item | fix | finding |
| --- | --- | --- |
| SF1: the extension's size and confirmation test were undeclared | `EXTENDED_DRAWS = 2000`, the R1 precedent of 1,200 more draws. `departure()` confirms a departure when ratio ± 2.576 σ_P excludes 1, the X81 precedent. The docstring and the evidence page both say R stays at 3,600. | No finding. The half-width at 2,000 draws is 2.576 × 1.0692 / √4000 = 0.04355. The test checks 0.0436 and confirms at 1.05 and 0.95 but not at 1.04, which is correct. |
| SF2: the tooling could not record an extension | `sizing()` now always reads at `PILOT_DRAWS`. The full pilot gets sizing only when every arm has 800 draws. Any other calibration run writes `calibration-pilot-smoke.json`. `extension_pilot()` reuses the `pilot__<arm>` parts for draws 0 to 799 (same keys, so the same files). It fits draws 800 to 1,999 under `pilot_extension__<arm>` with new seeds on the diagnostic stream, and writes `calibration-pilot-extension.json`. | No finding. `requested` is only recorded on each row. It does not change a fit, so the reused parts are identical. `departure` uses the arm's actual draw count, so a refused fit narrows nothing. |
| SF3: P3's expected drift could not end as a finite-sample red | Both texts now say that at R = 3,600 the interval cannot contain 1. They declare one exception for P3: its diagnosis is the mean atom term, and the mean SE × √n against sd(D_Ψ), each compared with the probe. Their figures (3.7% and 4.4%, 0.4963 against 0.4898 ± 0.6%, 0.974, 0.957, 0.980) match the review-1 probes and my recomputation. | No finding on accuracy. See N-3 and N-4 for wording. |
| N-a: P6's 0.09 SE needed qualifying, and the fast tier was not linked | The text now says "in three probe fits" and links `test_mtp_tuned_caps.py` and `_tuned_sweep_kinds.py`. | No finding. |
| N-b: line 45 was 108 characters | Rewrapped. | No finding. Every line of the module docstring is now within 100 characters. |
| N-c: the `PROVISIONAL_REPLICATES` comment | Now says this is the count the 800-draw pilot declares. | No finding. |

**How the extension behaves.** I simulated it with 400,000 draws per true ratio ρ. The 2,000-draw
interval includes the 800 draws that selected the arm, which the table accounts for.

| true ρ | P(listed at 800 draws) | P(confirmed, given listed) | P(confirmed) |
| --- | --- | --- | --- |
| 1.000 | 0.424 | 0.021 | 0.009 |
| 1.013 (P3's drift) | 0.475 | 0.067 | 0.032 |
| 1.020 | 0.539 | 0.138 | 0.074 |
| 1.030 | 0.653 | 0.299 | 0.195 |

A perfect arm is rarely sent to diagnosis, and P3's known drift seldom triggers one. The step has
little power against the departures that matter. An arm at ρ = 1.03 passes at R = 3,600 with
probability 0.725 and is confirmed with probability 0.19. This costs no gate, because R does not
move and the run's own reading catches it. It is a known property of the precedent rule, so it is
not a finding.

## New nits

- **N-1.** If a smoke run uses a draw count below 800 that is not a multiple of 50 and shares
  `--parts` with the full pilot, the full pilot silently loses draws. Smoke runs write to the same
  `pilot__<arm>` part files. `run_in_parts` reuses any part file that exists, and parts hold 50
  draws each. So a 30-draw smoke run leaves a 30-row `part-00000`, and the full pilot reads 780
  draws. Its `arms[...]["draws"]` would show this, but nothing refuses it.
  - Fix: put smoke runs under their own run label, or refuse a part whose row count is not the
    chunk size.
- **N-2.** Two cases are not settled before the pilot:
  - `extension_pilot` accepts any arms, not only those in the committed sizing's `extend` list.
    Reading the list from `calibration-pilot.json` would remove that choice.
  - Nothing says what follows a confirmed departure whose diagnosis finds no defect. The P3
    pattern would fit: record the expected reading in the red-cell reading, with R unchanged. A
    defect means fixing the code and repeating that arm's pilot.
  - The chance of either case arising is about 6% for seven perfect arms.
- **N-3.** The P3 exception says the drift and the probe must "match the probe within their
  Monte Carlo error" but gives no threshold. A threshold such as 2.576 combined SEs would make it
  mechanical. Recording a red as an owner row by this exception also departs from the letter of
  the guide's "Red cells" rule, which only counts a red as finite-sample when the interval
  contains 1. The row owner should note that waiver in the plan or brief.
- **N-4.** The module docstring calls P3's drift an "O(1/n) kernel drift". Review 1 attributed it
  to the curvature of the atom term in the fitted boundary (the Jensen term in E[1/β₁ₙ]), not to
  the kernel. "O(1/n) drift" would be accurate. The evidence-page sentence "An arm whose plug-in
  pass probability at 3,600 falls below 0.90, a" is also left unwrapped. That is cosmetic only.

## Checks run

- `ruff check` on the three Python files passes, and `ruff format --check` reports the tree
  formatted.
- `pytest tests/unit/test_mtp_tuning_extensions_design.py`: 48 passed.
- `python -m tests.prose`: exit 0. Its one finding on the page, a 51-word sentence at line 85, is the long-sentence finding that review 2 saw at line 81; that text moved and was not changed.
