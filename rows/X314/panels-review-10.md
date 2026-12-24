**Amend then implement.** 0 blockers, 1 major (design should-fix), 0 minors. No launch clearance.

Plans `d5d3a459e0c0..3a2111a5125c`, rev 10. Library `a0e7ec11fe2`. Static repeat on the changed panels and exposure decisions in [plan](plan.md), [frozen acceptance](frozen-acceptance.md) and [targeting evidence](targeting-evidence.md), against [review 3](independent-plan-review-3.md), chiefly #4. No fit, run, replay or assessment of a replacement implementation. Unchanged S masks and the individual historical study designs were outside this repeat.

| Claim | Check |
| --- | --- |
| Compare with today's default before S | Pass. Both `git merge-base a0e7ec11fe2 origin/main` and `git rev-parse origin/main` in the supplied library give `eccc61e254dc`. Keep D pinned. The earlier review reference is for reconciliation. L has no role on ordinary data. |
| Two automatic cells and three explicit cells | Pass. The M probe uses variance .36 + .16 + .09 = .61 and the stated fold seeds. Canonical W1 is symmetric and its sign flips with W2, hence EY0 = .5 and EY1 = [log(1+exp(2.2)) − log(1+exp(−1.8))]/4. The three regimes vary learner columns, with fixed folds and both guards. See `fit_probe.py:21–83`, `tests/studies/canonical_drtmle.py:44–59,238–254,303–398` and `evidence/seeds.py:25–39` at the specified harness. The latter allows indices beyond 799. |
| Availability and precision | Pass for a fixed regression check. Each of M1000, M2000 and each canonical regime requires all 800 pairs. Any new target loss fails, even if another key recovers. Missing D also stops judgment. The singleton mutation fails deterministically. For each cell a 1% independent loss risk is detected with probability 1−.99^800 > .9996. Identity on valid complete reports passing the absolute checks clears every paired gate jointly. No joint pass probability for a changed estimator follows. The M sizes share seeds. The conditional precision examples are consistent with the stated assumptions and do not size a registered study. |
| Historical exposure | Pass. `git diff 613d6582743 a0e7ec11fe2 -- tests/studies/evidence/registry.py` is empty. The selector at `estimators/_treatment_policy.py:52–76` exposes both settings. The two prefix losses of 18 and 20 independently exceed 8. Six does not decide the third cell. The R inputs and both failure audits depend on Python availability (`canonical_drtmle.py:470–496,560–595`). All 18 decisions stay open on the actual shipping diff. |
| Sequence | Pass. Only the outside diagnostic probe on a named pushed candidate precedes reader and launch clearance. Witnesses stay separate from the five new summaries. Full ordinary and canonical gates precede sparse acceptance. Neither diagnostic success nor panel passage releases the hold. |

## 1. Major — define the state for the two historical vetoes

[Frozen acceptance](frozen-acceptance.md) lines 70–87 require both tests on the same proposal and first-hit deletions. The candidate has a free endpoint, a box projection and a fraction of that projected segment. These give different counts. At the library pin, `fluctuation/_treatment_step.py:229–248` and `_treatment_fit.py:76–89` clip only to requested numeric bounds, with **no** clipping on auto. The group check reads the resulting probabilities. A new envelope contact is ambiguous under “active clipping.”

For example, take an automatic singleton with entry and current .01 and free increment log 4. Its free probability is .04/1.03, so the old ratio fires and the old clipping test does not. The projected endpoint is .03/1.02, so the ratio cannot fire there, while counting envelope projection as clipping would flag the opposite test. In fact all accepted group ratios are bounded by construction. A reader using those alone could silently erase the diagnostic.

Specify a separate hypothetical endpoint at each reached candidate update using the full free increment on its own rows, clipped only to the former explicit pair when present. Use that same vector for the fixed-entry group test and the old raw-versus-clipped indicator for the increment test. Record unevaluable states separately. Keep actual projected and accepted readings distinct. Count first-hit deletions only at decisions the old tests would have inspected, excluding internal rejected solver trials. Pin the example and its numeric counterpart in the reader. This changes diagnostic extraction before acceptance, with no change to the candidate, keys, margins or early availability probe.

## Response

| Finding | Decision | Specification |
| --- | --- | --- |
| 1 | Adopt | [Former-rule endpoint](frozen-acceptance.md#read-ordinary-and-explicit-fits-first), [targeting](targeting-repair.md) and plan §3 distinguish requested clipping and old group ratios from the projected and committed states. Pin both singleton examples on both routes, excluding unreached decisions from first hits. No candidate or threshold change. |
