# X171 findings review 2 (F7, F8)

2026-12-10, Opus 5.5 medium, fresh subagent (saved by the row thread; the reviewer could not write
files). It read both findings, the probes and their outputs, the audit README's severity table,
thresholds (section 4) and invariance list, and the cited code at 4b50873d. It ran nothing.

## X171-F7 (arm relabeling): confirmed, minor stands, with corrections

Evidence and root cause sound: `_longitudinal_nuisance.py:244` fills `A(s_{k-1})` with 0 at
`index == 0`; every intensity, the walk's slot designs and the continuation read it. Under
`A -> 1 - A` visit rows get `prev -> 1 - prev` but baseline rows keep 0; absorbing that needs a
`1{k > 0}` term that `k` and `s_k` cannot supply. The treatment model is invariant for
unpenalized members (`by_baseline`). p17 isolates the cause: initial gap 0.0092 without the
indicator, 7.5e-16 with it.

Corrections: the TR (`docs/technical-reference/continuous-time-longitudinal.md:55`, 175)
documents the 0 filler, so the defect is that the spec depends on the coding; `previous_treatment`
is a side mismatch nothing reads. One table row mixed p17 default (default tol) with p16 unpen
(1e-12). The lasso members stay slightly coding-dependent after the fix (standardized columns,
L1 penalty shifts).

Severity: minor by the table (no invariance row; no error against the truth shown; precedent
X156-F7), but a single n cannot tell an O_p(n^-1/2) gap from different limits.

Required:
1. Fix the table row (split p17 default from p16 unpen).
2. Cite TR lines 55 and 175 as the promise the fix changes; add them, the `history_restriction`
   strings (`_longitudinal_nuisance.py:78`, `longitudinal_result.py:121`), and the `design`,
   `treatment_design` and `by_baseline` docstrings to the fix's docs list.
3. Drop "or document one convention": the indicator is the fix.
4. Rerun the relabel pair at a second n (e.g. 2,400) and report the gap in SE units at both n;
   promote to major if gap/SE grows or the targeted gap does not shrink.
5. Witness without patched sklearn tolerances: initial estimates across the relabel pair at
   about 1e-10, targeted at a bound tied to the walk's `tol=`, unpenalized libraries,
   `cross_fit=False` or unit-keyed folds; mutation control (indicator removed) exceeds the bound.
6. State the lasso members' residual coding dependence, or leave the indicator and `b` columns
   unscaled and unpenalized so the default library is invariant too.
7. (optional) One treatment-model-only relabel check.

## X171-F8 (nuisance-phase memory): major confirmed on the 8 GB line only

Arithmetic and stop point check out (`default_cutoff` is the first call after `_fit_cap`); the
guard's streamed prediction bounds the measured addition at both cells.

The unit is wrong: the README counts copies of the largest design. The default treatment model's
`by_baseline(TX, b)` has `2(p + 4) + 1` columns over every visit row, about 2 frame units, so
9.1 frame copies are about 4.5 design copies, under the 8-copy line. Major holds on the 1M x 100
extrapolation (about 18 GB) alone; not a blocker. A two-point slope cannot show curvature
(per-cap fits, retained records, Cox models scale with event times), and R0 is measurable.

Required:
1. Restate the count in largest-design units; drop "above 8 design copies"; title "about 9
   frame-sized copies".
2. Measure R0 (100k x 100) with the same probe; refit the slope on three points; report the 1M
   figure as an extrapolation with its range.
3. Closing criterion: 1M x 100 extrapolation under 8 GB and R0 under 3 GB, same probe, at least
   three n.
4. Recalibrate the guard's nuisance-phase term in the same change; it must still bound the peak
   and not over-refuse.
5. (optional) Nuisance-phase wall time on a quiet machine. Attribution hints: `by_baseline`,
   `StandardScaler` copies in each lasso pipeline, per-fold `X[train]`/`X[rows]` copies
   (`longitudinal.py:1406-1446`).

## Remediation (row thread, 2026-12-10)

- F7: items 1-6 applied in the finding; item 4 run (`probes/p18_relabel_n.py`): gap/SE 0.048 at
  n = 600, 0.032 at n = 2,400 (initial 0.22, 0.09), so minor stands. Item 7 left to the minors PR.
- F8: items 1, 3, 4 applied; item 2 run: R0 adds 2.07 GB (2.57 GB peak, under 3 GB); three-point
  slope 10.0 frame units, 1M x 100 extrapolates to 18.6-20.2 GB; major on the 8 GB line. Item 5:
  the R0 nuisance phase took 4,025 s (recorded, not judged).
