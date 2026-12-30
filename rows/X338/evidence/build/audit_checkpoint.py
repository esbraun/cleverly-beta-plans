"""Append-only checkpoints of an audit ledger: save FOLDER CHUNKS, or restore FOLDER CHUNKS."""

import gzip
import json
from pathlib import Path
import sqlite3
import sys

mode, folder, chunks = sys.argv[1], Path(sys.argv[2]), Path(sys.argv[3])
TABLES = {"jobs": 5, "versions": 2}
chunks.mkdir(parents=True, exist_ok=True)
folder.mkdir(parents=True, exist_ok=True)
db = sqlite3.connect(folder / "ledger.sqlite", timeout=60)
files = sorted(chunks.glob("*.json.gz"))
if mode == "save":
    last = json.loads(gzip.decompress(files[-1].read_bytes()))["last"] if files else 0
    rows = db.execute("SELECT rowid,* FROM jobs WHERE rowid>? ORDER BY rowid", (last,)).fetchall()
    out = {
        "last": rows[-1][0] if rows else last,
        "jobs": [r[1:] for r in rows],
        "versions": db.execute("SELECT * FROM versions").fetchall(),
        "seconds": db.execute("SELECT coalesce(sum(seconds),0) FROM costs").fetchone()[0],
    }
    path = chunks / f"{len(files):04d}.json.gz"
    path.write_bytes(gzip.compress(json.dumps(out).encode(), mtime=0))
    print(path, len(rows), "jobs", round(out["seconds"] / 3600, 2), "CPU hours")
elif mode == "restore":
    if db.execute("SELECT count(*) FROM sqlite_master").fetchone()[0]:
        sys.exit("restore needs an empty folder")
    db.executescript(
        "CREATE TABLE jobs(family,number,side,seconds,data,PRIMARY KEY(family,number,side)); CREATE TABLE costs(id INTEGER PRIMARY KEY,seconds REAL); CREATE TABLE versions(side PRIMARY KEY,digest);"
    )
    for path in files:
        part = json.loads(gzip.decompress(path.read_bytes()))
        for table, width in TABLES.items():
            marks = ",".join("?" * width)
            db.executemany(f"INSERT OR IGNORE INTO {table} VALUES({marks})", part[table])
    if files:
        db.execute("INSERT INTO costs(seconds) VALUES(?)", (part["seconds"],))
    db.commit()
    print(db.execute("SELECT count(*) FROM jobs").fetchone()[0], "jobs restored")
else:
    sys.exit("save or restore")
