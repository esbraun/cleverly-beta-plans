# X315 paired advisory runner brief

**Historical only.** Superseded by [plan rev 4](plan.md). No run authority.

PRIORITY: fix study

**No launch authority.** After independent clearance of this brief, only the
coordinator's assigned run-only runner and private operator may execute it.
GCP only by X315 instruction, including checks, smoke and recovery. No local
or hosted runner fallback. Neither pilot nor acceptance nor registered studies
are assigned here. Do not apply the [pilot seed repair](seed-repair.md).
Preserve the [matrix](projections.md), [adapter rules](impact-operator.md)
and all paired arms, controls, original seeds, phases, stream and key order.
No edits to code, tests, artifacts, thresholds or schedules. No extensions,
selective retries, registrations, library commits or PRs. The coordinator
owns interpretation and plans handoff.

## Assignment and reservation

One unsharded Spot c3d-standard-8, label `x315-impact-a`, seven hours,
USD 0.91 reserved at USD 0.13/hour against the shared USD 50 Pacific-month
limit. Allow the slot and operator wait plus three waves of up to two CPU
hours per lane and one hour total for setup, checks, transfers and pushes.
This is a planning bound, not measured wall time. No paired rate yet.
The previous GCP diagnostic took 19 seconds for ten smoke draws including
verification on another design. Do not extrapolate that to these fits.
At 600 seconds reserved for summary, 240 rounds need less than 27.5 CPU
seconds each before startup costs, 200 need less than 33. S6 forecasts
seven pairs at 807 seconds plus one archive at 403.5 seconds and summary
with 547.5 seconds left. Use actual timing below. Do not run out the clock.

Before launch **and before each wave**, including a resumption, require
fresh coordinator confirmation after fetching both repos, checking both
mains, row ownership, overlapping work, registry additions, measured source
and data changes since the reviewed pins, independent reviews, capacity,
budget and remaining time. No saved clearance. If delayed between waves,
secure the checkpoint and delete the VM rather than pay for idle time.

Serialize X315 launch assignments. The ledger controls spend but cannot
reserve a slot against a concurrent launch. Recheck the live count just
before launch, coordinate using the plans log and defer to any prior
assignment. Never launch X315 waves on separate machines concurrently.

Use [operator.md](operator.md) **Slot and launch** verbatim in plans
PowerShell after setting the following. Follow the [VM guide](../../guide/study-vm.md)
on privacy, cost and recovery. Never expose identifiers, settings, bucket
paths, accounts, credentials, raw CLI output or logs. No credentials copied
to the VM. Use only the launcher, check the shared three-instance limit,
preview before launch, wait for this VM's ready file and use IAP. Stop on
a lock, budget stop, partial failure or unclear state. No bypass, capacity
substitution or blind retry. Report launch, stop and replacement privately.

```powershell
$label = 'x315-impact-a'
$hours = 7
```

## VM preparation

Run [operator.md](operator.md) **Worker** with these variables set first.
Keep its lean checkout, LF checks, eight CPUs and locked dev environment.

```bash
export BRANCH=codex/x315-impact
export PIN=bad6035c4df8e49e328a700d4a95ae7d353c4c64
```

Then prepare both trees and warm historical Git objects. No branch updates
during the run. Require all twelve focused modules green before any probe.

