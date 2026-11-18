# Fix-9 implementation review 3: commit 9debbd19 (thin-stretch row count stops at the next gap)

Reviewed: `9debbd19` on `fix9/c-thin-stretch` (parent `5b6867c5`), `src/cleverly/learners/density.py`
and `tests/unit/test_density_reconstruction.py`. Nothing was committed or pushed, and no branch was changed.
Both commits were extracted with `git archive` into the scratchpad, and the old and new
`density.py` were compared there. The working tree of `/home/user/cleverly-tmle` has someone else's
uncommitted edits in three unrelated files. I left them alone. Probe scripts and outputs are in
`probes/impl-review-3/`. They expect the two extracted trees at the scratchpad paths written in
them.

## Verdict

**Approve the code change.** It is correct, it is the right rule to within a rare, conservative
divergence, it touches no gate, and W4g has real nonzero cases and a mutation control that bites.
One item blocks the *declaration*, not the commit: the committed pilot rows for law C no longer
describe the code (B1). Five findings are non-blocking.

Targeted tests at `9debbd19`: `tests/unit/test_density_reconstruction.py`, `tests/unit/test_density.py`
and `tests/unit/test_density_bins_consistency.py`, **98 passed** in 142 s (`-n 8`). W4g's pilot-draw
test took 55.7 s and its mutation 24.5 s under contention, in line with W4f (31 s, 18 s).

## Blocking (for the declaration)

**B1. The committed pilot still holds C's pre-fix grid.** `tests/canonical/mtp_density_tails/pilot.csv.gz`
at `9debbd19` is the `5b6867c5` artifact. The fix changes the grid on 162 of the 3,000
`ic_gap_tail_C_n20000` draws (I recounted 162 on the committed code; `c_tail_census.py`) and on
`ic_gap_C_n20000` draw 25. So the design test still reads C at k = 8 exceedances, a tail clause of
0.919 (k = 1 gives 0.985). `test_the_ic_gap_clauses_pass_with_090` passes on the stale rows because
0.919 is above 0.90. `test_the_whole_study_passes_with_090` fails for an unrelated reason that this
commit does not touch: `calibration_classifier_G` has a plug-in of 0.894 and needs an extension.
Before the declaration, rerun those 163 C rows through the pilot runner at `9debbd19`. The seeds
are deterministic, so only the changed draws move. The probe refits (`c_refit_pilot.txt`) are
evidence, not artifact rows. I checked every other pilot label on doses alone (`other_census.py`):

- calibration (density, DR, classifier), boosting, stacked, logistic, learned and classifier-ratio
  labels: no edge change, except `classifier_C_n20000` draw 4, whose route reads the grid only for
  the warning;
- `cluster_C_n20000`: edges change on 159 of 3,000 draws, but none of the three warning readings
  (`cluster`, `cluster_gap_disabled`, `cluster_eager`) moves, here or on the two draws above. The
  fix only drops the spurious 1-row "cluster" that sat between the two gaps;
- G and T cluster labels: unchanged.

So the C ic_gap rows are the only artifact rows to refresh.

## Question by question

### (1) Correctness and choice of rule

The fix is correct. `_rows_beyond` counts from the run's outer end up to the nearest wide run on the
outer side: the smallest `lo >= x1` on the upper side, the largest `hi <= x0` on the lower side. If
there is none, it counts to the sample's end, which is the old count exactly. Ties at piece
boundaries are counted correctly. A piece is `[x, y)`, so no row sits at the left edge of an empty
piece, and `_count` on `[x1, lo]` or `[hi, x0]` counts exactly the rows of the stretch between. The
`wide` predicate is the cut test at factor 1, with the same strict `>` and the same floats, so a
run exactly at the threshold is neither wide nor cut, consistently.

Is it the right rule? The ideal rule counts up to the nearest run that is *actually cut*. That needs
the outer runs decided first, a fixed point. Every cut run is wide, so the nearest wide run is never
farther than the nearest cut run. The shipped count is therefore never larger than the ideal count,
and the shipped rule never cuts where the ideal one would not. It can only be more conservative. I
implemented the fixed-point rule (`mutdiff_fixed.py`) and compared:

| law (200 draws each, unless noted) | n = 2,000 | n = 20,000 |
| --- | --- | --- |
| normal, t3, t5, t2, bimodal, exponential, lognormal | 0 | 0 |
| C-like far cluster (high and low), two far clusters, tight clusters | 0 | 0 |
| Cauchy | 0 | 1 |
| t3 rounded to 0.1 (heavy ties) | 0 | 1 |
| law C tail pilot, 3,000 draws | | 1 (draw 1123) |

