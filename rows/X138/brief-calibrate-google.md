# X138 runner brief: calibration run p02c, attempt 4, on a Google VM (plan A1 rev 7.3)

For the thread that runs studies on Google. Run-only. Report to the X138 thread ("Calibrate the cost model
[X138]") at launch and when the run finishes or stops.

| | |
| --- | --- |
| machine | one on-demand `c3d-standard-8`, one thread per core: 4 CPUs, 32 GB |
| shards | 1; the run cannot be split |
| time | 9-18 h (not measured on this CPU), stops itself at 20 h; up to 96 core-hours |
| reserve | 24 h, at most about USD 9 listed (USD 10.08 in the launcher's estimate) |
| why Google, and why not Spot | `plan-a1-rev7.md` section 12 |

This VM runs only the harness and its prescribed saves and checks. Use no records from attempts 1–3.
Change no code, input, design or setting. Never rerun to change a result.

Plans is public. Keep credentials, cloud details, raw logs, archives and downloads private. Never inspect,
print, parse or diff `sealed.jsonl` anywhere. Only opaque transfer, SHA-256 and byte count are allowed.
Only its digest and size may enter Git. Push only the results described below, from the operator.
The X138 owner merges the one PR and alone opens the records after freezing the model.

## Operator setup and launch

Use a configured Linux Bash operator with signed-in gcloud, private settings, Python 3.11+ with Pacific
timezone data, Git write access, GNU tools and the private project mount. If missing, hand off before launch.
Use a clean, dedicated plans checkout on reviewed main with both output paths in scope. Keep this operator shell open at its root.
Stop on any failed command unless a recovery is specified. Never copy credentials to the VM.
Confirm all operators have retired old launchers. Check the current Pacific month's **billed spend before launch**.
At the reported spend named in [the VM guide](../../guide/study-vm.md#access-and-cost) a workflow stops every
running VM and blocks launches, which would end this run. Allow for billing lag, other jobs, storage, transfers
and this USD 10.08 reservation. Defer if at risk. Respect the guide's cap and fleet limit, and any hold or lock.

```bash
umask 077
set -o pipefail
git sparse-checkout set tools rows/X138/probes/p02c-records
git pull --ff-only origin main
git status --short
base=$(git rev-parse HEAD)
branch=claude/x138-calibrate-g
p=rows/X138/probes
git switch -c "$branch" "$base"
git sparse-checkout add rows/X138/probes/p02c-attempt-4
scratch=$(mktemp -d)
settings=${TMLE_VM_SETTINGS:-$HOME/.config/tmle-studies/settings.json}
field() { python -c 'import json,sys; print(json.load(open(sys.argv[1],encoding="utf-8-sig"))[sys.argv[2]])' "$settings" "$1"; }
profile=$(field configuration)
project=$(field project)
flags=("--configuration=$profile" "--project=$project")
gc() { gcloud "${flags[@]}" "$@"; }
artifacts=$(field artifacts)
zone=$(field zone)
label=x138-p02c-4
gc compute instances list
gc compute disks list
```

Require empty status and a fresh branch. Record `$base` for VM verification. Preview, check one VM,
the name, cost and remaining allowance, then launch once and record the deletion deadline.

```bash
vm="study-timing-$label-s1-of-1"
python tools/study_vm.py "$label" --timing --hours 24 --zone "$zone"
python tools/study_vm.py "$label" --timing --hours 24 --zone "$zone" --launch
```

A failed create can reserve the name even at zero settled hours. Inspect both fleet lists above and
`gc storage cat "$(field controls)/reservations.json"` privately. Only for confirmed capacity failure
with no live attempt, choose another zone in the region, set `zone` and a fresh `label` (e.g. `x138-p02c-4b`),
repeat budget checks and the block starting at `vm=`. Use the new VM name for every snapshot and command.
Report unresolved quota or setup problems. Never substitute Spot or change hardware.

Wait for this VM's marker (repeat the first command until it shows this hostname and four CPUs), then SSH.
Report launch privately. If boot fails, inspect privately, report and use the deletion block below.

```bash
gc storage cat "$artifacts/$vm/ready.txt"
gc compute ssh "$vm" --zone="$zone" --tunnel-through-iap
```

## Set up (on the VM)

Some timer units may be absent, so the disable command alone may fail. Check the idle result below. Use LF checkouts and verify with
`git ls-files --eol -- "$P" "$OUT"` after sourcing the environment.

```bash
sudo systemctl disable --now unattended-upgrades apt-daily.timer apt-daily-upgrade.timer man-db.timer google-cloud-ops-agent 2>/dev/null
cd ~ && git clone -q --filter=blob:none https://github.com/esbraun/cleverly-tmle.git
cd ~/cleverly-tmle && git checkout -q --detach 45645f681277d86eeb02caeaabf3206d14cba452
uv venv --python 3.13 && uv sync --locked --extra dev
cd ~ && git clone -q --depth 1 --filter=blob:none --no-checkout https://github.com/esbraun/cleverly-beta-plans.git
cd ~/cleverly-beta-plans
git sparse-checkout set rows/X138/probes/p02c-designs rows/X138/probes/p02c-records external-review/library-audit-2026-12-06/harness
git checkout -q main
git rev-parse HEAD
git status --short
git -C ~/cleverly-tmle status --short
LC_ALL=C lscpu | grep '^Model name:' > ~/p02c-start.txt
cat > ~/p02c.env <<'EOF'
unset OMP_NUM_THREADS OPENBLAS_NUM_THREADS MKL_NUM_THREADS VECLIB_MAXIMUM_THREADS NUMEXPR_NUM_THREADS BLIS_NUM_THREADS P02C_TEST_BOOT_ID P02C_TEST_CPU_MODEL
PY=$HOME/cleverly-tmle/.venv/bin/python
P=rows/X138/probes/p02c_calibrate.py
OUT=rows/X138/probes/p02c-records
cd ~/cleverly-beta-plans
EOF
. ~/p02c.env
{ echo "plans $(git rev-parse HEAD)"; git -C ~/cleverly-tmle rev-parse HEAD; nproc --all; lscpu | grep -E 'Model name|Thread\(s\)|Core\(s\)'; free -g | sed -n 2p; } | tee ~/p02c-machine.txt
$PY -c "import cleverly, sklearn; print(cleverly.__file__, sklearn.__version__)"
ls -A $OUT
$PY $P hull --out $OUT | tail -1
```

Start **every** later shell on the VM with `. ~/p02c.env`. This run is the exception to the guide's rule on
thread limits: they stay **unset**, because the harness sets them for each fit and refuses to start otherwise.

Go on only if all of these hold. If one does not, report it and delete the VM using the operator block below.

- Both checkouts are clean, plans HEAD equals the operator base and the library matches its pinned commit.
- `nproc --all` is 4 and `Thread(s) per core` is 1;
- `cleverly` loads from `~/cleverly-tmle` and scikit-learn is 1.9.1;
- `$OUT` holds only `queue.json` and `heavy.json`;
- the last line is `HULL OK`.

Then the idle check, with no SSH session doing anything else for 15 minutes:

```bash
. ~/p02c.env; nohup $PY $P idle --minutes 15 > ~/p02c-idle.log 2>&1 &
```

Require `IDLE PASS:` followed by worst-minute and limit metrics (`tail -1 ~/p02c-idle.log`).
On `IDLE FAIL:` identify noise with `top`, stop only an unnecessary service and repeat once.
On second failure or missing verdict, report privately and delete the VM.

## Launch and watch on the VM

```bash
. ~/p02c.env
nohup "$PY" -u "$P" run --out "$OUT" >> ~/p02c-run.log 2>&1 &
echo $! > ~/p02c.pid
nohup rows/X138/probes/p02c_vm_checkpoint.sh loop "$(cat ~/p02c.pid)" >> ~/p02c-ckpt.log 2>&1 &
echo $! > ~/p02c-loop.pid
```

The loop saves immediately, every 60 minutes and at exit. Saves may overlap fits. The harness's
unchanged 5% other-CPU rule judges their cost. Keep the operator session active with a blocking
`sleep 3600` between checks, shortened for milestones, retries or approaching expiry. Reconnect by SSH
to confirm `BURN-IN` and the first fresh save, then check hourly, after burn-in and at `PROJECTION`.
Send projected hours to X138. Keep checks short. Run status only after the copy finishes.

```bash
. ~/p02c.env
kill -0 "$(cat ~/p02c.pid)" && echo running || echo ended
tail -2 ~/p02c-run.log
tail -4 ~/p02c-ckpt.log
"$PY" "$P" status --out "$OUT"
```

Require a new UTC timestamp, unique label and matching `snapshot exit 0` for each save. A part's
success or an older zero is insufficient. Check the loop PID if overdue. Restart only a dead loop
with the same live run PID using the last two launch lines. For failed saves, wait for copying to stop,
then retry `rows/X138/probes/p02c_vm_checkpoint.sh once ckpt >> ~/p02c-ckpt.log 2>&1` promptly.
Verify and push every hourly checkpoint below. Preserve a cut last line unchanged.

## End or interruption

Capture status first (record unavailable if it fails). If the loop still runs, wait for its
`ended-` save and exit before moving records or restarting. Verify that pair before archive.

- `RUN COMPLETE` requires finished status. Proceed to finish.
- `STOP:` is terminal. Save the reason and status, then on the VM run
  `"$PY" "$P" archive --out "$OUT" --attempt 4` once. Only queue and heavy stay in records.
  Preserve a failed archive as incomplete and report it. Never overwrite an attempt.
- For traceback or refusal keep all partial records as found, record the error and mark incomplete.
  Never relaunch these or a STOP.
- Only after an unexpected kill or reboot, check `pgrep -af p02c_calibrate.py` and the loop,
  local records, same CPU model and count, and remaining VM time including settling and upload.
  With no old processes and enough time, repeat the launch block unchanged. The harness permits
  two restarts, gaps up to 2 h on the same boot or 6 h after reboot and 40–120 minutes settling.
  If impossible, finish as incomplete. If the VM or records are lost, preserve the latest verified
  snapshot as incomplete, report the gap and never resume from it.

## Finish on the VM

```bash
. ~/p02c.env
LC_ALL=C lscpu | grep '^Model name:' > ~/p02c-end.txt
cat ~/p02c-end.txt >> ~/p02c-machine.txt
if test -s ~/p02c-end.txt && cmp -s ~/p02c-start.txt ~/p02c-end.txt; then echo matched; else echo INELIGIBLE; fi
rows/X138/probes/p02c_vm_checkpoint.sh once final >> ~/p02c-ckpt.log 2>&1
tail -4 ~/p02c-ckpt.log
```

Flag a changed or missing model string as **ineligible for fitting**. Keep the VM until the final
pair and private handoff are verified. On any upload or verification failure repeat just `once final`
with the same log redirection. Each invocation generates a fresh `final-` label. Never overwrite or
combine partial pairs. Escalate before expiry if blocked.

## Verify each save on the operator

Use the full successful label from the VM log, including its suffix. Keep the two downloads together.
On download failure retry into a new folder. If the pair is bad or incomplete request a fresh save.

```bash
read -r -p 'Snapshot label: ' snap
d=$(mktemp -d "$scratch/save.XXXXXXXX")
gc storage cp "$artifacts/$vm/$snap/$snap.tgz" "$artifacts/$vm/$snap/$snap.sha256" "$d/"
(cd "$d" && sha256sum "$snap.tgz" | cmp - "$snap.sha256")
tar -tzf "$d/$snap.tgz"
```

Require only regular expected files and directories under `p02c-records` and optionally
`p02c-attempt-4`, plus `p02c-run.log` and `p02c-machine.txt`. Reject links, absolute paths
and traversal (check `tar -tvzf "$d/$snap.tgz"`). Extract privately.

```bash
mkdir "$d/files"
tar -xzf "$d/$snap.tgz" -C "$d/files"
src=$d/files
```

The publication block compares both inputs with main before changing Git. Set `kind` to `hourly`, `complete`, `stop` or `incomplete`.
For a completed run require grid, sentinels, progress, sealed data and harness hash in records.
For STOP require the archive and its hash. For incomplete runs record every missing file privately.
Use the following in the operator shell for each save. It verifies any harness digest before changing
the branch. With no file, hash zero bytes (`/dev/null`) and mark absence explicitly. A present empty
file has size 0. A missing harness hash on an incomplete run gets an independently computed digest,
reported as such. On mismatch stop publication, preserve both copies privately and report.

```bash
read -r -p 'Save kind: ' kind
publish_save() (
  set -euo pipefail
  case "$kind" in
    hourly|incomplete) ;;
    complete)
      for f in grid.jsonl sentinels.jsonl progress.jsonl sealed.jsonl sealed.sha256; do
        test -s "$src/p02c-records/$f"
      done ;;
    stop) test -s "$src/p02c-attempt-4/sealed.sha256" ;;
    *) exit 1 ;;
  esac
  test "$(git branch --show-current)" = "$branch"
  git diff --quiet
  git diff --cached --quiet
  records=$p/p02c-records
  attempt=$p/p02c-attempt-4
  for f in queue.json heavy.json; do
    git show "$base:$records/$f" | cmp - "$src/p02c-records/$f"
  done
  clean=$(mktemp -d "$d/public.XXXXXXXX")
  for dest in "$clean/p02c-records" "$clean/p02c-attempt-4"; do
    from=$src/${dest##*/}
    if test ! -d "$from"; then continue; fi
    mkdir "$dest"
    for f in queue.json heavy.json grid.jsonl sentinels.jsonl progress.jsonl; do
      if test -f "$from/$f"; then
        cp "$from/$f" "$dest/"
        cmp "$from/$f" "$dest/$f"
      fi
    done
    if test "$kind" = stop && test "$dest" = "$clean/p02c-records"; then continue; fi
    raw=$from/sealed.jsonl
    if test -f "$raw"; then
      hash=$(sha256sum < "$raw" | cut -d' ' -f1)
      bytes=$(stat -c %s "$raw")
    else
      hash=$(sha256sum < /dev/null | cut -d' ' -f1)
      bytes=absent
    fi
    printf '%s  sealed.jsonl\n' "$hash" > "$dest/sealed.sha256"
    printf '%s\n' "$bytes" > "$dest/sealed.bytes"
    if test -f "$from/sealed.sha256"; then cmp "$from/sealed.sha256" "$dest/sealed.sha256"; fi
    if test "$kind" != hourly && test -f "$raw"; then
      private=/mnt/project-files/x138/p02c-attempt-4
      mkdir -p "$private"
      cp -n "$raw" "$private/sealed.jsonl"
      (cd "$private" && sha256sum -c -) < "$dest/sealed.sha256"
      test "$(stat -c %s "$private/sealed.jsonl")" = "$bytes"
    fi
    if test -f "$raw"; then (cd "$from" && sha256sum -c -) < "$dest/sealed.sha256"; fi
  done
  # Clear both branch folders before copying anything, including on STOP.
  git rm -rq --sparse --ignore-unmatch -- "$records" "$attempt"
  for dest in "$records" "$attempt"; do
    test ! -e "$dest"
    public=$clean/${dest##*/}
    if test ! -d "$public"; then continue; fi
    mkdir "$dest"
    for file in "$public"/*; do
      cp "$file" "$dest/"
      cmp "$file" "$dest/${file##*/}"
      git add -f --sparse -- "$dest/${file##*/}"
    done
  done
  git diff --cached --name-only
  git diff --cached --quiet --no-renames -- ':(glob)**/sealed.jsonl'
  if ! git diff --cached --quiet; then git commit -m "X138 attempt 4 $kind"; fi
  git diff --cached --quiet --no-renames -- ':(glob)**/sealed.jsonl'
  git diff --quiet --no-renames "$base" HEAD -- ':(glob)**/sealed.jsonl'
  git push origin "HEAD:refs/heads/$branch"
)
publish_save
```

Run `publish_save` as a standalone command so errors abort it. On failure keep the private downloads,
inspect names only and resolve before continuing. Never push a commit containing raw sealed data.
Repeat the staged-name and base checks before **every** push. Keep the private bucket copy until
the owner confirms receipt. Snapshots expire after 30 days, so verify the project copy immediately
after final verification and obtain confirmation well before expiry. Never replace a different project file.

Neither `p02c_calibrate.py` (write_sha and archive) nor plan sections 4.5, 5 and 10 require sealed
data in Git. Plan section 4.5 needs the local file for `--final`. Only after freeze, the owner runs
the following inside a fresh private copy of the completed records outside Git, before the one
opening with `--final`. Never fit a stopped, incomplete or ineligible run.

```bash
cp -n /mnt/project-files/x138/p02c-attempt-4/sealed.jsonl .
sha256sum -c sealed.sha256
test "$(stat -c %s sealed.jsonl)" = "$(cat sealed.bytes)"
```

## Delete and report

Delete promptly after verified backup, or immediately on setup or idle failure. Also check after
automatic deletion or budget stop. Resolve leftover run disks privately.

```bash
gc compute instances delete "$vm" --zone="$zone"
gc compute instances list
gc compute disks list
```

Open one PR from `claude/x138-calibrate-g` to plans main titled
"X138 calibration records (p02c attempt 4, Google)". State the outcome, missing files and eligibility.
Report privately to X138 with the PR, commit, snapshot label, private verification and cleanup status,
machine file and CPU comparison, idle verdict and worst minute, hours and estimated cost. Include the
completion, STOP or error, restart lines, status, projection, trims, V1, top-up and cuts, final and last
state, line counts of grid, sentinels and progress, and sealed digest and size. Remove private scratch
and snapshots after owner confirmation. Keep the project copy private through the plan's opening.
