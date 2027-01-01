"""Audit committed summary rows and their producers without generating samples."""
import csv
import re
from functools import cache
from tests.studies.evidence.registry import ROOT, registered
from tests.studies.evidence.study_imports import imported_modules, module_path, study_specific_imports


@cache
def source(path):
    return (ROOT/path).read_text()


def run():
    studies = registered()
    counts = [0,0]
    hits = set()
    # Reviewed producer-to-cell mapping in plan section 5. All use one terminal Y.
    terminal = {
        "longitudinal-sdr": ("msm_identity__", "msm_logit__"),
        "longitudinal-incremental-dropout": ("msm_log_delta__",),
        "projection-thin-cells": ("rows_sdr__",),
        "working-model-few-events": ("sdr_dose__", "ipsi_dose__"),
        "msm-cumulative-bound": ("C3__", "S3__"),
    }
    near = []
    candidates = 0
    for study in studies:
        paths = study_specific_imports(
            [module_path(m) for m in (study.runner_module,study.properties_module) if module_path(m)],
            cache_imports)
        engine = [p for p in paths if re.search(r"\b(SDR|IPSI)\b",source(p))]
        msm = [p for p in paths if re.search(r"""\bmsm\s*=|['"]msm['"]|\bMSM\b""",source(p))]
        rows = []
        for j,name in enumerate(("summary.csv","properties.csv")):
            file = study.artifacts/name
            if not file.exists():
                print("absent",study.slug,name)
                continue
            with file.open() as stream:
                for row in csv.DictReader(stream):
                    counts[j]+=1
                    key = tuple(row.get(k,"") for k in ("scenario","estimand","property","cell"))
                    if j==1 and key[3].startswith(terminal.get(study.slug,())):
                        near.append((study.slug,key[3]))
                    if engine and msm and re.search("msm|sdr|ipsi|log_delta|C3|S3"," ".join(key),re.I):
                        rows.append(key)
        if engine and msm:
            candidates+=1
            print(study.slug,len(rows))
            hits.update(set(engine)&set(msm))
    print("candidates",candidates,"terminal cells",len(near),near)
    print("studies, primary and property rows",len(studies),counts)
    print("joint sources",sorted(hits))


cache_imports = cache(imported_modules)
if __name__=="__main__":
    run()
