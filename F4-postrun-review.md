# F4 post-run review (commits since e65aabfb: 4c6ac359, 5a2e400e, 8b859995)

Worktree C:/Users/erics/Documents/Projects/cleverly-tmle-beta-f4, head 8b859995 (== origin/agent/beta-f4).
Reviewer did not edit or commit. Probe script: plans/_f4_postrun_probe.py; test log: plans/_f4_postrun_tests.log.

## Verdict

Sound. The merge, run, artifacts, routing and diagnosis check out. Three doc/wording defects should
be fixed before the PR: one Medium, two Low. None moves a study or needs a regeneration.

## Findings

### M1. Owner closure condition invites the forbidden budget raise (docs/roadmap.md, `F4-calibration-draws` row)
The row ends: "The owner closes when a re-declared cell, **with its budget declared before its run**,
passes." The same section, about 20 lines above, says that raising a budget after a run is refused.
The registry `Margins` docstring says so too, as does the user's binding rule ("never buy a pass with budget").
Each gate is interval-shaped. The point SE ratio is 0.964, inside [0.93, 1.07]. A larger budget
therefore closes this owner almost surely, so the stated exit is exactly the closed route. Sibling owners
(`strata-boundary-mean`, `band-finite-sample`) use "with its law or size declared before its run, or
a small-sample interval correction with its own registered study". Fix: use the sibling wording, or
"a result-determining change with its own registered study". Do not name a budget.

### L1. Stale study/page counts (docs/technical-reference/method-evidence/index.md lines 13, 16)
- Line 13 says "the forty-three validation studies". The grid now has 44 rows: main had 43, and F4 adds 1.
- Line 16 says "the forty-four study pages". The directory now holds 45 study pages (49 files minus
  index, how-to-read, red-cells and validation-grid).
- Fix: "forty-four" and "forty-five". No test catches this. The fast suite and prose both pass with it.

### L2. Stale sentence on the verdict page (docs/technical-reference/natural-extension-verdicts.md line 11)
"Part (j) is the only part that ships now." Part (d) now reads "shipped" (line 35). Fix:
"Parts (d) and (j) ship now."

### I1 (informational). Diagnosis wording slightly over-reads the draw set
The draws differ from their siblings by no more than chance. Bartlett test across the three independent
both-correct `ate[low vs high]` n=2,000 cells: p = 0.20. Levene: p = 0.04, borderline. Pooled over all
4,400 independent fits, z-SD is 1.020, with a bootstrap 99% CI of [0.991, 1.047]. That is a pooled SE ratio
of about 0.98, well inside the 0.93 floor. This supports "finite-sample, no defect" more strongly than
"one draw set spreads wider than its siblings" does. Optional: add the pooled number to the owner row
and the reading test. The current text is not false.

### I2 (pre-existing, outside the reviewed range). Dangling "F4 plan" references
`tests/studies/canonical_multi_arm_mar_drtmle.py:13` cites "(F4 plan, Sections 3.4 and 3.5)".
`multi_arm_mar_drtmle_properties.py:73,88` cite "the F4 plan" and "the F4 implementation review".
These documents are never committed, and the F4 roadmap row is now deleted. Optional: cite the
declaration commit (afb18154 / 68739d13) instead.

## Checks that passed

- **Merge 4c6ac359.** A diff against both parents shows the resolution is correct. `drtmle.py`:
  relative to main, only F4 additions. The `n_arms != 2` refusal stays deleted. X18's observational
  message is kept verbatim ("...composite-indicator construction, which is not written yet;
  docs/roadmap.md X23 tracks this work."). `test_refusals_before_the_nuisance_fit.py`: the three-arm
  observational row is added, plus weighted, evaluation=, partial-guard and bivariate three-arm refusal
  rows. `scope-and-refusals.md` and `supported-estimands.md`: only X18's F4 "not written yet" rows are
  removed, and X18's observational row and X23 links remain. `references.md`: both drtmle paragraphs
  are present. Relative to main, the merge removes only the F4-owned rows: 26 files, all F4-scoped.
  Nothing from X18 or X20 is lost. One caveat: X18's X23 pointer text is pinned by no test (the row
  pins the shared prefix), and main did not pin it either.
