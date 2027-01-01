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

The run times CPU work, so **nothing else may run on this VM**: no second job, no tests, no large copies.
Attempts 1-3 stopped on noisy machines; use none of their records.

Do not change code, the harness, `queue.json`, `heavy.json`, the designs or any setting, and do not rerun
anything to change a result. **Never open, print, summarise, `cat`, `head`, `grep` or diff a `sealed.jsonl`**,
in any folder, snapshot or PR page: the X138 thread opens it once, after its model is frozen. You may commit
only the files the run writes, to `claude/x138-calibrate-g`, and open one PR from it into plans `main`. The
X138 thread merges that PR.

## Launch the VM (operator machine, from plans main)

```bash
python tools/study_vm.py x138-p02c-4 --timing --hours 24            # preview
python tools/study_vm.py x138-p02c-4 --timing --hours 24 --launch
```

The VM is `study-timing-x138-p02c-4-s1-of-1`. Follow [the VM guide](../../guide/study-vm.md#operator-steps) for
the ready file, the SSH command and the privacy rules. If the create fails for quota or capacity, try another
zone of the region with `--zone` after inspecting what was reserved. Do not fall back to Spot, to another machine
type or to two threads per core: report instead.

## Set up (on the VM)

```bash
sudo systemctl disable --now unattended-upgrades apt-daily.timer apt-daily-upgrade.timer man-db.timer google-cloud-ops-agent 2>/dev/null
cd ~ && git clone -q --filter=blob:none https://github.com/esbraun/cleverly-tmle.git
cd ~/cleverly-tmle && git checkout -q --detach 45645f681277d86eeb02caeaabf3206d14cba452
uv venv --python 3.13 && uv sync --locked --extra dev
cd ~ && git clone -q --depth 1 --filter=blob:none --no-checkout https://github.com/esbraun/cleverly-beta-plans.git
cd ~/cleverly-beta-plans
git sparse-checkout set rows/X138/probes/p02c-designs rows/X138/probes/p02c-records external-review/library-audit-2026-12-06/harness
git checkout -q main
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
ls $OUT
$PY $P hull --out $OUT | tail -1
```

Start **every** later shell on the VM with `. ~/p02c.env`. This run is the exception to the guide's rule on
thread limits: they stay **unset**, because the harness sets them for each fit and refuses to start otherwise.

Go on only if all of these hold. If one does not, do not launch: report it and delete the VM.

- `nproc --all` is 4 and `Thread(s) per core` is 1;
- `cleverly` loads from `~/cleverly-tmle` and scikit-learn is 1.9.1;
- `$OUT` holds only `queue.json` and `heavy.json`;
- the last line is `HULL OK`.

Then the idle check, with no SSH session doing anything else for 15 minutes:

```bash
. ~/p02c.env; nohup $PY $P idle --minutes 15 > ~/p02c-idle.log 2>&1 &
```

Its last line must be `IDLE PASS`. On `IDLE FAIL`, find the process with `top`, stop it if it is a system
service that the run does not need, and repeat once. After a second failure do not launch: report the log.

## Launch the run

```bash
. ~/p02c.env
nohup $PY $P run --out $OUT >> ~/p02c-run.log 2>&1 &
echo $! > ~/p02c.pid
nohup rows/X138/probes/p02c_vm_checkpoint.sh loop $(cat ~/p02c.pid) >> ~/p02c-ckpt.log 2>&1 &
```

Open a new SSH session and check that the process lives, `~/p02c-run.log` has a `BURN-IN` line and
`~/p02c-ckpt.log` ends in `exit 0`.

The VM now saves a snapshot every 30 minutes by itself. The run's log holds no sealed timing, by design. It prints
`BURN-IN`, one line per grid fit, `WINDOW <i> pass|discarded|crash`, `STATE ...`, `BLOCK <b> END`,
`PROJECTION <h> h`, possibly `TRIM`, `V1 at block 2 end`, `TOP-UP`, possibly `TOPUP CUT`, `FINAL STATE`, and at
the end `RUN COMPLETE` or `STOP: <reason>`. `set flag FAIL` on a window is not a fault.

## Check every hour

```bash
. ~/p02c.env; kill -0 $(cat ~/p02c.pid) && echo running || echo ended
tail -2 ~/p02c-run.log; tail -1 ~/p02c-ckpt.log; $PY $P status --out $OUT
```

One short check an hour, nothing more: your CPU use on the VM can discard a window. After each check download the
newest snapshot, verify its checksum as the guide says, list it with `tar -tzf`, extract it into a fresh folder
and push `p02c-records/` (and `p02c-attempt-4/` if present) to `claude/x138-calibrate-g`, a branch from plans
main, with `git add -f --sparse`. The last line of a file in a mid-run snapshot can be cut; leave it.
Run the first checks soon after the burn-in (1-3 h) and after `PROJECTION`, and send the X138 thread the
projected hours.

## When the process ends

| log ends with | what you do |
| --- | --- |
| `RUN COMPLETE` | finish as below |
| `STOP: <reason>` | save the `status` line, run `$PY $P archive --out $OUT --attempt 4`, finish as below; do not relaunch |
| a traceback, or a one-line refusal | finish as below and report the text; do not relaunch |
| none of these (killed, VM rebooted) | run "Launch the run" again at once, unchanged. First check that no `p02c_calibrate.py` process is left, and that the time left before the VM's deletion covers the rest |

The harness decides whether a relaunch resumes. On the same boot the gap since its last record may be at most
2 h, on a new boot 6 h, with the same CPU model and count; it settles for 40-120 minutes first, and allows two
restarts. If the VM or its records are gone, do not restore them from a snapshot: report it and stop.

**Finish:**

```bash
. ~/p02c.env; lscpu | grep 'Model name' | sed 's/^/at the end: /' | tee -a ~/p02c-machine.txt
rows/X138/probes/p02c_vm_checkpoint.sh once final
```

Download and verify `final`. In its records folder `sha256sum sealed.jsonl` must equal `sealed.sha256` (this
does not print the file). Push the records, open the PR "X138 calibration records (p02c attempt 4, Google)", and
only then delete the VM and check for a leftover disk. Delete the bucket snapshots once the X138 thread confirms
that it has the report.

**Report:** the PR; `p02c-machine.txt`; the last line of the idle log and its worst minute; `RUN COMPLETE`, the
`STOP:` line or the error; every `RESTART` line; the `status` line; the `PROJECTION`, `TRIM`, `V1`, `TOP-UP`,
`TOPUP CUT`, `FINAL STATE` and last `STATE` lines; `wc -l` of `grid.jsonl`, `sentinels.jsonl` and
`progress.jsonl`; the content of `sealed.sha256`; the VM's hours and estimated cost.

Scratch: the VM's own disk, its snapshots in the private bucket, and your download folder.
