# X316 discharge notebook verification

Run-only, a targeted regression test for the Markdown correction in 9c5b9cd11804.
No study, evidence regeneration, threshold change or approval to fit a calibration cell.
The two callbacks and all three refit cells run. The probe under reviews/notebook-review
is in the lean tree. No excluded study data is required.

## Operator

Only when assigned. Fetch both repositories, verify X316 ownership and pin, recheck Red main,
other changes and availability privately per guide/study-vm.md. The live operator uses
the private settings and flags there. Count all VMs including starting ones. If three slots
are occupied, defer. Preview a single two-hour reservation with
`python tools/study_vm.py x316-discharge-a --hours 2`. One hour for setup and removal,
one for the check. Maximum estimate USD 0.26. Recheck slots and the shared ledger before
adding `--launch`. Never override a block. Wait for the ready marker, then SSH through IAP
as in the guide. No local fallback. Run these commands on the disposable worker only.

~~~bash
set -eu
mkdir -p "$HOME/x316-check"
cd "$HOME/x316-check"
git clone --filter=blob:none --no-checkout --single-branch -b codex/x316-risks https://github.com/esbraun/cleverly-tmle.git lib
cd lib
pin=09422328d697aaf82ee1f909618de17c694f8c80
git merge-base --is-ancestor "$pin" origin/codex/x316-risks
git show "$pin":.lean-checkout | git sparse-checkout set --no-cone --stdin
git checkout --detach "$pin"
test "$(git rev-parse HEAD)" = "$pin"
test -z "$(git status --porcelain)"
test -f reviews/notebook-review/probes/discharge-to-readmission/probe.log
git ls-files --eol docs/examples/discharge-to-readmission.ipynb | grep 'w/lf'
uv sync --locked --python 3.13 --extra dev
nproc --all
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1
export VECLIB_MAXIMUM_THREADS=1 NUMEXPR_NUM_THREADS=1 MPLBACKEND=Agg
.venv/bin/python -m pytest -q tests/unit/test_documentation_runtime.py -k discharge -m slow
git status --porcelain
~~~

Keep the runner session active until the test exits and cleanup is checked. Poll the
foreground command every few minutes. Never end a turn mid-run. If disconnected, check the
same process and its output before deciding on recovery. No duplicate execution. This is
one atomic test with no resumable partial outputs, declared artifacts or checkpoint files.
Require one selected pass and a clean tree. Report the exact outcome, pin, elapsed time,
sanitized failure details if any, and cleanup to the coordinator for the row log. Do not
publish raw logs. Delete only this worker via the guide immediately after recording the
result. Verify both instance and disk absent. On interruption, report any actual completion
before considering a fresh assigned label. Never rerun a failure for a different outcome.

Scratch: disposable worker ~/x316-check only. No operator-side downloads.
