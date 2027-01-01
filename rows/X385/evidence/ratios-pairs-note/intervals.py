"""Run with the selected library on PYTHONPATH. Argument is a scratch file for cmp."""

import hashlib
import io
import runpy
import struct
import sys
from contextlib import redirect_stdout
from pathlib import Path
from unittest.mock import patch

from cleverly.estimators import AdaptiveIPTW
from cleverly.exceptions import DataError

build = Path(__file__).resolve().parents[1] / "ratios-pairs-build"
sys.path.insert(0, str(build))
import adaptive_check
import precision

raw = bytearray()


def record(key, item):
    raw.extend(f"{key} {item.name} {item.inference}\n".encode())
    raw.extend(struct.pack("<ddd", item.psi, item.variance, item._added))
    if item.supplies_inference:
        raw.extend(struct.pack("<ddd", item.std_error, *item.ci))
    return int(item.supplies_inference)


def screens():
    for route in precision.routes:
        for thin, count in ((0, 12), (1, 100)):
            start = len(raw)
            shown = hits = skipped = 0
            for j in range(count):
                key = f"{route} {thin} {j}"
                try:
                    result, names = precision.draw(route, thin, j)
                except DataError as exc:
                    if "on every row the outcome regression is fitted on" not in str(
                        exc
                    ):
                        raise
                    raw.extend(f"{key} constant training outcome\n".encode())
                    skipped += 1
                    continue
                arms = [result.estimates[name] for name in names]
                for item in arms:
                    record(key, item)
                pairs = [result.contrast(lambda p: p[0] - p[1], names)]
                if all(0 < a.psi < 1 for a in arms):
                    pairs.extend(result.ratio(*names, kind=k) for k in ("rr", "or"))
                for item in pairs:
                    shown += record(key, item)
                    hits += int(item._restored)
            print(
                route,
                thin,
                count,
                skipped,
                shown,
                hits,
                hashlib.sha256(raw[start:]).hexdigest(),
                flush=True,
            )


def adaptive():
    fit, retarget = AdaptiveIPTW.fit, AdaptiveIPTW.retarget
    counts = []

    def read(key, estimates):
        counts.append((key, sum(record(key, e) for e in estimates.values())))

    def fits(*args, **kwargs):
        result = fit(*args, **kwargs)
        single = result.single()
        read("pooled", single.estimates)
        for j, draw in enumerate(single.repeats):
            read(f"split {j}", draw.estimates)
        return result

    def replay(*args, **kwargs):
        result = retarget(*args, **kwargs)
        read("retarget", result[0])
        return result

    with (
        patch.object(AdaptiveIPTW, "fit", fits),
        patch.object(AdaptiveIPTW, "retarget", replay),
    ):
        with redirect_stdout(io.StringIO()):
            adaptive_check.check_fit()
        runpy.run_path(str(build / "neighbors.py"))
    print("adaptive shown", counts)


print("route thin attempts fit_skips pairs_shown restored sha256")
screens()
adaptive()
Path(sys.argv[1]).write_bytes(raw)
print("interval records", len(raw), hashlib.sha256(raw).hexdigest())
