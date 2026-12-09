# X165-F10 design review 3 (Opus, medium), head 728511fa

Verdict: NOT READY TO RUN. One major remains (S5): the sizing ignores the declared top-up, so a likely
pilot (r04 arms pooled at 0.935-0.94) returns `review` as a "confirmed departure". Fix S5 (cheap), then run.
Every finding from review 2 is fixed. The control flow is correct end to end (probe below).
Targeted tests: 24 passed (`-k "not thick and not mutation"`).
Probes: /tmp/x165-f10-designreview3/{alpha.py,sizing.py,sizing2.py,probe/flow.py}.

## Review-2 findings, confirmed (tests/studies/snmm_cell_floor.py = decl, snmm_cell_floor_run.py = run)
- S1 fixed. Pooling is per (arm, law): law_arm_pool (decl ~1172) and predictive_family_pass (~1191).
  `review` fires when the pilot is precise and no R reaches 0.95 (sizing, ~1255). sizing.json gets
  family_pass, at_target_family_pass and groups. The heterogeneous-pilot test is at test:120-139.
- S2 fixed. Three outcomes: cell_status (decl 926-948), band_status (951), chosen_floor (960, which never
  advances past an unresolved band), decisive_unresolved (980), top_up (run, TOPUP_SEED, own draws, pooled).
- S3 fixed. THICK_N 200k, D=4, arms glm_k1 and spline_k2, the reading is mean z * sqrt(2000/n), and the
  limit 0.229 is computed correctly (decl 278-290, 1322-1336). The mutation runs at the same settings.
- S4 fixed. The failure share is inside cell_status (decl 941-943), so a failure share in [5,10) moves K
  to 6 and does not send the plan to review. failures() is gated from the chosen floor (run failures()).
- Item 1 fixed: refusal_bounds (decl ~1063), and refusal_share is in screened_below/confirmed.
- Item 3 fixed: tune_choice maximizes the admitted yield with no 0.55 constraint (decl 741-766).
- Item 6 fixed: sizing.json writes no NaN.
- Item 7 fixed: confirm_order takes the lowest arm per unit (decl ~1031), with a Bonferroni level of
  1 - 0.01/12 (decl 576-577).
- Minor fixed: boundary reps are credited nowhere (kept_rows decl 840-842), and lower_share left cell_status.
- M5 fixed: the resume key hashes untracked bytes and records library versions (run _tree_state, _libraries).

## Major
S5. The sizing targets the first-read pass, but the rule has a top-up, so `review` mislabels calibrated arms.
- pooled_replicates and predictive_pass use cell_pass_probability, which is the first read only. The real
  decision is the two-look final pass (cell_outcome_probabilities).
- Probe (sizing2.py), 240 cells x 400 pilot kept:
  - every cell at 0.95 sizes at 4,000; at 0.945, 8,400; at 0.94 or 0.935, `review`.
  - only r04 arms at 0.94 (the rest 0.95): `review`. At 0.945: 6,000.
- With the top-up the final pass is 1.000 at true 0.94 and 0.999 at 0.935, already at R = 2,800.
  At 0.93 it is 0.903 (R = 2,800) and 0.940 (R = 4,000).
- Review 1's probes put r04 [5,10) shipped coverage at 0.93-0.935. So the likely pilot halts the plan
  before the primary, and calls an in-band arm a "confirmed departure".
- Fix:
  1. In predictive_pass, use cell_outcome_probabilities(R, TOPUP_KEPT, v)["pass_final"]. Cache it on a
     coverage grid of 0.0005, since it convolves.
  2. Floor R at at_target_replicates (2,800), so the top-up stays an exception.
  3. Write the expected count of topped-up cells and their CPU-h into sizing.json.
  4. Redefine `review` as the guide's "confirmed departure": a precise pilot with some (arm, law) pooled
     99% interval wholly outside [0.92, 0.98], or no R <= cap reaching 0.95 on the final pass.
  5. The S1(d) test (test:120-139) passes today only because the first-read sizing is inflated.
     Pooling cannot see one cell at 0.93 among seven at 0.9525: that group pools to 0.9497. The true
     family final pass with one such cell per arm is about 0.60 at 2,800 and 0.73 at 4,000.
     Keep the test as a statement of that blindness. Assert on the recorded per-cell plug-in final pass
     (run with heterogeneous per-cell data), or drop the <= 2,800 assertion and state the limit in the
     declaration.

