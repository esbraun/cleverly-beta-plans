"""One bounded run of one X106 B configuration in one arm. Writes JSONL stage records and a CSV."""
from __future__ import annotations

import json, os, resource, subprocess, sys, threading, time

T0 = time.perf_counter()
ARM_DIR, CONFIG, N, OUT, CSV = sys.argv[1], sys.argv[2], int(sys.argv[3]), sys.argv[4], sys.argv[5]
import psutil  # noqa: E402

PROC = psutil.Process()
PEAK = [0]
STOP = threading.Event()


def _poll() -> None:
    while not STOP.is_set():
        try:
            rss = PROC.memory_info().rss + sum(c.memory_info().rss for c in PROC.children(True))
        except psutil.Error:
            rss = 0
        PEAK[0] = max(PEAK[0], rss)
        STOP.wait(0.05)


threading.Thread(target=_poll, daemon=True).start()
RECORD: dict = {"config": CONFIG, "n": N, "arm_dir": ARM_DIR, "pid": os.getpid(), "stages": {},
          "tag": os.path.basename(CSV).rsplit("_", 1)[0]}


def flush(status: str = "running", **extra) -> None:
    RECORD.update(status=status, **extra)
    RECORD["process_peak_rss_bytes_polled"] = PEAK[0]
    RECORD["ru_maxrss_bytes"] = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss * 1024
    with open(OUT, "a") as f:
        f.write(json.dumps(RECORD) + "\n")
        f.flush()


def _vmhwm() -> int:
    with open("/proc/self/status") as f:
        for line in f:
            if line.startswith("VmHWM"):
                return int(line.split()[1]) * 1024
    return -1


class stage:
    def __init__(self, name: str) -> None:
        self.name = name

    def __enter__(self):
        with open("/proc/self/clear_refs", "w") as f:
            f.write("5")
        PEAK[0] = PROC.memory_info().rss
        self.rss0 = PROC.memory_info().rss
        self.t = time.perf_counter()
        print(f"START {self.name}", flush=True)
        return self

    def __exit__(self, *exc):
        rss1 = PROC.memory_info().rss
        hwm = _vmhwm()
        RECORD["stages"][self.name] = {
            "vmhwm_bytes": hwm,
            "incremental_peak_vmhwm_bytes": hwm - self.rss0,
            "seconds": time.perf_counter() - self.t,
            "start_rss_bytes": self.rss0,
            "end_rss_bytes": rss1,
            "incremental_end_rss_bytes": rss1 - self.rss0,
            "sampled_peak_rss_bytes": PEAK[0],
            "incremental_peak_rss_bytes": PEAK[0] - self.rss0,
            "ok": exc[0] is None,
        }
        print(f"END {self.name}", flush=True)
        flush("running" if exc[0] is None else f"failed in {self.name}: {exc[1]!r}")
        return False


with stage("imports"):
    import numpy as np
    import pandas as pd
    from sklearn.linear_model import LinearRegression, LogisticRegression
    import cleverly
    from cleverly import CausalStudy, ConditionalContrast, PointTreatment
    from cleverly.bases import Linear, Modifiers
    from cleverly import targeting_curves as tc

RECORD["cleverly_file"] = cleverly.__file__
RECORD["head"] = subprocess.run(["git", "-C", ARM_DIR, "rev-parse", "HEAD"], capture_output=True, text=True).stdout.strip()
RECORD["sentinel_block_bytes"] = hasattr(tc, "BLOCK_BYTES")
RECORD["numpy"] = np.__version__
if not os.path.realpath(cleverly.__file__).startswith(os.path.realpath(ARM_DIR) + os.sep):
    flush("refused: cleverly imported from outside the arm worktree")
    sys.exit(3)

LEARNERS = dict(outcome_learner=LinearRegression(), treatment_learner=LogisticRegression(),
                outcome_by_arm=True, q_bounds=(-8.0, 9.0))

with stage("fixture"):
    rng = np.random.default_rng(20261114)
    W = rng.uniform(-1, 1, (N, 3))
    A = rng.binomial(1, 1 / (1 + np.exp(-0.4 * W[:, 0])))
    Y = W[:, 1] + A * (1 + W[:, 0]) + rng.normal(0, 1, N)
    S = W[:, 0] + rng.normal(0, 0.25, N)
    T = W[:, 0] + W[:, 1] + rng.normal(0, 0.25, N)
    frame = pd.DataFrame({"Y": Y, "A": A, "W1": W[:, 0], "W2": W[:, 1], "W3": W[:, 2], "S": S, "T": T})
    roles = {}
    if CONFIG == "K":
        frame["C"] = np.arange(N) // 10
        roles = {"cluster": "C"}
    if CONFIG == "T":
        frame["S"] = np.round(np.clip(S, -1.0, 1.0) * 9.5) / 9.5  # 20 values
    study = CausalStudy(frame, design=PointTreatment(outcome="Y", treatment="A", adjustment=("W1", "W2", "W3"), **roles))

with stage("curve"):
    if CONFIG == "S":
        effect = study.identify(ConditionalContrast(Modifiers(["W1"]), model=Linear(["W1"])))
        fit = effect.estimate(random_state=0, **LEARNERS)
        curve = fit.effect_curve().diagnostics.targeting_curve(random_state=0)
    else:
        effect = study.identify(ConditionalContrast(Modifiers(["W1"])))
        kw = dict(compare="T", compare_computed_from=["W1", "W2"]) if CONFIG in ("C", "U", "M") else {}
        if CONFIG == "A":
            kw["n_half_samples"] = 2
        curve = effect.targeting_curve("S", computed_from=["W1"], score_kind="external", random_state=0, **kw, **LEARNERS)

frames = [curve.to_frame().assign(source="curve")]
mutations = {"U": [{"paired": False}],
             "M": [{"cut": "fixed"}, {"ranks": "fixed"}, {"tie_rule": "at_or_above"}, {"scores": "one_step"}]}.get(CONFIG, [])
for mutation in mutations:
    with stage("control:" + ",".join(f"{k}={v}" for k, v in mutation.items())):
        values = tc.control_values(curve, random_state=0, **mutation)
    rows = [{"score": s, "quantity": k[0], "q": k[1], "point": p, "se": e, "source": str(mutation)}
            for s, d in values.items() for k, (p, e) in d.items()]
    frames.append(pd.DataFrame(rows))
out = pd.concat(frames, ignore_index=True)
out = out.map(lambda v: float(v).hex() if isinstance(v, (float, np.floating)) else v)
out.to_csv(CSV, index=False)
RECORD["critical_value"] = float(curve.critical_value).hex()
RECORD["total_seconds"] = time.perf_counter() - T0
STOP.set()
flush("completed")
