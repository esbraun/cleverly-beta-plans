# X130 plan review 19 (rev 25)

**Verdict: revise.** No blockers. There are 3 majors, 2 minors and 3 nits. Phase 0 supports the
numbers rev 25 quotes. Each quoted figure matches `summary.txt`, and the P-mis and P-ins entry
holds on both laws. Three things are wrong or missing, though:

- The reasoning behind the change. The nominal-tool control (a) reports constant readings, so its
  fidelity verdict is fully determined by P-ok's direct simulation. Under the rule as coded, it
  fails P-ok's fidelity rule in all four law-and-`n` cells, L1 included. Rev 25's stated loss
  ("on L1, a tool that reports nominal readings would pass P-ok's fidelity rule") is false. The
  `1.5 delta` witness is the wrong criterion for this control, and the "narrow" 1.077 against
  1.075 does not matter.
- What phase 0 says about P-mem. P-mem sits inside its bands on L2, so the smoothing control
  cannot be read there.
- What phase 0 says about P-mis. Its bias on L2 at `n = 1000` (0.68 SD) is under half of L1's.
  Given the understatement the pilot measured, the separation rule, which is the merge condition,
  is at risk.

None of these needs a rerun.

I read rev 25 (`13deb546`) and its diff against rev 24, plus `progress.md`. I also read review 18
and its remediation: rev 21 adopted both findings, and the `_rows` wording and "at the final `b`"
are in place. Reviews 8 to 10 gave the witness's history (8 M3, 9 m3/m4, 10 M2/m3). From
`guide/`, I read `studies.md` ("Red cells", "Never game") and `process.md`. The data I read were
`/mnt/project-files/x130/phase0/` (`summary.txt` for both laws, `screen.jsonl`, the per-draw
`.jsonl` files, `phase0.py` and `brief.md`) and the study code in
`/mnt/project-files/x130/study-code/` (`fidelity`, `nominal_control`, `witness` and
`direct_status` in `_learner_assessment_rules.py`). I ran computations with cleverly-tmle
`claude/project-thread-2q1eja`'s `band_readings`. Reviewer: Opus plan review, 2026-11-30.

Counts: **0 blockers, 3 majors, 2 minors, 3 nits.**

## Checks that hold

Each figure rev 25 quotes, checked against `summary.txt` (estimate, 95% interval):

| claim (section 5, True status) | phase 0 | holds |
| --- | --- | --- |
| no failed draws | `failed: 0` in every job | yes |
| L2 screen failed at 0.4 (P-ok), passed at 0.5 | `screen.jsonl`: 0.4 `P-ok: false`, 0.5 all true | yes (nit N3 on why 0.4 failed) |
| P-ok inside its bands, both laws, both `n` | L1 1000: bias [-0.001, 0.027], ratio [1.034, 1.055], cov [0.946, 0.952]; L1 4000: [-0.020, 0.008], [0.968, 0.987], [0.933, 0.940]; L2 1000: [-0.024, 0.003], [1.066, 1.088], [0.946, 0.952]; L2 4000: [-0.013, 0.015], [0.980, 1.000], [0.932, 0.939] | yes |
| witness on L2 at 1000: 1.077 against 1.075, interval 1.066 to 1.088 | 1.0768 (1.0658 to 1.0878) | yes as a point value; the interval straddles 1.075 (M1) |
| L1 at 1000: bias 0.013, ratio 1.044 (1.034 to 1.055), coverage 0.949, each short of `1.5 delta` | 0.0132, 1.0441 (1.0336, 1.0548), 0.9487 | yes |
| at 4000 the witness falls short (ratio 0.977, 0.990) | 0.9774, 0.9899; coverage 0.936 on both laws is also short (0.0136 and 0.0142 against 0.024) | yes |
| P-mis and P-ins: 5% lower bound of the fail probability at least 0.95 | Not computed by phase 0 or by the study code (no function computes it). My computation: 1,000 repeats of 400 pairs per generator from each direct simulation, `band_readings` at the stopping truth variance. Both generators fail in 1.000 of repeats, and fail confidently in 1.000, in all eight P-mis and P-ins cells. True values: P-mis bias 1.62/2.80 SD (L1), 0.68/1.19 (L2); P-ins ratio 0.577/0.606 (L1), 0.569/0.582 (L2) | yes (m2: record it) |
| "every pipeline's entry holds on L2" | P-mem on L2 is inside all three bands at both `n` | formally yes; P-mem's role does not hold (M2) |