- **Red-cell policy in git order.** The policy text in the record docstring ("diagnosed first... without
  a defect, a red-cells ledger row and an owner row") dates from afb18154 (2026-10-02 18:45). That is
  before the run on 5a2e400e (run.log start 2026-10-03T10:29Z). The manifest records
  `publication_policy="reporting"`. No budget, margin, law or size moved.
- **Diagnosis credible.** properties.csv: SE-ratio CI [0.92941, 0.99997], floor 0.93. Band joint coverage
  CI [0.91958, 0.94616], floor 0.92. Recomputed from property-replicates: SD/SE is 1.037 for calibration,
  0.997 for n_2000 and 0.989 for both_correct, with mean SE 0.0377 in all three. Six blocks of 400 range
  from 1.019 to 1.064, so no outlier cluster. Kurtosis is -0.08 and skew 0.09, so no heavy tail. Bias is
  0.01 SE. The cells are independent (pairwise estimate correlation |r| < 0.03). My replay of calibration
  replicates 0-7 reproduces the artifact bit for bit. With simultaneous=True versus False, psi and SE
  are identical.
- **Owner.** `F4-calibration-draws` sits in the Red-cell owners table, not in Remediation or the
  main grid. The paragraph says it "does not gate the beta release". The red_cells.py CLAIMS entry is
  added, and the red-cells.md generated block reads 47 / 14 studies. The `#red-cell-owners` anchor
  survives the F4 row deletion. test_red_cell_ledger passes. In test_band_shortfall_reading, the
  `arms` READINGS entry (2.508/2.500/0.9337/0.9342) and the new draw-set test rebuild the numbers from
  committed rows (round_trip parse), and both pass.
- **LF, manifest and provenance.** For all 7 artifacts plus run.log, the blob sha256 equals the
  working-tree sha256. That equals the run.log hashes for the 7 artifacts. Text files are i/lf w/lf,
  and the .gz files are -text. Every manifest `study_module_sha256` equals the bytes at both 5a2e400e
  and HEAD. The reference hashes (Dockerfile, run_study.R 89c81c4f..., harness R files) equal the tree.
  run.log shows HEAD == upstream, a clean tree, thread variables 1, 16 jobs and exit 0.
  The default_bands.py docstring edit is Python-only and not gated, so no provenance row is needed.
- **Evidence page, grid and index.** The page has the comparator-boundary paragraph (p.25), the sentence
  that this is the only K-arm band measurement, the red-cell paragraph, five Limits including the
  known-probability-only line (F9), and Reproduction. It has a toctree entry and a grid row (20/22,
  red cells named under the owner). The 20-pass enumeration matches properties.csv. The evidence.md,
  theorem.md and technical-reference index links are present. Counts: see L1.
- **Roadmap.** Row 1.1 and the `### F4` section are deleted. The X23 dependency reads "none; reuse the
  shipped multi-arm missing-outcome path and its study helpers". No `#f4-` anchor remains in docs, src
  or tests. The only F4 strings left are the owner id and the I2 comments.
- **Verdict page part (d).** The refusal column reads "none; the refusal is removed", the verdict reads
  "shipped", and the owning row links `dr-tmle/theorem.md#more-than-two-arms`. Stale intro: see L2.
- **Tests (-n 8).** band reading, red-cell ledger, study provenance, drtmle_missing(+multi_arm, +study),
  refusals-before-fit, runner parity, documentation links, simultaneous design, drtmle evidence, and
  method_evidence (grid/index/ledger and multi-arm-mar subsets) all ran: 2661 passed, 47 skipped, 0 failed.
  `python -m tests.prose`: 3 findings, all present in the ledger.
