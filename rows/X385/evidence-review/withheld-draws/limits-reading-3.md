**Verdict — Yes, the change may be applied as written. Dispatch still requires the reviewed first-run total and stop list.**

**0 blockers · 0 major · 1 minor**

## 1. Rule 7

**No finding for the registered replay.** `worker.py:118–122,154–206` clears reads per draw, checks sample seeds, the flag and band exclusions, and saves both changed names in `moved`, retaining `diagnostic_rows` and clearing ordinary rows. `withheld.py:74–101` requires unique names, both limits changed, other fields unchanged except coverage, and one matching interval read per side, shown before and withheld after.

The controls rejected coverage alone, nonfinite values, wrong limits, df or confidence level, changed estimates or SEs, rounding, count changes, reordering, swapped twins, unrelated contrasts, stale constructions, wrong or duplicate reads, wrong statuses, absent flags and declared, observed or written bands (`test_diagnostic.py:126–193`, `probe.py:14–85`).

**A synthetic wrong draw can pass.** A discarded withheld read followed by a same-name shown estimate's `.ci` passed, including exact matches after rescaling or averaging. The hook records no estimate or SE and misses `.ci` (`inject.py:69–76`, `influence.py:3714–3732`). This requires a different reader. All nine shards bind only primary fits. Each reader makes one fit and copies numbers from the same object whose interval it reads once (`few_cluster_crossfit_ltmle.py:205–214`, `few_cluster_floor_ltmle.py:489–498`, `few_cluster_arm_means_ltmle.py:289–298`, `canonical_ltmle.py:310–331`).

## 2. Degrees of freedom and scope

**No finding.** `inject.py:71–74` reads `reference_df` from the fit. `withheld.py:54–64,93–99` uses it directly for the 97.5th t percentile, requires no on-side df and uses the normal percentile there. Both sides require positive SE, finite numbers and inclusive coverage against finite truth. Endpoint tolerance is absolute `1e-12`. The three studies and the regimen mean and contrast in `withheld.py:42–50` match `modules.txt:2,49–50` and `replay_gates.csv:97–98,2768–2769,2772–2773`.

## 3. Follow-up

**No finding under the specified handoff.** Null spending stopped dispatch before any fit. With frozen spend F, booked total S and current reservation L, SQLite serializes replacement of L by at most `floor(576000 − F − S + L)`. Extensions use the same balance (`replay.py:80–91,102–137,328–336`, `extend.py:192–196,377–400`). With 575,500 seconds spent and an interrupted reservation left charged, the simulated total reached 576,000 and attempt 12 stopped.

**The handoff is manual.** `runner-brief.md:39–46` requires first-run finalization, STOP, a reviewed total, one new directory and whole-study reconciliation. `replay.py:74–91` trusts those inputs. It cannot detect a completed or differently stopped first-run study in the list. Outside the brief, two fresh directories each selected nine shards and independently charged 260 seconds, giving `575500 + 260 + 260 = 576020`. There is no ledger transfer or `first.json` interruption window. Same-directory retries check completed shards and skip saved draws (`replay.py:206–214`, `worker.py:94–102`).

**No finding on mixing.** Stamps, digests and the reduction seal prevent first-driver shards entering a checked follow-up verdict (`replay.py:52–71,182–190,257–263,304–325`, `extend.py:358–374`). Removing any of the plan, helper or driver stamp entries failed verification.

## 4. Tests and runner brief

**Tests — no finding.** The diff applied cleanly to the copy. With the supplied helper, Python 3.13.7 and the verified library import, **99 pytest cases passed**. Mask checks, band checks, eight policy checks and both smoke passes succeeded. `test_checkpoint.py:46–99` passed screen, pair, repeated pair and verification, rejecting all six mutations. Its three keys had zero pairs. `checkpoint_check.py:14–23` also verified resume with two keys and one real pair.

**Minor — stale run instructions.** `runner-brief.md:28` still gives 114 shards, 56 studies and 84.777 hours. Lines 37–42 correctly give nine shards and about 0.2 hours (3,000 known keys and 0.168 hours in `shards.csv:3–5,89–94`). Label the old figures and the restart instruction in the ruling's `README.md:38–40` as historical. Rule 7 at `README.md:36` keeps the first run.

## 5. Other checks

**No other finding.** A synthetic flag reached both registered gates in each study with the exact replicate ID and no extension. `reduce_gates.py:159–186,223–249` restores the shared contrast. `sampled.py:310–314,421–430` scores misses and omissions on committed rows.

## Limits

No replay was started. I did not reproduce the reported 28 draws. Missing replicate tables prevented checking actual gate outcomes. Windows could not verify Linux locks, CPU enforcement or crash recovery. The checkpoint used the original driver HEAD and patched file hashes. Automatic approval review blocked removal of the copied Git pointer by policy. It remains in the scratch copy. No worktree was changed.

## Commands and tools

- PowerShell file inspection, copying and report writing, `rg`, read-only `git rev-parse` and `git diff --quiet`, `patch -p4`.
- Python version and import checks, `python -m pytest -q test_diagnostic.py test_sampled.py test_withheld.py` with cache disabled and temporary base directories. Ran `red_summary` and `original_ids` separately.
- Python scripts `checks.py`, `test_band.py`, `policy_check.py`, `test_checkpoint.py` (screen, pair, pair, verify), `checkpoint_check.py` and `smoke.py` (on, off).
- Review scripts `probe.py` (on, off), `registered.py`, `budget.py` and `handoff.py` using SQLite, synthetic rows and simulated CPU time.
