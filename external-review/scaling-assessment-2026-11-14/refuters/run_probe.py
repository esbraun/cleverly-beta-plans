"""Sequential bounded subprocess wrapper. Run only under global heavy-run token."""
import argparse
import json
import os
from pathlib import Path
import resource
import subprocess
import sys
import time

ROOT = Path(__file__).resolve().parent


def main():
    p = argparse.ArgumentParser()
    p.add_argument("case")
    p.add_argument("n", type=int)
    p.add_argument("--timeout", type=int, default=90)
    p.add_argument("--memory-gib", type=int, default=5)
    p.add_argument("--tag", default="")
    a = p.parse_args()
    env = dict(os.environ, PYTHONDONTWRITEBYTECODE="1", MPLCONFIGDIR="/tmp/scaling-mpl", PYTHONPATH="/workspace/cleverly-tmle/src")
    for key in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "VECLIB_MAXIMUM_THREADS", "NUMEXPR_NUM_THREADS"):
        env[key] = "1"
    name = f"{a.case}-{a.n}{a.tag}"
    def limit():
        cap = a.memory_gib * 1024**3
        resource.setrlimit(resource.RLIMIT_AS, (cap, cap))
    t0 = time.perf_counter()
    with (ROOT / f"{name}.jsonl").open("w") as out, (ROOT / f"{name}.stderr").open("w") as err:
        child = subprocess.Popen([sys.executable, str(ROOT / "probe.py"), a.case, str(a.n)], stdout=out, stderr=err, env=env, preexec_fn=limit)
        status = "finished"
        try:
            code = child.wait(timeout=a.timeout)
        except subprocess.TimeoutExpired:
            timeout_observed = time.time()
            child.kill()
            code = child.wait()
            status = "timeout"
    ended = time.time()
    record = dict(case=a.case, n=a.n, tag=a.tag, status=status, returncode=code, wall_seconds=time.perf_counter()-t0, end_unix_time=ended, timeout_seconds=a.timeout, address_space_limit_gib=a.memory_gib, concurrency="global heavy token; single family process" if not a.tag else a.tag)
    record["child_peak_rss_mib"] = resource.getrusage(resource.RUSAGE_CHILDREN).ru_maxrss/1024
    if status == "timeout":
        events = [json.loads(line) for line in (ROOT / f"{name}.jsonl").read_text().splitlines()]
        if events and events[-1].get("status") == "started":
            record["timed_out_stage"] = events[-1]["stage"]
            record["stage_elapsed_before_termination_seconds"] = max(0., timeout_observed-events[-1]["unix_time"])
    with (ROOT / "runs.jsonl").open("a") as out:
        out.write(json.dumps(record)+"\n")
    print(json.dumps(record))


if __name__ == "__main__":
    main()
