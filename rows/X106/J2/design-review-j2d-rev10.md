# X106 J2d design review, third pass: the memory guard (plan rev 10)

Stage: plan review before implementation (independent reviewer, 2026-11-19). Reviewed: "Rev 10: J2d
after the second design review" (`comparison-plan.md:1489-1760`) on top of rev 9 (`:1312-1488`);
the second review (`design-review-j2d-rev9.md`, 12 findings) and the first
(`design-review-j2d.md`); X106 `plan.md` 2.1 and 3.10; the evidence in
`evidence/2026-11-19-j2d/rev9/` (scripts, `fit.out`, `packet10.out`, `constants.json`,
`worker-share.json`, `witness10.jsonl`, `rss10*.jsonl`, `workers-*.jsonl`, `rev10.jsonl`,
`gap.jsonl`, `runs.sh`, `git log`); the candidate `claude/x106-part-j2d` at `58f239d`
(`/tmp/claude-0/wt_j2d`) and the frozen grid copy. A READY here permits implementation. It accepts
no memory claim.

## Verdict: REVISE

Counts: **major 2, should 4, minor 4.**

Rev 10 resolves most of the second review. The arithmetic width is right block for block, the
guard's count call now costs about 1 KiB and 0.15 ms, the separable family is wired, MARGIN rests
on binding cells, the `k` sentence is honest, and the new mutation controls bite. Two problems
block implementation. First, the range table still claims a joint corner that fails the plan's own
rule: every path fit with four regimens and two causes reads 1.22 to 1.235 (finding 1). Second, the
worker term is checked against a footprint taken in a reused process with pre-warmed workers. A
user's first parallel call starts its workers cold, and on that footprint the term falls below
1.0 at 20k, F 10, j 2 (finding 2). Both fixes are narrow. Finding 1 needs one more set of fitted
cells and a refit of one family. Finding 2 needs a fresh-process measurement and a per-worker
constant.

## How the checks were made

