# X314 solver checks · provisional, on hold

**No launch.** [The hold](row.md) covers this verification too. Only the outside reviewer or a fresh repeat reviewer can clear it on plans main. Require recorded clearance, clean implementation and brief reviews, and written assignment by the row and coordinator before dispatch. This brief covers only deterministic code checks on one private Linux Spot VM (1/1). Allow 30 minutes for checks (planning estimate, unmeasured) plus one hour for setup and reporting, rounded to two hours, USD 0.26 plus extras. No study, data transfer, forecast, evidence, extra draws outside test fixtures, full or fast suite, code edits, pushes or PRs.

## Operator

Use the [VM guide](../../guide/study-vm.md) and [forecast Operator](forecast-brief.md#operator) PowerShell definitions, preflight, launch, ownership, readiness and SSH blocks only. Use label `x314-check-a` if unused. Keep the two-hour wave. Replace the forecast pins and preview block with the following. The private file defines only two assignment pins, LIB for the reviewed pushed solver and PLANS for the merged reviewed brief and synthetic fixture. Check both against the written assignment. Use a clean **current plans main** checkout for the launcher. A stale checkout, changed instructions, unknown state, new hold or conflicting assignment stops dispatch.

```powershell
. $env:X314_ENV
function Confirm-SolverAssignment {
    if ($LIB -cne '613d6582743146939b4d47f045c97b01ff8cecbb' -or
        $PLANS -cnotmatch '^[0-9a-f]{40}$') { throw 'Wrong pins' }
    Invoke-Checked git fetch origin refs/heads/main:refs/remotes/origin/main
    Invoke-Checked git show origin/main:rows/X314/row.md
    if ((Invoke-Checked git show origin/main:rows/X314/row.md) -match '^\s*hold:') { throw 'Held' }
    if ((Invoke-Checked git rev-parse HEAD) -cne (Invoke-Checked git rev-parse origin/main)) { throw 'Refresh checkout' }
    if (Invoke-Checked git status --porcelain) { throw 'Dirty checkout' }
    Invoke-Checked git merge-base --is-ancestor $PLANS origin/main
    Invoke-Checked git diff --exit-code --quiet $PLANS origin/main -- rows/X314/solver-checks.md rows/X314/forecast-brief.md rows/X314/test_shard.sh rows/X314/shard.sh tools/wait_run.py
    $ref = 'refs/heads/codex/x314-solver'
    if ((Invoke-Checked git ls-remote --exit-code --refs https://github.com/esbraun/cleverly-tmle.git $ref) -cne "$LIB`t$ref") { throw 'Solver moved' }
}
Invoke-Checked git remote get-url origin
Confirm-SolverAssignment
Show-Preflight
```

Save the function with the private definitions. Read fresh main and confirm clearance at each step and immediately before **both** VM launch and starting checks with `Confirm-SolverAssignment`. Verify origin before fetching. Check Red main, overlapping work, slot ownership, unused prefix, locks, fleet (three maximum), reservations and Pacific monthly spend including lag and extras as in Operator. Repeat preflight immediately before launch. No retries or bypass. If held after creation, skip checks and clean up.

## VM

Put just LIB and PLANS in private `~/pins` as Bash assignments. No credentials. Use fresh scratch. Fetch only the assigned plans blobs for the fake driver and transport.

```bash
set -euo pipefail
source ~/pins
umask 077
cd ~
test "$(nproc --all)" = 8
git clone -q --filter=blob:none --depth 1 --no-checkout --branch codex/x314-solver https://github.com/esbraun/cleverly-tmle.git lib
git init -q inputs
git -C inputs remote add origin https://github.com/esbraun/cleverly-beta-plans.git
git -C inputs fetch -q --filter=blob:none --depth 1 origin "$PLANS"
test "$(git -C inputs rev-parse FETCH_HEAD)" = "$PLANS"
mkdir -p checks/rows/X314 checks/tools
for f in tools/wait_run.py rows/X314/{test_shard,shard}.sh; do
  git -C inputs show "$PLANS:$f" > "checks/$f"
  test -s "checks/$f"
  test "$(git -C inputs rev-parse "$PLANS:$f")" = "$(git hash-object "checks/$f")"
