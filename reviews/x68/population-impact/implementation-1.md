# X68 N1 implementation review, round 1

Reviewer: Opus 5.5 medium with repository access, on page branch commit after `7aa5b394`.

## Review of the population-impact diff (merge-base..HEAD, branch claude/project-thread-4x14x3)

**Verdict: REQUEST CHANGES.** One finding fails CI (F1). The law, its truths and the tests are otherwise sound. F2 and F3 are cheap fixes worth making in the same change.

### What I ran
- `pytest tests/unit/test_datasets_population_impact.py --durations=5` (serial): 16 passed in 7.7s. The `monte_carlo` fixture takes 4.3s and the `observed` fixture 2.6s.
- `pytest tests/unit/test_datasets_population_impact.py tests/unit/test_documentation_runtime.py -k "population or refit" -n auto`: 24 passed in 15.1s. The callback's `check` at documented size took 4.5s. I did not run the slow `check_refits` gate.
- `pytest tests/unit/test_documentation_api.py -n auto`: **1 failed**, 180 passed (F1).
- Doctests of `population_impact.py`: 2 passed.
- `ruff check` and `ruff format --check` on the changed .py files and the notebook: clean.
- mypy on the three new files: 2 errors, both in `tests/unit/tutorial_semantics/__init__.py:368-369`. The diff does not touch that file, so they are not from this change.

### Findings, by severity

**F1 (blocker, CI fails): `docs/api/object-index.rst` is missing both new names.**
- `docs/api/datasets.md:76-77` adds `cleverly.datasets.make_population_impact` and `population_impact_truth`, but the object index (around `docs/api/object-index.rst:208`) does not.
- Evidence: `test_the_categorised_pages_and_the_object_index_agree` fails with "Only on a categorised page (no stub will be generated): ['cleverly.datasets.make_population_impact', 'cleverly.datasets.population_impact_truth']".
- `nox -s docs -W` would also fail, because the links point to stubs that are never generated.
- Fix: add both names next to `point_survival_truth` in `object-index.rst`.

**F2 (medium, fast-tier cost): the Monte Carlo fixtures run again on every xdist worker.**
- File: `tests/unit/test_datasets_population_impact.py:81,195`.
- `monte_carlo` (7 draws of 2,000,000 rows) and `observed` are module-scoped, and the module has no `xdist_group`. Under `-n auto --dist loadgroup` the tests spread across workers, and each worker rebuilds the fixtures.
- Evidence: in `--durations`, the `monte_carlo` setup appears four times (5.7, 5.4, 5.3 and 5.0s) and `observed` twice (2.3 and 2.2s). That is about 26 CPU-seconds where about 7 are needed.
- Fix: add `pytestmark = pytest.mark.xdist_group("datasets_population_impact")`, as many unit modules already do (e.g. `tests/unit/test_bootstrap_fast_path.py:30`).
- The tolerances are fine as they stand:
  - 4 SE is about 0.0014 for a rate and 0.002 for a contrast.
  - The seeds are fixed and independent (10/11, 20/21, … 80), so the tests are deterministic.
  - The quadrature floor of 1e-10 is generous: 40 and 60 nodes agree to 6.7e-16.

**F3 (low, malformed RST): the module docstring table.**
- File: `src/cleverly/datasets/population_impact.py:9-21`.
- The row ``` ``transition_navigation`` ``` is 25 characters, wider than the 22-character first column.
- Evidence: `docutils.publish_doctree(module.__doc__)` gives "ERROR/3 Malformed table. Text in column margin in table line 7."
- No page renders the module docstring today, so it does not break the build, but it would break the moment one does.
- Fix: widen the first column's `=` rule to at least 25 characters.

**F4 (low, roadmap contract): the page has no row in the examples index.**
- The notebook is `orphan: true` (`docs/examples/population-impact.ipynb:1511`), so the build does not warn.
- But roadmap X68 (`docs/roadmap.md` around line 780) requires that "each new page has a row in the examples index … with its evaluation question, its method entry, and the failure mode it shows". `docs/examples/index.md` has neither the row nor a toctree entry.
- If the row is deliberately left for later, say so in the roadmap. Otherwise add the row and a toctree entry under "One treatment, harder data", and drop `orphan`.

**F5 (low, test coverage of derived keys): `or` and `cde_rr[visit=z]` are never checked.**
- File: `tests/unit/test_datasets_population_impact.py:116-139`.
- Neither the identity test nor any Monte Carlo test checks these keys. `paf`, `att` and `atc` are covered through the identities PAR0 = p·ATT and −PAR1 = (1−p)·ATC, with p checked by Monte Carlo through `offered_share`, so a swapped weight there would be caught.
- The formulas at `population_impact.py:110,125` are right. The gap is only test coverage.
- Fix: add two `approx` lines for `or` and `cde_rr` to `test_the_derived_truths_follow_from_the_rates`.