```bash
source "$HOME/x315.env"
cat >>"$HOME/x315.env" <<'ENV'
umask 077
export PIN=bad6035c4df8e49e328a700d4a95ae7d353c4c64
export BASE=b10cc1be8534834ad78a2e4980b2b69247bae7af
export HIST=c7f6f61e36b4d2d9c449886d215934e609553409
export PYTHONHASHSEED=0 CLEVERLY_THREAD_LIMIT=1 PYTHONPATH="$HOME/library/src"
export O="$HOME/x315-impact-out"
export D="$HOME/x315-ops"
ENV
source "$HOME/x315.env"
mkdir "$O" "$D"
test "$(git rev-parse '@{u}')" = "$PIN"
git switch --detach "$PIN"
git fetch --no-tags origin "$BASE" "$HIST"
git worktree add --detach --no-checkout "$HOME/ancestor" "$BASE"
git show "$BASE":.lean-checkout | git -C "$HOME/ancestor" sparse-checkout set --no-cone --stdin
git -C "$HOME/ancestor" checkout --detach "$BASE"
paths=(tests/canonical/{tmle3,tmle_weighted,tmle_learned_weighted}/replicates.parquet
       tests/canonical/{small_sample_wald,asymmetric_wald,tmle3_cvtmle,cvtmle_fold,zepid_cvtmle,default_bands,band_t_reference,learner_assessment_point,learner_assessment_reassignment}/property-replicates.parquet
       tests/canonical/learner_assessment_reassignment/run/L1-1000-P-ins.jsonl)
for tree in "$HOME/library" "$HOME/ancestor"; do
    (cd "$tree"
     printf '/%s\n' "${paths[@]}" | git sparse-checkout add --stdin
     for p in "${paths[@]}" tests/canonical/adaptive_tmle_trial/controls.csv; do
         test -s "$p"
         test "$(git hash-object --no-filters "$p")" = "$(git rev-parse "HEAD:$p")"
     done
     test -z "$(git ls-files --eol -- '*.py' '*.csv' '*.json' | grep -E 'w/(crlf|mixed)' || true)"
     test -z "$(git status --porcelain -uall)")
done
for p in tests/canonical/{small_sample_wald,asymmetric_wald}/{manifest.json,properties.csv,falsifiers.csv,property-replicates.parquet} \
         tests/canonical/sparse_arm_support/{provenance.json,registered-summary.json,registered-report.txt}; do
    git show "$HIST:$p" >/dev/null
done
uv sync --locked --python 3.13 --extra dev --extra docs
set -- tests/unit/test_x315_impact_*.py
test "$#" = 12
python -m pytest -q --tb=short -p no:cacheprovider "$@" tests/unit/test_test_tiers.py
python - <<'PY'
from tests.diagnostics.x315_impact.run import ROOT, verify_sources
from pathlib import Path
import os
print(verify_sources(ROOT, Path.home() / "ancestor", os.environ["PIN"], os.environ["BASE"]))
PY
```

Record both source digests privately for journal verification. Require the
same versions and digests on replacement. Stop on any discrepancy.

## Waves

Create these files once on each VM. Each line is one independent process.
The original streams take the first 240 keys each unless limited by the
registration or matrix. Variable uses 200, asymmetric uses 200 per half,
point uses 200 with the first two full paired ladders, S6 uses up to 30
complete 400-draw sets with the original 30 denominator. Require both Wald
censuses including forced zeros, the trial host comparator, the S6
20271308/20271306 distinction and the four sparse streams plus six fixed
witnesses. Preserve X313 ownership. No splitting inside a registration.

```bash
source "$HOME/x315.env"
cat >"$D/waves" <<'EOF'
1 ordinary tmle3
1 ordinary tmle_weighted
1 ordinary tmle_learned_weighted
1 options in_sample_design_width
1 options option_outcome_by_arm
1 options option_treatment_adjustment
1 options option_stopping_point
1 options omitted_variable_bound
2 variable variable_importance
2 bands default_bands
2 bands band_t_reference
2 crossfit tmle3_cvtmle
2 crossfit cvtmle_fold
2 crossfit zepid_cvtmle
2 bands adaptive_tmle_trial
2 wald small_sample_wald
3 wald asymmetric_wald
3 nested learner_assessment_point
3 nested learner_assessment_reassignment
3 sparse sparse_arm_support
EOF
cat >"$D/one" <<'SH'
source "$HOME/x315.env"
a=$1
r=$2
trap 'echo $? >"$D/$r.exit"' EXIT
python -m tests.diagnostics.x315_impact.run --adapter "$a" --registration "$r" \
    --archive "$HOME/ancestor" --head-sha "$PIN" --archive-sha "$BASE" --output "$O/$r"
SH
cat >"$D/start" <<'SH'
source "$HOME/x315.env"
mkdir "$D/launch-$1"
while read -r w a r; do
    if test "$w" != "$1"; then continue; fi
    if test -d "$O/$r"; then
        last=$(find "$O/$r" -maxdepth 1 -name '*.json' | sort | tail -1)
        test -n "$last"
        if grep -q '^{"event":{"report":' "$last"; then continue; fi
    fi
    test ! -e "$D/$r.pid"
    nohup bash "$D/one" "$a" "$r" >"$D/$r.log" 2>&1 </dev/null &
    echo $! >"$D/$r.pid"
done <"$D/waves"
SH
```