## Judgments
(a) Top-up as a second look: accept it, but fix the framing. No alpha spending is needed.
- 0.925 lies inside [0.92, 0.98], so passing it is correct, not a false pass. The rise from 0.08 to 0.30
  is power, which the top-up exists to buy.
- The error that matters is at the edges, and it moves from 0.0049 to 0.0088 at 0.92 (and likewise at 0.98).
  At 0.915 it is 0.0001 either way.
- Options computed (alpha.py; R = 4,000, top-up 8,000). Each line gives the false pass at 0.92, then the
  final pass and the final unresolved at 0.93:
  - as declared (0.99 at both reads): 0.0088; 0.940 / 0.054.
  - top-up read at 0.998: 0.0056; 0.860 / 0.133.
  - both reads at 0.995 (Pocock-like): 0.0045; 0.911 / 0.083.
- Recommendation: keep 0.99 at both reads. State the per-cell edge error as 0.009 against a single-look
  0.005; it is below 0.01. Delete "false pass at 0.925" (decl 127-129).
- Adjusting the level trades a 0.004 edge error for 3-8 points more review risk at 0.93, which is the
  likely regime. The plan owner may choose 0.995/0.995 if the 0.005 per-cell edge error is a hard
  requirement.

(b) Sizing at about 4,000: implemented correctly for what it computes.
- Pooled SD at 3,200 kept is 0.0039. Treating cells as independent within a group is slightly
  conservative: 0.952 against 0.956 with E[p^8] at 4,000. Negligible.
- But it is over-conservative because it ignores the top-up (S5). Sized on the final pass, a calibrated
  pilot sizes at the 2,800 floor, and the budget falls from 71 to 50 CPU-h.

(c) THICK_CHOICE product -3: fine.
- The gate tests specification (A2's logit linear in A1V and L2 for both learner classes). That bias does
  not depend on c: GLM is correctly specified at every c, and a cubic B-spline with linear extrapolation
  spans the linear L2 term.
- At c = -3 the A1V = 1 cell is about 2% of 200k rows, so it is thick.
- It does not test small-cell behavior at the study's operating c (about -5 to -7). That is the study's
  object, not the gate's. The hidden-A1V confounding strengthens as c grows more negative, so -3 is a
  fair, slightly weaker mutation setting. No change.

(d) The end-to-end control flow is correct. Add a design test.
- probe/flow.py monkeypatches run.draw_cells (fabricated reps in the lower half, with exact hit counts
  and data_error rows) and study.cell_reading (CP only). It drives run.main(["primary", --smoke, ...])
  on r04 at n = 500 in 7 scenarios. Every one gives the expected decision:
  - A: band 5 unresolved, top-up passes. K = 5, confirms on [2.5,5). Topped kept = 10,000.
  - B: band 5 fail+unresolved, band 6 unresolved and stays so. (None, "6-12"), review. The band-5
    unresolved cell is not topped.
  - C: band 5 fails, band 8 unresolved then passes. K = 6. The second primary call adds [3,6). The
    topped reading survives the redraw's _combine. Confirms on [3,6).
  - D: failure share 2% in band 10. No candidate passes.
  - E: failure share 2% in band 5 only. K = 6, so the bound gates only bands >= K.
  - F: K = 5, confirmation reads 0.95. "no [K/2,K) cell reads below nominal".
  - G: only band 10 passes after its top-up. K = 10 review; the screen reads family [5,10) cells.
- Runtime is 21 s for 7 scenarios at R = 2,000. A design test of A, B, C and E at R = 1,200, with
  study.TOPUP_KEPT monkeypatched to 2,000 and the confirm at 3,000, should take under 5 s. It covers glue
  no test reaches: decisive_unresolved -> top_up -> _combine -> chosen_floor -> boundary redraw ->
  confirm_order -> returns_to_review.

## Minor (5)
1. A capped (short) top-up reads FAIL (cell_status kept < target) and can move K. It should read
   UNRESOLVED and return the plan to review, as the primary's cap is a cost failure, not evidence.
2. Declaration typo, decl 187: "design testnever".
3. At K = 10 the boundary screen reads the family [5,10) cells at R, with credited reps included, not a
   600-kept own screen. It is harmless (K = 10 returns to review anyway), but state it.
4. The floor redraw overwrites cells.csv. First-read cell statuses survive only as band statuses in
   decision.json. Write cells_first.csv.
5. predictive_family_pass uses (E p)^cells per group, not E[p^cells]. It is conservative by about 0.004;
   state it or switch to E[p^8].