Where they differ, the nearest wide run is not cut because it has fewer than 20 rows beyond it and
is under 3 local spans. On Cauchy draw 55 at 20,000, the fix's count stops there, the inner run gets
factor 3, and two 20-row bins replace a 20-row bin, a gap and a 20-row bin (`look_cauchy.py`). No
thin bin results either way. I accept the one-pass proxy (N3 is about how it is described).

Edge cases checked (`edgediff.py`, `edges_small.py`):

- **Several far clusters, both tails:** `two_far_clusters` (two clusters above, one below) at
  20,000 changes 28 of 300 grids. Draws with a one-row bin flanked by empty bins fall from 24 to 0,
  and bins under 20 rows from 107 to 78. My two-cluster witness (body, moved extreme, a 25-row
  cluster, a second 25-row cluster) passes at r = 1.5, 2.5, 3.5 and 5 on both tails.
- **Low side:** `far_cluster_low` at 20,000: 20 of 300 changed, isolated single rows 18 to 0.
- **Ties:** a far cluster of 30 identical values, and a tied pair at the moved dose. At r = 1.5 and
  2.5 the old grid gives `[.., 0, 1, 0, 30]` or `[.., 0, 2, 0, 30]`; the new grid gives a 21-row
  bin, the gap, and 30. At r = 3.5 the far dose or pair stays isolated, as designed.
- **n near TAIL_ROWS:** n = 20 to 200, with 0 to 3 far rows, 200 draws each: no error and no edge
  change.
- **A gap exactly at the threshold:** handled consistently (see above).
- **Scope per core bin (N5):** `wide` is collected within one core bin. A far cluster's gap in a
  later core bin is not seen.

### (2) Grids it should not change

300 draws per law at n = 2,000 and 20,000 (`edgediff_300.txt`, `edgediff_heavy.txt`):

- **Zero edges changed** on the normal, t3, t5, t2, bimodal (30% second mode at +6), exponential and
  lognormal laws, at both sizes.
- **Changed** only where a second wide run lies beyond the first in the same core bin: the
  far-cluster laws above; tight clusters (78 and 61 of 300); Cauchy (1 of 300 at each size); rounded
  t3 (1 of 300 at 20,000). In every changed case, isolated single rows and thin bins fall or stay
  level. None rises.

On the study's own draws, the implementer's census (G, T, S, B, U identical on every pilot and fresh
draw) is right, and my census of the labels it skipped agrees (B1). The commit message's claim
"Grids without such a second gap are unchanged" is true by construction. The rounded-t3 and Cauchy
cases show that the "second gap" can be an ordinary sparse heavy tail, not only a far cluster (N3).

### (3) The witness and its mutation control

