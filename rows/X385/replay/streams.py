"""Bind the frozen gate rows to BASE's own draw, fit, seed and reader callables."""

import csv
import inspect
import sys
from importlib import import_module
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import patch

from tests.studies.evidence import replication as rep
from tests.studies.evidence.seeds import replicate_seed

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
from replay_gates import constant, frame_mask  # noqa: F401 - used by masks

modules = {
    a: (b, c)
    for a, b, c in (s.split() for s in (HERE / "modules.txt").read_text().splitlines())
}


def gates(*, inventory=False):
    for file in [HERE.parent / "replay_gates.csv", HERE / "additions.csv"]:
        with file.open(encoding="utf8") as f:
            for r in csv.DictReader(f):
                if (
                    inventory
                    or r["state"] == "wait"
                    or int(r["pair_fits"] or 0)
                    or (
                        r["study"] == "default-simultaneous-bands"
                        and int(r["flagged"] or 0)
                    )
                ):
                    yield r


def outputs(loop, key):
    """A property key may also write arms that carry no separate fit charge."""
    return [name.split("/", 1) for name in loop["cells_of"](key) if "/" in name]


class Captured(BaseException):
    pass


def loops(m, p, primary, slug):
    r = m.STUDY
    out = []

    def capture(func):
        def call(*a, **kw):
            args = inspect.signature(func).bind(*a, **kw)
            args.apply_defaults()
            out.append(args.arguments)
            if not primary and slug in (
                "longitudinal-sdr",
                "long-horizon-ltmle",
                "longitudinal-mtp",
                "longitudinal-repeated-crossfit",
                "sequential-baselines",
            ):
                return SimpleNamespace(values=[])
            raise Captured

        return call

    try:
        if primary:
            with patch.object(rep, "fit_primary", capture(rep.fit_primary)):
                m.draw_and_fit(n=r.n, replicates=r.replicates, n_jobs=1)
        else:
            with patch.object(rep, "_property_loop", capture(rep._property_loop)):
                p.generate_property_rows(n_jobs=1)
    except Captured:
        pass
    except (ValueError, KeyError, TypeError, AttributeError):
        if not out or slug not in (
            "longitudinal-sdr",
            "long-horizon-ltmle",
            "longitudinal-mtp",
            "longitudinal-repeated-crossfit",
            "sequential-baselines",
        ):
            raise
    assert out, slug
    return out


def binding(slug, start, end):
    m, p = [import_module("tests.studies." + name) for name in modules[slug]]
    r = m.STUDY
    assert r.slug == slug
    wanted = {}
    for row in gates():
        if row["study"] != slug:
            continue
        if row["stream"] == "linked ladder":
            continue  # derived from root_n_and_efficiency
        primary = row["stream"] == "study" or (
            row["family"] in r.scenarios and row["stream"] == row["family"]
        )
        name = row["family"] if primary else row["family"] + "/" + row["cell"]
        wanted.setdefault((primary, name), []).append(row)
    found = set()
    for primary in (True, False):
        targets = {name for phase, name in wanted if phase == primary}
        if not targets:
            continue
        for loop in loops(m, p, primary, slug):
            index = loop["replicate_of"] or rep._second
            for key in loop["keys"]:
                i = index(key)
                if not start <= i < end:
                    continue
                if primary:
                    cells = (loop["cell_of"] or rep._first)(key).split(";")
                else:
                    cells = list(loop["cells_of"](key))
                matched = targets.intersection(cells)
                if not matched:
                    continue
                found.update((primary, c) for c in matched)
                rows = [row for c in sorted(matched) for row in wanted[primary, c]]
                sampled = all(row["state"] == "wait" for row in rows)
                if sampled and slug != "thin-node-supplement" and i >= 400:
                    continue
                seed = (
                    loop["seed_of"](key)
                    if loop["seed_of"]
                    else [replicate_seed(r, c, i) for c in cells]
                    if primary
                    else None
                )
                if slug == "thin-node-supplement":
                    seed = p.design.seed_of(key[3], key[0], i)
                if slug == "learned-regimen-fold-covariance":
                    seed = m.primary_seeds(r, i) if primary else p._seeds(key)
                yield i, primary, key, seed, loop, rows
    if start == 0 and wanted.keys() - found:
        raise ValueError(sorted(wanted.keys() - found))


if __name__ == "__main__":
    import time
    import traceback

    for slug in sys.argv[1:] or modules:
        t = time.process_time()
        try:
            jobs = list(binding(slug, 0, 1))
            print(slug, len(jobs), round(time.process_time() - t, 2), flush=True)
        except Exception as exc:  # noqa: BLE001 - record the study error
            print(slug, type(exc).__name__, str(exc)[:450], flush=True)
            traceback.print_exc(limit=5)
