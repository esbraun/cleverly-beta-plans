# Tilted attributable intervals

Place: Google. Wait for independent code and declaration reviews and an authorized run.
Record the clean pushed declaration commit D with HEAD equal to upstream. Check the seed
ledger and holds first. Use the locked Python 3.13 dev environment, source and tests on the
import path, all numerical threads set to one. Use a fresh private external output directory
O and a lean checkout at D. No historical inputs. No launch from this ticket alone.

Run `python -m tests.studies.x399 smoke` first. Smoke uses the separate second key 2.
Allow four hours with two workers including verification. Keep logs and completed blocks
in private storage.

```bash
set -e
for a in 1 3 5 7; do
  b=$((a+1))
  mkdir -p "$O/$a" "$O/$b"
  python -m tests.studies.x399 run "$O/$a" "$a" & x=$!
  python -m tests.studies.x399 run "$O/$b" "$b" & y=$!
  wait "$x"
  wait "$y"
done
python -m tests.studies.x399 merge "$O"
```

Checkpoint complete CSVs with paths and checksums. After preemption restore verified
blocks for the same D and repeat the same shard commands. Each of eight shards must
have 75 blocks of 100 fits, 200 rows each. Merge once. Preserve rows.parquet,
agreement.csv, states.csv, verdicts.csv and manifest.json even on red.

Apply tests/studies/x399.md. Require all 120,000 unique finite rows. For PAR and PAF,
ordinary, few, ref_p2 and extrap need exact 99% lower coverage limits of at least .92
overall and, except ordinary, on restored rows. Both tests must fail for slope PAR,
rev3 PAF and extrap_slope PAF. Multi_logit restored coverage must reach .90 for both.
Empty required subsets fail. Report multi_tree with no gate. Investigate any failure,
including mismatches, convergence, outcome error, mixed groups and overlap. Escalate
unresolved failures before release. No additional draws or changes to gates.
