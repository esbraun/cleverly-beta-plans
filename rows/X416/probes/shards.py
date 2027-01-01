"""Serial probe. Uses real core workers inline so a kill leaves no child processes."""

import gzip
import json
import os
import pickle
import signal
from collections import Counter
from dataclasses import asdict, dataclass
from hashlib import sha256
from pathlib import Path
from time import monotonic
from unittest.mock import patch

import cleverly

assert Path(cleverly.__file__).resolve().parent == Path("tmle/src/cleverly").resolve()
from tests.studies.evidence import replication as core

BASE = "30b943026fc284e62460c41dbef16d36a088a5e0"


def encode(x):
    return json.dumps(
        x, sort_keys=True, separators=(",", ":"), allow_nan=False
    ).encode()


def digest(b):
    return sha256(b).hexdigest()


def need(ok, reason):
    if not ok:
        raise ValueError(reason)


def census(kind, expected, actual):
    counts = Counter(actual)
    wanted = set(expected)
    missing = sorted(wanted - counts.keys())
    repeated = sorted(k for k, n in counts.items() if n > 1)
    foreign = sorted(counts.keys() - wanted)
    if missing or repeated or foreign:
        raise ValueError(
            f"{kind} mismatch: missing {missing}, repeated {repeated}, foreign {foreign}."
        )


@dataclass(frozen=True)
class Task:
    cell: str
    replicate: int
    index: int
    # One audit request reads a declared span of committed replicates.
    outputs: tuple[str, ...]
    start: int
    stop: int

    def path(self):
        return core.checkpoint_file("probe", "audit", self.cell, self.replicate)


@dataclass(frozen=True)
class Plan:
    run: str
    commit: str
    declaration: str
    machines: tuple[str, ...]
    tasks: tuple[Task, ...]
    rule: str

    def __post_init__(self):
        need(
            self.rule
            in {
                "shown_only",
                "delivered_floor",
                "forbidden",
                "split",
                "shown_upper",
                "worst_upper",
                "worst_band",
                "report",
            },
            "Missing withheld rule",
        )
        need(self.tasks and self.machines and all(self.machines), "empty")
        need({t.index for t in self.tasks} == set(self.indices()), "assignment")
        need(len(set(self.checkpoints())) == len(self.tasks), "duplicate task")
        last = {}
        for t in self.tasks:
            need(
                t.outputs
                and type(t.index) is int
                and type(t.replicate) is int
                and t.stop > t.start >= 0,
                "invalid task",
            )
            for cell in t.outputs:
                need(last.get(cell, t.start) == t.start, "overlap or gap")
                last[cell] = t.stop

    def indices(self):
        return range(1, len(self.machines) + 1)

    def keys(self, i=None):
        need(i is None or (type(i) is int and i in self.indices()), "foreign index")
        return tuple(t for t in self.tasks if i is None or t.index == i)

    def checkpoints(self, i=None):
        return [t.path() for t in self.keys(i)]

    def stamp(self, i):
        self.keys(i)
        return {
            "version": 1,
            "run": self.run,
            "commit": self.commit,
            "declaration": digest(encode(asdict(self))),
            "machine": self.machines[i - 1],
            "index": i,
            "total": len(self.machines),
        }


def write(path, data):
    tmp = path.with_suffix(".partial")
    with tmp.open("wb") as f:
        f.write(encode(data))
        f.flush()
        os.fsync(f.fileno())
    os.replace(tmp, path)


class Codec:
    HIGHEST_PROTOCOL = pickle.HIGHEST_PROTOCOL

    def __init__(self, stamp, task, kill=False):
        self.identity = {"stamp": stamp, "path": task.path().as_posix()}
        self.kill = kill

    def dump(self, outcome, f, protocol):
        payload = pickle.dumps(outcome, protocol)
        f.write(encode(dict(self.identity, checksum=digest(payload))) + b"\n")
        if self.kill:
            f.flush()
            os.kill(os.getpid(), signal.SIGTERM)
        f.write(payload)

    def load(self, f):
        header, payload = f.readline(), f.read()
        need(
            header == encode(dict(self.identity, checksum=digest(payload))) + b"\n",
            "Invalid checkpoint",
        )
        return pickle.loads(payload)


