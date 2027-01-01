# X427 plan rev 2: second independent reading

Read at plans `c5310c2d`, run on main `ab7b9df6`, 2027-01-01.

**Verdict: clear. Build it.** 0 blockers, 0 majors, 2 minors. The minors are for the build; the plan needs no third revision.

The major and the four minors of [the first reading](independent-plan-review.md) are closed. The two further false promotions that the amendment found (a removed response mechanism, a shortened assignment) are real, and its completion check stops both.

## What was run

[prototype-rev2.patch](independent-plan-review/prototype-rev2.patch) is the first prototype plus the two rules of section 2, item 3. Scratch only.

- `probes/amend.py --check` passes, with every number the plan states.
- Removing any one of the three completion conditions, or the `max_iter_reached` test, makes it fail. Removing the per-fold half of the cap rule does not (n1).
- `inputs.py`: 136 estimates, 2 differences from the fit, both label only, both on the capped walk. As reported. The strata and DR cases refuse to fit, as before.
- Four test modules: 181 pass and 4 fail. The four are those that section 4 names and changes.
- Replay at other bounds against a fresh fit at those bounds ([fresh_fit.py](independent-plan-review/fresh_fit.py)): 36 of 36 agree on estimate, standard error, inference and label.
- Solves that fail for another reason ([failures.py](independent-plan-review/failures.py)): 60 replays ended in separation, with and without the fit's conditions. None read `supported`. The sweep reached no stalled or singular solve, so it says nothing on those.

## For the build

- **n1. The per-fold half of the cap rule has no witness.** Section 2 also marks a call when any fold stopped at the cap. A single split with five targeted folds already reads `experimental`, because the registered study measured two folds ([fold_cap.py](independent-plan-review/fold_cap.py), 36 of 36). A direct replay of a two-fold split is refused. So no input tried here lets that half change a label. Add a test in which it does, or leave it out.
- **n2. Say what the cap rule does not cover.** A walk that reaches the cap reads `experimental` even when its score would pass the fit's own check, so a direct replay can be more cautious than the fit. Other solver failures do not change the label; the returned fluctuation reports them. Put both in the `retarget` docstring, in a sentence each.
