"""F1 review: A/B bit identity of X27's cross-fitted MSM path. record|compare <worktree>."""

from __future__ import annotations

import sys
from pathlib import Path

import numpy as np

WT = Path(sys.argv[2])
sys.path.insert(0, str(WT))
sys.path.insert(0, str(WT / "src"))

import cleverly  # noqa: E402

assert str(WT).replace("/", "\\").lower() in cleverly.__file__.lower(), cleverly.__file__

sys.path.insert(0, "C:/Users/erics/Documents/Projects/cleverly-beta-plans")
from _f1_ab import arrays_of  # noqa: E402

OUT = Path("C:/Users/erics/Documents/Projects/cleverly-beta-plans/_f1rev_ab")


def subjects():
    from tests.studies import canonical_crossfit_longitudinal_msm as m

    for replicate in (0, 1):
        frame, _ = m.draw_scenario(m.SCENARIO, m.PRIMARY_N, replicate)
        yield f"cf-msm-r{replicate}", lambda frame=frame: m.fit_cleverly(frame)
    frame, _ = m.draw_scenario(m.SCENARIO, 800, 3)
    yield "cf-msm-simul", lambda frame=frame: m.fit_cleverly(frame, simultaneous=True)


def main(mode: str) -> None:
    OUT.mkdir(exist_ok=True)
    bad = 0
    for name, run in subjects():
        arrays = arrays_of(run())
        path = OUT / f"{name}.npz"
        if mode == "record":
            np.savez(path, **arrays)
            print(name, "recorded", len(arrays))
            continue
        saved = np.load(path)
        keys = set(saved.files)
        if keys != set(arrays):
            print(name, "KEYS DIFFER", sorted(keys ^ set(arrays))[:10])
            bad += 1
            continue
        diff = [k for k in sorted(keys) if not np.array_equal(saved[k], arrays[k], equal_nan=True)]
        print(name, "EQUAL" if not diff else f"DIFF {len(diff)}: {diff[:5]}")
        bad += bool(diff)
    print("FAILURES", bad)


if __name__ == "__main__":
    main(sys.argv[1])
