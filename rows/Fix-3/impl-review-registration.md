# Fix-3 PR 1: registration review (`550f4ae...5e11aac`)

Reviewed 2026-11-13. I edited nothing in cleverly-tmle and fitted no estimator; I only read
committed files and recomputed from them.

**Verdict: fix, then merge.** There is no blocker and one major finding. The major finding is a
documentation change; no artifact or code result moves.

Counts: blocker 0, major 1, minor 2, nit 3.

## Verified, no finding

- **Numbers on the page.** Every number the page quotes from the run equals the committed
  artifacts at the precision printed:
  - **Primary:** the rule covers 0.954 and 0.957, the shipped interval 0.917 and 0.955
    (`primary-shipped.csv`), bias 0.0192, lowest coverage 0.9540.
  - **Bounded means:** `boundary_mean` 0.951 and 0.952, paired gain 110 against 55 with lower
    bound 0.5653; `rare_ey0` 0.9525; `ho_sparse_treat_ey1` 0.9595; the witness covers 0 of 191.
  - **H3:** `ho_logit_msm_a/w` 0.935 and 0.8835, SE ratios 0.941 and 0.889, empirical-SD
    coverage 0.949 and 0.9495.
  - **H1 difference:** `ho_sparse_treat_ate` 0.9285, SE ratio 0.985, empirical-SD coverage
    0.956, misses 0.0555 against 0.016.
  - **Skewed continuous:** `ho_hurdle_ey1` 0.9304 over 1,998 fits (empirical-SD coverage 0.947);
    `lognormal06_ey1` 0.9335 (0.9545).
  - **Counts:** 2 of 2,000 failed fits (expected 3.12); 12 of 17 gated cells pass, and the
    five reds are the ones named; three falsifiers fired, none on a bounded mean.
  - **Grid row:** 2/2, 12/17, 62 reported rows, six limits.
  - **Ledger:** the five new rows and the counts 211 to 216 and 41 to 42.
- **The `withheld_triggers` fix is correct.** The committed `property-replicates.parquet` stores
  the shown trigger as NaN (150,496 rows), so the old `== ""` read found 0 shown fits.
  `fillna("")` is a no-op on the in-memory rows of a run, so the committed run's own summary
  was already right. I recomputed `stamp`, `summarize_properties`, `property_accounting` and
  `correct_properties` from the committed rows:
  - `properties.csv`: all 79 rows and every column match (rtol 1e-9, NaN equal NaN);
  - accounting: 10 rows, gates identical;
  - `falsifiers.csv`: `leg_failed` and `fired` identical.

  `withheld` is the only empty-string column the summary compares; `outcome_family` is always
  set. `small_sample_wald.py:213` and `:696` read in-memory values only.
- **Manifest.** All 11 result hashes in `manifest.json` match the committed files, including the
  three property-failure files that were copied by hand.
- **Scope.** The page says bounded means only, with a bold claim, the Result section and the
  Limitations. It names each refuted class with its owner, and states that `strata-boundary-mean`
  stays unchanged until PR 2 and regeneration. Eric's decision (PR 2 flips bounded means only;
  differences and skewed continuous outcomes are fixed in-row later) matches: both new owners are
  in Fixes row 2, and each closes on "a re-declared correction with its own registered study and
  new held-out laws".
- **Roadmap owners.** `X8-logit-small-stratum` gains `ho_logit_msm_a/_w`, and the
  `red_cells.CLAIMS` keys match. `F3-difference-near-bound` and `F3-skewed-continuous` carry
  acceptance text.
- **Other wiring.** The registry entry, the support-row exemption (its reason is accurate), the
  `document.py` two-leg measured column, and the new `test_method_evidence` restatement (it reads
  `lower_leg_ci_lower`, which for gated rows equals the accounted worst case).
- **Tests.**
  - `test_method_evidence -k small-sample-wald`: 58 passed, 12 skipped. The skips are cross-fit,
    exact-limit and comparison checks the study does not declare.
  - Red-cell ledger, provenance, design, documentation links, documentation prose, support rows
    and x26 red cells: 5,087 passed.

