# X151-F1 implementation review 1

Reviewed: cleverly-tmle `claude/project-thread-rnoq4v` at `cd198b3d`, diffed against the merge-base
`7f92b9e2` (origin/main has moved to `6547af18`). Plan rev 6, sections 4a to 7 and 9; reference
`d2/rules.py` `lead_family` and `d2/family.py`; `impl-notes.md`; `inventory.md`.

## Verdict

**Changes requested.** I found no numeric divergence from `lead_family` on the main TMLE path.
One finding is a blocker: the LTMLE and structural restamp path shows a `t(1)` interval where D2
withholds. Two findings are major: the section 9 inventory is incomplete, and the support-tier
move has not been declared. Every shared-test edit is needed, and none of them games a
validation test.

## Method

`/tmp/x151-rev/compare.py` draws each D2 cell and fits it through `d2.fit_point` or
`d2.fit_ltmle`. It builds the D2 inputs, runs `family.components` and `rules.lead_family`, and
compares K, df, variance and status with the library. Every run used `OMP_NUM_THREADS=1`.

On the following cells, K, df, V3 and status agree to within 1e-8, ATT included:

- `iid_giant0.5`, `re+_fewlarge`, `ctk4_equal40`, `iid_w10_equal100`, `iid_floor9`
- `iid_attc_giant0.3` (withheld)
- `ct_geom` and `mix6`, ATT only
- `ltmle_re+_ltmle5`, `ltmle_iid_giant0.5`, `ltmle_re_lnorm1_J30` (per-estimate arms)
- the JK1 giant (`concentrated_psu_plugin`)

So the following all match D2: the K0 Kish count with its equal-mass snap, the Ktest gate with
the arm-count fallback, Tw lowering the df only, V3, the `t(max(Kdf - 2, 1))` reference, and the
withholding of a status-path estimate below 3.

I ran `test_effective_clusters`, `test_cluster_ratio_variance`, `test_small_sample_reference`,
`test_replicate_weights` and `test_cluster_status` with `-n 4`: 393 passed.

## Findings

1. **Blocker. A restamped estimate with K below 3 shows a `t(1)` interval, and D2 withholds it.**
   - Where: `src/cleverly/inference/cluster.py:1639-1641` (`cluster_reference_df` floors at
     `t(1)` and no longer raises) and `src/cleverly/inference/influence.py:908-920`
     (`restamp_cluster_reference` keeps the fit-level status).
   - Which fits: LTMLE (`longitudinal/estimator.py:5513`), `StructuralNestedMean`
     (`longitudinal/structural.py:1883`) and blip fits. Each reads its status from the design
     count, then restamps each estimate on its own arms or centring.
   - What D2 does: `rules.py:102` withholds wherever the estimate's own `kl < 3`.
   - Evidence that the case occurs: the triage note in `impl-notes.md` says a cross-fitted LTMLE
     fit at 3 near-equal clusters raised here. That is an estimate D2 withholds.
   - Related gap: on this path, a per-estimate K that rounds below a floor the design count
     reaches keeps `influence_curve`, while D2 gives `few_cluster_plugin`.
   - Plan section 6 says the function "cannot raise on a fit that shows an interval" because the
     status withholds first. On this path the status does not withhold first.
   - Fix: in `restamp_cluster_reference`, read the estimate's own `EffectiveClusters`. Stamp
     `cluster_inference_status(own, minimum=floor)` when it is stricter than the fit's status:
     below 3 that withholds, below the floor it is `few_cluster_plugin`. Restore the `ValueError`
     in `cluster_reference_df` as a guard. Add a witness test: an LTMLE fit on 3 near-equal
     clusters whose arm-restamped K is below 3 must withhold, and a mutant that skips the
     per-estimate status must fail that test.

