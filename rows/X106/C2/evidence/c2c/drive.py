"""Run bench.py in fresh subprocesses for one arm (baseline or candidate worktree).

Usage: python drive.py <arm> <worktree> <n> <mode> <repeats> <timeout_s> [phase]

``mode`` is ``plain``, ``zero-resident``, ``grid-off``, ``feasibility=K`` or ``n-jobs=K``.
Appends one JSON row per run to results.jsonl, with the arm's HEAD, the imported path and every
stage marker.  Refuses a run whose imported cleverly is not under the arm's worktree.
"""
import json, os, pathlib, subprocess, sys, time

HERE = pathlib.Path(__file__).resolve().parent
arm, tree, n, mode, repeats, timeout = sys.argv[1], sys.argv[2], int(sys.argv[3]), sys.argv[4], int(sys.argv[5]), float(sys.argv[6])
phase = sys.argv[7] if len(sys.argv) > 7 else 'acceptance'
if mode == 'plain':
    flags = []
elif '=' in mode:  # feasibility=K or n-jobs=K
    key, value = mode.split('=', 1)
    flags = ['--' + key, value]
else:
    flags = ['--' + mode]
head = subprocess.check_output(["git", "-C", tree, "rev-parse", "HEAD"], text=True).strip()
env = dict(os.environ, PYTHONPATH=f"{tree}/src", PYTHONDONTWRITEBYTECODE="1",
           OMP_NUM_THREADS="1", OPENBLAS_NUM_THREADS="1", MKL_NUM_THREADS="1",
           VECLIB_MAXIMUM_THREADS="1", NUMEXPR_NUM_THREADS="1", PYTHONWARNINGS="ignore")
for _ in range(repeats):
    started = time.time()
    try:
        proc = subprocess.run([sys.executable, "-u", str(HERE / "bench.py"), "--n", str(n), *flags],
                              env=env, capture_output=True, text=True, timeout=timeout)
        lines, code, termination = proc.stdout.splitlines(), proc.returncode, "exit"
        stderr = proc.stderr[-2000:]
    except subprocess.TimeoutExpired as exc:
        out = exc.stdout.decode() if isinstance(exc.stdout, bytes) else (exc.stdout or "")
        lines, code, termination, stderr = out.splitlines(), None, "timeout", ""
    rows = [json.loads(l) for l in lines if l.startswith("{")]
    final = next((r for r in rows if r.get("final")), None)
    imported = next((r.get("file") for r in rows if r.get("stage") == "import"), None)
    if imported is not None and not imported.startswith(tree):
        raise SystemExit(f"refused: imported {imported} is not under {tree}")
    record = dict(arm=arm, head=head, tree=tree, n=n, mode=mode, phase=phase, returncode=code,
                  termination=termination, started=started, final=final, stages=rows, stderr=stderr)
    with open(HERE / "results.jsonl", "a") as f:
        f.write(json.dumps(record) + "\n")
    print(json.dumps(dict(arm=arm, n=n, mode=mode, termination=termination, final=final)), flush=True)
