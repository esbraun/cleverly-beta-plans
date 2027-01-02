#!/bin/bash
# The brief's run block; repeated in place while the driver pauses.
. ~/env.sh
while :; do
stamp=$(date -u +%Y%m%dT%H%M%SZ)
log="$ROOT/$stamp.log"
( python -m tests.studies.x441 run --root "$ROOT" --index "$I" --jobs "$(nproc --all)" >"$log" 2>&1 && touch "$log.done" ) &
pid=$!
python "$WAIT" --pid "$pid" --log "$log" --done-file "$log.done" --progress-cmd "tail -1 '$log'" --checkpoint-cmd "test -d '$ROOT'" --max-minutes 50 || true
wait "$pid"
test -f "$log.done"
python -m tests.studies.x441 snapshot --root "$ROOT" --index "$I" --output "$ROOT/$stamp"
dest="$BUCKET/$(hostname -s)/$stamp"
tar -C "$ROOT/$stamp" -czf "$ROOT/$stamp.tgz" .
(cd "$ROOT" && sha256sum "$stamp.tgz" >"$stamp.sha256")
gcloud storage cp "$ROOT/$stamp.tgz" "$ROOT/$stamp.sha256" "$log" "$dest/" --if-generation-match=0
last=$(tail -1 "$log"); echo "BLOCK $stamp $last $(date -u +%FT%TZ)"
case $last in *paused*) ;; *complete*) echo ALL_COMPLETE; break;; *) echo UNKNOWN; exit 3;; esac
done
