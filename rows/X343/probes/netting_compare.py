"""Paired: each fit read under the old and the new netting. usage compare.py OUT N cells..."""
import sys, warnings, dataclasses, pickle
import numpy as np
from joblib import Parallel, delayed
def old_sums(block, combination, floor):
    import cleverly.inference._silent_outcomes as s
    counts=np.bincount(block.codes,minlength=block.values.size); 
    if not block.codes.size: return np.zeros((2,3))
    out=NEW[0](block,combination,floor)
    eta=block.loadings@combination
    mean=counts@block.values/block.codes.size; spread=counts@(block.values-mean)**2/block.codes.size
    for side,sign in enumerate((1.,-1.)):
        out[side,1:]=0
        rows=np.flatnonzero(sign*eta>floor)
        if not rows.size: continue
        _,v=s._leading(np.abs(eta[rows])/block.scale[rows],block.codes[rows],counts)
        own=block.values[block.codes[rows[v]]]
        if own.size and np.any(own!=own[0]):
            far=(own-own.mean())**2; sq=eta[rows[v]]**2
            out[side,1]=np.sum(sq*(far-spread)); out[side,2]=np.sum((sq*far)**2); out[side,3:]=out[side,1:3]
    return out
NEW=[None]
def thin_one(name,cell,i,s,st,tl):
    from cleverly.exceptions import CleverlyError
    from tests.studies import projection_thin_cells as thin
    frame=tl.draw(cell.law,st.sample_rng(name,900000+i,0,st.PILOT_SEED))
    try: est=dict(tl.fit(cell.law,frame).estimates)
    except CleverlyError: return []
    out=[]
    for t,e in est.items():
        if not e.deciding or st.before(e) is None: continue
        res=[]
        for f in (NEW[0],old_sums):
            s._block_sums=f
            res.append(max(dataclasses.replace(p,design=dataclasses.replace(p.design)).silent_share for p in e.deciding))
        s._block_sums=NEW[0]
        out.append((name,t,'-',res[1],res[0],np.nan,e.supplies_inference))
    return out
def one(name,i):
    warnings.simplefilter("ignore")
    import cleverly.inference._silent_outcomes as s
    from cleverly.exceptions import CleverlyError
    from tests.studies import working_model_few_events as st, working_model_few_events_law as laws, projection_thin_cells_law as tl
    if NEW[0] is None: NEW[0]=s._block_sums
    s._block_sums=NEW[0]
    thin_=name in st.THIN_CELLS; cell=(st.THIN_CELLS if thin_ else st.CELLS)[name]
    if thin_: return thin_one(name,cell,i,s,st,tl)
    frame=laws.draw(cell.law,st.sample_rng(name,900000+i,0,st.PILOT_SEED))
    try: est=laws.estimates(cell.law,laws.fit(cell.law,frame))
    except CleverlyError: return []
    case=laws.classify(cell.law,frame); out=[]
    for t in cell.targets+((cell.bystander,) if cell.bystander else ()):
        e=est[t]; b=st.before(e)
        if b is None: continue
        res=[]
        for f in (NEW[0],old_sums):
            s._block_sums=f
            res.append(max(dataclasses.replace(p,design=dataclasses.replace(p.design)).silent_share for p in e.deciding))
        s._block_sums=NEW[0]
        out.append((name,t,case,res[1],res[0],b.get("covered",np.nan),e.supplies_inference))
    return out
if __name__=="__main__":
    import pandas as pd
    out,n=sys.argv[1],int(sys.argv[2])
    rows=[r for x in Parallel(4)(delayed(one)(c,i) for c in sys.argv[3:] for i in range(n)) for r in x]
    d=pd.DataFrame(rows,columns="cell target case old new cov shown".split())
    d["wo"]=d.old>.1; d["wn"]=d.new>.1
    assert (d.wn!=d.shown).all()
    d.to_pickle(out)
    g=d.groupby(["cell","target","case"]).agg(n=("wo","size"),old=("wo","sum"),new=("wn","sum"),lost=("wn",lambda w:(w&~d.loc[w.index,"wo"]).sum()),gained=("wo",lambda w:(w&~d.loc[w.index,"wn"]).sum()),d99=("new",lambda x:np.quantile(np.abs(x-d.loc[x.index,"old"]),.99)))
    print(g.to_string())