Run each line below **separately**, in order, only upon its own clearance.
Before advancing require previous wave completion, verified push, reporting
and no unresolved execution issue. Never start the same handle twice.

```bash
source "$HOME/x315.env" && bash "$D/start" 1
source "$HOME/x315.env" && bash "$D/start" 2
source "$HOME/x315.env" && bash "$D/start" 3
```

## Monitoring and first round

Keep the session active throughout with foreground two-minute sleep and
checks. Never end a turn mid-run. Check immediately after dispatch and
after reconnecting, then repeat with the sleep. Watch expiry, memory,
disk space and transfer time. Check original handles on disconnect.

```bash
source "$HOME/x315.env"
sleep 120
df -h "$HOME"
free -h
for p in "$D"/*.pid; do
    b=${p%.pid}
    r=${b##*/}
    echo "$r"
    if test -f "$b.exit"; then cat "$b.exit"; else ps -p "$(cat "$p")" -o etime=,time=,stat=; fi
    find "$O/$r" -name '*.json' -type f | wc -l
done
```

At first complete round and each checkpoint run the following. A completed
`round/0/end` implies all first-round adapter checks and archive comparisons
passed. Verify each subsequent new route too. Archive matches the guard-off
candidate on first use, with calibration retained. Empty Wald schedules must
have a verified census and summary. Report first CPU, archive count, startup,
sustained round costs, elapsed wall time and revised ETA to the coordinator.

```bash
source "$HOME/x315.env"
python - <<'PY'
import json, os
from pathlib import Path
for folder in sorted(Path(os.environ["O"]).iterdir()):
    ev = [json.loads(p.read_bytes())["event"] for p in sorted(folder.glob("[0-9]*.json"))]
    v = {e["step"]: e["value"] for e in ev if "value" in e}
    ends = [k for k in v if k.startswith("round/") and k.endswith("/end")]
    costs = [v[k] - v[k[:-4]] for k in ends]
    report = ev[-1].get("report", {}) if ev else {}
    print(folder.name, "rounds", len(costs), len(v.get("schedule", [])),
          "startup", v.get("round/0"), "first", costs[:1], "recent", costs[-3:],
          "archives", sum(k.endswith("/archive") for k in v),
          "status", report.get("status"), report.get("cpu_seconds"), report.get("overrun_seconds"))
PY
```

For a conservative ETA use measured wall/CPU and the slower of first and
recent round rates, limited by remaining CPU plus transfer and setup time.
Escalate immediately if >50% late or at risk of expiry. Driver accounts
7,200 CPU seconds per registration including startup, children, interruptions
and summary. Its previous-round admission with 600 seconds reserved cannot
guarantee an individual step finishes in time. Never extend the cap. Preserve
and flag any overrun. `budget` is terminal, unresolved where short.
`complete` describes schedule only. Require exit 0 with one matching terminal
report for either, check verified route hashes, attempted/paired/completed
counts, round costs, interruptions, summary when applicable and missing keys.
Preserve adverse outcomes, incomplete partners and all flags. On `blocked`,
nonzero exit, lost process, promotion, anchor, method, timing or archive
mismatch, secure all available journals, notify the coordinator and hold
new starts. Keep monitoring already running handles. Never clear a block.

