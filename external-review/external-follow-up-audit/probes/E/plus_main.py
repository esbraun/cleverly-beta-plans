"""E stage 1 only. Collect all attempts, including readable intervals with failed diagnostics."""
import argparse
from concurrent.futures import ProcessPoolExecutor, as_completed
from hashlib import sha256
import math
from multiprocessing import get_context
import os
from pathlib import Path
import resource
import sys
from time import monotonic
import warnings

import cleverly
import numpy as np
import plus_pilot as law
from plus_common import (JOB, LIBRARY, OUT, ROOT, CELLS, STEP, N, WIDTH, check,
                         git, proof, meta, valid_interval, validate, inventory, site_fields)
sys.path.insert(0,str(ROOT/"probes/R"))
from long_sampling_transport import log, produce, read


def safe(x):
    value = float(x)
    return value if math.isfinite(value) else str(value)


def design(draw,row):
    frame,names,_,_,seed,sites,types,prefix = draw
    check(prefix==row["seed"] and seed==row["fit_seed"] and len(frame)==row["n"]
          and len(names)==row["p"],"draw shape")
    a = frame["A"].to_numpy()
    row["treated"] = int(a.sum())
    key = sha256(a.tobytes())
    key.update(frame["W1"].to_numpy().tobytes())
    if sites is None:
        key.update(frame["Y"].to_numpy().tobytes())
    else:
        key.update(types.tobytes())
        key.update(sites.tobytes())
        markers,count,source = site_fields(row["cell"])
        row["site_marker_source"] = source
        row[markers] = types.tolist()
        row[count] = int(types.sum())
        row["latent"] = .06 if row["cell"]=="flat" else float(.6*types[sites].mean())
        eff = law.effective_clusters(sites,arms=[a==0,a==1])
        row.update(effective=float(eff.effective),inflation=float(eff.inflation))
    row["pair_key"] = key.hexdigest()


def attempt(cell,i):
    start = monotonic()
    block,n,p = CELLS[cell]
    seed = [20261219,505,1,block,i]
    row = dict(cell=cell,index=i,n=n,p=p,seed=seed,
               fit_seed=int(np.random.SeedSequence(seed+[1]).generate_state(1)[0]),
               issued=False,supplies_inference=None,psi=None,se=None,lo=None,hi=None,
               row=None,label=None,limits=None,reason=None,inference=None,failure=None)
    phase = "generate"
    with warnings.catch_warnings(record=True) as caught:
        warnings.simplefilter("always")
        try:
            draw = law.generate(cell,1,i)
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
                if block<2:
                    scaler = result.nuisance.scaler
                    fitted = scaler.unscale_levels(result.nuisance.outcome.observed)
                    y = draw[0]["Y"].to_numpy()
                    q = draw[0]["W1"].to_numpy()+.25*draw[0]["A"].to_numpy()
                    row["training_rmse"] = float(np.sqrt(np.mean((y-fitted)**2)))
                    row["training_q_rmse"] = float(np.sqrt(np.mean((q-fitted)**2)))
                # Keep the original public fields even when a later check raises.
                audit = law.inspect_draw(draw,result)
                for k in ("arm_count","correction","converged","initial_nonzero","target",
                          "control_ok","curve_ok","score_ok","groups","imbalance","kish"):
                    if k in audit:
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
        cell = header["cell"]
        yield (cell,1,i),attempt,(cell,i)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("mode",choices=["main"])
    parser.add_argument("out",type=Path)
    parser.add_argument("cell",choices=CELLS)
    parser.add_argument("--plans",required=True)
    parser.add_argument("--start",type=int)
    parser.add_argument("--stop",type=int)
    command = parser.add_mutually_exclusive_group()
    command.add_argument("--verify",action="store_true")
    command.add_argument("--summary",action="store_true")
    a = parser.parse_args()
    root = Path(os.environ["E_PLUS_ROOT"]).resolve()
    check(git(root,"rev-parse","HEAD")==LIBRARY and not git(root,"status","--porcelain")
          and Path(cleverly.__file__).resolve()==root/"src/cleverly/__init__.py"
          and Path(law.__file__).resolve()==ROOT/"probes/E/plus_pilot.py"
          and tuple(CELLS)==law.CASES,"library/pilot pin")
    check(OUT==a.out and os.environ["E_PLUS_REV"]==a.plans and not list(OUT.rglob(".pending-*")),
          "stage or pending files")
    stamp = proof(a.plans,JOB)
    from plus_read import check_math
    check_math()
    cell = a.cell
    check(STEP*WIDTH==N and (a.start,a.stop)==((None,None) if a.summary else (0,STEP)),
          "invalid window")
    folder = OUT/"main"/cell
    existing = {f"{i:05d}.json.gz" for i in range(STEP if a.summary or a.verify else 0)}
    check(folder.is_dir() and not folder.is_symlink()
          and {p.name for p in folder.iterdir()}==existing,"chunk tree")
    batch = [(folder/f"{i:05d}.json.gz",meta(stamp,cell,i)) for i in range(STEP)]
    log("start",stamp=stamp,cell=cell,first=0,end=STEP)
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
    log("complete",cell=cell,first=0,end=STEP)


if __name__=="__main__":
    main()
