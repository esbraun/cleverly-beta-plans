"""Strict dispatch adapter for the existing R worker. See briefs/R-F6-worker.md."""
import os
from pathlib import Path
import re
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "briefs"))
import R_worker as sup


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
    os.environ.update(F6_LIB=root, F6_JOB=job, F6_REV=rev, F6_PILOT=acceptance)
    return [root, elapsed, job, rev, limit, step, *tokens]


if __name__ == "__main__":
    try:
        params = configure(sys.argv[1:])
    except (ValueError, sup.Hold) as exc:
        sys.exit("invalid F6 assignment: " + str(exc))
    sys.exit(sup.main(params))
