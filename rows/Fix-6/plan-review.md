# Fix-6 plan review (rev 1.1)

Review model and effort per the project instructions, 2026-11-12, read-only, against cleverly-tmle
`1136744`. Citations and numbers spot-checked correct (canonical_drtmle.py:165/:381, multi-arm
:150/:269, stratified :198/:282-310, _support_rows.py:59-90/:1697/:1709-1749/:1880-1889,
stratified_drtmle_properties.py:115, drtmle_foldwise_properties.py:330-339, reduced.py:946-1003;
0.072/0.037 SD at R = 6,000; 0.156/0.400 at R = 4,400; multi-arm 0.060 at R = 3,600; pilot_b rows).
The 3,300-replication figure checks (R >= 3,284 by the delta method).

1. **Blocker.** §2.4 readings leave gaps: a slope interval faster than -1 (the pooled binary ladder
   read -1.32 [-1.76, -1.02]) or strictly between -1 and -1/2 fits no row. Read second order as
   upper end < -1/2; "contains -1/2" not shown; upper end >= 0 non-contracting. Rows below the
   resolution target are read on coverage and SE ratio only.
2. **Major.** D13 would license Wald intervals from a `reporting` record; the only reporting
   precedent licenses a point estimate (G50). Split the stratified primary into a gated record.
3. **Major.** The "2,400" budget cites the per-cell [0.93, 1.07] rule; these primaries are judged
   on the 0.8-1.2 SE-ratio margin. Name each row's rule, run the arm-pooled predictive rule over
   all estimands, record the result in the design test.
4. **Major.** Cite canonical-drtmle's pooled contraction ladder (tc -1.32, oc -0.92 [-1.53,
   -0.48]); its treatment_correct_n1500 rung is owned by RM18-boundary and stays; D01 names it.
5. **Major.** X8's acceptance is rewritten to fit an outcome. Put the new acceptance verbatim in
   the declaration before the run; justify why a pooled-only standing record is not an unfixed
   defect; state the disposition for D01-D03 (RM18/X8 are in FLAGGED_EXPERIMENTAL).
6. **Major.** (a) Multi-arm law is non-H1 (linear-remainder-audit.md:91): restrict the H1 claim,
   close the multi-arm cell empirically. (b) A first-order linear term shows as SE miscalibration,
   not slope -1/2: say the slope reads the bias rate only. (c) The sqrt(K) pilot check is mixture
   arithmetic (z_marg ~ sum sqrt(p_v) z_v ~ 0.27): present as an identity. D5's (g_0, V) argument
   is correct; no better correction found.
7. **Minor.** `summarize_contraction_properties` passes on slope upper < 0 for one parameter; unit
   S needs its own verdict function; declare each rung's level verdict budget.
8. **Minor.** Reuse `drtmle_foldwise.fit_cleverly(frame, scenario, Fit())`; do not add a keyword
   to `canonical_drtmle.fit_cleverly`.
9. **Minor.** The canonical stratified primary excludes the marginal (:214-218); adding it is a new
   row.
10. **Minor.** point_row cells are free strings; the toy-fit resolution test is the gate; assert
    the key matches; evidence lists drtmle-foldwise; D12 limit: no foldwise multi-arm
    outcome_correct cell.
11. **Minor.** Continue the X8 stream past r = 800; time an n = 8,000 foldwise fit in the pilot
    before choosing a cloud runner (~83 CPU-hours, ~21 h on four cores vs a 24 h limit).

Verdict: implement after fixes.

## Remediation (plan rev 2)

All eleven findings applied in `plan.md` rev 2: 1 (§2.4 table), 2 (four records, §5), 3 (§5 "The
rule each primary row is judged by"), 4 and 5 (D2 context, standing-record argument, verbatim
acceptances in D2 and D4, dispositions), 6 (§2.2, §2.3), 7 and 8 (§3), 9 (§5 unit S primary),
10 (§3 support rows, D6), 11 (§3 pairing, §5 where it runs). New open question Q5 on who rules the
acceptance rewrites.

## Second pass (rev 2)

Ten of eleven fixes confirmed (performance.py:198 SE-ratio sanity 0.8-1.2; four-record split;
fit reuse; stream continuation). New findings:

- R1 (major, blocking). The X8 acceptance let the marginal or `v1` drop out as "below target" if its
  realised half-width exceeded 0.25. Name both rows; a half-width above 0.25 reads `not resolved`.
- R2 (major). Both verbatim texts stated unmeasured results: delete X8's "smaller bias of the same
  sign"; make RM18's n = 1,500 clause conditional; n = 1,000 covers `treatment_correct` only.
- R3 (minor). D13 cited the reporting ladder as evidence; keep it out, add a limit line.
- R4 (minor). §4's mutation-control labels must match the §2.4 table.
- R5 (minor). §6 should point the X8 row at the D4 verbatim text.

Q5 ruling: the RM18 rewrite is sound and not gaming once R2 is applied; the X8 rewrite is sound once
R1 is closed (the old clause cannot be met because foldwise does not cover the stratified fit).
The design review checks the declaration carries both texts byte for byte.

Remediation (rev 2.1): R1 to R5 applied. With R1 closed, the review's only blocker is resolved and
the rest were wording fixes; implementation starts.

## Third pass (rev 2.2 and 2.3 rulings)

R-a sound (size the paired treatment_correct cell properly: R = 800 passes about half the time at
0.156 SD). R-b sound. R-c not acceptable: the sign clause bounds strata only one-sidedly, and
dropping `v1` after the pilot showed its unfavourable slope (-0.75 raw) looks like gaming; `v1` is
sizable at about 5,200 per outer rung under second-order planning (3,100 at the pilot's value).
R-d must be restricted to coverage and SE-ratio rows, exclude every row an acceptance text reads,
and name each row with a numeric threshold. The stratified both-correct marginal at 0.19 SD is a
diagnosis item. Rev 2.2 consistent with the rule. Verdict: proceed after fixes. Remediation: rev 2.4.