The retuning pilots also check out. Two folds give 1.146 (1.125 to 1.168), whose interval crosses
1.15. Three folds give 1.075 (1.042 to 1.110), a coin flip on the `1.5 delta` witness. Rev 25 is
right that neither is a clean P-ok on the `1.5 delta` criterion.

## Findings

### M1 (major). Control (a)'s fidelity verdict is fixed by phase 0, and it fails on L1 too; the witness is the wrong criterion

Location: section 5, True status, "Retuning P-ok for L1 was piloted"; cell 1, mutation control
(a).

Control (a) replaces each reading by its nominal value (`nominal_control`), so the fidelity error
is the same on every sample and generator: `e_k = nominal_k - true_k`. In `fidelity`,
`values.var(ddof=1)` is then 0, the scale is `truth_sd` alone, and the interval is
`e_k +- t(0.975, 79) tau_k`, with `t = 1.990`. Nothing in it depends on the plasmode runs. With
`tau_k` taken from the phase 0 intervals (bias 0.0071 SD; ratio 0.0050 to 0.0056; coverage 0.0016
to 0.0017):

| cell | reading | `e` | interval | `delta` | control (a) fails fidelity | `|e| >= delta` |
| --- | --- | --- | --- | --- | --- | --- |
| L1, 1000 | SE ratio | -0.0441 | [-0.0549, -0.0334] | 0.05 | yes | no |
| L1, 4000 | coverage | +0.0136 | [+0.0101, +0.0171] | 0.016 | yes | no |
| L2, 1000 | SE ratio | -0.0768 | [-0.0880, -0.0656] | 0.05 | yes, wholly outside | yes |
| L2, 4000 | coverage | +0.0142 | [+0.0107, +0.0177] | 0.016 | yes | no |

The other readings in each cell pass, so each row shows the reading that fails. Each verdict is
deterministic. It is also robust to how the declaration computes `tau`. The three thin cases need
only `tau` of at least 0.0030 (L1 ratio), 0.0012 (L1 coverage) and 0.0009 (L2 coverage), and the
measured values are about twice that. Three consequences follow.

1. **Rev 25's stated loss is false.** On L1 the nominal tool fails P-ok's fidelity rule at both
   `n` under the rule as coded. Review 8 M3 already gave the region where the nominal tool passes,
   `|e| <= delta - t tau`, which is about 0.039 for the SE ratio. L1's 0.044 lies outside it. The
   noisy version also fails: the plan's own operating characteristic fails a tool at mean error
   0.045 with probability 0.9. So "a tool that reports nominal readings would pass P-ok's fidelity
   rule" on L1 should not be in the plan, nor in the declaration it feeds.
2. **The real distinction is why the control fails, not whether it fails.** In three cells the
   nominal error is smaller than `delta`. There the control fails only because the truth's Monte
   Carlo term widens the interval past the `delta` edge. Those fails show the rule is not blind to
   a constant reading, but they are not evidence that the rule detects a tool that ignores P-ok's
   departure from nominal. A larger `R` for P-ok's truth would turn them into passes. Only on L2 at
   `n = 1000` does the nominal error itself exceed `delta`, and there it lies confidently outside
   (`|e| - t tau` = 0.066 > 0.05).
