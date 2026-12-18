# X141 part 2: C1 equivalence results

The C1 hook (`tests/canonical/riesz_equivalence.py`, cleverly-tmle 69ac9df02b, design
[c1-design.md](c1-design.md), brief [brief-c1.md](brief-c1.md)) fits every key of the four Riesz
studies with replicate below 400 through the streamed solver and through main's dense solver,
and judges each key by the declared rule. Both runners are done.

## Runner B: riesz_point, riesz_regimen, riesz_weak_overlap

Records: plans branch `claude/x141-p2-c1-B` at f6e9272f, `rows/X141/p2/c1/B/`, 4 cores. The
mutation control caught every arm on both keys before the first key of each study. No crashes.

| study | keys | direct keys | off the declared rule | compared row values | readout over 1e-10 |
| --- | --- | --- | --- | --- | --- |
| riesz_point | 2,800 | 2,000 | 0 | 118,400 (worst 2.8e-14) | 0 |
| riesz_regimen | 2,400 | 1,200 | 1 | 43,200 | 8 (one key) |
| riesz_weak_overlap | 1,600 | 1,200 | 5 | 4,800 | 2 (one key) |

### The six keys off the declared rule

Under the declared rule C1 fails on these six keys. The declared rule measures rounding with
two reference reorderings of main's dense solver (`permuted`, one fixed seed; `reversed`).
Five of the six keys are in `reported/severe_n2000`,
where 39 of 400 keys have an inner-fold coordinate-descent solve that stops at its sweep limit
(`selection_converged=False`). Such a solve's held-out loss is the iterate at the sweep limit, so
it moves with the rounding of the Gram, and two reorderings undersample that.

`settle/settle.py` refits each of the six keys with 16 reorderings of main's dense solver
(the declared seed and seeds 1 to 15, plus `reversed`) and applies the same rule against the
union of their discrete differences and the largest of their gaps. Outputs: `settle/*.json`.
This wider reference was chosen after the failures were seen, so it is an amendment of the
rule, not the declared rule; the held-out confirmation below tests it on keys it has not seen.

Why the evidence reads as rounding of unconverged solves rather than a defect:

- Base rate: in `severe_n2000` streamed flips a discrete item in 7 of the 39 keys with a solve
  at its sweep limit (50, 63, 88, 219, 301, 308, 399), and the two declared references flip one
  in 8.
- In 23 of those 39 keys streamed's loss gap to dense is at most 3e-11, and in 8 of them
  (29, 69, 164, 291, 325, 337, 338, 392) the declared references themselves move by O(1). A
  defect in the sweeps or update order of unconverged solves would show O(1) gaps on most keys.
- riesz_direct has 91 keys with a solve at its sweep limit; all match under the declared rule.
- Streamed lands on outcomes the references reach: its loss gaps equal a reference
  reordering's to about 1e-10 on reps 63, 219, 308 and 88.

| key | streamed against dense | main's solver against itself (16 reorderings) | with 16 references |
| --- | --- | --- | --- |
| regimen ladder_n1000 rep 176 (no solve at its sweep limit) | normalized loss gap 4.36e-12, 4.36x the 1e-12 floor (the declared reference was 7.1e-13); `small` 4.74x; nothing discrete | loss gaps up to 1.8e-12 normalized | matches |
| severe rep 63 | `selection_converged` flips in call 1; loss gap 3.35e-2 | 2 of 16 flip the same item with loss gap 3.3e-2 | matches |
| severe rep 219 | flips in calls 3 and 8; loss gap 0.548 | 10 of 16 flip (calls 3, 4, 6, 8), with loss gaps 0.281 or 0.548 | matches |
| severe rep 308 | flips in call 3; loss gap 8.07e-2 | 1 of 16 flips the same item, loss gap 8.1e-2 | matches |
| severe rep 50 | flips in call 0; loss gap 0.204 | 4 of 16 flip it, loss gaps 7.0e-2 to 7.7e-2 | matches by the factor only: 0.204 is outside the references' spread, at 2.66x their largest gap, inside the 4x allowance; `small` lands on reordering 1's 7.03e-2 exactly |
| severe rep 88 | `c1` differs in call 6, flip in call 9; estimate 0.193529 against 0.193386 | 13 of 16 reorderings choose the same `c1` as streamed and give its estimate 0.193529 to 1e-14 | matches |

