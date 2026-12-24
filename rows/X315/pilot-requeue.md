# X315 pilot continuation after schedule stop

**Historical only.** Superseded by [plan rev 4](plan.md). No run authority.

PRIORITY: fix study

Subject to clean reviews and explicit assignment. Read [operator](operator.md)
and [original brief](pilot-brief.md), [amendment](seed-repair.md) and
[observed costs](pilot-stop.md). This addendum replaces the old pin, fresh
smoke command, focused test list and launch label. All monitoring, disjoint
draw counts, byte checks, backups, progress pushes, error handling, recovery,
cleanup and separate forecast clearance in the original brief apply.

Use x315-pilot-b, one VM, two hours. Check live capacity and preview before
launch. The measured projection is 3,710 CPU seconds plus verification and
setup. The budget allows one hour for setup and transfer. Do not exceed the
shared cap. Use the following values in the operator procedure.

```bash
export BRANCH=codex/x315-variance
export PIN=f56f55498c6805867d791183a0fa67329e7fb331
```

After setup detach at that PIN instead of the old pin. Keep the original
in history for source-tree verification. Use the original environment and
output setup then the following commands. No phase 1 generation. The full
focused list already passed on the same production tree. Run only the
updated deterministic driver tests.

```bash
source "$HOME/x315.env"
git cat-file -e c7f6f61e36b4d2d9c449886d215934e609553409^{commit}
uv sync --locked --python 3.13 --extra dev --extra docs
python -m pytest -q --tb=short -p no:cacheprovider tests/unit/test_x315_safety_driver.py
test -z "$(git status --porcelain)"
```

Restore only the original verified smoke directory under the empty output.
Use the private snapshot smoke01 or its identical stop01 from x315-pilot-a.
Verify the archive digest before extraction and allow only the 20 smoke
JSON paths. If the attached identity cannot read it, use the operator's
verified copies from plans checkpoint 04da85b0d689 and IAP transfer of
those 20 files. No credentials on the worker. Require original manifest and
summary payload hashes in the amendment, exact versions, no differences
outside the seed repair on measured paths, 18 valid records and zero stops.

```bash
source "$HOME/x315.env"
python -m "$MODULE" --phase smoke --output "$O" --verify-only
```

Create phase.sh exactly as in the first brief. Omit the smoke launch.
Report verification. With explicit clearance run the original eight-worker
pilot command and its verification, retain all assignment and rejection
records, then pause for separate clearance for the original forecast.
A failed schedule, mismatch or stop is terminal. No discretionary retry.

Use the existing checkpoint branch `codex/x315-pilot-ckpt` from
04da85b0d689, same ckpt/x315/pilot-a/ directory for this continuing
schedule. Require the restored smoke bytes unchanged. Commit and push
only new verified files as each part finishes and at least every 30 minutes.
Use fresh local operator scratch x315-pilot-b and clean checkpoint worktree
codex-x315-pilot-ckpt. Poll in the foreground at least every two minutes.
Never end the turn mid-run. Report times and confirm both VM and disk absent.
