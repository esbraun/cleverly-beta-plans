"""Driver: ``run.py SET [SET ...]`` with SET ``heavy``, ``mid``, ``rerun``, ``width``, ``scale``, ``rss``, ``jobs``
(``cells-SET.json``).  A cell with ``seal: "final"`` is recorded with ``set: "final"``
whichever list it runs from (X142 I-b design review finding 3).

Start one driver per core; they share one queue, longest first (smallest first with ``ORDER=ascending``).  A driver claims a cell by
creating ``out/<id>.claim`` exclusively, runs it in a fresh process (``child.py``), and keeps the
result only when the child exits 0 and the last line of ``out/<id>.jsonl`` parses with status
``ok``; then it adds the cell id, the threads setting, the code commit and library versions to the
row (``out/<id>.json``).  Anything else is moved aside to ``out/failed/`` and the cell is free
again.  ``run.py --reset`` (before restarting every driver after a machine restart) removes the
claims of cells with no ``out/<id>.json``.  A cell is tried at most :data:`ATTEMPTS` times: each try
writes ``out/<id>.attempt.N`` first, so a try that a crash or an out-of-memory kill ends still
counts; the child's output and traceback are in ``out/<id>.log``.

``threads: 1`` pins BLAS and OpenMP to one thread (as every earlier record); ``threads:
"default"`` drops those variables, so BLAS uses its own default (``ALLOWANCE_UNPIN`` is set for
the record only; no code here reads it).
"""
import glob
import json
import os
import shutil
import subprocess
import sys
import tempfile
import time

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "out")
PINNED = {k: "1" for k in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS",
                           "VECLIB_MAXIMUM_THREADS", "NUMEXPR_NUM_THREADS")}
SKIP = {"id", "mode", "n", "jobs", "threads", "cost", "origin", "seal"}
#: Tries per cell (X142 H review): each try leaves ``out/<id>.attempt.N``, kept across restarts.
ATTEMPTS = 2
os.makedirs(os.path.join(OUT, "failed"), exist_ok=True)

if sys.argv[1] == "--reset":
    for claim in glob.glob(os.path.join(OUT, "*.claim")):
        if not os.path.exists(claim[: -len(".claim")] + ".json"):
            os.remove(claim)
    sys.exit(0)


def provenance():
    code = subprocess.run([sys.executable, "-c", "import cleverly, os; print(os.path.dirname(cleverly.__file__))"],
                          capture_output=True, text=True).stdout.strip()
    head = subprocess.run(["git", "-C", code, "rev-parse", "HEAD"], capture_output=True, text=True).stdout.strip()
    versions = subprocess.run([sys.executable, "-c", "import sklearn, numpy, scipy, sys; "
                               "print(sklearn.__version__, numpy.__version__, scipy.__version__, sys.version.split()[0])"],
                              capture_output=True, text=True).stdout.split()
    return dict(cleverly_path=code, commit=head, versions=dict(zip(("sklearn", "numpy", "scipy", "python"), versions)),
                nproc=os.cpu_count())


PROV = provenance()
# The grid's code (design review 2, finding 5): EXPECT_COMMIT, set by run.sh, must be the checkout's.
if os.environ.get("EXPECT_COMMIT") and not PROV["commit"].startswith(os.environ["EXPECT_COMMIT"]):
    sys.exit(f"cleverly checkout is at {PROV['commit']}, not {os.environ['EXPECT_COMMIT']}")
cells = []
for which in sys.argv[1:]:
    cells += [dict(c, set=c.get("seal", which)) for c in json.load(open(os.path.join(HERE, f"cells-{which}.json")))]
# ``ORDER=ascending`` (the heavy tier, run.sh) starts with the smallest cell, so the first cells above
# n 100,000 to run are the least likely to run out of memory (design review 2, finding 5).
cells.sort(key=lambda c: c["cost"] if os.environ.get("ORDER") == "ascending" else -c["cost"])
for cell in cells:
    final = os.path.join(OUT, cell["id"] + ".json")
    claim = os.path.join(OUT, cell["id"] + ".claim")
    if os.path.exists(final):
        continue
    if len(glob.glob(os.path.join(OUT, cell["id"] + ".attempt.*"))) >= ATTEMPTS:
        continue
    try:
        os.close(os.open(claim, os.O_CREAT | os.O_EXCL | os.O_WRONLY))
    except FileExistsError:
        continue
    attempt = len(glob.glob(os.path.join(OUT, cell["id"] + ".attempt.*"))) + 1
    if attempt > ATTEMPTS:
        os.remove(claim)
        continue
    open(os.path.join(OUT, f"{cell['id']}.attempt.{attempt}"), "w").close()
    raw = os.path.join(OUT, cell["id"] + ".jsonl")
    if os.path.exists(raw):
        shutil.move(raw, os.path.join(OUT, "failed", f"{cell['id']}.{int(time.time())}.jsonl"))
    case = {k: v for k, v in cell.items() if k not in SKIP | {"set"}}
    env = dict(os.environ)
    if cell.get("threads", 1) == 1:
        env.update(PINNED)
        env.pop("ALLOWANCE_UNPIN", None)
    else:
        for k in PINNED:
            env.pop(k, None)
        env["ALLOWANCE_UNPIN"] = "1"
    log = open(os.path.join(OUT, cell["id"] + ".log"), "a")
    if cell["mode"] == "traced":
        with tempfile.NamedTemporaryFile("w", suffix=".json", delete=False) as fh:
            json.dump([dict(case, n_jobs=cell.get("jobs", 1))], fh)
        args = ["traced", str(cell["n"]), raw, "@" + fh.name]
    else:
        args = ["rss", raw, json.dumps(case, sort_keys=True), str(cell["n"]), str(cell.get("jobs", 1))]
    start = time.time()
    code = subprocess.run([sys.executable, os.path.join(HERE, "child.py"), *args], env=env, stdout=log,
                          stderr=subprocess.STDOUT, check=False).returncode
    row = None
    try:
        row = json.loads(open(raw).read().strip().splitlines()[-1])
    except (OSError, ValueError, IndexError):
        pass
    if code == 0 and row is not None and row.get("status") == "ok":
        row.update(id=cell["id"], set=cell["set"], origin=cell.get("origin"), mode=cell["mode"], threads=cell.get("threads", 1),
                   wall=round(time.time() - start, 1), **PROV)
        with open(final + ".tmp", "w") as fh:
            fh.write(json.dumps(row) + "\n")
        os.replace(final + ".tmp", final)
        print(cell["id"], "ok", round(time.time() - start), "s", flush=True)
    else:
        if os.path.exists(raw):
            shutil.move(raw, os.path.join(OUT, "failed", f"{cell['id']}.{int(time.time())}.jsonl"))
        os.remove(claim)
        print(cell["id"], "FAILED", code, (row or {}).get("status"), flush=True)