In every key the final estimates of streamed and dense agree to 1e-14 except rep 88, where the
declared dense run is the minority outcome of main's own solver. Every discrete difference is
an inner-fold selection solve's `selection_converged` or the `c1` it chose.

### Readout against the committed artifacts

The ten readout values over 1e-10 are two keys, both with a solve at its sweep limit:
regimen `ladder_n1000` rep 194 (cells D-both and D-Qwrong; committed std_error 4.06 and 0.56
against 0.024 and 0.024 from streamed) and weak_overlap `severe_n2000` rep 88 (above). In both,
the declared dense run reproduces the committed rows: streamed's gaps to dense (rep 194
std_error 0.798, estimate 1.7e-2; rep 88 1.19e-4 and 8.4e-2) equal its readout gaps. In both,
dense is the minority outcome of main's own solver: on rep 194 both declared references flip
the same `c1` choices (calls 4 and 64) as streamed, which settles the key under the declared
rule, and on rep 88 13 of 16 reorderings agree with streamed. No other committed row moved.

## Runner A: riesz_direct

Records: plans branch `claude/x141-p2-c1-A` at 127c9929, `rows/X141/p2/c1/A/riesz_direct/`, 4
cores, one container, no restart. The control caught every arm before the first key.

| keys | direct keys | match | crashed | suspects | settled or near ties | readout compared | readout over 1e-10 |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 5,600 | 5,600 | 5,600 | 0 | 0 | 0 | 24,000 | 19,055 (worst 3.6e-2) |

Every key matches main's dense solver under the declared rule, with no settling.

The seam is not involved: no key settled anything, so main's dense solver on runner A sits off
the committed rows exactly as streamed does. The cause is a change on main after the artifacts
(commit 9df2077eea, 12-01): cleverly-tmle #1052 (X155-F3, 12-07) changed the inner-fold seed of
each member from `default_rng([seed, fold, member])` to `default_rng([seed, fold])`, so every
member now shares member 0's inner folds (a trailing 0 in the seed list draws the same stream).
Members 1 and later moved; #1052 was merged as seeding-only ("study moved: none"). A
first-parent bisect of main on `root_n_and_efficiency/dl_point_n1000` replicate 1 finds its
merge 7d1ef555a6 as the first commit whose D-sieve estimate leaves the committed 0.163141; main
at f496e7150e gives 0.175943434, equal to streamed's to 1e-15.

Values over, of estimate and std_error: the D-sieve and R-additive cells, most of their values;
`C-invalid_ate_n4000__plugin_only_control` 800 of 800; primary `dl_point_n4000` 794 of 800;
`D-appendix` 126 of 2,400 (96 at n = 1,000, 30 at n = 2,000, none at 4,000); `C-fixed` (fixed
penalty, no inner folds) none. The D-appendix values are not traced key by key; the rule above
covers them, because dense reproduces them. Under the project rule that seeding-only changes never
trigger study reruns, the coordinator confirmed (12-18) that `riesz_direct`, `riesz_point` and
`riesz_weak_overlap` stay as committed and are not regenerated; C1's baseline is main's dense
solver after #1052, not the committed rows.

## Held-out confirmation of the amended rule (declared before it runs)

`confirm/confirm.py` at cleverly-tmle 69ac9df02b runs the control, then judges 600 keys not
used above by the declared rule: weak_overlap `reported/severe_n2000` replicates 400 to 799
and regimen `regimen_bias/ladder_n1000` replicates 400 to 599. Each key off the declared rule
is refitted against `dense`, `reversed` and the 16 reorderings, and judged by the same compare
and factor against their union. Pass: all 600 keys recorded, no crash, and every key matches
under the declared rule or the amended one. Fail: any key off both. A failure is reported as
is and investigated as a defect suspect; the rule is not widened again.

## Held-out confirmation: result

Records: `c1/confirm/out/` (from plans branch `claude/x141-p2-c1-confirm` at b9168506), 4 cores,
one worker restart that the run survived; the control caught every arm first.