**F6 (low, callback brittleness): exact-digit string matches on refit outputs.**
- File: `tests/unit/tutorial_semantics/population_impact.py`, lines 201 (E-value "2.09"/"1.89"), 229 ("1.950"/"7.03"), 260 ("0.041"), 264 ("0.016") and 293 (`f"{dummy.lower:.2f}" == "0.00"`).
- `survey_nonresponse.py` (7 matches) and `msm_projections.py` (12) do the same, and the prose quotes these digits, so lines 201, 229, 260 and 264 follow convention.
- Line 293 is fragile at a sign boundary: a lower end of −0.004 prints "-0.00" and fails.
- Fix for line 293: `assert abs(dummy.lower) < 0.005`.
- Line 181 (`f"{parts:.4f}" == f"{ate.psi:.4f}"`) is a fair witness for "holds to the printed digits", since the prose says the identity holds only approximately. It will flip if a refit lands on a rounding edge, so a tolerance such as `abs(...) < 5e-5` plus the printed-string check would be sturdier.

**F7 (low, a narrated claim with no witness).**
- Notebook cell [44] says "the 70% refits spread about as much as the standard error predicts" (printed 0.0114 against the expected 0.01256).
- `check_refits` (lines 272-282) checks only placebo and random_common_cause.
- Fix: add a loose ratio check on the `subset` sd against the printed expectation, e.g. a factor of 0.5 to 2.

**F8 (nit): a doctest line that only restates the definition.**
- File: `population_impact.py:159`. `round(ey1 - ey_obs, 4) == round(-par[reference=1], 4)` holds by the definition of the key.
- Fix: show the PAR value itself, e.g. `round(truth["par[reference=1]"], 4)` gives `-0.0799`.

### Checked and correct
- **The law and its truths.**
  - `arm_mean` is E(Y^a|W) = Σ_z P(Z=z|a,W)·P(Y|a,z,W). This is valid because nothing confounds Z and Y beyond W.
  - `cde_ey{a}[visit=z]` is E_W P(Y|a,z,W) = E[Y^{a,z}].
  - ATT is E[g(m1−m0)]/E[g] and ATC is E[(1−g)(m1−m0)]/E[1−g].
  - PAR is ey_obs − ey_ref and PAF is 1 − ey_ref/ey_obs. These match the library's sign convention ("mean as treated, minus the mean if every unit had A=1") and the notebook's sign flips.
  - Both identities in the test are exact.
  - 40 and 60 nodes agree to 6.7e-16.
- **The masking.** The response mechanism reads only (A, W), and `top_box` is NaN exactly where `responded == 0` (`population_impact.py:223-227`). The Horvitz–Thompson test with the true π(A,W) checks this with real power.
- **The wrong-truth controls bite.**
  - A visit that ignores the offer misses the ATE by 0.050, against a 4 SE of about 0.002.
  - The respondent-only current rate misses by 0.012, against about 0.0019.
  - A controlled rate read at the other visit level misses by about 0.18.
- **The callback** checks what the page narrates:
  - every support label and row (T26.binary and T30);
  - each interval covering its truth;
  - the ATE interval missing the true gain;
  - ATT > ATC;
  - the direct-effect interval being wider than the ATE's;
  - the tilt root and the offered-only tilt finding none;
  - the confounder benchmarks being the maximum, plus a nonzero witness at half the tipping strength;
  - the refusal naming `observation_reads` and F12, plus a witness that response differs by arm.

  `EXPECTED_REFIT_CELLS` ("sensitivity", "refutation", "generated-outcomes") matches the notebook cells that `check_refits` reads.
- **Docstrings.** The two public functions use numpydoc form, with Examples and See Also entries that carry descriptions. Their doctests are deterministic and pass. The helper functions are not exported, so they are not validated.

Files: `/home/user/cleverly-tmle/src/cleverly/datasets/population_impact.py`, `/home/user/cleverly-tmle/tests/unit/test_datasets_population_impact.py`, `/home/user/cleverly-tmle/tests/unit/tutorial_semantics/population_impact.py`, `/home/user/cleverly-tmle/docs/api/datasets.md`, `/home/user/cleverly-tmle/docs/api/object-index.rst`, `/home/user/cleverly-tmle/docs/examples/index.md`, `/home/user/cleverly-tmle/docs/examples/population-impact.ipynb`.

## Fates (author)

- F1 fixed: both names added to `docs/api/object-index.rst`.
- F2 fixed: `pytestmark = pytest.mark.xdist_group("datasets_population_impact")`.
- F3 fixed: first column widened; `docutils.publish_doctree` reads the docstring with no error.
- F4 not changed: plan rule 3.7 forbids page threads from editing `docs/examples/index.md`; the
  index rows land in the X68 closing step, so the page stays `orphan: true` until then.
- F5 fixed: `or` and `cde_rr[visit=z]` identities added.
- F6 fixed: the dummy lower end reads `abs(dummy.lower) < 0.005`; the split identity also has an
  `abs(...) < 5e-5` check beside the printed-digit one. The other digit matches follow the
  tutorial convention and the prose quotes them.
- F7 fixed: `check_refits` checks the printed reference 0.0126 and a subset-spread ratio in (0.5, 2).
- F8 fixed: the doctest prints `par[reference=1]` (-0.0799).