2. **Major. The section 9 inventory is incomplete.**
   - Where: `inventory.md:7-30` and `inventory.py`.
   - Missing studies:
     - `case-control-known-prevalence`: the case-control weights make the matched-set masses
       unequal, so row `T-case-control.design-ii` moves from `clustered` to `t`.
       `impl-notes.md` lists this as a moving test.
     - `few-cluster-confirm`: its defect check moved from V0 to V3.
   - Missing parts that section 9 requires: the implementation-grid keys whose `_dependence`
     tier moves, and the list of failing tests.
   - Fix: extend `inventory.py` to read weighted and matched-set designs and to classify each
     grid key through `_with_dependence`. Then add both studies and the tier-move table.

3. **Major. Unequal-mass fits with J of 40 or more and K below 40 lose `supported`, and the
   change is not declared.**
   - Where: `src/cleverly/_support.py:762` (`_effective_cluster_count`).
   - Observed on the ATE at `iid_invN_lnorm1.5_J50`, `ct_geom_J50` and `iid_mix6`, and on
     `jk1_iid_lnorm1_J60`. Each has status `influence_curve` and D2 says `supported`, but the
     library prints `experimental`: "No registered study covers this configuration", because no
     `t`-tier row exists.
   - This is a registry consequence, not a numeric divergence.
   - Fix: list these keys under finding 2. State the label loss in the PR body and in
     `docs/user-guide/inference.md` near lines 193-197. Make sure the regenerated studies add
     the `t` rows.

4. **Minor. The 5 `test_no_floor_falls` parameters are not explained by regeneration.**
   - Where: `impl-notes.md`, "Validation tests that move legitimately".
   - The snapshot is a ratchet, and it admits only moves to `unmeasured_estimand_plugin`.
   - Fix: update `_estimand_floor_snapshot.json` with a per-entry ruling, citing plan section 4,
     instead of deferring it to "regeneration".
   - The other moving tests are explained by their pinned `J - 2` values or their records:
     crossfit-LTMLE (2), the clustered unequal study (2), arm-means (1), the case-control row and
     few-cluster-confirm.

5. **Minor. The docstring of `_shared_centring` contradicts its code.**
   - Where: `src/cleverly/inference/results.py:743-755`.
   - The docstring says "the first input's mass". The code returns the first non-None centring,
     so ATE - ATT reads the treated centring whatever the input order.
   - Fix: return `estimates[chosen[0]].centring`, or reword the docstring and name the
     convention in the inference reference.

6. **Minor. A stale comment, and a mixed Satterthwaite df.**
   - Where: `src/cleverly/longitudinal/structural.py:961`.
   - The comment says `influence_covariance` scales the de-meaned sum. It now gives V3.
   - The multi-split df divides a V3 diagonal by V0 term variances.
   - Fix: correct the comment, and state the mix, or compute the diagonal as V0 for the df.

7. **Minor. The accepted plan divergences need documentation.**
   - The policy-weighted and MSM paths read the design-only count, with no per-estimate arms.
     Acceptable. Document it in `docs/technical-reference/inference.md`.
   - `concentrated_psu_plugin` fires on any unequal PSU mass, random weights included. This
     follows section 6 as written. Say so in `docs/technical-reference/replicate-weights.md:214`.
   - The section 7 overhead benchmark of under 50 ms was not measured. Run it, or waive it in the
     PR.

## Shared-test edits (check 2)

Every edit listed in `impl-notes.md` either follows from a renamed field or signature, or
replaces a V0 oracle with V3 and adds a nonzero witness that V0 differs.

The weakest-looking edit is the replaced "add psi back" mutant. Its replacement is sound: V3 is
shift-invariant, so the old mutant could no longer fail, while the new `_equal_shares` mutant
does.

The `fold_evaluated` df of 34 follows section 6. The `_regime` interleaving and the `n=396` and
`N=360` equal-size panels keep the witnesses exact at J, and they do not hide the unequal case,
which other tests cover.

## Remediation