| keys | crashed | declared rule | solves at the sweep limit | amended rule run | amended match | failed |
| --- | --- | --- | --- | --- | --- | --- |
| 600 | 0 | 594 | 28 keys | 6 | 5 | 1 |

The confirmation fails its declared pass rule on one key: weak_overlap `severe_n2000`
replicate 604. Streamed reports `selection_converged=False` in seam call 9, where dense and all
17 references report `True`; the chosen `c1` (1.25) is the same in every pipeline, and the rows
agree to 1.1e-15 (estimate 0.216752 for the direct arm). Two outputs do differ: streamed's
held-out loss gap is 0.0599 (inside the 16 reorderings' 0.150, so only the discrete flag
fails), and streamed raises the penalty search's "reached 10,000 sweeps" `ConvergenceWarning`
(`direct.py`), which dense does not. As declared, it was investigated as a
defect suspect (`c1/confirm/investigate/`):

- In call 9 two inner-fold solves (the third inner fold, the two smallest penalties) stop at
  10,000 sweeps in streamed; dense finishes them in one sweep through the active-set step.
- Their Gram (33 columns) is singular: smallest eigenvalue -2.8e-16 in dense and +4.2e-16 in
  streamed, next 6.3e-5. The inputs differ by 1.0e-15 relative (the Gram) and 7.0e-15 (the
  moment); penalties are equal. Streamed's Gram is symmetric to 2.2e-16, dense's exactly.
- Refitting the first of the two solves on dense's inputs plus symmetric noise of that 1e-15
  size leaves it at the sweep limit in 2 of 200 draws (1 of 200 on streamed's inputs); the
  second, warm-started from the first, in 5 and 7 of 200 (`perturb604.py`, which perturbs the
  Gram only).
- What tips this key is the asymmetry (`sym.py` and `sym.txt`, from the review). Every streamed
  Gram is symmetric only to 5.6e-17 to 2.2e-16, because `_moments.py` `training()` divides by
  the column scales in two steps, which round G_ij and G_ji differently. Making streamed's Gram
  symmetric, with nothing else changed, lets both solves finish in one sweep; dense's Gram with
  streamed's moment also finishes. The asymmetry does not raise the rate, though. Over 1,000
  draws of symmetric noise the solves stop at the limit in 12 and 29 draws on dense's inputs,
  16 and 39 with streamed's antisymmetric part added, and 16 and 38 on the symmetrized streamed
  Gram (Fisher p about 0.4 and 0.2). It acts as one more rounding-sized perturbation of a solve
  whose convergence is a matter of chance on this Gram, and main's own solver stops at the
  limit under such changes at about the rate streamed hit it.
- The same mechanism (a singular inner-fold Gram whose active-set step is accepted or not at
  rounding) is behind call 4 of this key, where streamed, `small` and dense all stop at the
  limit on one solve and streamed on a second.

Finding: no defect. The flag `selection_converged` of an inner-fold search on a singular Gram is
not reproducible under rounding in either solver. The flag itself does not move `rho`
(DirectFit docstring: only the outer solve gives it). The unconverged inner solve's held-out
loss does enter the penalty search's totals, so the same event can move the chosen penalty and
the estimate, as on first-round rep 88; on rep 604 it moved neither. Held-out rep 761 is a
second flip of the same kind (call 5) that the amended rule settled.

## Verdict

C1 does not pass as declared: the declared rule fails on six keys of the first runs, and the
amended rule fails on one of the 600 held-out keys. Six of these seven keys were traced to
inner-fold solves that stop at, or just clear, their sweep limit (a singular Gram shown on rep
604), whose outcome main's dense solver also changes under reordering or rounding-sized noise; the seventh (regimen rep 176) is a held-out loss gap of 4.36 times the
1e-12 floor with nothing discrete, as are the held-out regimen keys 404 and 417 that the
amended rule settled. In six of them the final estimates agree to 1e-14; in the seventh (rep
88) they differ because the declared dense run is main's minority outcome. Every other key
matches: 9,994 of the 10,000 direct keys of the first round under the declared rule, and 599 of
the 600 held-out keys under the declared or amended rule. On that evidence the streamed solver is judged
equivalent to main's: study moved: none, no regeneration. This judgement rests on the
investigation, not on a pre-declared rule, and the part 2 pull request says so.
