import numpy as np, cleverly.longitudinal.hazard as hz
from concurrent.futures import ThreadPoolExecutor
def install(k):
    ex=ThreadPoolExecutor(k)
    def parts(state,inputs,horizons):
        part=hz._path_score_block if inputs.multinode else hz._score_block
        memory=(0,2,3,1) if inputs.multinode or inputs.weight is not None else (2,3,0,1)
        shape=(inputs.n_regimens,inputs.n_causes,len(horizons),inputs.n); terms=hz._terms_buffer(shape,memory); rows=np.empty(shape)
        def f(b):
            a,z=b; terms[...,a:z],rows[...,a:z]=part(state.block(a,z),inputs.block(a,z),horizons)
        list(ex.map(f,hz._row_blocks(inputs.n)))
        row=np.empty(shape[::3]) if inputs.multinode or (inputs.weight is None and inputs.weighted) else np.empty(shape[::3][::-1]).T
        scale=np.empty(shape[:3])
        for h in range(len(horizons)):
            for j in range(inputs.n_causes): row[...]=rows[:,j,h]; scale[:,j,h]=row.mean(axis=1)
        return terms,scale,rows
    def direction(state,inputs,horizons,c):
        pu=c if c.ndim==4 else c[None]; step=np.empty_like(state.logits)
        def f(b):
            a,z=b; step[a:z]=hz._direction_block(state,inputs,horizons,pu if pu.shape[0]==1 else pu[a:z],a,z)
        list(ex.map(f,hz._row_blocks(len(step)))); return step
    def wt(state,inputs):
        t=np.empty(inputs.at_risk.shape)
        def f(b): a,z=b; t[a:z]=hz._walk_terms_block(state.block(a,z),inputs.block(a,z))
        list(ex.map(f,hz._row_blocks(inputs.n))); return t
    hz._score_parts=parts; hz.direction=direction; hz._walk_terms=wt
