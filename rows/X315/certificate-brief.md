# X315 prospective clearance on the locked comparison

**Historical only.** Superseded by [plan rev 4](plan.md). No run authority.

PRIORITY: fix study

This job requires a reviewed, published qualification with status
`frozen_for_review`. The coordinator must first record the selected vector,
input commit and file SHA256 on plans main, confirm applicability, recheck
both repositories, ownership and overlap and give the worker the exact
lock. A missing lock, different status or changed source stops the job.
No fits, sampling, reoptimization after new data, acceptance, extension
or follow-on work. The audit replay must reproduce the identical selection.

Use [operator](operator.md) and [qualification setup](qualification-brief.md)
including the exact same library pin, archive and new output directory.
Use a **new** VM x315-certify-a for two hours, USD .26 on the previous
preview. Recheck capacity and cost. Allow the same setup and two audit
passes plus two minutes each for the additional single-thread computation.
Reprice and recheck time against the measured qualification first.
Use a separate run-only worker. Report launch immediately.

After setup set LOCK and SHA from the published lock (40 and 64 hex
digits respectively). On the VM use

```bash
source "$HOME/x315.env"
git -C "$HOME/checkpoints" -c http.version=HTTP/1.1 fetch origin refs/heads/codex/x315-qualify-ckpt
test "$(git -C "$HOME/checkpoints" rev-parse FETCH_HEAD)" = "$LOCK"
git -C "$HOME/checkpoints" worktree add --detach --no-checkout "$HOME/lock" "$LOCK"
git -C "$HOME/lock" sparse-checkout set ckpt/x315/qualify-a
git -C "$HOME/lock" checkout --detach "$LOCK"
test -z "$(git -C "$HOME/lock" status --porcelain)"
echo "$SHA  $HOME/lock/ckpt/x315/qualify-a/qualification.json" | sha256sum -c -
python -m pytest -q -p no:cacheprovider --tb=short tests/unit/test_x315_certify*.py
test -z "$(git status --porcelain)"
```

Report to the coordinator. Wait for the fresh ownership, source and
overlap check. On explicit clearance run this command in place of the
qualification calculation.

```bash
source "$HOME/x315.env"
cat >"$HOME/certify.sh" <<'SH'
source "$HOME/x315.env"
test ! -e "$HOME/certificate.exit"
trap 'echo $? > "$HOME/certificate.exit"' EXIT
args=(--archive "$A" --audit "$HOME/lock/ckpt/x315/qualify-a/qualification.json" --output "$O/certificate.json")
if ! test -f "$O/certificate.json"; then
  python -m tests.diagnostics.x315_precision.certify "${args[@]}"
fi
python -m tests.diagnostics.x315_precision.certify "${args[@]}" --verify-only
for repo in "$HOME/checkpoints" "$HOME/lock" "$HOME/library"; do
  test -z "$(git -C "$repo" status --porcelain)"
done
SH
nohup bash "$HOME/certify.sh" >"$HOME/certificate.log" 2>&1 </dev/null &
echo $! >"$HOME/certificate.pid"
```

Follow the qualification polling, recovery, backup and verification
procedure replacing qualification with certificate in PID, log, exit
marker and published filename. Stay active with foreground polling every
two minutes, never end the turn mid-run, reconnect to the same process
after disconnection and resume from verified checkpoints after any restart.
Push the published file after each part and at least every 30 minutes to
`codex/x315-certify-ckpt` at ckpt/x315/certify-a/certificate.json from
separate plans worktree codex-x315-certify-ckpt based on the lock notice.
No changes to inputs, results, code, tests or thresholds. Stop on any
failure. Preserve a hold exactly as published. Verify the remote backup,
remove only x315-certify-a resources as in the operator instructions and
report checksum, pin, exits, statuses, cost estimate and verified cleanup.
No authorization to draw follows from a certificate.
