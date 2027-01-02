from dataclasses import replace
from time import process_time
import sys
import numpy as np
from scipy.stats import norm
from cleverly.inference._hidden import _level_shift
from reproduce import cell, draw, hidden, study, q

def read(i, frame, r, h):
    hit = hidden(r, h)
    if not hit:
        return
    e, a, f = hit
    n = len(frame)
    masks = q._level_rows(r.data, f)
    assert all(v == 1 for _, _, v, _ in masks)
    m = np.logical_or.reduce([s for _, _, _, s in masks])
    x = q.boundary_coefficient(f, h)[m] / n
    d = _level_shift(x, 0, a.alpha)[0]
    z = norm.isf(a.alpha/2)
    truth = study.truth(cell, h)
    def check(se):
        l, u = replace(a, variance=se**2, node=None).ci
        return [int(l <= truth <= u), u-l]
    nodes = a.node.loadings
    loads = nodes.loadings[:, nodes.levels.index(a.name), :] / n
    parts = []
    for t in range(1, h+1):
        c = q.boundary_coefficient(f, t)/n
        rows = (frame.A1.to_numpy()==1) & (c!=0)
        y = frame[f"Y{t}"].to_numpy()[rows]
        assert np.isfinite(y).all()
        b = [v for v in q.boundary_cells(f) if v.time==t and (rows & v.rows).any()]
        flat = int(y.min()==y.max())
        assert len(b)==flat
        if flat:
            assert np.array_equal(rows,b[0].rows) and b[0].value==y[0]
        paid = np.sum(loads[rows,nodes.times.index(t)]**2) if t in nodes.times else 0.
        assert (paid>0)==bool(flat)
        if t==h:
            assert np.array_equal(m,rows) and flat and y[0]==1
        v = .25*.75*.75**(2*(h-t))
        g = .003*.97**t*.9**(t-1)
        parts.append([len(y),y.sum(),flat,paid,v*np.sum(c[rows]**2),
                      v*len(y)*(.15/g/n)**2,.15*.75**(t-1)*(y.mean()-.25)])
    se = a.std_error
    oracle = np.sqrt(a.node.influence_variance+sum(p[4] for p in parts if p[2]))
    print(i,h,e.psi,se,d,*check(se),*check(se+d/z),*check(oracle),
          *check(oracle+d/z),*np.ravel(parts),flush=True)

def main(start, end, stride):
    clock = process_time()
    fits = 0
    for i in range(start,end,stride):
        frame = draw(i)
        take = []
        rows = frame.A1.to_numpy()==1
        for h in study.HORIZONS:
            rows &= frame[f"A{h}"].to_numpy()==1
            y = frame[f"Y{h}"].to_numpy()[rows]
            if np.isfinite(y).any() and np.nanmin(y)==1:
                take.append(h)
        if take:
            try:
                r = study.fit(cell,frame)
            except Exception as err:
                print("failed",i,type(err).__name__,flush=True)
                continue
            fits += 1
            for h in take:
                read(i,frame,r,h)
            if fits%10==0:
                print("cpu",i,fits,process_time()-clock,flush=True)
    print("end",fits,process_time()-clock)
if __name__=="__main__":
    main(*map(int,sys.argv[1:]))