W4g has real nonzero cases. `_extreme_before_cluster` with r = 1.5 and 2.5 builds a run that is
wide at factor 1 and has 30 cluster rows beyond the second gap. Under the old count, the moved dose
is isolated in a 1-row bin on both tails. The cases at r = 3.5 and 5 check that a far dose is still
isolated, and every case checks that the cluster keeps its gap and its 30 rows. The mutation
(`wide=[]`, which counts to the sample's end) gives exactly four "ordinary spacing left 1 rows"
findings and pushes pilot draw 2107 to 0.294 against `> 0.2`. The test passed, so the control
fails as intended. The `<= 0.08` on draw 2107 (0.0738 recorded) copies W4f's convention and is a
witness, not a gate.

My mutation probes (`mutate.py`, `mutdiff.py`) found gaps:

| mutation | W4f | W4g | my two-cluster case | real grids moved (of 200) |
| --- | --- | --- | --- | --- |
| count on the inner side | fails | fails | fails | |
| `wide` at factor 3 | passes | fails | fails | |
| farthest wide run instead of nearest (M2) | passes | **passes** | fails | two clusters 9; rounded t3 1; far cluster low 1 |
| every empty run stops the count (M1) | passes | **passes** | **passes** | two clusters 69; tight 19; Cauchy 6; t2 1 |
| `wide` needs only `> 2h`, no local-span test (M5) | passes | **passes** | **passes** | two clusters 40; Cauchy 6 |

See N1.

### (4) Gaming a validation gate

Nothing games a gate. `git diff 5b6867c5 9debbd19` touches only `density.py` and the reconstruction
test. No threshold, margin, cell, count, `GAP_BOUND_*`, floor, `BOOSTER_CEILINGS` or study file
changes.

The fix does matter to a floor. At C's stale k = 8 the tail clause is 0.919. Using the plan's 0.978
for the calibration family, the whole-study designed pass would be about 0.87, below the 0.90
floor. At k = 1 it is about 0.935. The plan sanctions diagnosing a defect before the declaration
("sizing may change, a threshold may not"). The defect is real and deterministic: W4g reproduces it
without any pilot seed.

The rule was tuned after looking at the pilot's draws. The independent check is the 3,000 fresh
draws (`pilot_read_fresh` stream), where exceedances fall from 6 to 1. That matches the pilot's 1
of 3,000, so re-reading k from the regenerated pilot carries no material selection bias. Record the
fresh count beside the pilot count in the declaration note.

### (5) Is the remaining exceedance a sampling tail of the declared design?

Yes, if it is described accurately. It is not a second defect, but "remaining" is the wrong word.

- **It was created by the fix, not left over.** Pilot draw 2122 read 0.0234 before the fix (the last
  body dose isolated between two gaps, `r_n` 20.2 against 17.8) and 0.1052 after (`c_up.txt`). The
  pilot trade is 8 exceedances removed and 1 added. On fresh draws, 6 are removed and draw 968
  remains, cut from 0.393 to 0.1021. Say "the fix removes 8 and introduces 1 (2122); on fresh draws
  6 fall to 1 (968)".
- **The mechanism is the declared factor-3 merge.** On draw 2122 the uncut run [7.586, 9.120] is
  1.08 local spans (`c_runs.txt`), an ordinary spacing that factor 1 itself only barely cuts. The
  last body dose joins a 20-row bin [6.18, 9.248] next to the far cluster's gap. Draw 968's run is
  1.98 spans.
- **G shows the same tail under the rule it already declares.** G's own tail pilot has k = 1 at
  0.1017 (draw 975), with top values 0.0949 and 0.0889 (`g_top.py`). On draw 975 the top spacing is
  1.33 local spans, merged into a 24-row outer bin [6.18, 10.04]. That is the same configuration and
  the same size of gap. After the fix, C's top changed-draw values (0.1052, 0.0967, 0.0762, 0.0738)
  have the same shape. A bin next to an empty gap bin, rather than at the sample's end, makes no
  visible difference.

So calling 2122 a sampling tail of the factor-3 design is honest, once the design is understood to
cover thin stretches between two gaps. That extension is this commit's own change: before it, the
rule counted to the sample's end and applied factor 3 only at the outer end.

## Non-blocking

**N1. Two parts of the new rule have no witness.**

- *Nearest versus farthest:* swapping the nearest wide run for the farthest passes every W4 test,
  although it moves 9 of 200 two-cluster grids and reproduces the defect on a two-cluster sample.
  Add a second far cluster to `_extreme_before_cluster`, as in my `two_clusters` (25 rows at +6 and
  25 at +12 past the moved dose), so that the farthest-run mutation leaves four 1-row bins.
- *The factor-1 local-span test in `wide`:* replacing it with "every empty run" (M1) or "`> 2h`
  only" (M5) passes every test, although M1 moves 69 and M5 40 of 200 two-far-cluster grids. Both
  err conservative, so this is a coverage gap, not a defect. A witness: a moved extreme at about
  r = 2 followed by 25 rows split by one ordinary empty piece must still be cut at factor 1.

CLAUDE.md asks for a witness when a guard can disappear. These are cheap dose-only checks.

**N2. Two claims need tighter wording.**

- Describe 2122 as introduced, not "remaining" (question 5).
- "Grids without such a second gap are unchanged" is true, but the second gap need not be a far
  cluster. A sparse heavy tail (Cauchy, rounded t3) qualifies, about 1 in 300 draws.

**N3. The rule's text says "next gap", but the code stops at the next *wide* run.**
The `THIN_STRETCH_FACTOR` comment says "up to the next gap or the sample's end". The code stops at
the next run wide enough to be a gap at factor 1, whether or not that run is cut (Cauchy draw 55, C
draw 1123). The `bin_edges` docstring's "a gap at that span" is ambiguous. Suggested wording: "up to
the next run longer than its own local span and `2 h` (cut or not), or the sample's end".

**N4. The technical reference omits the thin-stretch rule.** The statistician's grid description,
"The grid of the density route" in `docs/technical-reference/longitudinal-tmle.md`, gives only the
factor-1 gap test. It omits factor 3 and how the beyond-count is bounded. The omission dates from
the factor-3 commit, but this change alters the same rule. Fix it in the row's docs pass.

**N5. The rule only sees wide runs inside the run's own core bin.** A far cluster's gap in a later
core bin is not seen, so the old count returns when a core edge falls inside the thin stretch. That
needs a cluster within a few rows of the core-bin size (364 rows at 20,000, 77 at 2,000), which law
C's cluster (about 30 rows, or 3 at 2,000) never reaches. There, the core edge, which is never
removed, already forces thin bins under both commits (`edges_small.py`, case (c)). Note it in the
docstring or leave it alone.

**Nit.** `_cluster_draw()` fits draw 2107 twice per run, once in the pilot-draw test and once in the
mutation, about 25 to 55 s each. A module-level cache of the unmutated value would save one fit, at
the cost of coupling the two tests. Optional.
