"""Immutable inputs shared by the correct-GLM worker and its no-fit reader."""
from importlib.metadata import version
import json
import os
from pathlib import Path
import platform
import subprocess

ROOT = Path(__file__).resolve().parents[2]
OUT = Path("runs/R-sn-main")
JOB = "rmain-x165-glm-a"
LIBRARY = "e42b72ba6b8aea7dde178f4c02ab8eb85654a62e"
PILOT = "97078bd7fa8a7ff34dea9854fade22b388ddc5b1"
STEP, WIDTH = 80, 50
# attempts, data seed, fit seed, bootstrap seed
SETS = {"dense":(2000,73265000,74265000,75265000),
        "tail":(16000,73165000,74165000,75165000)}
THREADS = dict.fromkeys(("OMP_NUM_THREADS","MKL_NUM_THREADS","OPENBLAS_NUM_THREADS",
                         "BLIS_NUM_THREADS","NUMEXPR_NUM_THREADS","POLARS_MAX_THREADS"),"1")
PREVIOUS = {
    "R-sn-correct.md":"c2c50475e9008e7005a7badf5555bcd5e34dece8",
    "briefs/R-sn-pilot.md":"17d0b4625150f341f09dd1b340c7f8ddde5209f6",
    "probes/R/sn_correct.py":"0a3bfca9982949b7c8fe169831b8af6df6dc20a1",
    "briefs/R_worker.py":"30cf0c159ebbf14bbe2dd87016a85906d493ea00",
    "probes/R/long_sampling_transport.py":"0bbe7bff1501d0a41062692991abb1345b19de09",
    "probes/R/long_sampling_read165.py":"538ee09c5f51217151d661ee8cf16297b696b04c",
    "runs/R-sn-pilot/pilot.jsonl":"74aaca0f07f88ffb3867a954aed91f0e2ec02d3a",
    "runs/R-sn-pilot/pilot.status":"573541ac9702dd3969c9bc859d2b91ec1f7e6e56",
    "runs/R-sn-pilot/pilot.stderr":"e69de29bb2d1d6434b8b29ae775ad8c2e48c5391",
    "runs/R-sn-pilot/pilot.time":"10de38965ffad2b76c2e7996beab88ad5b3f9fc7",
    "runs/wave-long-sn-pilot.txt":"ce1a7787cd6fed5c25ef27e6b90125c1574c74f8",
}
SOURCES = (*PREVIOUS,"briefs/short.sh","briefs/R-sn-main.md","R-sn-pilot-results.md",
           "probes/R/sn_main_common.py","probes/R/sn_main_worker.py",
           "probes/R/sn_main.py","probes/R/sn_main_read.py")


def check(ok,*details):
    if not ok:
        raise ValueError(str(details))


def git(root,*args):
    return subprocess.check_output(["git","-C",str(root),*args],text=True,timeout=12).strip()


def proof(rev,job):
    check(__debug__ and Path.cwd().resolve()==ROOT and git(ROOT,"rev-parse","HEAD")==rev,"plans")
    blobs = {}
    for f in SOURCES:
        check(Path(f).is_file() and not Path(f).is_symlink(),"source",f)
        key = git(ROOT,"hash-object","--no-filters",f)
        check(key==git(ROOT,"rev-parse","HEAD:./"+f)==PREVIOUS.get(f,key),"source changed",f)
        blobs[f] = key
    rows = [json.loads(s) for s in Path("runs/R-sn-pilot/pilot.jsonl").read_bytes().splitlines()]
    check(len(rows)==84 and rows[0]["plans"]==PILOT and rows[0]["library"]==LIBRARY
          and rows[0]["pilot_only"] and rows[-1]["event"]=="complete"
          and rows[-1]["attempts"]==64 and rows[-1]["problems"]==[],"pilot not cleared")
    for j,r in enumerate(rows[19:-1]):
        seed = 71650000+100*(j//8)+j%8
        check(r["event"]=="attempt" and r["case"]==rows[0]["cases"][j//8]
              and r["seed"]==seed and r["fit_seed"]==seed+1000000 and r["ok"],"pilot attempt",j)
    check(all(r["final"]<=.0004 if r["q"]==.95 else
              r["final"]>.95 if r["q"]==.94 and r["rho"]>=.99 else True
              for r in rows[4:19]),"pilot power")
    versions = {k:version(k) for k in ("cleverly","numpy","scipy","pandas","scikit-learn")}
    py = platform.python_version()
    check(platform.machine()=="x86_64" and all(os.environ[k]==v for k,v in THREADS.items()),"runtime")
    for name,sha in (("long-sn-pilot",PILOT),(job,rev)):
        env = Path(f"runs/wave-{name}.txt").read_text().splitlines()
        check(env[0]==LIBRARY+" "+sha and py+" library src cleverly __init__.py" in env
              and all(k+" "+v in env for k,v in {**versions,**THREADS}.items()),"environment",name)
    return dict(plans=rev,library=LIBRARY,pilot=PILOT,python=py,packages=versions,
                threads=THREADS,blobs=blobs)