done
cp checks/tools/wait_run.py .
cd lib
test "$(git rev-parse origin/codex/x314-solver)" = "$LIB"
git show "$LIB:.lean-checkout" | git sparse-checkout set --no-cone --stdin
git checkout -q codex/x314-solver
test "$(git rev-parse HEAD)" = "$LIB"
state=$(git status --porcelain)
test -z "$state"
git ls-files --eol src/cleverly/fluctuation/{_bounded_root,iterative,mechanism}.py src/cleverly/estimators/targeting.py tests/unit/test_{bounded_mechanism,composite_missing_data,drtmle_fit,drtmle_missing,reduction_alternation}.py | awk '$1!="i/lf" || $2!="w/lf" {bad=1} END {exit bad || NR!=9}'
```

Run once after the final refresh. CI uses Python 3.12 for Ruff and mypy. Use locked environments throughout, including 3.13 in place of CI's floating dependency leg. Run only the explicit files below in one process per interpreter.

```bash
set -euo pipefail
source ~/pins
umask 077
cd ~/lib
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 NUMEXPR_NUM_THREADS=1 LIB
test ! -e ~/run.pid
test ! -e ~/run.done
test ! -e ~/run.log
nohup bash -euo pipefail -c '
  SECONDS=0
  changed=(src/cleverly/estimators/targeting.py src/cleverly/fluctuation/{_bounded_root,iterative,mechanism}.py)
  direct=(tests/unit/test_{bounded_mechanism,composite_missing_data,drtmle_fit,drtmle_missing,reduction_alternation}.py)
  related=(tests/unit/test_drtmle_{companion,crossfit,h1_symmetry,missing_multi_arm,projection,reduced_routing,review_diagnostics,score_loads}.py
           tests/unit/test_{best_iterate,fluctuation,fluctuation_score,reduced_submodel,step_bound,stopping_rule,stopping_rule_engines,targeting_failures}.py
           tests/unit/test_{influence_drtmle,influence_gateaux_drtmle,remainder_drtmle,stratified_drtmle_exact,stratified_alternating_bit_identity,known_treatment_mechanism,sparse_arm_support}.py)
  for v in 3.12 3.11 3.13; do
    echo "setup $v"
    export UV_PROJECT_ENVIRONMENT="$HOME/env-$v"
    bin="$UV_PROJECT_ENVIRONMENT/bin"
    uv sync --locked --python "$v" --extra dev
    "$bin/python" --version | grep -F "Python $v."
    if [[ $v == 3.12 ]]; then
      echo lint
      "$bin/ruff" check "${changed[@]}" "${direct[@]}"
      "$bin/ruff" format --check "${changed[@]}" "${direct[@]}"
      echo types
      "$bin/mypy" "${changed[@]}"
      echo lifecycle
      PATH="$bin:$PATH" bash ~/checks/rows/X314/test_shard.sh
    fi
    echo "tests $v"
    "$bin/python" -m pytest -q "${direct[@]}" "${related[@]}"
    echo "passed $v at ${SECONDS}s"
  done
  test "$(git rev-parse HEAD)" = "$LIB"
  state=$(git status --porcelain)
  test -z "$state"
  touch ~/run.done
' > ~/run.log 2>&1 </dev/null &
echo $! > ~/run.pid
```

Use [forecast VM keepalive](forecast-brief.md#vm) from `set -euo pipefail` in its polling block **through** `test -f ~/run.done` only, substituting `~/env-3.12/bin/python` for the polling interpreter once installed (use system `python3` during setup). Stay active in the foreground every two minutes through cleanup. Never end the turn mid-run. Check the private log for all stages, skips and failures. A missing marker or incomplete checks cannot pass. On reconnect inspect ID, PID, log and marker before resuming polling. No automatic restart, completed check repeats, checkpoint branch or upload. Return interrupted work for reassignment.

Scratch: disposable VM `~/pins`, `~/lib`, `~/inputs`, `~/checks`, `~/wait_run.py`, `~/env-3.*`, uv caches and `~/run.{pid,log,done}`. Keep raw output private. Record sanitized stage status, failed node IDs and elapsed time privately on the operator even on failure. Use [forecast Cleanup](forecast-brief.md#cleanup) VM deletion block promptly with `$verified` meaning this private record is saved. Always check inventory and confirm owned disk and VM absence, including after preemption. Escalate ambiguous ownership or leftovers privately. No operator worktree or result files. Return only sanitized status including cleanup, failed node IDs and duration to the row. Retire the private attempt file after receipt and recovery.
