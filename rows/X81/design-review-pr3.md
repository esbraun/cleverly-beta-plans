# X81 PR 3 design review: `adaptive-iptw-repeats` and the sizing change

Scope: PR 3 on cleverly-tmle `claude/x81-pr3` at b51c69c97 (the repeated-splits fit, the study
module, the sizing module `tests/studies/adaptive_iptw_repeats_sizing.py` and the design test),
and plan rev 5.3 5.1, the budget and section 8, where stage 2 grew from 8,000 to 20,000 frames
after the declared criterion failed for the flat truth on the study's own seeds.

**Verdict: no blockers.** The criterion and the sizeable window are unchanged, and the change to
20,000 frames holds on fresh seeds. The findings below are code fixes on PR 3 and plan wording.

## The sizing change

- **The prototype's 0.039 was a lucky draw that the plan selected: no modelling finding.** The
  module and `rows/X81/proto/rem3_sizing_design.py` agree on the truth samplers, the stage noise,
  the paired noise, the duplicate check, the procedure and the sizeable flag. The prototype's
  0.039 is about 15 events among about 386 sizeable runs, where the module's 0.075 expects about
  29, some 2.7 SD low. The plan chose 4,000 then 8,000 as the only pair of a table of 500-run
  estimates that met the criterion, which selects for such a draw. Plan: say so.
- **20,000 is not tuned to its own seeds: no finding.** Rerun on unused flat seeds 9100 to 9103
  (1,000 runs each): at 8,000 frames 58 of 775 sizeable runs end with no R (0.075), at 20,000 28
  of 775 (0.036). This agrees with the module's 0.075 and 0.0345.
- **Plan: record which stage-2 counts were tried.** 12,000 (0.057) and 16,000 (0.046, no margin)
  on the same truths, then 20,000, the first count that passes with margin. No others were tried.
- **Plan: the two stresses belong to the prototype.** Twice the paired SD, and a -0.005 shift in
  the lowest cell, were measured only at 4,000 then 8,000 on the prototype's stream. The module
  does not implement them at 20,000. Label them so, or drop them.
- **Plan: the duplicate check is overstated.** `duplicate_check` reads only the seven
  representatives, so it never sees the duplicate rows. The sentence that it "fails only when
  the duplicates' correlation makes the 7-cell product too optimistic" claims more than it
  computes. Reword to what it computes.
- **Plan and code: the P95 budget at both stages.** The plan gives 120 CPU-h at stage 1 alone.
  With stage 2 it is 1.5 × (57.47 + 66.95 + 2.99), about 192 CPU-h. State both and assert both.

## The code

- **`declare()` and a partial stage 2.** A set of stage-2 frames that is present only in part
  must raise in `declare()`. Add a test.
- **Pin the binding truth's runs.** The design test should pin the first runs of the flat
  truth's shard 0, the truth that binds the criterion.
- **`_would_build_band`.** The hook should follow the estimated-weights predicate.
- **Convergence columns.** The sizing rows should keep the gate's convergence columns.

## Disposition

| finding | kind | disposition |
| --- | --- | --- |
| prototype 0.039 a selected lucky draw | plan | adopted in rev 5.3 (5.1 "Frame counts and operating characteristics") |
| fresh-seed rerun 0.075 / 0.036 | plan | adopted in rev 5.3 (same paragraph) |
| stage-2 counts tried | plan | adopted in rev 5.3 (same paragraph) |
| stresses are the prototype's | plan | adopted in rev 5.3 (labelled as measured at 4,000 then 8,000 on the prototype's stream) |
| duplicate check wording | plan | adopted in rev 5.3 (5.1 "The check") |
| P95 budget at both stages | plan and code | adopted in rev 5.3 (5.1 "Budget": 120 and 192); assertion fixed on claude/x81-pr3 (e739fdf6d) |
| partial stage 2 in `declare()` | code | fixed on claude/x81-pr3 (e739fdf6d) |
| flat shard 0 pinned | code | fixed on claude/x81-pr3 (e739fdf6d) |
| `_would_build_band` predicate | code | premise did not hold (`estimated_weight_plugin` supplies inference); the hook now reads the construction site's `supplies_inference` predicate, pinned by a test (e739fdf6d) |
| convergence columns | code | fixed on claude/x81-pr3 (e739fdf6d) |

Next (plan section 8): sizing stage 1 on four cloud runners.
