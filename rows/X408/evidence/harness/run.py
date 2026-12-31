"""Launch from workspace root. The requested output directory must not exist."""

import json
import os
import subprocess
import sys
import uuid
from collections import Counter
from pathlib import Path

from schedule import HERE, METHODS, ROOT, RUNS, SIZES, THREADS, dump, settings, write


def run(mode, folder):
    hashes = settings(mode)
    folder = folder.resolve()
    folder.mkdir()
    nonce = uuid.uuid4().hex
    env = dict(
        os.environ,
        PYTHONHASHSEED="88001",
        PYTHONDONTWRITEBYTECODE="1",
        **dict.fromkeys(THREADS, "1"),
    )
    env.pop("OPENBLAS_CORETYPE", None)

    def paths(tree):
        root = ROOT / tree
        return os.pathsep.join(map(str, (root / "src", root)))

    env["PYTHONPATH"] = paths("tmle")
    # A separate process discovers the native kernel without overriding it.
    detect = """import numpy, scipy.linalg, threadpoolctl, sklearn
pools=[p for p in threadpoolctl.threadpool_info() if p['user_api']=='blas']
assert pools and all(p['internal_api']=='openblas' for p in pools)
kernel,={p['architecture'] for p in pools}
assert kernel
print(kernel)"""
    kernel = subprocess.check_output(
        [sys.executable, "-c", detect], env=env, text=True
    ).strip()
    env["OPENBLAS_CORETYPE"] = kernel
    write(
        folder / "request.json",
        dict(mode=mode, nonce=nonce, hashes=hashes, kernel=kernel),
    )

    def launch(tag, script, args, tree="tmle"):
        env["PYTHONPATH"] = paths(tree)
        print(tag, flush=True)
        with (folder / f"{tag}.log").open("x", encoding="utf8") as log:
            child = subprocess.run(
                [sys.executable, str(HERE / script), mode, *map(str, args)],
                env=env,
                stdout=log,
                stderr=subprocess.STDOUT,
            )
        write(folder / f"{tag}.exit", [nonce, child.returncode])
        child.check_returncode()

    for n in SIZES:
        launch(f"A-{n}", "closed.py", (n, folder))
    cells = [
        c
        for n in SIZES
        for c in json.loads((folder / f"A-{n}.json").read_text())["cells"]
    ]
    accepted = 4 if mode == "dev" else 2000
    assert len(cells) == 24 and all(
        c["counts"]["accepted"] == accepted and c["discrepancies"] == 0 for c in cells
    )
    assert sum(c["comparisons"] for c in cells) == 24 * accepted * 6
    summary = {
        "A": {
            "accepted": 24 * accepted,
            "comparisons": 24 * accepted * 6,
            "empty": sum(c["counts"]["empty"] for c in cells),
        }
    }
    for method in METHODS:
        counts = Counter()
        worst = Counter()
        peak = 0
        for part in (0, 1):
            for role in RUNS:
                launch(
                    f"{method}-{part}-{role}",
                    "worker.py",
                    (method, part, role, folder, nonce),
                    "tmle" if role == "build" else "base",
                )
            launch(
                f"{method}-{part}-comparison",
                "comparator.py",
                (method, part, folder, nonce),
            )
            result = json.loads(
                (folder / f"{method}-{part}-comparison.json").read_text()
            )
            assert result["nonce"] == nonce
            counts.update(result["counts"])
            for k, v in result["worst"].items():
                worst[k] = max(worst[k], v)
            peak = max(peak, result["peak"])
        assert all(counts[k] > 0 for k in ("full", "nonfull", "retained", "changed"))
        summary[method] = dict(counts=counts, worst=worst, peak=peak)
    write(folder / "summary.json", summary)
    print(dump(summary))


if __name__ == "__main__":
    run(sys.argv[1], Path(sys.argv[2]))