Probes used the evidence modules unchanged (`cases.build`, `constants.json` loaded into
`_memory_guard.CONSTANTS`, `MARGIN = 1.35`), on the candidate (`PYTHONPATH=/tmp/claude-0/wt_j2d/src`)
with threads at 1, one warm-up fit per probe, and a fresh `tracemalloc.start()` after
`gc.collect()`. Scripts and outputs are in `/tmp/claude-0/scratch/review10/`: `probe.py`
(`hzp.out`, `hzp2.out`, `jj.out`, `joint.out`), `mk.py` (Markov width), `retain.py`,
`conc.py` (a copy of `workers.py` with SDR and IPSI at F 10 and 20, 20k; `conc20k.jsonl`),
`wt.py` and `wt2.py` (the worker term re-evaluated), `idle.py` (a warm loky worker's RSS). I also
reran `alloc.py` at 2k and 20k. The probes took about 20 minutes of machine time. No grid was rerun.

| probe | in the stated range? | traced peak | predicted / peak |
| --- | --- | ---: | ---: |
| hazard paths T 4, R 4, F 3, **J 2** (20k) | yes | 172.9 MiB | **1.221** |
| hazard paths T 8, R 4, F 3, **J 2** (5k) | yes | 84.8 MiB | **1.230** |
| same (20k) | yes | 338.4 MiB | **1.230** |
| hazard paths T 10, R 4, F 3, **J 2** (20k) | yes | 421.2 MiB | **1.233** |
| hazard paths T 12, R 4, F 3, J 2 (20k) | no, footnote (f) | 504.0 MiB | 1.235 |
| hazard paths T 12, R 4, **F 10**, J 1 (20k) | yes, footnote (f) | 316.2 MiB | 1.357 |
| hazard backward T 4, R 4, F 3, J 2 (20k) | yes | 96.5 MiB | 1.973 |
| SDR survival T 8, R 4, F 3, J 2, least squares (5k) | yes | 213.8 MiB | 1.354 |
| IPSI survival T 8, R 4, F 3, J 2 (5k) | yes | 215.7 MiB | 1.346 |
| LTMLE survival T 8, R 4, F 10, J 2, P 32, least squares (5k) | yes | 68.9 MiB | 1.694 |
| SDR T 8, R 4, **F 10, P 128** (width 143), least squares (5k) | yes | 82.6 MiB | 1.554 |
| IPSI T 8, R 4, **F 10, P 128** (width 143) (5k) | yes | 102.7 MiB | 1.418 |

## Findings

1. **major: path fits with four regimens and two causes fall below the 1.32 rule at every T, inside
   a stated range row. Footnote (f) blames T 12.**
   Evidence: rev 10's one rule (`:1521`) puts a shape in range when its prediction is at least 1.32
   times its traced peak. The `hazard_paths` row (`:1618`) claims `T ≤ 12 (f), R ≤ 4, J ≤ 2`, and
   footnote (f) says "T 12 at J 2 with F 10 falls below the rule, so T 12 is J 1 only". My probes
   above give 1.221 at T 4, 1.230 at T 8 (both 5k and 20k), 1.233 at T 10 and 1.235 at T 12 with
   F 3. T 12 with F 10 and J 1 reads 1.357. So neither T 12 nor F 10 is the cause: R 4 with J 2 is,
   at every T. The unmargined draw is about 0.91 of the traced peak there. Against the 20k RSS
   ratio for `hz_path` (1.13 to 1.15, `packet10.out`), the prediction covers RSS by only about
   7 per cent. The cause is in the grid: `hazard_paths` cells with J 2 come from the `extra` family
   at R 1 and 2 only, and from `hz_policy` at R 2 (`grid.py`). R 4 was fitted only at J 1. This is
   the box problem of the second review's finding 5(b) again. The footnotes now mark T, R and J
   extended at one point, but the row's fitted axes are still treated as a product. The same is
   true of F 10, which was fitted only at R 2, J 1, P 2 (the `f10` family), and of widths above 17,
   fitted only at F 3 and J 1 (the `wide` family). My F 10 × P 128 × R 4 probes for SDR and IPSI
   held (1.554, 1.418), and so did the R 4 × J 2 probes for the other families (1.346 to 1.973).
   So the one failure I found is `hazard_paths`, but the table does not say which joint corners
   were measured.
   Required: fit `hazard_paths` cells at R 3 and 4 with J 2 (T 4 and 8, F 1 and 3, 5k and 20k) and
   refit that family, or limit the row to J 2 at R ≤ 2 and say so. Correct footnote (f). For each
   row, state which pairs of axes were fitted jointly. A pair fitted only at the base of the other
   axis should be marked like T 12, R 8 and J 3 are. The fit-out tables should list any checked
   joint corner the packet adds.

2. **major: the worker term is checked against a footprint taken in a reused process with warm
   workers. A user's first parallel call is cold, and there the term does not cover the
   footprint.**
   Evidence: rev 10 chooses `m(F)` and `w(F)` against the concurrent footprint, "the parent's RSS
   rise plus each child's RSS above idle" (`:1649-1650`). It reports a lowest ratio of 1.47
   (`:1660`). `workers.py` runs every case and job count in one process, one after another, and
   warms the workers with a small fit before each row. That understates the footprint in two ways.
   (a) The parent's RSS rise is measured from an RSS that already holds heap freed by earlier rows.
   In `workers-conc-100k.jsonl` the one-worker rows give RSS rise over traced peak of 0.35 to 1.07.
   In my 20k rerun, the IPSI F 10 j 1 row shows an RSS rise of 0.2 MiB against a traced peak of
   156 MiB. A fresh process needs at least its traced peak. Raising the parent's share to its
   traced peak where the rise is smaller takes the lowest ratio from 1.47 to 1.43 at 100k (IPSI F 5,
   j 2), and to 1.38 at 20k (`wt.py`). (b) Workers are warmed and their idle RSS is subtracted. In a cold call,
   loky starts the workers during the fit. Each warm worker holds 218 MiB RSS, or 141 MiB unique
   (`idle.py`). That memory belongs to the call, and the formula has no term for it. Take SDR,
   T 8, R 2, F 10, j 2 at 20k (`conc20k.jsonl`). The prediction is 1.35 × 4.87 × 139 MB = 915 MB.
   The corrected warm footprint is 661 MB, and two cold workers add 296 to 457 MB (unique to
   resident). The ratio is then 0.82 to 0.96. That is an under-count inside the stated range at the default 10 folds. It
   breaks the claim "the worker term covers the concurrent footprint with room inside the margin".
   At 100k the baseline is a smaller share of a draw, which is why the evidence rows pass.
   Required: measure the footprint in a fresh process per case and job count, with the executor
   cold. Count the parent's share as at least its traced peak. Add a per-worker constant
   `min(j, F) · baseline` (or `min(j, B)` for parallel replicates), with `baseline` the measured
   unique memory of a started worker. Alternatively, state that the term assumes warm workers and
   put that sentence in the docstring and the technical reference. Re-evaluate the worker table at
   20k as well as 100k.

3. **should: the guard reads the width at the last node, which is not the widest design under a
   Markov order.**
   Evidence: `fit_counts` uses `data.history_width(n_times, include_current=True)`
   (`_memory_guard.py`). Without a Markov order the design only grows with t, so the last node is
   the widest. With `markov_order` set, the window drops early covariate blocks, and an early node
   can be far wider. On a panel with 20 covariates at node 1 and one at each later node, a
   four-level node 1 and order 1, the widths by node are 24, 26, 8 and 6 (`mk.py`). The guard reads
   6 and the widest is 26. LTMLE and SDR accept `markov_order` (`estimator.py:612`). The grid has no
   Markov cell, and the range table has no Markov column, so such a fit is predicted from a width
   four times too small without the out-of-range clause.
   Required: take `max(history_width(t, include_current=True) for t in 1..T)`. This is still
   independent of n (T calls). Either add `markov_order` to the range table as "not calibrated",
   so it triggers the extrapolation clause, or add Markov cells. Extend the width witness with a
   Markov panel whose early block is wider.

4. **should: the range table has columns the guard cannot evaluate, and "inside the range" is not
   yet defined as a test.**
   Evidence: the refusal and the preview add the extrapolation clause "when any count lies outside
   the family's range table, which the guard holds" (`:1736-1738`). The table has a censoring
   column (`:1610`), but `FitCounts` carries no censoring field. Six-level nodes, learned regimens,
   H and the Markov order (finding 3) are also not counts. The plan does not say whether a
   footnoted extension (for example LTMLE T 12 at R 2, F 3, J 1) is in range for the clause. It
   also does not say whether joint corners inside a row's box are in range (finding 1). The
   checklist item "the range table in `_memory_guard` and the out-of-range clause" (`:1748`) leaves
   all of this to the implementation.
   Required: define the in-range predicate in the plan as per-family bounds on named `FitCounts`
   fields, plus the footnoted extensions as explicit points, plus the excluded corners. Add
   `censored: bool` (and the Markov order) to `FitCounts`. Add a fast-suite witness: the clause
   appears for one out-of-range fit per kind (T, J × R, censoring at T 8, Markov), and is absent for
   an in-range fit.

5. **should: the worker term has no fast-suite witness at all, not even of its arithmetic.**
   Evidence: "The worker term has no traced fast-suite witness because it spans processes. These
   runs are its evidence" (`:1664-1665`). That is right for the bytes. But the term's arithmetic is
   new code: interpolation of `m` and `w` in F, the flat extension, the gate on `j > 1 and F > 1`,
   the `max` with the bootstrap, and the `n_jobs=1` remedy shown only when the term is non-zero. All
   of it is pure arithmetic on `FitCounts`. None of it is witnessed, and no mutation control
   reaches it. The checklist's "the witnesses and controls above" lists none for it.
   Required: add unit witnesses of `predicted_bytes` on fixed counts. Cover F 3, 5, 7 (between
   points), 10 and 20 (flat), and for a family with one measured F, F 1 and j 1 (term zero), j > F,
   and bootstrap against workers. Assert the `n_jobs=1` remedy appears exactly when the term is
   non-zero. Add one mutation (`m := 1`, or `w` frozen at its F 3 value) that the witness must
   catch.

6. **should: `m` and `w` are measured at one n, and the flat extension runs against the plan's own
   mechanism.**
   Evidence: (a) Every worker row is at 100k. At 20k the parent holds 2.23 draws for SDR and 1.97
   for IPSI at F 10 (`conc20k.jsonl`), against `m` = 1.83 and 1.64 in the table (`:1548-1549`). The
   sum still covered the warm footprint in my rerun, because `w` is the largest per-worker peak.
   Still, the plan's statement that "the parent holds 1.8 and 1.6 draws" is true at 100k only.
   (b) The plan explains the parent's growth as one returned mechanism per fold (`:1557-1559`),
   which grows with F. Measured `m` and `w` are convex in F for SDR and IPSI (slopes 0.08 then 0.14
   per fold for SDR `w`). A flat extension above F 10 therefore under-counts by construction. At
   F 20 and 20k I measured parent multiples of 2.68 and 2.47 and per-worker shares of 2.04 and
   1.91. The total still covered the warm footprint (lowest 1.30, parent at its traced peak), but
   the margin falls with F. (c) `hazard_backward` and `hazard_paths` were measured at F 3 only.
   They are extended flat to F 10, and their rows claim F ≤ 10 without a footnote. Every family
   measured at two folds rose from F 3 to F 10. (d) A small part of the parent's excess outlives
   the fold phase. At 20k, j 2 keeps 25 MiB (0.18 draw) more after the fit than j 1 does
   (`retain.py`). With `repeats > 1` the formula adds `m − 1` once. That is inside the margin, but
   nothing measured `repeats > 1` or a bootstrap at j > 1 for SDR or IPSI at F 10.
   Required: extend `m` and `w` above F 10 with the last segment's slope, not flat. Otherwise say
   in the refusal clause and the reference that above F 10 the prediction may under-count. Footnote
   the F 3-only families' F ≤ 10. State the n at which `m` and `w` were measured. Add the 20k rows
   to the evidence (finding 2's fresh-process run can produce them).

7. **minor: the refusal wording cannot come out of the shared helper as written.**
   `check_memory_budget` (`utils/memory.py:296-301`) builds the sentence itself: "would need about
   X MiB at its peak, and Y is available now. The prediction may exceed the true peak by up to a
   factor of k". The plan's wording (`:1727-1733`) has a conditional `k` ("at one worker … and by
   more with n_jobs > 1"), the learner sentence, the range clause, GiB with exact bytes, and "the
   budget is". That needs a change to the shared helper, which B2, C1 and D3 also use and whose
   message tests they hold, or a guard-local message. The checklist names neither. The example
   also says "8 nodes" and then "(T 12 > 8)".
   Required: name the mechanism in the checklist, list the other guards' tests it touches if the
   helper changes, and fix the example.

8. **minor: numbers and records the evidence does not carry, or carries differently.**
   "`repeats = 2`, three bootstrap replicates … 1.72 to 1.97" (`:1586`): the bootstrap rows in
   `fit.out` start at 1.64 (`ltmle_eos` 20k), so the range is 1.64 to 1.97. In the controls table,
   end of study "after 0.71" reads 0.70 in `witness10.jsonl` (0.7046), and SDR 0.32 reads 0.31
   (0.3148). The declared `sdr_width` control (after 0.81) and `sep2_RSJ` (0.72) are in
   `witness10.jsonl` and `runs.sh` but not in the plan. They should be reported as weak and
   dropped, as the rev 9 controls are. The separable checked cells (1.46, 1.74) are missing from
   the checked table. "2,964 calls over 254 tests" (`hwcheck.py`) and "0.11 to 0.26 ms" (`alloc.py`)
   are in no committed output. My rerun of `alloc.py` gives 1.1 KiB and 0.12 to 0.18 ms at 2k and
   20k. "No cell was dropped" (`:1507`) sits beside `runs.sh`'s "those refused records were
   dropped" (the separable R 2 redesign).
   Required: correct these lines, and commit the `hwcheck.py` and `alloc.py` outputs.

9. **minor: "R 2 to 4 is the whole space" for the separable family needs its condition.**
   `separable.py` requires two causes and one shared first cause, so with a binary treatment there
   are two non-trivial separable arms beside two static arms. With a treatment of K levels there
   are K(K − 1), and nothing stops two labels from declaring the same arms. Required: say "for a
   binary treatment", and put R > 4 in the out-of-range predicate (finding 4).

10. **minor: two sentences in the worker section.**
    "Linear in j by construction, which is conservative only while workers do not share pages"
    (`:1624-1626`; my wording in the second review) has the direction wrong. Shared pages make a
    sum of per-worker RSS count them more than once, which is more conservative. The real risk at
    larger j is memory that grows with j itself: the parent's pre-dispatched arguments, results
    arriving at once, and cold worker baselines (finding 2). Separately, the form of the worker term
    (a parent multiple and a share, piecewise linear in F) and `workerterm.py` were committed with
    the results (`f4667a74`). Rev 10c declared only that the term "is chosen against this
    footprint". That is legitimate, but the plan should say the form was chosen after seeing the
    F 10 rows, as rev 9 said of the separable family. Required: reword both.

## The second review's findings

| # | status |
| --- | --- |
| 1 width builds the design | **resolved.** `history_width` matches `history_design` block by block (window covariates, `K − 1`, `1 + a` atoms, mixed components, held nodes skipped, Markov window start). My rerun gives 1.1 KiB and about 0.15 ms flat in n. The witnesses are as required. The width is not the widest under a Markov order (finding 3). |
| 2 `w` only at F 3 | **partly.** F 5 and F 10 rows were measured, and the parent multiple is a real discovery. The footprint method and cold workers (finding 2), one n and the flat extension (finding 6) remain. j ≤ 4 is stated. |
| 3 MARGIN and binding cells | **resolved.** One binding cell per family at 20k: margined over RSS 1.16 to 1.32. 1.35 covers the largest ratio, 1.32. The threading sentence is corrected. |
| 4 `k` at j > 1 | **resolved** (option 2). 3.30 fitted and 3.31 checked check out against `fit.out`. The refusal states the one-worker bound and "more with n_jobs > 1". |
| 5 in-range rule | **partly.** One rule, applied uniformly to the listed checked cells, with footnotes and a censoring column. The box claim still fails at `hazard_paths` R 4 × J 2 (finding 1). The predicate is not defined over counts the guard holds (finding 4). |
| 6 separable family | **resolved.** The rule `separable > 0` is in `fit_counts`, R 2 and 3 are fitted, and a wiring witness is planned. The "whole space" condition is finding 9. |
| 7 learner wording | **resolved.** The wording reaches the docstrings, the reference, the user guide and the preview. The gap cells are a packet record. The isolated nuisance fit is committed to the packet. |
| 8 thin controls | **resolved.** All kept controls are at or below 0.71, including a width control at 0.38, and the policy control is described correctly. The unreported weak controls are finding 8. |
| 9 numbers | **mostly resolved.** The fitted table, the worker table, the MARGIN figures and the controls match the evidence. Residues are in finding 8. |
| 10 scaffold differences | **resolved** (checklist). The worker arithmetic needs a witness (finding 5). |
| 11 refusal wording | **resolved in content.** "repeats", bytes, the range clause and the `n_jobs=1` gate are all there. The mechanism and the example are finding 7. |
| 12 concurrent refits | **resolved.** |

## Checked, not findings

- **The width arithmetic in general.** I read `history_width` against `history_design`,
  `window_covariates`, `component_design`, `dose_block` and `arm_indicators`. Each branch has the
  same column count. Zero-width covariate blocks are skipped by both, mixed components count
  `len(levels) − 1` or `1 + atoms`, held nodes add nothing, and the arm range starts at
  `window_arm_start`. The only divergence is a one-level node, where the design raises and the
  width returns 0, and such a panel cannot be built. On the Markov panel the two agree at every t
  (`mk.py`). Only the choice of t is wrong (finding 3).
- **Joint corners that held.** SDR and IPSI at F 10 × width 143 × R 4 (1.554, 1.418), LTMLE
  survival F 10 × R 4 × J 2 × P 32 (1.694), SDR and IPSI survival R 4 × J 2 (1.354, 1.346), hazard
  backward R 4 × J 2 (1.973), and hazard paths T 12 × F 10 at J 1 (1.357). The SDR and IPSI R 4 ×
  J 2 cells sit just above the rule.
- **Numbers spot-checked against the evidence.** The fitted-cell table (all 27 rows of `fit.out`),
  the checked-cell table apart from finding 8, the worker-share table (`worker-share.json`), the
  concurrent table (recomputed with `wt.py`: 1.47 to 3.77), the RSS and MARGIN figures
  (`packet10.out`: binding 1.03 to 1.17, margined over RSS 1.16 to 1.32, largest 1.32, threads at
  most 0.02), the default-library ratios, and the twelve mutation rows.
- **The in-range rule.** It is applied uniformly. Every fitted cell is at least 1.35, the two
  listed checked cells below 1.32 are excluded, and the next checked cell is 1.33 (censored SDR).
  The rule rests on RSS measured at 20k and 100k only. At 5k the absolute sizes are small enough
  that this does not matter for a refusal.
- **Sum-of-peaks rows for the families not rerun concurrently.** Against parent traced plus the sum
  of per-worker peaks, which is at least the warm footprint, the term reads 1.21 to 1.75 for LTMLE,
  MTP, SDR MTP and the hazard families (`wt2.py`). The F 10 SDR and IPSI sum-of-peaks rows (0.88 to
  1.16) are superseded by the concurrent rows, and they are the reason for rev 10c.
- **Declarations.** Rev 10 runs were declared in `9f2c842c` (13:08, which includes `MARGIN = 1.35`
  and the witness fixtures) and `e3cc45c1` (14:24). Rev 10b was declared in `9f5a1104` (15:24) and
  rev 10c in `cb12c371` (15:49). All results were committed in `f4667a74` (16:09). `witness.py` was
  not changed after its declaration. The F 10 worker rows partly preceded the 10b declaration and
  are cited as its reason, which `runs.sh` says.
- **`k`.** The one-worker figure is the largest margined ratio over fitted and checked cells
  (3.30, 3.31). Below 5k, `c0` can make the ratio larger (`hazard_separable` `c0` is 15.6 MB). The
  out-of-range clause covers n < 5k once n is in the predicate (finding 4). The 2k witnesses read
  at most 2.12.
- **Placement.** The guard still runs after the other preflights (follower masks, `path_slots` on
  policy path fits), which allocate in proportion to n before it. Rev 8 decided this placement, and
  both earlier reviews accepted it. The masks are boolean and small beside a draw.
- **Separable wiring and the mixed-node fix** in `58f239d` are as the plan says. A mixed panel
  reaches the `_continuous` family through `node_kind`.
