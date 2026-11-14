Verdict: fix then run.

# X54 PR B, S-i `boundary-node-ltmle`: pre-run design review

Branch `claude/x54-part-b` at `cd24e619` (worktree `/home/user/x54-b`). Plan rev 3.1, sections
1.2, 2.5, 3.2, 4.2, 5.5, 5.8, 6, 9. Rules: `docs/development/method-benchmarking.md`, the plans
guide `guide/studies.md` ("Sizing", "Red cells", "Design rules"), template `guide/step-prompts.md`
section 7. Accepted already and not re-raised: the hazard path ships on law B without an
attributable control (rev 3.1); only statistics the supplement changes are gated; the failure
bound is 0.05, the harness maximum.

Severity counts: 2 blocker, 1 major, 3 minor, 1 nit.

Scratch scripts behind the numbers below (run from the worktree with `.venv/bin/python`):
`/tmp/claude-0/x54-review-b/g2.py`, `g2b.py` (G2 under the failure accounting), `fire.py` (firing
floors, zero cells, failure-bound trip), plus the inline commands quoted in each finding. All
read the committed pilot `tests/canonical/boundary_node_ltmle/pilot.csv.gz` (400 draws per cell).

## Gated cells

| gated rule | rows | pass probability (this review) | control power | smallest per-fit cell |
| --- | --- | --- | --- | --- |
| `bias` (G2) | 24 `supplemented` rows | complete case 1.00 every row; under the worst-case loss accounting: `interior_n200_crossfit` `always` 0.54 (predictive k), `contrast` 0.84, `interior_n100` `never` 0.95, every other row 1.00. Family about 0.4 to 0.5 | n/a | node 4 risk set about 6 rows at n = 100 (follow 0.0625) |
| `firing floor` | 19 rows | at least 0.999 every row, worst-case fills included; family about 1.00 | plug-in fails it at the control cell (0.824 firing coverage) | 958 expected firing draws (clustered) |
| `zero-cell coverage` | 2 rows | about 1.00 (pilot 1.000 and 0.9725 against a 0.92 lower end at R = 4,000) | n/a | 4,000 draws |
| `paired gain` (i) | control row | n/a | 1.00 | 205 pilot firing draws |
| `plug-in loses coverage` (ii) | control row | n/a | 0.9995 at pilot point rates; 0.86 predictive | 205 / 195 pilot draws |
| primary (harness G1, G2, SE ratio, `interior_n200`, R = 1,000) | 3 estimands | G1 `never` 0.65 (plug-in), 0.54 predictive; SE ratio `always` red by design (pilot 1.29) | n/a | as above |

## Findings

### B1 (blocker). G2 fails under the declared loss accounting with probability about one half

The failure accounting reads every lost key at the worst vertex: a bias leg is recomputed with the
lost errors at the survivors' minimum or maximum, margin held at 0.25 complete-case SD
(`tests/studies/evidence/property_failures.py:937-1028`, `failures.py:367-370`), and a leg that
fails its worst case makes the cell red (`property_failures.py:2459-2463`). The cross-fitted cell
loses keys at about 0.015 (pilot 6 of 400: 4 study-GLM IRLS failures, 2 "no unit followed regimen
'always' through time 4 in outer training fold"). Its `always` errors are right-skewed (pilot
range -0.128 to 0.618, SD 0.095, standardized bias 0.087), so 60 fills at the maximum move the
mean by about 0.1 SD.

Recomputed with the harness rule (99% Student interval inside ±0.25 SD at both vertices), 1,000
draws of R = 4,000 resampled from the pilot, k ~ Binomial(4,000, p) with p ~ Beta(7, 395) from
6/400 (`g2b.py`):

```text
interior_n200_crossfit always   pass 0.541   smallest failing k at the pilot values 69
interior_n200_crossfit never    pass 1.0     smallest failing k 207
interior_n200_crossfit contrast pass 0.838   smallest failing k 102
interior_n100 always            pass 0.996   smallest failing k 111
interior_n100 never             pass 0.95    smallest failing k 72
interior_n100 contrast          pass 0.999   smallest failing k 152
```

At the plug-in p = 0.015 the cross-fitted `always` row passes 0.76 (`g2.py`). Both figures are
optimistic, because resampling 394 pilot errors caps the survivors' maximum at the pilot's, and
4,000 draws will reach further into the right tail. The declaration reads a red `bias` row as a
defect suspect (`regenerate.py:74-75`), so about one run in two would stop the supplement for a
property of the loss accounting, not of the estimator. The design test computes no G2 pass
probability and no worst-case reading (`tests/unit/test_boundary_node_study_design.py` has
pass-probability tests for the firing and zero floors only, `:204-227`).

