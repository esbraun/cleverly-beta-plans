"""Shared X158 assignments. No fits or estimator imports here."""
from pathlib import Path
import re

MSM = ("coarse", "wrong", "fine", "uneven")
CURVE = {"a2":"alarm-a-2000", "a4":"alarm-a-4000", "contrast":"contrast", "milder":"milder"}
FIRST = {"main":dict(a2=20000,a4=40000,contrast=60000,milder=8170000),
         "confirm":dict(a2=8200000,a4=8220000,contrast=8240000,milder=8260000)}
TOTAL = {"history":dict(coarse=42,wrong=42,fine=29),
         "fresh":dict.fromkeys(MSM,140), "main":dict.fromkeys(CURVE,4000),
         "confirm":dict.fromkeys(CURVE,16000)}
PRIMARY = {c:((7,10,12) if c=="contrast" else (1,2,5,6)) for c in CURVE}
STEP = 84
THREADS = ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS",
           "BLIS_NUM_THREADS","NUMEXPR_NUM_THREADS","POLARS_MAX_THREADS")


def check(ok, msg):
    if not ok:
        raise ValueError(msg)


def width(cell):
    return 1 if cell in MSM else 5 if cell=="a4" else 10


def counts(stage):
    return {cell:r//width(cell) for cell,r in TOTAL[stage].items()}


def location(stage):
    return Path("runs") / ("R-dose-"+stage)


def seeds(stage, cell, index):
    check(type(index) is int and 0 <= index < TOTAL[stage][cell], "bad replicate")
    if stage == "history":
        return 5000+index,index
    if stage == "fresh":
        return 8160000+index,8161000+index
    value = FIRST[stage][cell]+index
    return value,value


def targets(stage, cell, requested):
    if stage != "confirm":
        check(not requested, "targets reserved for confirmation")
        return PRIMARY.get(cell, ())
    check(re.fullmatch(r"[0-9]+(?:,[0-9]+)*", requested), "missing confirmation targets")
    parsed = tuple(map(int,requested.split(",")))
    check(parsed == tuple(i for i in PRIMARY[cell] if i in parsed), "invalid confirmation targets")
    return parsed