## Immutable checkpoint chain

Snapshot after the first round, each finished registration, at least every
30 minutes and well before expiry. Use successive global four-digit numbers
starting at 0001. Never reuse a label. Keep one transfer in flight. Each
archive adds only new numbered events to the preceding verified prefix.
A zero-change check needs no upload. Keep temporary files, logs and process
markers out. Save this as `$D/journal.py` on the VM and the same text as
`journal.py` in private operator scratch. The operator uses Python 3.12+
with assertions enabled. Use the same `waves` file there too. Create operator scratch and the
worktree below before saving the two files there.

```python
import hashlib, json, os, re, sys, tarfile
from pathlib import Path

mode, root, target = sys.argv[1:]
root, target = Path(root), Path(target)
allowed = {r: a for w, a, r in (s.split() for s in Path(__file__).with_name("waves").read_text().splitlines())}
pins = {"bad6035c4df8e49e328a700d4a95ae7d353c4c64", "b10cc1be8534834ad78a2e4980b2b69247bae7af"}
def pack(x):
    return json.dumps(x, sort_keys=True, separators=(",", ":"), allow_nan=False).encode()
def check(r, i, prev, raw):
    rec = json.loads(raw)
    e = rec["event"]
    assert raw == pack(rec) and set(rec) == {"event", "sha256"}
    h = hashlib.sha256(pack([prev, i, e])).hexdigest()
    assert rec["sha256"] == h
    if i == 0:
        x = e["identity"]
        assert x["adapter"] == allowed[r] and x["registration"] == r and set(x["sources"]) == pins
        print(r, x)
    else:
        assert "identity" not in e
    if "report" in e:
        print(r, i, e["report"]["status"])
    return h, "report" in e

assert __debug__
if mode == "stage":
    # target is a fresh staging directory. The sibling saved tree contains
    # hard links to exactly the previously acknowledged events.
    saved = target.parent / "saved"
    target.mkdir()
    for d in sorted(root.iterdir()):
        r = d.name
        assert r in allowed and d.is_dir() and not d.is_symlink()
        prev, done = None, False
        for i, p in enumerate(sorted(d.glob("[0-9]*.json"))):
            assert not done and p.name == f"{i:08}.json" and p.is_file() and not p.is_symlink()
            prev, done = check(r, i, prev, p.read_bytes())
            old = saved / r / p.name
            if old.exists():
                assert old.read_bytes() == p.read_bytes()
            else:
                (target / r).mkdir(exist_ok=True)
                os.link(p, target / r / p.name)
    for p in saved.glob("*/*.json"):
        assert (root / p.relative_to(saved)).is_file()
elif mode == "import":
    # root is private, initially empty. Apply deltas in order once only.
    state = {}
    with tarfile.open(target, "r:gz") as t:
        seen = set()
        for m in t:
            assert m.name not in seen
            seen.add(m.name)
            if m.isdir():
                assert m.name == "." or m.name in {"./" + r for r in allowed}
                continue
            match = re.fullmatch(r"\./([a-z0-9_]+)/([0-9]{8})\.json", m.name)
            assert match and m.isfile() and not m.issparse()
            r, n = match.groups()
            assert r in allowed
            d = root / r
            if r not in state:
                old = sorted(d.glob("*.json"))
                prev, done = None, False
                for i, p in enumerate(old):
                    assert not done and p.name == f"{i:08}.json"
                    prev, done = check(r, i, prev, p.read_bytes())
                state[r] = len(old), prev, done
            i, prev, done = state[r]
            assert not done and i == int(n)
            prev, done = check(r, i, prev, t.extractfile(m).read())
            state[r] = i + 1, prev, done
        assert state
        for m in t.getmembers():
            if m.isfile():
                (root / Path(m.name).parent).mkdir(mode=0o700, exist_ok=True)
                t.extract(m, root, filter="data")
else:
    raise ValueError(mode)
```