3. **The `1.5 delta` threshold is a proxy that no longer applies.** Review 8 asked for a reading
   "shown by direct simulation to move by at least `1.5 delta_k`", a margin for true values
   measured from 300 to 400 tuning draws. At `R = 20,000` the true value is known to about
   `+-0.011`, so the operative condition for control (a) can be computed exactly. "Holds
   narrowly, 1.077 against 1.075" is therefore not a reliability concern. On L2 at 1000, control
   (a) fails with certainty and its error lies about 4.8 `tau` beyond `delta`. Conversely, `witness()`
   tests the point value only, and its interval (1.066 to 1.088) straddles 1.075. A declaration
   that read the `1.5 delta` witness on intervals would find it not established. That is one more
   reason not to rest anything on it.

On the goalpost question: rev 25 does relabel cells after seeing data. It turns L1's control (a)
from a read entry condition into "printed and not read". That touches the "dropping or
relabelling cells" clause of `studies.md`'s "Never game", and it reverses review 10 m3's adopted
remediation (the witness as an entry condition at `n = 1000`). The relabel cannot make any cell
greener, because control (a)'s verdict is known now and is a fail everywhere. It is still
unnecessary, and its stated reason is wrong. Rev 25 does deserve credit for saying plainly that
the change came after phase 0.

Fix (no rerun):

- Replace the `1.5 delta` witness, for control (a), with the computation above. Recompute it in
  the declaration from P-ok's direct simulation and state the verdicts in the plan now.
- Keep control (a) read against P-ok's fidelity rule in every law-and-`n` cell (it must fail). On
  each cell, label whether the fail is a departure (`|e_k| - t tau_k > delta_k`: L2 at 1000 only)
  or rests on the truth's Monte Carlo term (the other three).
- Restate "What this loses" correctly: on L1 at both `n` and on L2 at 4000, P-ok's true readings
  lie within `delta` of nominal. There the fidelity rule cannot tell a tool that tracks P-ok's
  departure from one that reports nominal readings, beyond the truth-error margin. This is a
  property of P-ok on those laws, and the docs state it.
- Drop "the witness was declared as part of P-ok's entry condition" and the `n = 4000` fallback
  that is built on it. Remove `witness()` from the screen's successor logic, or redefine it as the
  departure test above.