## Findings

### M1 (major): the page and the roadmap quote post-run probe results that no committed file supports

**Where.** `docs/technical-reference/method-evidence/small-sample-wald-intervals.md`, the
Result section's owner table (lines 190-192), and `docs/roadmap.md`, the
`X8-logit-small-stratum`, `F3-difference-near-bound` and `F3-skewed-continuous` rows.

**What.** These quote the post-run probes:
- the fitted curve equals the efficient influence function at n = 400,000;
- both shortfalls vanish at n = 8,000;
- the treated arm carries about 90% of the difference's variance;
- "today's identity interval is as red on fresh draws (0.930)";
- "a hand-built curve for H2 matched the fit's".

The probe scripts are only in the private plans repo (`rows/Fix-3/exploratory/postrun/`), and
their outputs only in a session scratch folder. CLAUDE.md asks for "a source, a test or
artifact" behind each material claim. The owners' acceptance readings in the roadmap rest on
these sentences. The sibling owner rows cite committed diagnostics instead, for example
`tests/diagnostics/x8_logit_small_stratum/`.

**Smallest fix**, either of:
- (a) Port the probes, with their seeds and output CSVs, into
  `tests/diagnostics/fix3_postrun/`, as the x8 diagnostic was, and link them from the page and
  the roadmap rows.
- (b) Cite only committed artifacts. "Today's identity interval is as red" can read 0.926 from
  `candidate_identity_normal` and `ho_sparse_treat_ate__normal_reference_control` in
  `properties.csv`, and the one-sided misses are already there (`lower_miss_rate` and
  `upper_miss_rate`). Drop the n = 400,000, n = 8,000, 90% and hand-built-curve sentences, or
  label them as an exploratory diagnosis that is not part of the evidence.

### m1 (minor): H2's red is put down to skewness alone

The page's Result section and the `F3-skewed-continuous` row read "the misses are one-sided,
which no symmetric df corrects" and "no defect". The post-run review classes H2 as "skewness,
plus learner leverage": the saturated learner's cells of about 6.5 rows shrink the residuals,
and a leverage adjustment moves the fresh-draw SE ratio from 0.934 to 0.966. The owner's
acceptance target (a revised rule passing H2) depends on both parts. **Fix:** add one clause
naming the learner's leverage on cells of about 6 rows, and back it as in M1.

### m2 (minor): the PR body against `docs/development/pull-requests.md`

The body states the claim, the evidence, the checks run and which file to read first, and it
names the artifacts that moved (`550f4ae` changes only `tests/canonical/small_sample_wald/`).
Two gaps:
- **No study named for the changed paths.** For an implementation pull request the guide asks
  to name each registered study that evaluates a changed path, or to say why none applies. The
  body says no result can move, but does not name the paths PR 1 changes outside the new study:
  `structural.py`'s one-split df (the structural model check) and the stricter df refusal in
  `delta.py`. Add one line: the one-split df is pinned to the old formula at relative 1e-12
  (T11), and the base and head fits were bit-identical on 36 estimates (implementation review),
  so no study is regenerated.
- **Fast suite not run locally.** The guide's definition of done asks for every relevant check
  locally. The body says so honestly. Keep the sentence, and expect CI to be the gate.

### Nits

- n1. `descriptions.py`: the three `drtmle_v2_*` rows give no n, unlike every other row. The
  study runs at n = 2,000.
- n2. Every reported row's "what must hold" text mentions "for the leverage pair the SE-ratio
  interval containing 1", which reads oddly on non-leverage rows. Word it per row.
- n3. The page says `strata-boundary-mean` holds "two primary truth rows and two pointwise and
  band cells". It holds one pointwise cell and one band cell (ledger lines 169-172). Also, the
  roadmap's "covers 0.9304" for H2 is over the 1,998 completed fits; the lower leg over 2,000 is
  0.9295. The page says "over the completed fits", and the roadmap should too.
