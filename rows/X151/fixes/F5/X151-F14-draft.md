# X151-F14 (draft) An unclustered ATT reads `supported` and covers 0.83 when its control arm's weight `g/(1-g)` sits on a few dozen rows

Draft, 2026-12-09, from `plan-review-1.md` R6. It goes to
`external-review/library-audit-2026-12-06/findings/X151-F14.md` when the X151 thread files it; the
id is free on every branch as of this date.

- Severity: blocker (proposed). The evidence is a committed probe at R = 2,000, not a declared
  study; the coverage interval's lower end (0.806) lies far below the 0.92 floor of the bar stated
  in X151-F5, on a `supported` label and a short SE. Class: correctness, label.
- Root cause: the point ATT curve weights each control row by `g_n/(1-g_n)`, so the control arm's
  mass sits on the few controls in high-propensity regions. At D2's `iid_mix6` law (6 of 100
  clusters at g = 0.9, so about 12 controls carry weight 9), the control arm's Kish count of
  `g/(1-g)` on the true `g` is median 21.7 (p10 18.5, p90 25.4) over 2,000 draws; the treated
  arm's `1/g` count is 42.2. The mechanism is X151-F5's (shrunk `g_n`, second-order remainder,
  noisy variance on a row-sparse arm; `rows/X151/fixes/F5/plan.md` section 1), on the other arm.
  It is not the cluster rule: no `cluster=` is passed. The support match is `T02.binary`
  (`src/cleverly/_support_rows.py`), whose evidence has no row-sparse control arm.
- Promise broken: the `supported` label on the point ATT, which claims a calibrated interval for
  the composition (support row `T02.binary`).
- Observed (`rows/X151/fixes/F5/probes/uncl_att.py`, cleverly-tmle `cd198b3d`, 2026-12-09; D2's
  `iid_mix6` law, n = 2,000, binary outcome, D2's `LogisticRegression(C=1)` learners, default
  cross-fitted TMLE, no `id`, the library's shown interval; R = 2,000, about 8 CPU-minutes timed by the session (the script does not print it); output
  `probes/out/uncl_att.txt`; the per-replicate rows are not committed (`*.gz` is ignored) and the
  repro regenerates them):

  | estimand | coverage (exact 99%) | SE ratio (99% bootstrap) | bias | label, row |
  | --- | --- | --- | --- | --- |
  | ATT | 0.829 (0.806, 0.850) | 0.752 (0.724, 0.785) | +0.0019 | `supported`, `T02.binary`, 2000 of 2000 |
  | ATE | 0.930 (0.915, 0.944) | 0.912 (0.876, 0.953) | -0.0000 | same |
  | EY1 | 0.930 (0.914, 0.944) | 0.914 (0.876, 0.953) | -0.0000 | same |
  | EY0 | 0.939 (0.924, 0.952) | 0.958 (0.921, 0.998) | -0.0000 | same |

  The ATE and EY1 rows confirm X151-F5's unclustered claim on real unclustered fits; they stay
  under F5. The ATT is the new failure. The bias is small next to the SE, so the gap is the
  variance. The clustered ATT at the same law reads 0.742 (D2 today's rule, R = 4,000) and is
  labelled `experimental` (X151-F4).
- Not measured: the ATC, whose treated arm carries `(1-g)/g` and is row-sparse in the same law by
  symmetry with the ATE's treated arm. The fix counts it the same way (plan section 2), but no D3
  cell targets it; it is listed here so the filed finding does not claim it.
- Repro: `PYTHONPATH=<cleverly cd198b3d>/src OMP_NUM_THREADS=1 python
  rows/X151/fixes/F5/probes/uncl_att.py 2000 OUT.csv 4`, then `python uncl_att.py --read OUT.csv`. The
  read step prints the commit only when `CLEVERLY_COMMIT` is set (otherwise it prints `?` for the
  commit), and the script hard-codes the D2 law path
  `/home/user/cleverly-beta-plans/rows/X151/fixes/F1/d2`; edit that line in another checkout.
- Pinned commit: `cd198b3d` (branch `claude/project-thread-rnoq4v`: main plus the F1 `lead` rule;
  the lead does not touch unclustered fits).
- Disposition: X151, fix table with F5 (TRACKER row 1f proposed in the plan). Fix: plan F5
  (`rows/X151/fixes/F5/plan.md`): the arm-Kish floor counts the ATT control arm with `g/(1-g)`, so
  this fit reads `experimental` (`sparse_arm_plugin`); D3's ATT cells span the floor and the
  registered study `sparse-arm-support` carries ATT rows.
