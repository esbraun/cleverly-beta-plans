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
