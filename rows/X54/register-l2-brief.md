# X54 (l): register S-l2 (PR 4)

Task: register `few-cluster-longitudinal-designs` in cleverly-tmle and merge it. Plan
`rows/X54/plan.md`: 5.2 (cells, step cells, terminal rule), 5.4 and 5.5 (consequences, owners of
reds), 5.7 and 5.8 (record, published figures, not-decided cells), 7 (docs), 8 step 9.

**Branch.** `claude/x54-l2-register`, from `claude/x54-l23-code` (`e5c227d3`) with main merged. Do not
push to `claude/x54-l23-code`: S-l3's record runs at `e5c227d3` and S-l2's at `3d1c9e1f`, and both
commits must stay reachable.

**Record.** The studies thread ("Redesign X54 S-l2 and S-l3 studies") writes the record files and
pushes them to `claude/x54-l2-record`: `properties.csv`, `property-not-decided.csv`,
`property-unreadable.csv`, `point-floors.csv`, looks, lost draws, moments, audit rows, timing and
stamp. Merge that branch when it lands; never edit those files. It also runs the independent refit check
(`diag/l23-check/`) and tells you its result.

**What is known now.** 448 (family, design, kind) keys. No floor falls below the pilot's prediction and
243 rise above it. The six `k3_l3_*` designs reach 30 to 40 for most kinds. The one floor still open is
cross-fitted `k3_l2_censored_end` `stochastic_contrast` (14 or more). Of the gated cells, 29,179 or fewer
have no reading and 2,296 or fewer stayed open under a standing red (*not decided*). No key was
listed below target, so there is no rerun and no two-stage cell. No red reads as a defect.

**Work, startable before the record lands.**

1. The registry entry, `regenerate.py`, `MOMENT_RECORD_FILES`, `red_cells.py` owners, and
   `document.py` support for keys that carry a design. S-l1 (`few-cluster-point-estimands`) is the
   model; follow its files.
2. `LONGITUDINAL_ESTIMAND_FLOORS`, `KIND_RANGES` and `MEASURED_FOLLOW_SHARES` from the record's
   `point-floors.csv` and `pilot-follow.csv`, checked by a test against the record. A transfer red of a
   shipped entry applies plan 5.4: the entry becomes the larger of the two, family-wide for
   `contrast_always_never`. Read this one first, because it changes the shipped fit floor.
3. The evidence page and the docs of plan section 7. The page states: the not-decided cells per key and the
   red that decided the key; that a reader does not learn which law or mechanism fails below the floor
   there; terminal and skipped-step keys; heavy-tail marks; intervals withheld by truncation; both
   replicate counts and the look-bias table; the sizing resolution (0.925 against 0.90); the nuisance
   standard. R comparator evidence is pending and labelled so.
4. GitHub refuses files over 100 MB. Check `properties.csv` before the commit.
5. Targeted tests only. `python -m tests.docs_impact`, `nox -s docs`.

**Before the merge.** An implementation review in a fresh context, then one independent review of the
finished change (`guide/early-challenge.md`), since this changes support labels. Fix confirmed findings, then
open the PR, merge on green as a merge commit, and update `progress.md` and `row.md`.
