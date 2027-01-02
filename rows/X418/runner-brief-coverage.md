PRIORITY: fix study
# X418 confirmation
Place: Google. The design is reviewed. HOLD until the reviewer sends the two pins.

One 8-vCPU Spot VM, shard 1 of 1, 100 deterministic parts. About 9.27
CPU-hours plus imports, allow 4 hours to delivery and 6 hours before expiry.
At the plans root preview python tools/study_vm.py x418-confirm --hours 6.
Only the assigned operator may add --launch after checking hold, fleet,
ledger, budget and private settings. Wait for ready.txt. Use guide/study-vm.md.

The smoke pin is codex/x413-repair d78172a3804af42e3e56025da46c99f4b563520c.
Do not launch on that pin. The reviewer sends the pins once the joined build
of X413 is cleared, merged or not. The library must still hold the 628 floors. Verify clean HEADs equal upstream and those SHAs.
Confirm both scripts match the declaration and the counts still exist.
Ensure the declaration reserves the stream. Lean checkout, no canonical
inputs or sparse additions. From the library root use locked Python 3.13
dev sync without installing the project. Set private E to an env file
defining P (plans root), O (new absolute output), BUCKET (assigned VM
artifact prefix) and these lines

    export P O BUCKET
    export B="$P/rows/X418/probes" PATH="$PWD/.venv/bin:$PATH" PYTHONPATH=src:.
    export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1
    export NUMEXPR_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1
    snapshot() (
      set -eo pipefail
      cd "$O"
      files=([0-9]*.gz)
      test -f "${files[0]}" || exit 0
      t=$(mktemp -d)
      tar -czf "$t/data.tgz" "${files[@]}"
      cd "$t"
      sha256sum data.tgz > data.sha256
      gcloud storage cp data.tgz data.sha256 "$BUCKET/$(hostname -s)/$(date +%s%N)-$$/" --if-generation-match=0
      rm data.tgz data.sha256
      rmdir "$t"
    )
    export -f snapshot

Check nproc --all gives 8. Use six workers and one numerical thread each.
Stop on any failed check. No optimization flags. Run once after clearance

    source "$E"
    python "$B/gate.py" size || exit 1
    mkdir -p "$O"
    seq 0 99 | xargs -P6 -n1 bash -c '
      set -eo pipefail
      t="$O/$1.gz"
      test ! -f "$t" || exit 0
      python "$B/confirm.py" confirm "$1" | gzip > "$t.tmp"
      test "$(gzip -dc "$t.tmp" | wc -l)" = 1200
      mv "$t.tmp" "$t"
      snapshot
    ' _ >"$O.log" 2>&1 &
    pid=$!

Save pid in E. Keep the session active until done. Repeat at timeout 3300000 ms

    source "$E"
    python "$P/tools/wait_run.py" --pid "$pid" --log "$O.log" --done-file "$O.done" --progress-cmd 'ls "$O"/*.gz | wc -l' --checkpoint-cmd 'bash -c snapshot' --max-minutes 50

If interrupted use 9 minutes and 600000 ms and report it. Verify exit and
100 parts. Snapshot before expiry. Operator verifies checksums and gzip
integrity after each part and hourly. Push complete parts from a second
worktree only to x418-confirm-ckpt with git add -f --sparse. Use the guide
fallback on commit_refs. No write credentials on the VM. For recovery
confirm old VM gone, same platform and pins, fresh label and O, restore only
verified parts and resume unchanged. Never repeat a part to alter a verdict.

Operator merges exactly 0.gz through 99.gz once on verified downloads

    source "$E"
    set -o pipefail
    gzip -dc "$O"/*.gz | python "$B/gate.py" merge >"$O.report"

Require exit zero, 2412 rows, three counts of targets and one decision. Publish all parts, timings,
pins, declaration, report and every failed target in the results review.
Follow section 5. No tuning or automatic shipping.
Scratch: O, log, report, temporary archives, downloads and private snapshots.
After verified handoff delete these, confirm disk and VM deletion, reconcile spend.
