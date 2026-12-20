# External follow-up audit findings

- Auditor: Codex, R archive recovery
- Date: 2026-12-19
- cleverly-tmle commit: e42b72ba6b8aea7dde178f4c02ab8eb85654a62e
- PyPI version checked: none for this packet
- Machine: historical source inspection only. Execution records belong to the GCP jobs.
- Time spent: preparation checkpoint, R

## Summary

This ledger supplements [R-primary](R-primary.md). It records the source of each
historical witness, planned variants and checks that must be interpreted together.
The [brief](briefs/R-recovered.md) gives the commands and limits. The [dispatcher](probes/R/recovered.sh)
pins revisions and paths. The [probe](probes/R/recovered.py) pins blob IDs, retains
line numbers and prints the selected source ranges. No new result is claimed here.

### Plans history

These are revisions of cleverly-beta-plans, never library revisions. History was
checked with `git log --format='%H %P %s' -- rows/Xnnn`, deletion history under
`rows/Xnnn/probes`, and `git ls-tree -r <parent> rows/Xnnn/probes`.

| row | immutable source revision | reason |
| --- | --- | --- |
| X146 | `81584c74933f4fd95ac02c747edf2aa71f974aee` | Parent of 4c4a2cb8, which moved p12 before closure 9716a6db. The other selected probes match the later parent as well. |
| X147 | `6979b01c63f36c94dcb643501e021381381e98c2` | Retained under `external-review/library-audit-2026-12-06/evidence/X147/probes`. The runner reads the identical blobs from its own pinned plans checkout. |
| X149 | `0a412a3dced8ba48658e626f62f644ae997dea26` | Parent of 142d6e2c closing X149. |
| X154 | `880616fc8e7a652db32836902ae1c9bfd5c7a03b` | Parent of d080cdb2 closing X154. |
| X155 | `deb020c5374078171ab786c46465987ce01db3ba` | Parent of fcf06ae6 closing X155. |

### Original sources and scope of replay

| ID | stem | Git blob ID | selection |
| --- | --- | --- | --- |
| slots | p01_learner_contract | `38826a6885746a240e0339d54d49e0ea58c34074` | Both ColumnTransformer slots, plain, weighted and clustered with string arms. Omit unrelated learners. |
| labels | p04_super_learner | `7c8bab62892ac95453feec9548e336c67c0cd3a0` | Original string and 1/2 fits plus a matched 0/1 reference. |
| nan | p07_glm_screen | `7836d9064019a916ac3ff8e8742e3bb281d62746` | GLM and screen NaN cases, preserving RNG draws through the p > n screen. |
| reach | p09_label_coding_reach | `7e089c97cea0f6d51fdf83116e9698d20f24a577` | Complete additional treatment recoding control in its own process. |
| levels | p12_two_of_k_levels | `0b1dd00565128626805a6d2f041e6fe58fbddbbe` | Same blob as `evidence/X166/X146-F9-repro.py`. Only the direct class check is additional. |
| atoms | p13_atom_density_swap | `6de66832458c73e52f8b0f19e5c82363cd9075be` | Complete original, including mixed-dose and [0,2] controls. |
| shift | p14_atom_density_public | `eba3cb2e3582dd80b67dbddf158a49fe6277f869` | Both original fits. Omit separate million-draw truth illustration and its print. |
| X147 helper | _common | `b34c66bba9cac0ddc15a3b226f7dcaa094ba3aae` | Original helpers for the next three cases. |
| roles | p09_dropped_roles | `5f1ebd0853b935fcacb56f456d64175825f897b8` | Lines 1–10 with twin columns and duplicate strata. |
| att | p11_ctmle_default | `8b888ea8fd48daa98d84e95b7912d17f9bbda8a7` | Restrict loop to its one outstanding ATT tuple. |
| ids | p19_clusters_levels | `f154be0aa18b32b85f87c9c95a620a3c39027661` | String control plus NaN, pd.NA, None. |
| bands | p03_bands | `f3d77abc8bdd81fc69ded5758be8503dba771d36` | Seed 11 cluster block only, lines 78–97. Catch ungrouped refusal separately so the grouped control still runs. |
| trial | p04_atmle_surface | `be9b25666762deeda6fed31fd47c6991cdd91ef6` | Original frame. F6 describes the integer transformation in prose, so its call is reconstructed. |
| point | p10_labels | `5ae6c4487c0d9d8f34037b4156888febfb06c011` | Original fixed penalty and cosine sieve, appendix and RR control. Add two RR variants. |
| keys | p10b_key_gaps | `347125f6234e64639c6dee9f95e17d96058bd559` | Complete original including default and extreme penalties. |
| regime | p11_regimen | `6c8933ba236f06df0486bcffdef5e4ae75a3fc69` | Reuse the panel, contrast and learners only, then vary the direct settings. |

## Regression of earlier fixes

Entries are checks awaiting execution, with expected observations. No row here clears
a method. The original p12 final print assumes column 1 is label 2, which need not
hold on the unweighted auxiliary fit if label 0 is present. Read the added lookup via
`classes_`. For p14, a plausible point estimate alone cannot vindicate the masses.

| earlier id | still reproduces? | close variant fails? | EFA id |
| --- | --- | --- | --- |
| X146-F1 | slots, named refusal vs working indices | primary_data grid and single-slot pipelines | — |
| X146-F2 | labels, compare classes and predictions to 0/1 and swapped columns | reach, only 0/1 should reach the study's learners | — |
| X146-F3 | nan, both missing designs must refuse | primary_data isolated NaN and infinity | — |
| X146-F8 | atoms and shift, high-atom mass should correlate positively with its truth | mixed, [0,2] and levels controls | — |
| X146-F9 | primary_data zero-weight case already includes untasked SL | positive weights and reversed outcomes there | — |
| X147-F1 | primary_data p10 fits plus roles p09, expect both sets to retain W1 | dropped strata twin | — |
| X147-F2 | primary_data p11 RR/OR/EY default vs explicit | att completes p11, primary_data adds single means and mismatch | — |
| X147-F3 | primary_data p20 shares plus ids p19 missingness by dtype | primary_data p25 longitudinal and from_arrays | — |
| X149-F1 | bands, absent codes must refuse and correct codes must reproduce fitted critical value | median and coarser codes, row-level multiplier mutation should narrow | — |
| X154-F6 | trial, clip rounded outcome to [−2,5] as in pinned test_atmle_refusals.py:113–116. Expect classifier refusal before any observed linear/logistic fit and finite regressor fit | scaler pipeline, original continuous outcome, planning parity | — |
| X155-F4 | keys and point, default vs fixed penalties, altered c2 or folds, appendix and declared sieves | RR and regimen, changed settings should be experimental or explicitly refused | — |

## Coverage

For X147, primary_data re-expresses p10's two fits (without its auxiliary truth
simulation), the three main p11 comparisons, p20's float missingness ladder, and both
p25 containers. Those inputs are intentionally not scheduled twice. For X146, the
four p12 g-formula fits already use the original data, weights, learner settings and
draw count in primary_data. Its p13 and p14 reconstructions use different inputs, so the
originals are separately included here. The extra X154 fit counter observes only
scikit-learn logistic and linear regression calls in the current process. The successful
regression control must register calls before that counter can support a refusal claim.
For X155, inspect the default controls and the reason for any refusal. A refusal on
a malformed input cannot establish correct labelling of a fitted option.
