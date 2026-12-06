"""The environment record every cell carries (plan section 4, "Environment")."""

from __future__ import annotations

import functools
import json
import os
import platform
import subprocess
from typing import Any

PACKAGES = ("cleverly", "numpy", "pandas", "scipy", "scikit-learn", "catboost", "threadpoolctl",
            "joblib", "polars", "pyarrow", "matplotlib", "psutil")


def _cgroup_memory() -> str | None:
    for path in ("/sys/fs/cgroup/memory.max", "/sys/fs/cgroup/memory/memory.limit_in_bytes"):
        try:
            with open(path) as handle:
                return handle.read().strip()
        except OSError:
            continue
    return None


def _cpu_quota() -> str | None:
    try:
        with open("/sys/fs/cgroup/cpu.max") as handle:
            return handle.read().strip()
    except OSError:
        return None


@functools.lru_cache(maxsize=4)
def _interpreter_facts(python: str) -> dict[str, Any]:
    """Package versions and the cleverly commit, read by the cell's own interpreter."""
    code = (
        "import json, importlib.metadata as m, os, subprocess\n"
        f"pk = {PACKAGES!r}\n"
        "out = {}\n"
        "for p in pk:\n"
        "    try: out[p] = m.version(p)\n"
        "    except Exception: out[p] = None\n"
        "commit = None\n"
        "try:\n"
        "    import cleverly\n"
        "    d = os.path.dirname(cleverly.__file__)\n"
        "    commit = subprocess.run(['git', '-C', d, 'rev-parse', 'HEAD'], capture_output=True, text=True).stdout.strip() or None\n"
        "    dirty = subprocess.run(['git', '-C', d, 'status', '--porcelain', '--', '.'], capture_output=True, text=True).stdout.strip()\n"
        "    out['cleverly_path'] = cleverly.__file__\n"
        "    out['cleverly_dirty'] = bool(dirty)\n"
        "except Exception: pass\n"
        "out['cleverly_commit'] = commit\n"
        "import sys; out['python'] = sys.version.split()[0]\n"
        "print(json.dumps(out))\n"
    )
    try:
        done = subprocess.run([python, "-c", code], capture_output=True, text=True, timeout=120)
        return json.loads(done.stdout.strip().splitlines()[-1])
    except Exception as exc:  # noqa: BLE001
        return {"error": repr(exc)}


def environment(python: str) -> dict[str, Any]:
    import psutil

    vm = psutil.virtual_memory()
    return {
        "host": platform.node(),
        "platform": platform.platform(),
        "cpu_count": os.cpu_count(),
        "affinity": len(os.sched_getaffinity(0)) if hasattr(os, "sched_getaffinity") else None,
        "cpu_quota": _cpu_quota(),
        "cpu_model": _cpu_model(),
        "memory_total": vm.total,
        "memory_available_at_start": vm.available,
        "cgroup_memory_max": _cgroup_memory(),
        "packages": _interpreter_facts(python),
        "thread_env": {k: os.environ.get(k) for k in (
            "OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS",
            "VECLIB_MAXIMUM_THREADS", "NUMEXPR_NUM_THREADS")},
    }


def _cpu_model() -> str | None:
    try:
        with open("/proc/cpuinfo") as handle:
            for line in handle:
                if line.startswith("model name"):
                    return line.split(":", 1)[1].strip()
    except OSError:
        pass
    return platform.processor() or None