Code commits on `claude/project-thread-rnoq4v` of cleverly-tmle; plans commit on the same branch
here (the commit that adds this section).

| finding | fix | commit |
| --- | --- | --- |
| 1 (blocker) per-estimate status | `restamp_cluster_reference` takes `minimum` and `floors` and derives each estimate's status from its own effective count (`_own_cluster_status`: withheld below 3; `influence_curve` -> `few_cluster_plugin` below the floor or under dominance; a status that says more stands). `cluster_reference_df` raises `ValueError` below 3 again. Witness and mutants in `tests/unit/test_longitudinal_cluster_status.py::TestAnEstimateReadsItsOwnCount` (a regimen followed in few clusters is withheld / plugin while the fit is not; mutants that restamp on the fit's status or skip the own count fail). Numeric check against `d2/rules.py` `lead_family`: 0 of 360 label/df mismatches over six LTMLE scenarios, 20 reps each. Three tests that the restored rule moved were fixed (cluster doctest, structural df within 0.2 of Kish, zero-mass mutant patching the restamp's count). | `83c76164` |
| 2 (major) inventory incomplete | `inventory.py` gains few-cluster-confirm's cluster-level draws, `--grid` (classifies all 538 support-row cases under the old and new counts) and `--failing`; `inventory.md` regenerated: case-control-known-prevalence and few-cluster-confirm in "Studies to regenerate", the grid-key tier-move table (`T-case-control.design-ii`, 300 -> 31, clustered -> t), and the failing-test list. | this commit |
| 3 (major) undeclared tier move | `docs/user-guide/inference.md` declares that J >= 40, K < 40 reads t and `experimental` until the rows are added at regeneration; PR-body text drafted in `impl-notes.md`. | `f0ae0abd` |
| 4 (minor) estimand-floor snapshot | Not edited. Ruling proposal in `impl-notes.md` (re-record at regeneration, extend the ratchet, or change the rule; recommend re-record). | this commit |
| 5 (minor) `_shared_centring` docstring | Docstring states the first input in `chosen` order with a mass of its own, `None` otherwise, and the ATT convention; the derived-estimate row of `docs/technical-reference/inference.md` says the same. | `f0ae0abd` |
| 6 (minor) structural comment, V3/V0 | Stale comment replaced; comment and docstring state the V3 diagonal against V0 term variances on unequal clusters (df errs high). Not changed numerically, to keep results fixed. | `f0ae0abd` |
| 7 (minor) divergences, benchmark | Policy-weighted / MSM design-only count documented in `docs/technical-reference/inference.md`; `concentrated_psu_plugin` on any unequal PSU mass in `docs/technical-reference/replicate-weights.md`. Benchmark measured: 89 ms design-only, 140-156 ms with arms at n = 1e6, J = 1e5 (target 50 ms missed); waiver proposed in `impl-notes.md`. | `f0ae0abd`, this commit |

Checks: targeted pytest (`test_longitudinal_cluster_status`, `test_clustered_cross_fitted_ltmle`,
`test_structural_nested_mean`, `test_cluster_status`, doctests of `cluster.py`, `results.py`,
`structural.py`) pass; ruff, ruff format and mypy clean; `docs_impact` PASS; `nox -s docs` builds
with `-W`.

## Re-review

Reviewed: cleverly-tmle `claude/project-thread-rnoq4v` at `f0ae0abd`, against `cd198b3d`
(the commit review 1 read). Read-only, except this section. Every run used
`OMP_NUM_THREADS=1`.

**Verdict: not clean.** All 7 findings are fixed correctly, and the remediation games no test:
no threshold, floor, seed, artifact or record was edited. One major item remains. Plan section 5's
user-facing texts were never implemented. Review 1 missed this, and the remediation's
per-estimate withholding now makes it visible.

### Checks

- **Finding 1 (blocker): fixed, and it matches `lead_family`.**
  - `/tmp/x151-rr/compare.py` fits D2's LTMLE draws through `d2.fit_ltmle`. It computes
    `family.components` and `rules.lead_family` for each estimate, and compares the status
    (influence_curve / plugin / withheld) and the df with the library.
  - Seven runs, 162 estimates: `ltmle_iid_ltmle5` x8, `ltmle_re+_ltmle5` x8,
    `ltmle_iid_giant0.5` x4, `ltmle_re_lnorm1_J30` x4, and three stressed runs. Each stressed run
    moves 90% of the `always` followers out of 2 or 3 of the 5 clusters, which leaves fewer than
    3 effective clusters for that regimen.
  - Result: 0 mismatches in status or df (rtol 1e-6). The stressed runs include 40 estimates that
    D2 withholds, and the library withholds each of them.
  - `_own_cluster_status` follows `rules.py:100-105` on every branch:
    - it withholds where the raw `K < 3`;
    - it labels `influence_curve` as `few_cluster_plugin` where `floor(K + 0.5)` falls below the
      estimate's floor or I > 1.07;
    - any stricter status stands.
- **The witness fails under the old behaviour.**
  - I copied the new test class onto `cd198b3d`. Both LTMLE witnesses fail there:
    `ey_regimen[always]` reads `few_cluster_plugin` where the test expects
    `no_cluster_variance_plugin`.
  - On `f0ae0abd` I added three mutants of my own. Each one fails the class:
    - the floor is ignored (`minimum=3`);
    - the `floors` map is ignored;
    - the design-only count is used in place of the estimate's own count.
  - The restored `ValueError` in `cluster_reference_df` is a real guard, and the mutant test
    exercises it.
- **Callers of the restamp.**
  - LTMLE and MSM pass the family floor and each estimate's floor.
  - Structural passes the floor of 20 that its own status reads.
  - Blip passes 3, as its comment says.
  - The policy-weighted call passes 20, while that fit's status reads the family floor (6 or 4).
    This mismatch is unreachable: a clustered fit with `variance="policy_weighted"` is refused
    (`test_a_clustered_policy_weighted_fit_is_refused`).
  - On the witness fit, `summary()` runs, the withheld estimates refuse `.ci`, and
    `effective_clusters` records the same 2.32 that withheld them.
- **Edits the remediation made to tests.**
  - The doctest change from 300/700 to 400/600 is needed. The old example reads K = 11.03 and
    `influence_curve` on `cd198b3d` too, so that doctest was already failing.
  - Structural: `df_tolerance=0.2` around 6, where Kish K is about 7.86. Legitimate.
  - The zero-mass mutant now patches both readers of the count. Legitimate.
- **Findings 2 to 7.**
  - The inventory now lists case-control-known-prevalence and few-cluster-confirm, the grid table
    and the failing-test list.
  - The tier move is declared in `docs/user-guide/inference.md`, with PR-body text.
  - The docstrings and comments of findings 5 and 6 are accurate.
  - The divergences are documented.
- **Test runs.** These passed (381 + 85):
  - `test_longitudinal_cluster_status`, `test_clustered_cross_fitted_ltmle`,
    `test_structural_nested_mean`, `test_cluster_status`, `test_few_cluster_reference` and
    `test_structural_support`;
  - the doctests of `cluster.py`, `influence.py` and `results.py`;
  - the blip and estimand-floor modules.
- **Lint.** `ruff check` and `ruff format --check` pass on the changed files.

### Items

1. **Major. Plan section 5's texts are not implemented.**
   - The plan (section 5, "Texts") specifies these texts:
     - Withheld: "reads {J} clusters with positive weight mass, but their mass is concentrated:
       the effective number of clusters is {K:.1f} ...".
     - Experimental: "{K:.1f} effective clusters of {J}, below the floor ...".
     - Where `Kdf < K` sets the reference: "the influence curve is correlated within clusters,
       and {Kdf:.1f} effective clusters carry its variance ...".
     - The t-reference note is to be rewritten to name `K`.
   - None of these exists in `src/`.
   - The `no_cluster_variance_plugin` record (`_inference_status.py:1305-1320`) still reads
     "fewer than 3 clusters with positive weight mass, in the fit or in one reported stratum".
     The `t_reference` note (`_summary/vocabulary.py:660`) still reads "fewer than {threshold}
     clusters with positive weight mass".
   - Effect: on the remediation's own witness fit (3 equal positive-mass clusters), `summary()`
     tells the user "The fit reads fewer than 3 clusters with positive weight mass". The reason
     is wrong: the estimate is withheld at 2.32 effective clusters on its own arms. Every withhold
     at K < 3 with J >= 3 shows the same wrong reason, on the point path too.
   - Fix: implement the section 5 texts, at least the withheld reason and the t-reference note.
     Otherwise declare the divergence in impl-notes and in the PR body. Then add a test that the
     withheld text names K.
2. **Nit. One row of the inventory's failing-test list is inaccurate.**
   - The row says the "cluster_reference_df" doctest moved under the restored rule.
   - In fact it is the `cluster_inference_status` doctest, and it already failed at `cd198b3d`.
   - Fix: correct the reason. The code fix itself is right.

### Ruling: estimand-floor snapshot (impl-notes, options 1 to 3)

**Option 2 is right, in a conditioned form.** Option 1 and option 3 are wrong.

- **The 5 moves.** I reran them, and each is one of these:
  - `influence_curve` -> `few_cluster_plugin`;
  - `few_cluster_estimand_plugin` -> `few_cluster_plugin`.

  Each occurs at J equal to the floor (6 or 8), on strata or arms of unequal mass.
- **No floor falls.** Every move goes to an equal or stricter label, and no floor value changes.
  So the "a floor may not be lowered" gate does not apply. The test fails because it asserts
  equality, not because a floor fell.
- **Why not option 1.** `_estimand_floor_snapshot.json` is defined as the output of the code
  before X54 (l) (`7ed98ccdb`). Re-recording it on the X151 code would make it a snapshot of the
  current code compared with itself. That destroys the X54 (l) equivalence the test exists to
  hold, and the re-recording would absorb any lighter move unseen.
- **Why not option 3.** It would reverse the switch's intent.
- **How to do option 2.** In `test_no_floor_falls`:
  - admit a move to `few_cluster_plugin` only where the current estimate's own
    `effective_clusters` rounds below its `estimand_floor`, or where its dominance condition
    fails;
  - admit a move to `no_cluster_variance_plugin` only where the estimate's own count is below 3;
  - read both conditions from the current fit's estimate, never unconditionally;
  - keep the exact-equality rule for every other move, measured estimates included;
  - leave the JSON untouched;
  - add a mutant control: an estimate that moves to `few_cluster_plugin` while its count reaches
    its floor must fail the test.

### Ruling: the 50 ms overhead waiver

**Accepted.** The measured cost is 89 to 156 ms per estimate at n = 1e6, J = 1e5. That is about
the cost of the `influence_variance` call that accompanies the count (144 ms). The count runs once
per fit, estimate and rows mask: `rank_exposures` runs it once per candidate, and no bootstrap,
replicate or refit loop runs it per draw. State the waiver and the numbers in the PR body, as
drafted. The suggested follow-up, caching the cluster factorisation, is optional.

## Re-review remediation

Code commit `a729001b` (cleverly-tmle, on `f0ae0abd`).

| item | change | where |
| --- | --- | --- |
| 1 (major) section 5 texts | The `no_cluster_variance_plugin` record's `plain_reason`, `reason`, `assessment_note` and `bootstrap_note` now say "fewer than 3 effective clusters" and define the count. The short `t_reference` note names the effective count. `summary()` appends each withheld or `few_cluster_plugin` estimate's own count to the reason, grouped by count: "ey_regimen[always], ate_regimen[always vs never] read 3 clusters, but their mass is concentrated: the effective number of clusters is 2.32." At equal masses it prints "reads 3.00 effective clusters." | `_inference_status.py`, `_summary/vocabulary.py` (`CLUSTERS_CONCENTRATED`, `CLUSTERS_EFFECTIVE`), `_summary/_estimates.py` (`_cluster_counts`) |
| 1, test | `test_the_summary_states_the_effective_count_that_withheld` (witness `fit_concentrated_followers`). It fails on `f0ae0abd`'s source (checked with the src changes stashed) and passes now. `test_inference_status_registry` reads the new reason. | `tests/unit/test_longitudinal_cluster_status.py` |
| 2 (nit) inventory row | The row now names the `cluster_inference_status` doctest and says it already failed at `cd198b3d`. | `inventory.md` |
| snapshot ruling, option 2 | `test_no_floor_falls` admits a move only where `explained_move` holds on the current fit's own reading of that estimate. The count is `effective_clusters`; the family floor comes from the configuration's patched floors; the own floor is `estimand_floor`; dominance is read from the `EffectiveClusters.concentrated` calls the fit made, matched on the count. Admitted moves: from `influence_curve` or `few_cluster_estimand_plugin` to `few_cluster_plugin` when the rounded count is below min(family, own floor) or the count is concentrated; to `no_cluster_variance_plugin` when K < 3; and from `influence_curve` to `few_cluster_estimand_plugin` when family floor <= rounded K < own floor, not concentrated. A derived ratio reads the fewest of its inputs, with floor 40. Every other move keeps the old rules, measured estimates included. The JSON is unchanged. | `tests/unit/test_estimand_floor_snapshot.py` |
| snapshot mutant control | `TestTheCountAdmitsOnlyWhatItExplains`: a move to `few_cluster_plugin` at K = 7.6 with floor 8 fails `_check`; dominance admits it; a withhold needs K < 3; an estimand-floor move reads the own floor (14.6 of 15 fails the family test, 12.7 passes); no lighter move is admitted; a missing reading admits nothing. | same |

**Divergences from section 5's text (declare in the PR body).**

- The count J printed is the estimate's `n_clusters`. `ParameterEstimate` does not carry the
  largest share, so the withheld text omits it.
- Counts print to two decimals, not `.1f`, so a count just below 3 never prints as "3.0".
- The experimental and `Kdf < K` texts of section 5 are not added as separate notes. The
  `few_cluster_plugin` reason gets the same count sentence; the df column already shows `Kdf`.

**Move the review did not list.** The rerun found more than the 5 moves the review named. Moves
from `influence_curve` to `few_cluster_estimand_plugin` occur at J equal to the configuration's
count: drtmle ey1/ey0 at K = 12.70 (own floor 15), ltmle `ey_regimen` at 9.55 (12), tmle ey1/ey0
at 8.72 (10). Each sits between the family floor and the estimate's own floor. The conditioned
rule admits them on the same reading.

**Checks.**

- These pass (273): `test_estimand_floor_snapshot` (every configuration),
  `test_longitudinal_cluster_status` and `test_inference_status_registry`.
- `test_summary_contract`: 6 failures, and the same 6 fail on `f0ae0abd` and on `11fa724f~1`
  (before F1). F1 did not cause them. They are 5 `longitudinal:clustered_weighted` readings,
  where the df cell prints a raw float (5.927094596511634) and the table passes the width, and
  `test_note_numbers_come_from_constants` (`degenerate_mechanism` writes "1e-6"). Out of scope;
  this needs an owner row.
- `ruff check`, `ruff format`, `mypy` (project config, 343 files) and `nox -s docs` (`-W`) pass.
- Docs: `user-guide/inference.md` ("below 3 effective clusters", and the note gives the count)
  and `user-guide/reading-output.md`. `docs_impact --worktree` lists pages from the whole
  branch; the PR body owes them waivers or edits.
