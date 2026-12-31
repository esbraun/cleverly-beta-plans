"""Append-only checkpoints of one group's ledger.

save FOLDER CHUNKS, or restore FOLDER CHUNKS --lost HOURS, where HOURS is the CPU time that the
lost machine may have spent after the last checkpoint. Give an upper limit, never zero by habit.
"""

import argparse
import gzip
import json
import os
import sqlite3
import sys
from itertools import zip_longest
from pathlib import Path

from audit_status import FAMILIES

SCHEMA = "CREATE TABLE jobs(family,number,side,seconds,data,PRIMARY KEY(family,number,side)); CREATE TABLE costs(id INTEGER PRIMARY KEY,seconds REAL); CREATE TABLE versions(side PRIMARY KEY,digest);"


GROUPS = {g: {k for k, (h, _) in FAMILIES.items() if h == g} for g in "ABCD"}


def read(chunks, candidate=None):
    """Every chunk in order, with a candidate for the next one.

    A gap, a foreign group or family, a step back or a second source is an error.
    """
    files = sorted(chunks.glob("*.json.gz"))
    if [path.name for path in files] != [f"{i:04d}.json.gz" for i in range(len(files))]:
        sys.exit(f"{chunks}: a chunk is missing")
    parts = [json.loads(gzip.decompress(path.read_bytes())) for path in files]
    if candidate is not None:
        files, parts = [*files, Path("the new chunk")], [*parts, candidate]
    last, seconds, count, versions = 0, 0.0, 0, {}
    for path, part in zip(files, parts, strict=True):
        # Chunks written before this check name neither their group nor their start.
        if part.get("group", chunks.name) != chunks.name or part.get("first", last) != last:
            sys.exit(f"{path}: not the next chunk of group {chunks.name}")
        if strangers := {job[0] for job in part["jobs"]} - GROUPS.get(chunks.name, set()):
            sys.exit(f"{path}: {sorted(strangers)} is not of group {chunks.name}")
        count += len(part["jobs"])
        if part["last"] < last or part["seconds"] < seconds or count != part["last"]:
            sys.exit(f"{path}: rows or CPU time are out of order")
        for side, digest in part["versions"]:
            if versions.setdefault(side, digest) != digest:
                sys.exit(f"{path}: another source for {side}")
        last, seconds = part["last"], part["seconds"]
    return parts, last, seconds, versions


def save(folder, chunks):
    parts, last, _, versions = read(chunks)
    db = sqlite3.connect(folder / "ledger.sqlite", timeout=60, isolation_level=None)
    db.execute("BEGIN")
    if db.execute("SELECT coalesce(max(rowid),0) FROM jobs").fetchone()[0] < last:
        sys.exit("the ledger is older than its checkpoints")
    held = db.execute("SELECT * FROM jobs WHERE rowid<=? ORDER BY rowid", (last,))
    stored = (tuple(job) for part in parts for job in part["jobs"])
    if any(a != b for a, b in zip_longest(held, stored)):
        sys.exit("the ledger does not hold the rows of its checkpoints")
    rows = db.execute("SELECT rowid,* FROM jobs WHERE rowid>? ORDER BY rowid", (last,)).fetchall()
    out = {
        "group": chunks.name,
        "first": last,
        "last": rows[-1][0] if rows else last,
        "jobs": [r[1:] for r in rows],
        "versions": db.execute("SELECT * FROM versions").fetchall(),
        "seconds": db.execute("SELECT coalesce(sum(seconds),0) FROM costs").fetchone()[0],
        "over_budget": (folder / "over-budget.txt").exists(),
        "requested": {path.name: path.read_text() for path in folder.glob("*-requested.json")},
    }
    db.execute("ROLLBACK")
    if any(versions.get(side, digest) != digest for side, digest in out["versions"]):
        sys.exit("the ledger has another source than its checkpoints")
    read(chunks, out)
    path = chunks / f"{len(parts):04d}.json.gz"
    temp = path.with_suffix(".partial")
    temp.write_bytes(gzip.compress(json.dumps(out).encode(), mtime=0))
    os.replace(temp, path)
    print(path, len(rows), "jobs", round(out["seconds"] / 3600, 2), "CPU hours")


def restore(folder, chunks, lost):
    if lost is None or not 0 <= lost < 100:
        sys.exit("give --lost, the CPU hours spent after the last checkpoint")
    if (folder / "ledger.sqlite").exists():
        sys.exit("restore needs an empty folder")
    parts, last, seconds, versions = read(chunks)
    if not parts:
        sys.exit("no checkpoint")
    db = sqlite3.connect(folder / "ledger.sqlite")
    db.executescript(SCHEMA)
    for part in parts:
        db.executemany("INSERT INTO jobs VALUES(?,?,?,?,?)", part["jobs"])
    db.executemany("INSERT INTO versions VALUES(?,?)", versions.items())
    db.execute("INSERT INTO costs(seconds) VALUES(?)", (seconds + 3600 * lost,))
    db.commit()
    for part in parts:
        for name, text in part.get("requested", {}).items():
            (folder / name).write_text(text)
    if parts[-1].get("over_budget"):
        (folder / "over-budget.txt").write_text("restored", encoding="utf8")
    print(last, "jobs restored,", round(seconds / 3600 + lost, 2), "CPU hours charged")


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("mode", choices=["save", "restore"])
    parser.add_argument("folder", type=Path)
    parser.add_argument("chunks", type=Path)
    parser.add_argument("--lost", type=float)
    args = parser.parse_args()
    args.folder.mkdir(parents=True, exist_ok=True)
    args.chunks.mkdir(parents=True, exist_ok=True)
    if args.mode == "save":
        save(args.folder, args.chunks)
    else:
        restore(args.folder, args.chunks, args.lost)
