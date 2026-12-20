"""Collect one w25 confirmation without any interim coverage or bias summaries."""
import argparse
from concurrent.futures import ProcessPoolExecutor, as_completed
from hashlib import sha256
import math
from multiprocessing import get_context
import os
from pathlib import Path
import resource
from time import monotonic
import warnings

import cleverly
import numpy as np
import plus_pilot as law
from plus_main import design, safe
from plus_common import LIBRARY
from plus_confirm_common import (CELL, CHUNKS, JOB, OUT, ROOT, STAGE, STARTS, STEP, check,
                                 fit_seed, git, inventory, meta, prefix, proof, valid_interval, validate)
from long_sampling_transport import log, produce, read


def attempt(i):
    start = monotonic()
    seed = prefix(i)
    row = dict(cell=CELL,index=i,n=500,p=25,seed=seed,data_seed=seed+[0],fit_seed=fit_seed(seed),
               issued=False,supplies_inference=None,psi=None,se=None,lo=None,hi=None,
               row=None,label=None,limits=None,reason=None,inference=None,failure=None)
    phase = "generate"
    with warnings.catch_warnings(record=True) as caught:
        warnings.simplefilter("always")
        try:
            draw = law.generate(CELL,STAGE,i)
            design(draw,row)
            phase = "fit"
            result = law.solve(draw)
            phase = "return"
            e = result["ate"]
            row["psi"] = safe(e.psi)
            row.update(label=e.support.label,row=e.support.row,reason=e.support.reason,
                       limits=e.support.limits,inference=e.inference,
                       supplies_inference=bool(e.supplies_inference))
            if row["supplies_inference"]:
                row["lo"],row["hi"] = map(safe,e.ci)
                row["se"] = safe(e.std_error)
                row["issued"] = valid_interval(row)
                check(row["issued"],"invalid interval")
            phase = "diagnostic"
            if row["issued"]:
                row["reference_df"] = None if e.reference_df is None else float(e.reference_df)
                row["df"] = None if e.effective_df is None else float(e.effective_df)
                row["factor"] = float(e.leverage.factor_count)
                raw = result.nuisance.propensity.values
                bounded = result.nuisance.bounded_propensity(result.config.g_bounds)
                row["capped"] = int(np.any(np.abs(raw-bounded)>1e-12,axis=1).sum())
                scaler = result.nuisance.scaler
                fitted = scaler.unscale_levels(result.nuisance.outcome.observed)
                y = draw[0]["Y"].to_numpy()
                q = draw[0]["W1"].to_numpy()+.25*draw[0]["A"].to_numpy()
                row["training_rmse"] = float(np.sqrt(np.mean((y-fitted)**2)))
                row["training_q_rmse"] = float(np.sqrt(np.mean((q-fitted)**2)))
                audit = law.inspect_draw(draw,result)
                for k in ("arm_count","correction","converged","initial_nonzero","target",
                          "control_ok","curve_ok","score_ok"):
                    row[k] = audit[k]
            check(all(math.isfinite(x) for x in row.values() if isinstance(x,float)),
                  "nonfinite diagnostic")
        except MemoryError:
            raise
        except Exception as exc:
            row["failure"] = dict(phase=phase,category=type(exc).__name__,message=str(exc))
            for key,x in row.items():
                if isinstance(x,float) and not math.isfinite(x):
                    row[key] = str(x)
    row["warnings"] = [dict(category=w.category.__name__,message=str(w.message)) for w in caught]
    log("attempt",**row,seconds=monotonic()-start,rss_kib=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss)


def attempts(header):
    for i in range(header["start"],header["stop"]):
        yield (CELL,STAGE,i),attempt,(i,)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("mode",choices=["main"])
    parser.add_argument("out",type=Path)
    parser.add_argument("cell",choices=[CELL])
    parser.add_argument("--plans",required=True)
    parser.add_argument("--start",type=int)
    parser.add_argument("--stop",type=int)
    command = parser.add_mutually_exclusive_group()
    command.add_argument("--verify",action="store_true")
    command.add_argument("--summary",action="store_true")
    a = parser.parse_args()
    root = Path(os.environ["E_CONFIRM_ROOT"]).resolve()
    check(git(root,"rev-parse","HEAD")==LIBRARY and not git(root,"status","--porcelain")
          and Path(cleverly.__file__).resolve()==root/"src/cleverly/__init__.py"
          and Path(law.__file__).resolve()==ROOT/"probes/E/plus_pilot.py"
          and STAGE==2 and law.WIDTH[CELL]==(500,25,1),"pins")
    check(OUT==a.out and os.environ["E_CONFIRM_REV"]==a.plans and not list(OUT.rglob(".pending-*")),
          "stage or pending files")
    stamp = proof(a.plans,JOB)
    from plus_confirm_read import check_math
    check_math()
    if a.summary:
        check(a.start is None and a.stop is None,"no partial summary")
        start,end = 0,CHUNKS
    else:
        start,end = a.start,a.stop
        check(start in STARTS and end==start+STEP,"window")
    folder = OUT/"main"/CELL
    required = end if a.summary or a.verify else start
    check(folder.is_dir() and not folder.is_symlink()
          and {p.name for p in folder.iterdir()}=={f"{j:05d}.json.gz" for j in range(required)}
          and all(p.is_file() and not p.is_symlink() for p in folder.iterdir()),"chunk tree")
    batch = [(folder/f"{j:05d}.json.gz",meta(stamp,j)) for j in range(start,end)]
    log("start",stamp=stamp,stage=STAGE,cell=CELL,first=start,end=end)
    if a.summary:
        log("inventory",**inventory([r for path,h in batch for r in read(path,h,validate)]))
    elif a.verify:
        for path,h in batch:
            rows = read(path,h,validate)
            log("verify",chunk=h["chunk"],attempts=len(rows),sha256=sha256(path.read_bytes()).hexdigest())
    else:
        with ProcessPoolExecutor(max_workers=7,mp_context=get_context("spawn")) as pool:
            jobs = [pool.submit(produce,t,attempts,validate) for t in batch]
            try:
                for done in as_completed(jobs):
                    log("published",**done.result())
            except BaseException:
                for job in jobs:
                    job.cancel()
                raise
    log("complete",stage=STAGE,cell=CELL,first=start,end=end)


if __name__=="__main__":
    main()