The IRLS failures are not a package defect: the study GLM fails on a node whose pseudo-outcome
holds values of 1e-289 to 1e-56 beside a few near 1, which a separated downstream fold fit predicts
on held-out rows (reproduced on pilot replicates 10 and 118: 37 rows, 19 distinct values, minimum
nonzero 6.0e-289).

Remediation (changes the declaration): (1) stop the IRLS loss at its source. A fallback that only
acts where `QuasiBinomialGLM` now raises (step-halving or keeping the last iterate with a warning,
as PR A did for complete separation) changes no converged fit, and PR A's scan found no committed
failure file with that text, so it moves no registered study. That leaves the structural rate of
about 0.005, k near 20, where every row passes at 0.99 or more. (2) Add to the design test, for
every gated rule, the pass probability under the worst-case accounting at the predictive 95th
percentile of k, and the family-wise product, with a floor of 0.90. If (1) is not taken, the
cross-fitted cell needs another design (for example fewer folds) before the declaration, not a
moved margin.

### B2 (blocker). The primary phase is predicted red on two counts, and one has no declared reading

The primary (`interior_n200`, R = 1,000, harness G1, G2 and SE-ratio band 0.80 to 1.20) reads
three estimands. From the pilot (inline command on `pilot.csv.gz`, Clopper-Pearson threshold 925
of 1,000 for a 99% lower end of 0.90):

```text
always   covered 379/400  SE ratio 1.29
never    covered 371/400  SE ratio 0.88
contrast covered 382/400  SE ratio 1.17
G1 pass at R = 1,000: p = 0.9275 -> 0.648; predictive over Beta(372, 30) -> 0.543
```

(a) `never` is flagged at node 4 on about 10% of draws, so its primary coverage is mostly the
rare-event regime that the property family declares as F31. The declaration routes a red primary
SE ratio and a red primary G2 (`regenerate.py:69-73`) but says nothing of a red primary G1, which
has a 35 to 46% chance. That reading would be decided after the run.

(b) The `always` SE ratio of 1.29 is red against 1.20 by design. The declaration calls it "the
declared width cost of the bound ... not a red cell". The two documented routes do not allow
that: `method-benchmarking.md` "Red cells" publishes a no-defect red under `reporting` with an
owner row, and the plans guide calls a red calibration row whose SE-ratio interval excludes 1 a
defect suspect. The declaration names no owner row and no rule that exempts the primary. The
registered grid row would then carry a red primary with no route.

Remediation (changes the declaration): declare the primary readings in full before the run: the
G1 route for `never` (F31 rare-event limit, by the same identity as the property family, with its
owner row) and the SE-ratio route with its owner row in the Red-cell owners table. Alternatively
declare a primary whose harness gates measure the supplement, for example the `always` and
contrast estimands only, with `se_ratio_sanity` set from the construction and justified in the
record before any run. Whichever is chosen, put the predicted pass probability of each primary
gate in the design test.

### M1 (major). Clause (ii) power is computed at the pilot's point rates

`test_the_paired_control_has_power_at_the_declared_size` asserts power at least 0.90 from
`boundary_node_pilot.control_power`, which plugs in the pilot rates: plug-in coverage 169/205 on
firing draws and 174/195 on non-firing draws. The gap of -0.068 has a pilot SE of about 0.035.
Propagating that uncertainty (Beta posteriors on both rates and on the firing share, then the
declared Newcombe 99% rule at R = 4,000) gives:

```text
predictive power clause ii 0.857
plug-in power clause ii    0.9995
```

A failed clause is declared a design-test failure in which nothing ships and the law is redesigned
(`regenerate.py:76-78`), so a 14% chance of that outcome is too high for an 8-cell run. The guide
asks for power at the declared floor before the declaration, and its rule for budgets across arms
says that a pilot of a few hundred draws cannot size a rule whose predictive SD is near the
margin. Clause (i) is safe: 36 gains and 0 losses in 205 firing draws, power 1.0 either way.

Remediation (no change to the rule): extend the pilot of `interior_n200` to about 2,000 draws on
the pilot stream (about 0.06 s per fit, a few CPU-minutes), recompute both clauses' power with the
pilot uncertainty in the design test, and declare only if both reach 0.90.

