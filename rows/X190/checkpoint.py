"""Copy X190 atomic JSON outputs. Never run or change the benchmark."""

import hashlib
import io
import json
import os
from pathlib import Path
import re
import subprocess
import sys
import tarfile
import uuid

import benchmark as driver


JOBS = {job["name"]: job for job in driver.schedule("full")}
PINS = {
    "base": "6a08da3dad963ac066f1ece5abcb7a0e8b53be9c",
    "candidate": "04e619f75a56976f45b47cba8dc9d33a855edc24",
    "driver": "c498ec208d68dd4ae3798282acec352d21ae5c42d4a4702e9e989ac9efe6e930",
}


def check(condition):
    if not condition:
        raise ValueError("Unexpected X190 data or checkpoint order")


def capture(folder):
    # A running worker atomically replaces its partial and renames it on completion.
    # Retry across a rename. Only the partial can change contents in place.
    for _ in range(10):
        paths = sorted(folder.glob("*.json"))
        try:
            data = {p.name: p.read_bytes() for p in paths}
        except FileNotFoundError:
            continue
        if paths == sorted(folder.glob("*.json")):
            return data
    raise RuntimeError("Unstable checkpoint")


def publish(files):
    tag = "ck-" + uuid.uuid4().hex
    archive = Path(tag + ".tgz")
    with tarfile.open(archive, "w:gz") as tar:
        for name, blob in files.items():
            info = tarfile.TarInfo(name)
            info.size = len(blob)
            tar.addfile(info, io.BytesIO(blob))
    digest = hashlib.sha256(archive.read_bytes()).hexdigest()
    sums = Path(tag + ".sha256")
    sums.write_text(f"{digest}  {archive.name}\n")
    subprocess.run(
        ["gcloud", "storage", "cp", str(archive), str(sums),
         f"{os.environ['DEST']}/{tag}/", "--if-generation-match=0"],
        check=True,
    )
    with Path("sent").open("a") as log:
        print(tag, digest, file=log)


def upload():
    import fcntl

    with Path("lock").open("w") as lock:
        fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
        files = capture(Path(os.environ["O"]))
        # Preserve a distinct cumulative snapshot per final even if several
        # processes finished between polls. Include all interrupted attempts.
        saved = Path("cursor")
        count, last = json.loads(saved.read_text()) if saved.exists() else (0, "")
        finals = [name + ".json" for name in JOBS if name + ".json" in files]
        check(len(finals) >= count)

        def save(group, n, previous):
            digest = hashlib.sha256()
            for name, blob in sorted(group.items()):
                digest.update(name.encode() + b"\0" + blob + b"\0")
            key = digest.hexdigest()
            if group and key != previous:
                publish(group)
                Path("next").write_text(json.dumps([n, key]))
                Path("next").replace(saved)
            return key

        for i in range(count + 1, len(finals) + 1):
            group = {k: v for k, v in files.items()
                     if k in finals[:i] or ".interrupted-" in k}
            last = save(group, i, last)
        save(files, len(finals), last)


def inspect(archive, target, stage):
    tag = archive.stem
    check(re.fullmatch(r"ck-[a-f0-9]{32}", tag))
    digest = hashlib.sha256(archive.read_bytes()).hexdigest()
    check(archive.with_suffix(".sha256").read_text().split() == [digest, archive.name])
    files = {}
    with tarfile.open(archive, "r:gz") as tar:
        for item in tar:
            check(item.isfile() and item.name not in files)
            name, _, suffix = item.name.partition(".")
            check(name in JOBS and re.fullmatch(
                r"(?:(?:partial|interrupted-[1-9][0-9]*)\.)?json", suffix
            ))
            blob = tar.extractfile(item).read()
            state = json.loads(blob)
            check(state["pins"] == PINS and state["job"] == JOBS[name])
            check("error" not in state)
            if suffix == "json":
                check(len(state["rows"]) == JOBS[name]["reps"])
            files[item.name] = blob

    names = list(JOBS)
    done = [n for n in names if n + ".json" in files]
    check(files and done == names[:len(done)])
    partials = [k for k in files if k.endswith(".partial.json")]
    if partials:
        check(partials == [names[len(done)] + ".partial.json"])
    if stage != "checkpoint":
        check(not partials and len(done) == {"smoke": 15, "full": 29}[stage])
    print(tag, digest, "completed", len(done), "partials", partials)
    target.mkdir(parents=True, exist_ok=True)
    old = capture(target)
    for k, v in old.items():
        if not k.endswith(".partial.json"):
            check(files.get(k) == v)
        else:
            stem = k.removesuffix(".partial.json")
            check(any(blob == v for name, blob in files.items()
                      if name.startswith(stem + ".interrupted-"))
                  or any(json.loads(files[name])["rows"][:len(json.loads(v)["rows"])]
                         == json.loads(v)["rows"]
                         for name in (k, stem + ".json") if name in files))
    for name, blob in files.items():
        if old.get(name) != blob:
            (target / name).write_bytes(blob)
    for name in old.keys() - files.keys():
        (target / name).unlink()


if __name__ == "__main__":
    check(hashlib.sha256(Path(driver.__file__).read_bytes()).hexdigest() == PINS["driver"])
    if sys.argv[1:] == ["upload"]:
        upload()
    else:
        _, path, target, stage = sys.argv
        inspect(Path(path), Path(target), stage)
