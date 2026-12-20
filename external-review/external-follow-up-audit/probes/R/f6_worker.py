"""Strict dispatch adapter for the existing R worker. See briefs/R-F6-worker.md."""
import os
from pathlib import Path
import re
import sys
from tempfile import TemporaryDirectory
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "briefs"))
import R_worker as sup


def restore_fixture():
    # Exercise the shared custody path on synthetic bytes outside the worker spool.
    with TemporaryDirectory() as tmp:
        src = Path(tmp)/"source"
        src.mkdir()
        path = src/"fixed-00000.json.gz"
        path.write_bytes(b"synthetic")
        raw = (sup.digest(path.read_bytes())+"  "+path.name+"\n").encode()
        (src/"SHA256SUMS").write_bytes(raw)
        dest = Path(tmp)/"target"
        cells = {"fixed": (0, 1)}
        with patch.object(sup, "OUT", dest), patch.dict(
                os.environ, R_RESTORE=str(src), R_RESTORE_SHA256="0"*64):
            try:
                sup.restore(cells)
            except sup.Hold as exc:
                sup.require(str(exc) == "restore manifest digest mismatch", "wrong restore rejection")
            else:
                raise ValueError("altered manifest accepted")
            os.environ["R_RESTORE_SHA256"] = sup.digest(raw)
            tasks, files = sup.restore(cells)
            restored = dest/"main/fixed/00000.json.gz"
            sup.require(tasks == [("restore", "fixed", 0, 1)] and files == {restored} and
                        restored.read_bytes() == path.read_bytes(), "restore fixture")


def configure(args):
    root, elapsed, job, rev, limit, step, *tokens = args
    match = re.fullmatch(r"rmain-f6-(pilot|main)-(a|resume[1-9][0-9]?)", job)
    sup.require(match and (limit, step) == ("6600", "30"), "wrong assignment or budget")
    stage, attempt = match.groups()
    acceptance = ""
    if stage == "main":
        sup.require(tokens and re.fullmatch(r"pilot=[0-9a-f]{40}", tokens[0]),
                    "supply approved pilot evidence commit")
        acceptance = tokens.pop(0)[6:]
        sup.require(acceptance not in (rev, "0" * 40), "distinct pilot evidence required")
    sup.require(tokens == ["fixed", "cond"], "both entire cells in order")
    restored = "R_RESTORE" in os.environ or "R_RESTORE_SHA256" in os.environ
    sup.require(restored == (attempt != "a"), "recovery requires authenticated restoration")
    sup.OUT = Path("runs/R-F6") / stage
    sup.DRIVER = "probes/R/f6.py"
    sup.SIZES = dict.fromkeys(tokens, 7 if stage == "pilot" else 30)
    sup.CAP = dict(fit=900, verify=180, restore=180, summary=600)
    restore_fixture()
    print("verified synthetic restore", flush=True)
    os.environ.update(F6_LIB=root, F6_JOB=job, F6_REV=rev, F6_PILOT=acceptance)
    return [root, elapsed, job, rev, limit, step, *tokens]


if __name__ == "__main__":
    try:
        params = configure(sys.argv[1:])
    except (ValueError, sup.Hold) as exc:
        sys.exit("invalid F6 assignment: " + str(exc))
    sys.exit(sup.main(params))
