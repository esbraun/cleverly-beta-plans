# X385 replay, first run: how it was continued

The reviewer's instructions to the runner, 2026-12-31 08:36 UTC.

The run stays: BASE edd7cb45, driver 1baf1cba, same directory, same ledger, no restart. This page wins over the brief where they differ.

1. **Do not touch** the running `replay.py screen longitudinal-repeated-crossfit 0`. Its 29 CPU-hours are accepted. Stop only its dispatcher: the parent process `replay.py run` (and your chain script, if it would start more shards). A dispatcher must not run beside the queue. The screen goes on without its parent. Its pair stage is started by the queue below.
2. Take two studies out, before a shard of theirs starts. In the output directory `$D`:

```sh
printf '%s\n' '{"study": "learned-rule-ep-declared", "stage": "review", "error": "moved to the second run by the reviewer for its price"}' > "$D/learned-rule-ep-declared.stop"
printf '%s\n' '{"study": "learned-rule-ep", "stage": "review", "error": "moved to the second run by the reviewer for its price"}' > "$D/learned-rule-ep.stop"
```

3. With the shell setup of the brief (BLAS threads at 1), start **three** more at once from one queue, detached. Longest first:

```sh
cat > ctl/queue.py <<'PY'
import csv, os
first = """longitudinal-incremental-dropout longitudinal-incremental
learned-regimen-fold-covariance learned-regimen-ltmle-three-node learned-rule-fold-covariance
learned-rule-cvtmle learned-rule-optimal-regret longitudinal-repeated-ipsi learned-rule-learners
learned-regimen-ltmle-three-node-adaptive""".split()
out = {"learned-rule-ep", "learned-rule-ep-declared", "longitudinal-repeated-crossfit"}
s = [r for r in csv.DictReader(open(os.environ["R"] + "/shards.csv")) if r["study"] not in out]
s.sort(key=lambda r: (first.index(r["study"]) if r["study"] in first else 99, -float(r["expected_hours"])))
for r in s:
    print(r["study"], r["start"])
PY
python ctl/queue.py > ctl/queue.txt
nohup setsid xargs -a ctl/queue.txt -P 3 -L 1 sh -c \
  'python "$R/replay.py" run "$0" "$1" >> "ctl/log-$0-$1.txt" 2>&1 || exit 255' > ctl/queue.log 2>&1 &
```

   Exit 255 makes xargs start no more. Then let the others end, and tell me. A study stop exits zero and the queue goes on. Finished shards only check themselves.
4. When the crossfit screen has ended, run `python "$R/replay.py" run longitudinal-repeated-crossfit 0`. It skips the finished screen and does the pairs.
5. Each hour copy to a place off the machine: every `.sqlite` through SQLite's backup call, plus `.json`, `.jsonl.gz` and `.stop`.
6. When all shards are done: `check`, then report to me. No `reduce`, `extend` or `final` before my answer.

The clustered studies few-cluster-cross-fitted-ltmle, few-cluster-floor-cross-fitted-ltmle and few-cluster-arm-means-cross-fitted-ltmle stop, as expected. Leave their `.stop` files. Tell me at once about a stop in any other study, and if the ledger passes 140 CPU-hours.
