# X315 pre-extension archive qualification

**Historical only.** Superseded by [plan rev 4](plan.md). No run authority.

PRIORITY: fix study

**No new data or drawing authority.** Read [operator](operator.md),
[VM guide](../../guide/study-vm.md), [sensitivity declaration](sensitivity-resolution.md),
[forecast reading](forecast-review.md). Separate, assigned run-only worker.
No acceptance, extension, registration, pilot replay with fits or new bootstrap.
One VM, x315-qualify-a, two hours. The original forecast took 148.524 seconds
for calculation and verification. Allow an hour for provisioning, downloads
and operator handoff and up to another hour for archive inspection and the
stronger calculation twice. USD .26 at the launcher estimate. Preview and
confirm shared budget and slot per operator. Never change the cap. The
coordinator must fetch both repos, confirm source applicability and ownership,
clear intersections and approve the pin before launch. No concurrent X315
compute assignment. The [certificate](certificate-brief.md) is separate and
requires a reviewed lock even after a successful qualification. Report each launch and each stop when it happens. Delete promptly after backup.

## Worker checkout

Use the operator procedure with these values and substitute --python 3.13.18
for --python 3.13 in its uv sync command to match the exact archived patch, retrying an interrupted
transport on the same worker with HTTP/1.1 if needed. Use the merged brief commit for the checkpoint base. No sparse additions
to the library. Require the pilot commit in history. For the archive use
the public plans checkpoint branch and detach on the exact object.

```bash
export BRANCH=codex/x315-variance
export PIN=19982e5de591523ffd84f2eece485607602f4b94
```

```bash
source "$HOME/x315.env"
git switch --detach 19982e5de591523ffd84f2eece485607602f4b94
git cat-file -e f56f55498c6805867d791183a0fa67329e7fb331^{commit}
uv sync --locked --python 3.13.18 --extra dev --extra docs
cat >>"$HOME/x315.env" <<'ENV'
export PYTHONPATH="$HOME/library/src"
export O="$HOME/x315-qualification"
export A="$HOME/checkpoints/ckpt/x315/pilot-a"
export MODULE=tests.diagnostics.x315_safety.audit
ENV
source "$HOME/x315.env"
git -c http.version=HTTP/1.1 clone --single-branch --no-checkout --filter=blob:none \
  --branch codex/x315-pilot-ckpt https://github.com/esbraun/cleverly-beta-plans.git "$HOME/checkpoints"
git -C "$HOME/checkpoints" sparse-checkout set ckpt/x315/pilot-a
git -C "$HOME/checkpoints" -c http.version=HTTP/1.1 checkout --detach 83d6c18c0e22c777c5cbff5bda9039c255c98431
test -z "$(git -C "$HOME/checkpoints" status --porcelain)"
test "$(find "$A" -type f | wc -l)" = 3623
test -z "$(git status --porcelain)"
python -m pytest -q -p no:cacheprovider --tb=short tests/unit/test_x315_audit*.py tests/unit/test_x315_qualify*.py tests/unit/test_test_tiers.py::test_the_tier_lists_name_existing_modules_once
test -z "$(git status --porcelain)"
mkdir "$O"
```

## Verify and report

After the tests report status. The coordinator rechecks both repositories
before the archive calculation. On clearance use this detached command on
the worker, with the original single-thread settings.

```bash
source "$HOME/x315.env"
cat >"$HOME/qualify.sh" <<'SH'
source "$HOME/x315.env"
test ! -e "$HOME/qualification.exit"
trap 'echo $? > "$HOME/qualification.exit"' EXIT
if ! test -f "$O/qualification.json"; then
  python -m "$MODULE" --archive "$A" --output "$O/qualification.json"
fi
python -m "$MODULE" --archive "$A" --output "$O/qualification.json" --verify-only
sha256sum "$O/qualification.json"
test -z "$(git -C "$HOME/checkpoints" status --porcelain)"
test -z "$(git status --porcelain)"
SH
nohup bash "$HOME/qualify.sh" >"$HOME/qualification.log" 2>&1 </dev/null &
echo $! >"$HOME/qualification.pid"
```

Stay active with foreground polling every two minutes. Never end the turn
mid-run. Check the PID, output and exit marker together on the same VM.
On a transport issue reconnect and check that handle first.

```bash
source "$HOME/x315.env"
pid=$(cat "$HOME/qualification.pid")
for i in $(seq 1 24); do
  if test -e "$HOME/qualification.exit" || ! kill -0 "$pid" 2>/dev/null; then break; fi
  sleep 5
done
if test -f "$HOME/qualification.exit"; then
  cat "$HOME/qualification.exit"
else
  ps -p "$pid" -o etime=,stat=
fi
```

At every completed part and at least every 30 minutes preserve any
published qualification.json with the guide's immutable upload and
operator verification steps. Stage only the finished file, never pending
writes or logs. Report if no output exists. Require byte-identical
verification, original digests and no change to either checkout.
Use the whole-file sha256sum for LOCK verification, separately from
the printed payload digest. Report payload.qualification.status.
Retain all flags, even infeasible or unresolved, unchanged. Preserve
an error for diagnosis. No rerun on a discrepancy or failed check.

Use separate plans worktree codex-x315-qualify-ckpt and new branch
`codex/x315-qualify-ckpt` from the pinned brief. Commit the published file
at ckpt/x315/qualify-a/qualification.json with X315 in the title and
push after publication. No library edits, no PR. If preempted verify
the old process stopped and restore only a verified published file to
an empty directory on an approved fresh attempt at the same pins.
Without a published result the deterministic read-only calculation can
resume from the immutable inputs. No new sampling. Report the pinned
commit, checksum, elapsed time, statuses, runtime estimate and verified
absence of the assigned VM and disk. Remove only verified operator scratch
x315-qualify-a and clean pushed checkpoint worktree. No other cleanup.
The coordinator alone determines next steps.
