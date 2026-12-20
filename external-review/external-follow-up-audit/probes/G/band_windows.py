"""Disjoint windows and confirmation targets shared by the dispatcher and readout."""
from pathlib import Path
from hashlib import sha256
import json
import re


def check(condition, message):
    if not condition:
        raise ValueError(message)


def phase_counts(phase):
    return {"primary": (1250, 100), "confirmation": (5000, 400)}[phase]


def windows(phase, cell):
    check(cell in ("PJ1", "LJ1"), "unknown band law")
    n, _ = phase_counts(phase)
    if cell == "PJ1":
        bounds = [*range(0, n, 1250), n]
    elif phase == "primary":
        bounds = [0, 625, 1250]
    else:
        bounds = [0, *range(375, 4751, 625), n]
    return tuple(zip(bounds, bounds[1:]))


def folder(phase, cell):
    windows(phase, cell)
    return Path("runs") / ("G-band-" + phase) / cell


def targets(endpoints):
    return {"both": ("nominal", "gross"), "nominal": ("nominal",),
            "gross": ("gross",)}[endpoints]


def read_lock(phase, cell, endpoints, lock):
    wanted = targets(endpoints)
    if phase == "primary":
        check(lock == "-" and endpoints == "both", "primary requires both endpoints")
        return None, None
    check(phase == "confirmation" and re.fullmatch(
        r"runs/G-band-read/g-band-read-[a-z0-9-]+\.jsonl", lock), "primary readout path")
    path = Path(lock)
    check(path.is_file() and not path.is_symlink() and
          path.with_suffix(".status").read_text().strip() == "0", "unverified primary summary")
    raw = path.read_bytes()
    primary = json.loads(raw)
    check(primary["phase"] == "primary" and primary["cell"] == cell
          and primary["eligible_clean"] == primary["clean"]["n"] == primary["attempts"] == 1250
          and primary["read_checks"] is True and primary["missing_clean"] == 0
          and primary["stage_targets"] == "both" and primary["no_pooling"] is True,
          "primary denominator or identity")
    selected = tuple(k for k in targets("both") if primary["decisions"][k]["trigger"])
    check(selected == wanted, "repeat only the frozen triggered endpoints")
    return primary, sha256(raw).hexdigest()


def packet(phase, cell, start, stop, endpoints, lock):
    check((start, stop) in windows(phase, cell), "invalid band packet")
    return read_lock(phase, cell, endpoints, lock)