### m1 (minor). The red-cell readings live in prose, and two of them are not mechanical

The readings are in the docstring of `tests/canonical/boundary_node_ltmle/regenerate.py:51-83`,
fixed at the declaration commit, which meets "declared before the run". Two cannot be applied
from published columns. The "finite-sample" route for a red firing floor needs "the 99% interval
of the cell's SE ratio contains 1", but no SE ratio is published on the firing subset
(`READING_COLUMNS`, `boundary_node_properties.py:83-105`). The F31 reading takes any non-firing
coverage below 0.925 with no lower limit, and "non-firing" draws include draws that are
supplemented at nodes 1 to 3 (`firing` reads node 4 only, `boundary_node_ltmle.py:363-364`).
Remediation: publish a firing-subset SE ratio with its interval and a `rare_event_limit` flag that
excludes draws supplemented at another node, so the post-run reading is code. This does not change
the gates.

### m2 (minor). Law B gates cannot fail through the supplement

The supplement only adds variance with the centre unchanged
(`test_the_supplemented_interval_contains_the_plugin_interval`), and the node carries 0.037 of the
variance under law B. So law B's firing floor and zero cell measure the hazard path's curve
interval on flagged draws, which is still worth measuring. They cannot show that the coefficient
bound is right or wrong. Rev 3.1 accepts the missing control. The wording "does not lose
coverage" (`regenerate.py:39-40`, `longitudinal-tmle.md`) is true by construction and reads as
evidence. Remediation: say that law B measures the coverage of the hazard-path interval on
flagged draws, and that the coefficient bound rests on its unit witness (see impl review M3).

### m3 (minor). No smoke has run

`guide/studies.md` step 3 requires a smoke of the shared driver with at least two replicates per
group before the brief. The README gives the command (`--replicates 2 --output ...`), but no smoke
output is recorded. Run it after the fixes and before the brief.

### n1 (nit). The plan text drifts from the declared law

Plan 5.5 names law B's chosen point (0.3, 0.3, 0.3, 0.02) with share 0.03. The code picks hazards
(0.5, 0.5, 0.5, 0.05) by the declared rule: flag 0.495, share 0.0371 (`laws.summary`), and the
docstring says 0.04. Plan 5.5's budget says 0.2 s per fit and `regenerate.py:15` says 0.06 s. Update
the plan text to the code.

## Checks with no finding

- Law A and law B: the estimand is well defined, and truths and flag probabilities are exact
  Gauss-Hermite integrals (`boundary_node_laws.py:20-30`). Recomputed: `always` 0.19543, `never`
  0.29406, contrast -0.09863; node 4 flag under `always` 0.4976 at n = 200, nodes 1 to 3 at most
  0.0700; share 0.696. Law B: flag 0.495 and 0.538, share 0.037, truths 0.756 and 0.867. The design
  test checks each against large draws (`test_boundary_node_study_design.py:76-93`, `:251-283`).
  Positivity holds: known mechanisms with `g_bounds=(1e-8, 1.0)`.
- Paired control attributability: both arms are read off one fit
  (`boundary_node_ltmle.py:331-378`), and the McNemar clause uses the same draws. Clause (i) can
  fail for a plug-in that covers like the supplement, and clause (ii) for one that loses nothing
  (`test_boundary_node_study_design.py:458-473`).
- Something to measure: the firing floor is gated only where 600 or more firing draws are expected
  (19 rows; `never` at n = 200 expects 419, at n = 400 44, clustered 42). The plug-in arm fails the
  floor at the control cell, so the floor can detect a missing or undersized supplement on law A.
  The zero cells measure 2.5(5).
- Failure bound 0.05: P(more than 200 lost keys) is 0.0003 for the cross-fitted cell under the
  predictive Beta(7, 395), 95th percentile 120, and about 5e-6 at n = 100 (`fire.py`). The bound
  is safe. The worst-case imputation is what bites (B1).
- Firing floors under worst-case fills: at least 0.999 for every gated row (`fire.py`).
- Runnable declaration: `regenerate.py` calls `declared_run.run`, which accepts only `--output`,
  `--jobs` and `--fresh` (`tests/canonical/declared_run.py:144-202`). Seeds are distinct
  (`:318-321`). The module list passes `tests/unit/test_study_provenance.py`. The design and
  provenance tests pass (`pytest -q -n 2 tests/unit/test_boundary_node_study_design.py
  tests/unit/test_study_provenance.py`: 191 passed in 31 s).
