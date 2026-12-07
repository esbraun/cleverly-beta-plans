# Design re-review: ep-outcome-types (A)+(B) at cleverly-tmle 63e9a001

Opus medium, 2026-12-07. Not clean: the study code has no blocker or major. Every design number
reproduces: (A) R = 300 with all six products 1.00 and the 1/pi witness at 0.9999998; (B)
R = 2,400 with product 0.99928 and its witness at 1.0; floors, pilot CSVs, laws and controls all
check out. Nothing dangles from (C). The major is in the brief.

| # | sev | where | fix |
| --- | --- | --- | --- |
| 1 | major | brief 37-40, 75-77, 88-89 | The resume key and the merge include the installed library versions, which float: a successor or a later shard is refused, or the merge stops. Commit a lock (uv pip compile or a freeze at the pinned commit) to the run branch. Every shard, successor and the merge installs with `uv pip install -e ".[dev]" -c <lock>`. Step 6 says so. |
| 2 | minor | `fixed_gates`, design test, brief | (B)'s number is a pass probability at the pilot point, not an assurance; name it that. An independent 1,200-draw probe reads the intercept at -0.0001 SD, so the pilot's -0.128 was noise. Keep R = 2,400. |
| 3 | minor | (B) witness; design test ~259 | State the (B) 1/pi witness as the family event: P(any gated EP rescue coefficient outside ±0.25 under the mutation). Mark `test_ep_with_the_true_regression_reads_at_the_oracle` as (C)'s recorded reading. Plan side done in rev 4.1. |
| 4 | minor | `design_numbers` whole line | Add the TMLE primary rows' pass probability (R = 2,400, same law as (B)) to the whole-study product, or state that they are excluded. |
| 5 | minor | brief 32 | Add a step: the X159 thread creates `claude/x159-ep-outcome-types-run` at the pinned commit, with the lock, before runners start. Each runner checks `git ls-remote` for it. |
| 6 | minor | brief 55-59 | The log is `$O.stdout.log`, not `$O/stdout.log`. Give the exact one-line status command: pgrep alive/dead, the checkpoint count against `shard.json` keys, `tail -n1` of the log. Give the sanctioned wait: foreground `sleep 240` then the command, or a Monitor until-loop where sleep is blocked. |
| 7 | nit | brief 49, 65 | Use `>>` on relaunch. Run `git worktree add` from the repo root. |
| 8 | minor | brief 88-96 | Write the five `*_NUM_THREADS=1` assignments into the merge block. Give exact restore commands: fetch each `-ckpt-sN`, `git show FETCH_HEAD:x159-shard-N.tgz`, `tar xzf`, the freeze files, and a diff of the three freezes. |
| 9 | nit | regenerate.py:29; design test | Name `__t_offset`, not "an `__t_*` row". Optionally pin 0.493 / SD(EP W3) >= 4. The d = 20 complex tau is not exactly centred; this is harmless. |

Cost note: the ~4.5 h per shard assumes physical cores. Treat the 6.5 h two-shard fallback as soft.

## Confirming review (code f984d290, brief 5d584cb)

Code clean at f984d290: 274 tests pass, `design_numbers()` whole study 0.998937 with the primary
bias rows in it, and the coverage and SE exclusion is stated. All nine findings are fixed in the
code. Brief: not clean.

| # | sev | where | fix |
| --- | --- | --- | --- |
| 1 | major | step 4, 5, 7 | `$O` is unset in a fresh shell. Begin each command with `O=$HOME/x159-shard-<i>;`. |
| 2 | major | step 4 Monitor | `pgrep -f "shard <i>/3"` matches its own wrapper shell, so it stays alive forever. Use `pgrep -f "[s]hard <i>/3"`, or save `$!` to `$O.pid` and test with `kill -0 $(cat $O.pid)`. |
| 3 | minor | step 5 | End the first push with `cd <repo root>`. Give exact commands for later pushes: `tar czf ... --exclude='*.tmp' --warning=no-file-changed`, `git add -f`, commit, push, `cd` back. A successor uses `git worktree add ... FETCH_HEAD`, then `git checkout -B ...-ckpt-s<i>`, not `--orphan`. |
| 4 | minor | step 2 | Write the freeze with `uv pip freeze --exclude-editable`, then append `.venv/bin/python -V`, because the resume key holds the Python patch version. |
| 5 | nit | step 1 | Give the exact fetch, `checkout -B --track` and `rev-parse HEAD @{u}` commands. |
| 6 | nit | red-cell reading | A red primary coverage or SE row moves no EP verdict. Say so in the brief, so the code pin stays at f984d290. |
| 7 | nit | step 5 | Inline the REST fallback instead of pointing at plans `guide/environment.md`. |
