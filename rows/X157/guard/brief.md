# Runner brief: X157-F7 guard measurement (cold parallel IPSI and SDR), run 2

PRIORITY: fix study (X157-F7 gates PyPI 0.2.11).

Plan: [`../fix-F7-plan.md`](../fix-F7-plan.md) rev 3 (reviews 1 and 2 approved this measurement).
Run 1 (12-07, main `530661c9`) stopped after 23 of 95 cells; its records are kept in
`records-530661c9/` and are not resumed, because X137 parts 2a and 4 (#1097, #1143) changed the
IPSI and SDR fits since. Run only: do not change code, cells, thresholds or seeds, and do not
rerun a finished cell to change a result.

- **Model and effort:** Sonnet 5.5, medium.
- **Box:** a 4-core, about 15 GB cloud session; nothing else running. Check with `nproc --all`
  and `free -g` and put both in the report.
- **cleverly-tmle:** main at `a1d96b03`, detached:
  `git -C /home/user/cleverly-tmle fetch origin main && git -C /home/user/cleverly-tmle checkout --detach a1d96b03`.
  Venv: `python3 -m venv /tmp/venv && /tmp/venv/bin/pip install -e "/home/user/cleverly-tmle[all]" psutil`.
  Every record stamps the commit; report it.
- **plans:** branch `claude/x157-guard-run2` (holds this brief). Checkpoint branch
  `claude/x157-guard-run2-ckpt`.
- **Script:** `rows/X157/guard/measure.py`, with `cases.py` and `tfix.py` beside it (byte copies of
  the X106 rev 9 builders). The audit cells import the harness at
  `external-review/library-audit-2026-12-06/` and `rows/X157/probes/ipsi_route.py` from the same
  checkout, so run from the plans checkout.
- **Scratch:** `/tmp/x157-run/` (records and logs while running), `/tmp/x157-ckpt/` (checkpoint
  worktree), `/tmp/venv`. Delete all three at the end, after the results are pushed.

## Command

    cd /home/user/cleverly-beta-plans/rows/X157/guard
    mkdir -p /tmp/x157-run
    OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 NUMEXPR_NUM_THREADS=1 \
      nohup /tmp/venv/bin/python measure.py /tmp/x157-run/records > /tmp/x157-run/run.log 2>&1 &
    echo $! > /tmp/x157-run/pid

- 95 cells, each in its own fresh process; most take 1 to 6 minutes at 100k. Expect 4 to 6 h.
- The driver appends one JSON line per cell to `/tmp/x157-run/records/records.jsonl`. A cell that
  dies or passes the 13.5 GB watchdog is recorded as `died` or `oom`, and the run moves on.
- Never set `X157_SMOKE_N`. It is for smoke runs only.
- The driver prints nothing at the end; it is finished when the process exits and
  `records.jsonl` has 95 lines.

## Keep the session alive

Cloud runner machines restart when a session sits idle, and a restart kills background jobs. Stay
in the foreground for the whole run and never end the turn while it is going. Each check is one
call, with the Bash timeout at `3300000`:

    python /home/user/cleverly-beta-plans/tools/wait_run.py --pid $(cat /tmp/x157-run/pid) \
      --log /tmp/x157-run/run.log --max-minutes 50 --checkpoint-every 60 \
      --progress-cmd "wc -l < /tmp/x157-run/records/records.jsonl" \
      --checkpoint-cmd "bash /tmp/x157-ckpt.sh"

If the long timeout is refused, use `--max-minutes 9` with timeout `600000` and say so in the report.

## Checkpoints

Before launching, set up the checkpoint worktree and script (never commit into the running tree):

    cd /home/user/cleverly-beta-plans
    git fetch origin claude/x157-guard-run2
    git worktree add -B claude/x157-guard-run2-ckpt /tmp/x157-ckpt FETCH_HEAD
    cat > /tmp/x157-ckpt.sh <<'SH'
    set -e
    mkdir -p /tmp/x157-ckpt/rows/X157/guard/records
    cp /tmp/x157-run/records/records.jsonl /tmp/x157-run/run.log /tmp/x157-ckpt/rows/X157/guard/records/
    cd /tmp/x157-ckpt && git add -A rows/X157/guard/records
    git commit -q -m "X157-F7 guard run 2 checkpoint" || true
    git push -q -u origin claude/x157-guard-run2-ckpt
    SH

If `git push` fails server-side ("commit_refs"), push the two files through the GitHub REST git
data API instead.

**Restart:** after any restart, restore `records.jsonl` from `claude/x157-guard-run2-ckpt`
(`rows/X157/guard/records/records.jsonl`) into `/tmp/x157-run/records/`, then run the same
command again. The driver skips every cell already recorded.

## When it finishes

1. Copy `records.jsonl` and `run.log` into `rows/X157/guard/records/` on `claude/x157-guard-run2`.
2. Write `rows/X157/guard/records/table.md`: one row per record with tag, est, P, folds, n, jobs,
   status, adjusted GiB, PSS-rise GiB, predicted GiB, respawns and seconds.
3. Commit and push `claude/x157-guard-run2`. Do not open a PR: the row thread folds the records
   into its own plans PR.
4. Report once to the thread "Fix X157-F7 for 0.2.11" with the branch and commit, the counts of
   `ok`, `error`, `oom` and `died`, the wall time, the box, and the first error text if there is one.
5. Delete the scratch: `git worktree remove --force /tmp/x157-ckpt`, `rm -rf /tmp/x157-run /tmp/x157-ckpt.sh /tmp/venv`.

**Do not interpret.** The row's thread reads the records.
