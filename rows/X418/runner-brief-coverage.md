# X418 conditional coverage
Place: Google. Hold. No launch for closure or solely to lower floors.

Only if reopened to investigate silent misses after X413, obtain independent design review
and freeze clean pushed study and plans heads. This diagnostic targets the same law and
counts as the smoke, with no registration or shipping authority. The reproducibility pin
is codex/x413-repair d78172a3804af42e3e56025da46c99f4b563520c. The merged SHA and
reviewed plans SHA do not yet exist here. Require them in the assignment, compare the
readers with the pin and re-smoke before using the merged revision. Stop on differences
until reviewed. No canonical data needed. Use the lean patterns and locked 3.13 dev sync.
Run from the library root. Set P to the absolute reviewed plans root in a private env file
E, O to a new private output directory, V to the assigned VM index 1 through 3.
Include in E

    export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1
    export NUMEXPR_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 PYTHONPATH=src:.
    export B="$P/rows/X418/probes" O V
    export PATH="$PWD/.venv/bin:$PATH"

Budget 720000 fits, 56.3 CPU-hours at 108.07 seconds per 384, allow 2x.
Three 8-vCPU Spot machines, 10 h each, roughly 5 h plus transfers at six workers.
Preview python tools/study_vm.py x418-a --shards 3 --indices 1 2 3 --hours 10
from plans, then repeat with --launch only after private quota, hold, ledger and cap checks.
Wait for each ready file. Use assigned private settings and attached identity only.
Confirm nproc --all gives 8. Each VM owns 40 consecutive parts, zero-based.

    source "$E"
    mkdir -p "$O"
    seq $(((V-1)*40)) $((V*40-1)) | xargs -P6 -n1 bash -c '
      set -eo pipefail
      t="$O/$1.gz"
      test ! -f "$t" || exit 0
      python "$B/screen.py" 1 "$1" 120 3000 | gzip > "$t.tmp"
      test "$(gzip -dc "$t.tmp" | wc -l)" = 6000
      mv "$t.tmp" "$t"
      snapshot
    ' _ >"$O.log" 2>&1 &
    pid=$!

Add this function to E. Set BUCKET privately to the assigned artifact prefix.

    snapshot() (
      set -eo pipefail
      cd "$O"
      files=([0-9]*.gz)
      test -f "${files[0]}" || exit 0
      t=$(mktemp -d)
      tar -czf "$t/data.tgz" "${files[@]}"
      cd "$t"
      sha256sum data.tgz >data.sha256
      gcloud storage cp data.tgz data.sha256 "$BUCKET/$(hostname -s)/$(date +%s%N)-$$/" --if-generation-match=0
      rm data.tgz data.sha256
      rmdir "$t"
    )
    export BUCKET
    export -f snapshot

Keep the session alive to completion. With pid saved in E, repeat with timeout 3300000 ms

    source "$E"
    python "$P/tools/wait_run.py" --pid "$pid" --log "$O.log" --done-file "$O.done" --progress-cmd 'ls "$O"/*.gz | wc -l' --checkpoint-cmd 'bash -c snapshot' --max-minutes 50

If interrupted use 9 minutes and 600000 ms and report it. Verify exit and 40 parts,
snapshot before expiry. Operator verifies checksums and gzip integrity after each part
and hourly, stages complete parts with git add -f --sparse in a separate plans worktree
on x418-coverage-ckpt, pushes there only. Use the guide fallback on commit_refs.
After preemption confirm the old VM gone, restore verified parts only to fresh O on
equivalent hardware, same V, new attempt label. Resume the same commands.
Operator merges once, O containing exactly 0.gz through 119.gz

    source "$E"
    set -o pipefail
    gzip -dc "$O"/*.gz | python "$B/read.py" merge >"$O.report"

Check exit zero before publishing. Report every loss, withholding and stratum, including
missing counts. Apply plan section 5. No seed changes, retuning or replacement draws.
Scratch: O, adjacent logs, report, temporary staging and snapshot archives, operator
downloads and private snapshots. After verified handoff delete all scratch and remote
copies, confirm VM and disk deletion and reconcile the ledger.
