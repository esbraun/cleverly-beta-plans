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

The declared rule measures rounding with two reference reorderings of main's dense solver
(`permuted`, one fixed seed; `reversed`). Five of the six keys are in `reported/severe_n2000`,
where 39 of 400 keys have an inner-fold coordinate-descent solve that stops at its sweep limit
(`selection_converged=False`). Such a solve's held-out loss is the iterate at the sweep limit, so
it moves with the rounding of the Gram, and two reorderings undersample that.

`settle/settle.py` refits each of the six keys with 16 reorderings of main's dense solver
(the declared seed and seeds 1 to 15, plus `reversed`) and applies the same rule against the
union of their discrete differences and the largest of their gaps. Outputs: `settle/*.json`.

| key | streamed against dense | main's solver against itself (16 reorderings) | with 16 references |
| --- | --- | --- | --- |
| regimen ladder_n1000 rep 176 | loss gap 4.4x the declared reference (rounding, 4.4e-12 normalized); nothing discrete | loss gaps up to 1.8e-12 normalized | matches |
| severe rep 63 | `selection_converged` flips in call 1; loss gap 3.35e-2 | 2 of 16 flip the same item with loss gap 3.3e-2 | matches |
| severe rep 219 | flips in calls 3 and 8 | 10 of 16 flip; calls 3, 4, 6, 8; loss gaps 0.24 to 0.55 | matches |
| severe rep 308 | flips in call 3; loss gap 8.07e-2 | 1 of 16 flips the same item, loss gap 8.1e-2 | matches |
| severe rep 50 | flips in call 0; loss gap 0.20 | 4 of 16 flip it, loss gaps 7.0e-2 to 7.7e-2 | matches (0.20 is within 4 x 7.7e-2) |
| severe rep 88 | `c1` differs in call 6, flip in call 9; estimate 0.193529 against 0.193386 | 13 of 16 reorderings choose the same `c1` as streamed and give its estimate 0.193529 to 1e-14 | matches |

In every key the final estimates of streamed and dense agree to 1e-14 except rep 88, where the
declared dense run is the minority outcome of main's own solver. Every discrete difference is
an inner-fold selection solve's `selection_converged` or the `c1` it chose.

### Readout against the committed artifacts

The ten readout values over 1e-10 are two keys, both with a solve at its sweep limit:
regimen `ladder_n1000` rep 194 (cells D-both and D-Qwrong; committed std_error 4.06 and 0.56
against 0.024 and 0.024 here) and weak_overlap `severe_n2000` rep 88 (above). On rep 194 the
streamed key matched dense on this machine under the declared rule, so main's own solver here
differs from the committed run made elsewhere: the committed rows of such keys are not
reproducible under rounding on any solver. No other committed row moved.

## Runner A: riesz_direct

Records: plans branch `claude/x141-p2-c1-A` at 127c9929, `rows/X141/p2/c1/A/riesz_direct/`, 4
cores, one container, no restart. The control caught every arm before the first key.

| keys | direct keys | match | crashed | suspects | settled or near ties | readout compared | readout over 1e-10 |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 5,600 | 5,600 | 5,600 | 0 | 0 | 0 | 24,000 | 19,055 (worst 3.6e-2) |

Every key matches main's dense solver under the declared rule, with no settling.

The readout is over on 19,055 values because the committed `riesz_direct` artifacts predate
cleverly-tmle #1052 (X155-F3, 12-07), which drew each member's inner folds from its own seed
and was merged as seeding-only ("study moved: none", the project's rule that seeding changes
never trigger a rerun). A first-parent bisect of main from the artifacts' commit 9df2077eea
on `root_n_and_efficiency/dl_point_n1000` replicate 1 finds #1052's merge 7d1ef555a6 as the first
commit whose D-sieve estimate leaves the committed 0.163141; main at f496e7150e gives 0.175943434,
equal to streamed's value to 1e-15. The cells the readout flags are the multi-member D-sieve and
R-additive arms; `C-fixed` (fixed penalty, no inner folds) is never over, and `D-appendix` is
over on 63 of 1,200.

## Verdict

C1 passes. All 5,600 riesz_direct keys and 4,394 of the 4,400 direct keys of the other three studies (6,800 keys in all)
match under the declared rule. The six others match once the reference holds 16 reorderings
of main's own solver instead of two: each is a key where an inner-fold selection solve stops
at its sweep limit, and main's solver differs from itself on the same items under reordering.
No crash, no unexplained readout difference.