def inspect(plan, i, root, sealed=False):
    stamp = plan.stamp(i)
    need((root / "identity").read_bytes() == encode(stamp), "foreign identity")
    files = {}
    expected = set(plan.checkpoints(i))
    for p in root.rglob("*.pkl.gz"):
        name = p.relative_to(root)
        need(name in expected, "foreign file")
        files[name.as_posix()] = digest(p.read_bytes())
    if sealed or (root / "done").exists():
        need(
            len(files) == len(expected)
            and (root / "done").exists()
            and (root / "done").read_bytes() == encode([stamp, files]),
            "Incomplete shard",
        )
    return files


def read_one(plan, root, t):
    with gzip.open(root / t.path(), "rb") as f:
        return Codec(plan.stamp(t.index), t).load(f)


class Pause(Exception):
    pass


def run(plan, i, root, fit, *, machine, seconds=120, kill=None):
    stamp = plan.stamp(i)
    need(machine == stamp["machine"], "foreign machine")
    deadline = monotonic() + seconds
    if not root.exists():
        root.mkdir()
        write(root / "identity", stamp)
    existing = inspect(plan, i, root)
    for task in plan.keys(i):
        if task.path().as_posix() in existing:
            read_one(plan, root, task)
    if (root / "done").exists():
        return len(existing)

    def serial(p, tasks, jobs):
        for task in tasks:
            if monotonic() >= deadline:
                raise Pause
            codec = Codec(stamp, task.key, kill == task.key.replicate)
            with patch.object(core, "pickle", codec):
                value = core._work(p, task)
            yield task, value

    with patch.object(core, "_pool", serial):
        try:
            result = core.fit_replicates(
                plan.keys(i),
                fit,
                n_jobs=1,
                label="audit",
                implementation="probe",
                cell_of=lambda t: t.cell,
                replicate_of=lambda t: t.replicate,
                checkpoint=root,
            )
        except Pause:
            return "paused"
    files = inspect(plan, i, root)
    need(len(files) == len(plan.keys(i)), "incomplete")
    if not (root / "done").exists():
        write(root / "done", [stamp, files])
    return result.reused


def snapshot(plan, i, root, dest):
    files = inspect(plan, i, root)
    dest.mkdir()
    for name, expected in files.items():
        data = (root / name).read_bytes()
        need(digest(data) == expected, "changed")
        (dest / name).parent.mkdir(parents=True, exist_ok=True)
        (dest / name).write_bytes(data)
    write(dest / "manifest", [plan.stamp(i), files, (root / "done").exists()])


def restore(plan, i, source, dest, machine):
    need(not dest.exists(), "Restore needs an absent destination.")
    stamp, files, sealed = json.loads((source / "manifest").read_bytes())
    need(
        encode(stamp) == encode(plan.stamp(i)) and stamp["machine"] == machine,
        "foreign",
    )
    census(
        "Snapshot",
        [*files, "manifest"],
        [p.relative_to(source).as_posix() for p in source.rglob("*") if p.is_file()],
    )
    stage = dest.with_suffix(".stage")
    stage.mkdir()
    write(stage / "identity", stamp)
    for t in plan.keys(i):
        name = t.path().as_posix()
        if name in files:
            data = (source / name).read_bytes()
            need(digest(data) == files[name], "changed")
            (stage / name).parent.mkdir(parents=True, exist_ok=True)
            (stage / name).write_bytes(data)
            read_one(plan, stage, t)
    need(files == inspect(plan, i, stage), "foreign member")
    if sealed:
        write(stage / "done", [stamp, files])
        inspect(plan, i, stage, True)
    stage.rename(dest)


def merge(plan, roots):
    ids = [json.loads((r / "identity").read_bytes())["index"] for r in roots]
    census("Shard", plan.indices(), ids)
    paths = dict(zip(ids, roots, strict=True))
    for i, root in paths.items():
        inspect(plan, i, root, True)
    return [(t, read_one(plan, paths[t.index], t)) for t in plan.tasks]
