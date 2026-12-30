from repro import run, settled
import numpy as np
from pathlib import Path
import time

def scores(x):
    for draw in x.repeats:
        if hasattr(draw,'fits'):
            yield from (s.fluctuation for f in draw.fits.values() for s in f.steps if s.fluctuation)
        else:
            yield from draw.fluctuations.values()

def stats(x,c,w):
    e=next(iter(x.estimates.values()))
    bad=[a for a in c if not settled(a)]
    fs=[f for a in bad for f in scores(a) if not f.converged]
    return [len(c),len(bad),int(settled(x)),int(e.supplies_inference),e.support.label,
            max([float(f.relative_score_norm) for f in fs] or [0]),
            max([float(f.score_norm) for f in fs] or [0]),len(getattr(e.jackknife or e.replicate,'failures',())),
            sum('ConvergenceWarning' in v.category.__name__ for v in w)]

if __name__=='__main__':
    path=Path(__file__).with_suffix('.csv')
    if not path.exists(): path.write_bytes(b'route,law,seed,n,bad,full,interval,label,relative,score,failed,warn,cpu\n')
    done={tuple(row.split(',')[:3]) for row in path.read_text().splitlines()}
    for i in range(30):
        for route in 'JRL':
            for law in ['ordinary','rare','weights','few','tilt']+(['six'] if route=='L' else []):
                seed=39300+i
                if (route,law,str(seed)) in done: continue
                t=time.process_time()
                j=(10 if route=='J' else 16) if law=='few' else (6 if law=='six' else 10 if route=='J' else 18)
                try:
                    row=stats(*run(route,seed,j,6 if law=='few' else 10,
                                   .04 if law=='rare' else .5,law=='weights',law=law))
                except (ValueError,RuntimeError) as err:
                    print(route,law,seed,str(err)[:95],flush=True)
                    row=[0,0,0,0,type(err).__name__,0,0,0,0]
                with path.open('a',newline='') as out:
                    print(route,law,seed,*row,round(time.process_time()-t,4),sep=',',file=out)