- Not tuned to the pilot: the switch to gating only what the supplement changes covers every cell
  and follows from the -ln f identity, and the 600 firing gate and the 0.92 zero floor come from
  the law and from rev 2. `BELOW_ALL_DRAW_G1` in the design test pins a published reading and is
  not a gate.

## Confirmation (re-declaration at `ef75e87b`)

Verdict: run.

Severity counts: 0 blocker, 0 major, 2 minor (new), 0 nit. Every earlier finding is fixed or
closed.

Recomputed from the 2,000-draw pilot (`/tmp/claude-0/x54-review-b/confirm.py`, predictive: the
pilot rates are drawn from their Beta posteriors). The targeted tests pass:
`test_boundary_node_variance.py`, `test_boundary_node_study_design.py`, `test_fractional_glm.py`,
`test_red_cell_ledger.py`, `test_study_provenance.py` and `test_documentation_prose.py`, 395
passed.

- **B1 fixed.** `QuasiBinomialGLM(numerical_separation=True)` acts only in the `for ... else`
  branch after `max_iter`, where the learner used to raise. Both outcomes of that branch keep the
  same last iterate, so a fit that converged, or that already kept its last iterate, is
  bit-identical (`tests/studies/fractional_glm.py:194-228`). Only this study opts in. The pilot
  now loses 6/2,000 draws at n = 100 and 3/2,000 cross-fitted draws, all "no unit followed".
  G2 under the worst-case accounting, with k drawn from Beta(lost+1, 2,000-lost+1): every one of
  the 24 rows passes 300 of 300 simulations. The largest |standardized bias| is 0.088. The
  family product is about 1.0, and the design test's product over all 47 clauses is 0.993.
- **B2 fixed.**
  - `never` G1 at R = 1,000: pilot coverage 0.940 (1,880/2,000), predictive pass 0.945. The 0.65
    figure was a 400-draw artifact.
  - The SE ratios are 1.288 for `always` and 1.187 for the contrast. Both are declared red before
    the run, in code: `PRIMARY_RED_READINGS` (`tests/studies/boundary_node_ltmle.py:84-91`), owner
    `X54-supplement-width`. That owner is a row of the roadmap's Red-cell owners table, and the
    design test asserts it is listed in `owner_ids()` (`test_boundary_node_study_design.py:382-383`).
  - The route is allowed. The record is `reporting`, and `red_cells.findings` accepts a red row
    with a listed owner under `reporting`. `CLAIMS` entries can be added only once the rows are
    red, so adding them at registration is the required order, as `F1-power-design` did. Margins
    stay (0.80, 1.20), and no band was widened.
- **M1 fixed.** Clause (ii) has predictive power 0.991 (plug-in coverage 830/1,002 on firing
  draws against 898/998). Clause (i) has power 1.00.
- **m1 fixed.** Firing-subset SE ratio, `rare_event_limit`, and quiet draws that exclude draws
  supplemented at another node. **m2 fixed:** the wording. **n1:** the plan text is still to be
  updated by the row thread. **m3 open:** run the smoke before the brief.

New minors:

- **c-m1.** The owner claims the whole truth row, so a coverage or bias failure on
  `risk[always]` or the contrast would be red under the same owner. The declaration calls such a
  failure a defect suspect (`regenerate.py:72-74`), but no code separates the legs.
  Remediation, at registration: assert that each owned row reads `bias_equivalent` and
  `coverage_valid` True in `performance-tests.csv`, which already has per-leg columns. Better,
  add that assertion now to the design test's registration path.
- **c-m2.** The `never` primary coverage leg, pass probability 0.945, is read as a defect suspect
  if red. The same shortfall in the property family's quiet draws is read as F31's rare-event
  limit. That is about a 5% chance of a defect-suspect reading for a known regime. Remediation:
  route a red `never` primary G1 like `rare_event_limit` (F31), declared before the run.

Observation for PR A, not PR B: the new `fractional_glm.py` docstring says that the long-horizon
studies refit this learner inside a bootstrap with `n_bootstrap=199`, where a replicate that
raises is dropped. It also says that PR A's separation changes "are not shown to leave those
bootstrap rows unchanged". PR A's "moves no registered study" claim therefore needs a check:
does any committed long-horizon run record dropped bootstrap replicates from this learner? If
so, those studies are stale.
