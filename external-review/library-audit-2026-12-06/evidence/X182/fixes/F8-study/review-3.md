## Review 3 of `clustered-in-sample-tmle` (Rev 3 at 882bc541; plans at 5918719b): clean on design, with four minor brief and wording fixes

Opus medium design review. I edited and pushed nothing. The worktree is back on branch `claude/x182-f8-study` at 882bc541 with a clean tree. Checks run:
- The design test passes (21 tests, 27 s).
- Ruff check and format pass on the study files.
- mypy reports nothing in the study files. Its 361 errors are all in other modules and were not introduced here.

### Review-2 items: all genuinely fixed
- **R2-1 (pilot and sizing):** fixed.
  - `pilot-summary.csv` now holds 6,000 draws per cell for every law at J = 40, 60 and 100. Every gated positive is sized at its own reading, J = 60 included.
  - R = 8,000 is the smallest multiple of 400 at which the predictive joint pass (G1/G2 on all 45 positives × the band on the 15 at J = 100) reaches 0.959; at 7,600 it is 0.949. I recomputed this independently.
  - **The predictive math is correct:**
    - The Gauss-Hermite weights are normalised correctly (probabilists' form, 31 nodes).
    - Pilot error is taken as √(c(1−c)/n) for coverage, 1/√n for bias, and from the cell's measured kurtosis for the SE ratio.
    - The rewritten G1 and band functions reproduce the old sums exactly (0.99999997 both ways at coverage 0.925).
    - A 400,000-draw Monte Carlo of the exact rule on the binding cell (`unequal_crt` `ey0`, J = 100) matches: coverage band 0.99827 vs 0.99832 in the design test, SE band 0.98875 vs 0.98893.
    - Treating cells as independent is conservative, because their pass events are positively associated.
  - The new pilot also resolves the Rev 2 anomalies. `unequal_crt` `ey1` at J = 40 now reads 0.931, not 0.917, and `equal10_arms` now agrees with the committed J = 39 readings.
- **R2-2 (`unequal_crt` at J = 40):** fixed.
  - It stays gated. The predictive probability of any red there is 0.00012; the weakest cell is `ey0` at coverage 0.9255, comfortably above the floor at R = 8,000.
  - The declared reading for a red confined to `unequal_crt` is in the properties docstring and the plan.
  - The new LIMITS line says cluster-randomized designs were measured only at p = 1/2 with sizes 2 to 18, and not stratified or matched.
  - That reading requires the `t_reference` arm to cover below 0.95. The pilot's `t_reference` reads 0.934 at J = 40, so the condition always holds and adds nothing. It does no harm.
- **R2-3 (checkpoint archive):** fixed. The X132 pattern is followed: one `runs/ckpt.tgz` per push, tar exit 1 tolerated and exit 2 stops, `split -b 90m` above 90 MB, and restore via `cat ckpt.tgz* | tar xzf`. The paths line up with the later `mv` steps.
- **R2-4 (arithmetic):** fixed. 74,000 keys, about 9.7 min of keys at 4 workers, about 20 min wall.

### Is the brief mechanically runnable by a Sonnet runner?
Yes, with the minor fixes below.
- Every block sources `/tmp/x182-f8/env.sh`.
- The run is tracked with a PID file and `kill -0`.
- Waits use `timeout 240 tail -f /dev/null || true`.
- The checkpoint push runs in a `set -e` subshell from a second worktree.
- Results go to `tests/canonical/clustered_in_sample_tmle/` on the study branch.
- The brief says not to open a PR. guide/studies.md permits a results PR but does not require one, and registration happens on a later branch, so this is consistent.
- The declared-run copy step does not touch the committed `pilot-summary.csv`.

### Minor findings
1. **The first-checkpoint check has no block that runs it** (brief.md, "First checkpoint" and "Keepalive"). It compares the key count at "five minutes after launch", but keepalive checks come every 4 minutes and nothing records the launch time.
   - Fix: add `date +%s > /tmp/x182-f8/start` to the Run block.
   - In the keepalive, print the elapsed minutes `m` and the expected count `1900*J*m`.
   - State the rule as: tell the row thread if the count is below `1900*J*m/1.5` at any check from the second one on.
2. **Finish does not say to push the final checkpoint first.** Add "run the checkpoint block once more after the run ends" as the first step of Finish.
3. **Expected at Ready:** the brief still names declaration commit 7ea4b395, and its NOT READY note says the review "has not run". Set both to the final commit (882bc541 if nothing changes).
4. **Stale docstring:** the regenerate.py docstring (around lines 24–28) still says the pilot sizes "the log ratios and the cluster-randomized law". It now sizes every gated cell.

### The plan's open question: should the T12 limits quote `unequal_crt` `ey0` at J = 40?
Yes, it should quote it, but not as one line per cell under 0.94.
- In the pilot, about 13 gated cells read below 0.94: all of `unequal_crt` at 40 and 60 except `log_or`, three `unequal_informative` cells at 40 and two at 60, and `unequal_crt` `ey0` at 100. A list that long makes a poor `limits` entry.
- Instead, quote one line per law at J = 40 and 60: the lowest measured coverage and SE ratio, naming the weakest cell. For example: "cluster-randomized: coverage 0.926 (`ey0`, 40 clusters) to …, SE ratio 0.96 to …".
- Also quote any J = 100 cell that passes the band but reads below 0.94 (`unequal_crt` `ey0` reads 0.940 in the pilot).
- This covers what the coordinator's rule aims at, in a readable size.

Nothing in this report comes from memory.

### Disposition (row thread)
All four minor fixes applied: the docstring at cleverly-tmle 0778311f; the brief's start file, pace check, final checkpoint push and Ready commit in this plans commit. The T12 limits follow the per-law wording above (plan.md, Registration).