- Optional and free: add a control (a') that adds `1.5 delta_k` to the real tool's readings on
  P-ok's samples. It keeps the tool's own between-sample scatter, so it measures the rule's power
  in every cell independently of how far P-ok departs from nominal. It must fail.

### M2 (major). P-mem is an adequate pipeline on L2, so the smoothing control cannot be read there

Location: section 5, True status ("every pipeline's entry holds on L2"); cell 1, "Control, the
smoothing reason"; the budget row for cell 1 (2 x 30 P-mem per law and `n`).

P-mem's direct simulation on L2 is inside all three bands at both `n`. At `n = 1000` the bias is
0.122 [0.078, 0.166], the ratio 0.947 [0.918, 0.976] and the coverage 0.919 [0.906, 0.931]. At
`n = 4000` the bias is 0.143 [0.099, 0.187], the ratio 0.916 [0.888, 0.944] and the coverage
0.911 [0.897, 0.923]. Its true status is therefore "pass", the opposite of its declared role as
"the memorizing pipeline", which fails. Under a perfect generator I resampled 400 pairs from
P-mem's direct simulation, 4,000 times, with `band_readings` at the stopping truth variance. One
generator passes 0.228 (`n = 1000`) and 0.084 (`n = 4000`) of the time. Both pass 0.052 and
0.007 of the time. Neither ever fails confidently, because the bias sits 0.06 to 0.08 SD inside
the edge, within one reading half-width.

The control requires P-mem's "agreement with P-mem's true status [to drop] by at least 0.2". On
L2, agreement with "pass" is about 0.05 and 0.01 even with a perfect generator, so a drop of 0.2
cannot occur. Exact copies would also flatter P-mem toward its true "pass", which raises
agreement rather than lowering it. On L2 the cell is red by construction, or it is read as
evidence against the memorization claim when it says nothing about it.

The control does hold on L1. P-mem fails there on bias (0.387 and 0.536 SD, wholly outside), and
under a perfect generator it fails both generators in 1.000 of repeats (confidently 0.90 and
1.00), so a drop is possible. Its true coverage on L1, though, sits on the band edge: 0.882
[0.867, 0.896] and 0.879 [0.863, 0.893]. The clause "the tool's coverage reading for P-mem rises
toward its band" is therefore weak on L1 too, since coverage is already at the edge.

Fix: before the declaration, state that the smoothing control is read on L1 only, because on L2
P-mem's true status is "pass" (give the figures above). Either drop P-mem from L2's cell 1, which
saves 2 x 30 x 2 x 400 fits at each of two `n` (96,000 fits, about a tenth of the study), or keep
it there as a printed adequate-pipeline reading with no rule. Restate the L1 claim on the bias
reading and the agreement drop, and keep the coverage rise as a printed reading, not part of the
claim. This is a scope consequence of the true status, fixed before any tool runs. It is not a
post-hoc relabel.

### M3 (major). L2's P-mis bias is less than half of L1's, which puts the separation rule (the merge condition) at risk; rev 25 does not record it

Location: section 5, True status (phase 0 results); cell 1, separation rule and the P-mis pilot
paragraph.

P-mis's true bias is 1.62 and 2.80 SD on L1, but 0.68 and 1.19 SD on L2. On L2 at `n = 1000`,
its other readings are close to their bands as well: SE ratio 0.974, coverage 0.872 against the
0.88 edge. The rev 12 pilot found that the plasmode reads P-mis's bias at roughly 0.15 to 0.35 of
its true value on L1: a mean of 0.24 (smooth) and 0.58 (rough) against 1.66, with a range of
-0.04 to 1.32 over 7 samples. If anything like that ratio carries over, P-mis's L2 bias reading
at `n = 1000` would centre near 0.1 to 0.25 SD. A confident fail needs the reading's lower bound
above 0.2, so the reading itself must be about 0.3 or more. Most L2 `n = 1000` samples would then
not fail confidently.

The separation rule needs at least 5 to 14 of 30 confident fails in each cell, and 105 of 120
pooled at `L = 0.8`. Even with 30 of 30 in every other cell, the pooled level part fails if L2 at
`n = 1000` gives fewer than 15 of 30. Under the rule's fail branch, "Part A does not merge with
the learned plasmode's docs claim". Eric chose `L = 0.8` from power curves over an unknown true
rate. Phase 0 is the first evidence that one of the four cells has a much weaker failure to
detect. The proportional-shrink model is a hypothesis from 7 samples on one law, not a rule.
Still, this is the same kind of "likely outcome recorded before tuning" that the plan already
writes for P-slow.

Fix: in the phase 0 results, record P-mis's L2 figures and the prediction with its uncertainty.
Run the rev 12 pilot's design on L2 at `n = 1000`: 7 P-mis samples, both generators at 400 draws.
That costs about 5,600 fits of a main-terms TMLE, well under a CPU-hour. If it predicts that the
level part will fail, put it to Eric before the declaration, as rev 17 did for drift. Do not
change L2 or `L` because of it (rev 25's own "L2 then leaves the study rather than its rules
changing" is the right principle). The decision needed is whether Part A runs as declared and
expects the fail branch.

### m1 (minor). "Control (a) must still fail the P-mis agreement rule" carries no information, by the plan's own logic for control (b)

Location: section 5, True status, last sentences of the retuning paragraph; cell 1, control (a).

Rev 25 says the nominal tool "is caught on L1" by the P-mis and P-ins agreement rules and the
separation rule. The P-mis agreement cells are expected to be red for the real tool: the plan
gives all four green with probability about 0.03 to 0.3. The plan already says that when the
agreement rule is red, control (b) "cannot separate the real tool from the mutated one; its
verdict is printed and is not read as support". The same applies to control (a) against P-mis
agreement. P-ins agreement and the separation rule do catch a fully nominal tool, and
deterministically: nominal intervals of the sample's own width sit inside every band, so P-ins
agreement is 0 of 30 and P-mis has no confident fails. They catch it only through the failing
pipelines, though. A tool that flattens adequate pipelines toward nominal but reads failing ones
correctly, the case review 8 M3 raised, is tested by P-ok's fidelity alone. M1 shows where that
test has teeth.

Fix: drop P-mis agreement from the list of rules said to catch control (a), or apply control (b)'s
"printed, not read as support when red" clause to it. Say that P-ins agreement and separation
catch a fully nominal tool and that P-ok fidelity is the only check against flattening adequate
pipelines.

### m2 (minor). Phase 0 supersedes figures the plan still quotes, and the entry computation for P-mis and P-ins is not recorded

Location: section 5, cell 1 (floor paragraph, pilot paragraph, false-alarm cap), cell 2, and
"Why P-ok's entry is not a tighter margin".

- P-ins's true SE ratio is quoted as 0.49 in three places: the floor paragraph, "against a true
  0.49" in the printed readings, and cell 2's "0.49 in tuning". Phase 0 gives 0.577 and 0.606 on
  L1. The pilot's P-ins reading of 0.67 to 0.71 is then much closer to the truth than "also
  understated" against 0.49 implies.
- P-mis is quoted at 1.66 and 2.78 SD. Phase 0 gives 1.62 and 2.80. The difference is small but
  should be stated.
- The false-alarm cap figures (`q_delta`, caps of 7, 10 and 13 at ratios 1.089 and 1.11) come
  from the tuning ratio. P-ok's L1 ratio is 1.044, and on L2 at 1000 it is 1.077.
- P-par's "1.07 to 1.08" sits beside phase 0's 1.048 (1.015 to 1.082) at `n = 1000`.
- The P-mis and P-ins entry rule ("5% lower bound of the fail probability at least 0.95") was not
  computed. It holds trivially (1.000 in my computation above), but rev 25 asserts it without
  saying how.

Fix: in the phase 0 paragraph, give the eight P-mis and P-ins true readings and the computed fail
probabilities (or state that the bootstrap will run in the declaration and that a perfect
generator fails every resample). Mark the tuning-era figures in cells 1 and 2 as superseded, or
replace them with phase 0's.

### N1 (nit). The screen's 300 draws are the first 300 of the full-`R` run

`run_job` resumes by job name, so the screen's draws 0 to 299 for `L2_c0.5_P-ok_n1000` are reused
in the 20,000. The fresh 19,700 alone give a ratio of 1.0767, against 1.0769 for the first 300,
so the selection has no visible effect. Say so in one sentence, since the slope was chosen on
those 300 draws.

### N2 (nit). `L2_c0.6_P-ok_n1000.jsonl` holds 29 draws that the plan does not mention

The screen loop does not stop at the first pass, and the run was cut off during slope 0.6. Those
29 draws are not used and are not a screen result. Note this so the declaration's provenance
does not read them as a third slope screened.

### N3 (nit). Slope 0.4 failed on the witness alone

At 0.4, P-ok's 300-draw readings were all inside their bands (bias 0.002, ratio 1.055, coverage
0.950). The screen rejected it only because 1.055 fell short of 1.075. By M1's criterion,
`|e| - t tau > delta`, slope 0.4 would probably have carried control (a) as well. Its 300-draw
point is 0.055 from nominal, but that figure is too noisy to say. Nothing needs rerunning, since
the screen was declared on the `1.5 delta` witness and 0.5 passed it. The phase 0 paragraph
should say why 0.4 failed, because the reason is the same quantity rev 25 then demotes.

## Options for P-ok (question 3)

- **Exact computation (M1), free.** The control (a) verdicts are computed from the existing
  phase 0 files and are deterministic. This is the recommended option.
- **Three folds on both laws.** P-ok's direct simulation would rerun at `R = 20,000` in four
  law-and-`n` cells, which is 80,000 fits. At the brief's 1.0 s and 2.1 s per fit, scaled by
  about 0.6 to 0.7 for fewer folds, that is roughly 25 to 45 CPU-h. `q_delta`, the caps and the
  smoke would also be recomputed. The payoff is uncertain. On L1 at 1000 the pilot puts the
  three-fold ratio at 1.075 (1.042 to 1.110), so `|e| >= delta` holds with probability about 0.9
  and `1.5 delta` about half the time. At 4000 it is unlikely to help. On L2, fewer folds would
  push a ratio already at 1.077 toward the 1.15 edge and put P-ok's own entry at risk. It is not
  worth it.
- **Three folds on L1 only.** This costs about 15 to 20 CPU-h (both `n`, since P-ok is one
  pipeline across `n`) and makes P-ok a different pipeline on the two laws. It is not
  recommended.
- **A different witness.** The constant-offset control (a') in M1 is free and reads the rule's
  power in every cell. P-par is no help: its ratio is 1.048 on L1 and it is not read in cell 1.

## Commands

```
cd /home/user/cleverly-beta-plans
git show HEAD -- rows/X130/plan.md rows/X130/progress.md
cat /mnt/project-files/x130/phase0/out-L1/summary.txt /mnt/project-files/x130/phase0/out-L2/summary.txt
cat /mnt/project-files/x130/phase0/out-L2/screen.jsonl
sed -n 74,91p /mnt/project-files/x130/study-code/_learner_assessment_rules.py    # fidelity: var(ddof=1)/O + truth_sd^2
sed -n 202,212p /mnt/project-files/x130/study-code/_learner_assessment_rules.py  # nominal_control
# control (a): e = nominal - true, tau = (upper - lower)/(2*1.96), interval e +- 1.990*tau, against delta
python3 nom.py out-L1/summary.txt out-L2/summary.txt
# perfect-generator fail and pass probabilities: 400 pairs per generator resampled from each
# direct simulation, band_readings at truth variance 0.1 sd^2/400 (1,000 to 4,000 repeats)
cd /home/user/cleverly-tmle && PYTHONPATH=. .venv/bin/python failp.py; PYTHONPATH=. .venv/bin/python mem.py
# screen draw reuse: SE ratio of draws < 300 against draws >= 300 in L2_c0.5_P-ok_n1000.jsonl
```

## Remediation (rev 26)

| finding | action |
| --- | --- |
| M1 | Adopted. The `1.5 delta` witness is withdrawn; True status computes control (a)'s fidelity verdict in all four cells (it fails everywhere), labels each a departure (L2 at `n = 1000`) or a Monte Carlo fail, restates what P-ok's closeness to nominal loses, and keeps control (a) read in every cell. Control (a') (real readings shifted by `1.5 delta_k`) is added. Rev 25's L1 relabel is reverted. |
| M2 | Adopted. The smoothing control is read on L1 only; on L2, P-mem's samples are printed as an adequate pipeline's with no rule; on L1 the claim rests on bias and the agreement drop, with coverage printed. |
| M3 | Adopted. The pilot design was run on L2 (12 samples): P-mis failed confidently on 1 of 8 at `n = 1000` and 1 of 4 at `n = 4000`. The prediction (the separation rule fails) is recorded in cell 1 and goes to Eric before the declaration; neither L2 nor `L` changes. |
| m1 | Adopted. Control (a)'s P-mis agreement verdict is printed only; it must fail P-ins agreement and P-ok fidelity. |
| m2 | Adopted. P-mis, P-ins, P-par and the false-alarm cap figures are updated to phase 0, and the P-mis and P-ins entry computation is recorded with its method. |
| N1 | Adopted: the screen's 300 draws and the fresh 19,700's ratio are stated. |
| N2 | Adopted: the slope-0.6 remnant is named and not read. |
| N3 | Adopted: slope 0.4 failed on the withdrawn point check alone, with every band held. |