On the VM set `snapshot` to the next label. Use the [VM upload block](../../guide/study-vm.md#operator-steps)
in the same subshell as shown. Sorting keeps members in sequence. Remove
owner metadata. Review privately for sensitive content before any Git push.
Quarantine problematic output unchanged in private storage and escalate.

```bash
source "$HOME/x315.env"
snapshot=0001
mkdir -p "$D/saved"
stage="$D/$snapshot"
python "$D/journal.py" stage "$O" "$stage"
test -n "$(find "$stage" -type f -print -quit)"
(
export TAR_OPTIONS='--sort=name --owner=0 --group=0 --numeric-owner'
O=$stage
bucket=$(curl -fsS -H 'Metadata-Flavor: Google' http://metadata.google.internal/computeMetadata/v1/instance/attributes/study-artifacts)
dest="$bucket/$(hostname -s)/${snapshot:?}"
tar -C "${O:?}" -czf "$HOME/$snapshot.tgz" . &&
  (cd "$HOME" && sha256sum "$snapshot.tgz" > "$snapshot.sha256") &&
  gcloud storage cp "$HOME/$snapshot.tgz" "$HOME/$snapshot.sha256" "$dest/" --if-generation-match=0
)
```

On the private operator machine from plans, create once. On takeover use
the existing remote branch in a clean worktree and replay its ordered parts
into empty scratch before continuing. GitHub write credentials stay here.

```powershell
$branch = 'codex/x315-impact-ckpt'
$work = "$HOME/codex-x315-impact-ckpt"
$scratch = "$HOME/x315-impact-a"
New-Item -Type Directory -Path "$scratch/review" -Force:$false -ErrorAction Stop
git worktree add -b $branch $work HEAD
if ($LASTEXITCODE) { throw 'Check existing checkpoint branch' }
```

Use the [guide download block](../../guide/study-vm.md#operator-steps)
from `$scratch` with matching `$snapshot` and `$vm`. Require successful
transfer, SHA256 and safe member listing. After its Pop-Location, run the
following in scratch. Match every identity including both exact digest
values to preparation, check versions and terminal reports before pushing.
A failed import requires fresh reconstruction from verified parts.
Only verified compressed journal deltas and their SHA256 go to Git.

```powershell
Set-Location $scratch
$src = "$scratch/$vm-$snapshot"
python journal.py import review "$src/$snapshot.tgz"
if ($LASTEXITCODE) { throw 'Bad journal' }
```

After inspection split losslessly into 80 MiB chunks. Allow at least five
minutes for pushes. On server `commit_refs` use the [REST Git data fallback](../../guide/environment.md#cloud-sessions).

```powershell
$rel = "ckpt/x315/impact/$snapshot"
$out = "$work/$rel"
New-Item -Type Directory -Path $out -ErrorAction Stop
Copy-Item -LiteralPath "$src/$snapshot.sha256" -Destination $out -ErrorAction Stop
@'
import hashlib, pathlib, sys
p, out = map(pathlib.Path, sys.argv[1:])
with p.open("rb") as f:
    i = 0
    while data := f.read(80 * 1024**2):
        (out / f"part-{i:05}").write_bytes(data)
        i += 1
h = hashlib.sha256()
for q in sorted(out.glob("part-*")):
    h.update(q.read_bytes())
assert h.hexdigest() == (out / (p.stem + ".sha256")).read_text().split()[0]
'@ | python - "$src/$snapshot.tgz" $out
if ($LASTEXITCODE) { throw 'Bad split' }
git -C $work -c core.autocrlf=false add -f --sparse -- $rel
if ($LASTEXITCODE) { throw 'Stage failed' }
git -C $work commit -m "X315 preserve advisory checkpoint $snapshot"
if ($LASTEXITCODE) { throw 'Commit failed' }
git -C $work push -u origin "HEAD:refs/heads/$branch"
if ($LASTEXITCODE) { throw 'Verify remote before recovery' }
```

Confirm remote HEAD and record the relative snapshot, attempt label,
digest and commit. Only then acknowledge that delta on the VM.

```bash
source "$HOME/x315.env"
snapshot=0001
cp -al "$D/$snapshot/." "$D/saved/"
```

## Recovery and release

Check the original process, markers and cloud state before any action.
After verified backup delete the assigned instance immediately and check
its disk even after preemption, using the [guide cleanup commands](../../guide/study-vm.md#operator-steps).
A replacement requires confirmation the old job stopped, coordinator
approval, a fresh unused attempt letter, slot, preview, equivalent template
and measured remaining hours plus one rounded up. Return to the coordinator
after repeated preemption. Never move a started registration to another
platform. Preserve the latest available verified chain including in-flight
steps. Reconcile any uploaded but unpushed delta first. Report any lost
work or uncertain CPU accounting before resuming. Never erase elapsed charges.

Hold an incomplete registration when its last verified snapshot could omit
subsequent work with unknown CPU cost. A prefix ending in a completed step
or the identity alone does not charge later lost work. Only a recorded
started operation triggers the interrupted-step charge. Require reviewed
reconciliation and an enforceable remaining budget before any such resume.
Otherwise retain the incomplete registration without further work.

Recreate preparation and scripts only. For each delta in order on the new
VM use the old attempt's relative VM label, snapshot number and independently
verified digest from the checkpoint branch. The example uses the first
attempt. For expired private objects reconstruct on the VM from the public
checkpoint branch at the verified commit by concatenating that directory's
`part-*` in lexical order into the named tgz and checking the same digest.
No GitHub write access required. For that fallback run this once on the
replacement VM, then substitute the cat command for each storage cp.
Set CKPT to the verified checkpoint commit. Do not pull on the running tree.

```bash
source "$HOME/x315.env"
git clone --filter=blob:none --no-checkout --single-branch --branch codex/x315-impact-ckpt \
    https://github.com/esbraun/cleverly-beta-plans.git "$D/checkpoints"
git -C "$D/checkpoints" sparse-checkout set ckpt/x315/impact
git -C "$D/checkpoints" checkout --detach "${CKPT:?verified commit}"
# For each snapshot in the restore loop below, replace gcloud storage cp with
# cat "$D/checkpoints/ckpt/x315/impact/$snapshot"/part-* >"$D/$snapshot.tgz"
```

```bash
source "$HOME/x315.env"
old=study-x315-impact-a-s1-of-1
snapshot=0001
bucket=$(curl -fsS -H 'Metadata-Flavor: Google' http://metadata.google.internal/computeMetadata/v1/instance/attributes/study-artifacts)
gcloud storage cp "$bucket/$old/$snapshot/$snapshot.tgz" "$D/$snapshot.tgz"
printf '%s  %s\n' "${expected:?set verified SHA256}" "$D/$snapshot.tgz" | sha256sum -c -
python "$D/journal.py" import "$O" "$D/$snapshot.tgz"
```

After the last import, run `source "$HOME/x315.env"` and
`cp -al "$O" "$D/saved"` once on the fresh VM. Check mode 0700, full
prefixes, identities, terminal states and last incomplete operation. Do
not relaunch blocked, budget or complete records. After clearance use the
same start command for only the unfinished wave. Confirm replay revalidates
anchors, the identical schedule and any shortcut, retaining prior results
and charging interrupted steps. A discrepancy stops work.

Report final checkpoint commit, labels, focused tests, exits, pair and
round counts, CPU, interruptions, flags, shortfalls, elapsed times, actual
start-to-delete hours times USD 0.13 as an estimate separate from billing,
and confirmation of disk and instance absence. No shard merge. The row
reviews the complete private reconstruction and records its decision.

Scratch: disposable VM home library, ancestor, x315.env, x315-impact-out,
x315-ops including logs, scripts, markers and stages, snapshot tgz and sha256
files and VM caches. Private operator `$HOME/x315-impact-a` and clean pushed
worktree `$HOME/codex-x315-impact-ckpt`. Remove only this operator scratch and
worktree after verified push and confirmed receipt.
