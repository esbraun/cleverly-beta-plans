"""Development only. Run with this imported before cleverly. Patch two modules in memory."""
from importlib.machinery import SourceFileLoader
from dataclasses import replace
import numpy as np
from collections import defaultdict
from contextlib import contextmanager
from span import decide
mode="span"
@contextmanager
def setting(value):
    global mode
    old=mode
    mode=value
    try: yield
    finally: mode=old

def code(self, name):
    if name in ("cleverly.inference.influence","cleverly.inference.results"):
        s=self.get_source(name)
        if name.endswith("influence"):
            k="    _unspecified_contrast: bool ="
            assert s.count(k)>=1
            s=s.replace(k,"    closure: tuple = field(default=(),compare=False,repr=False)\n"+k)
        else:
            k="    parents = _input_records((estimates[key].support for key in chosen), bool(own_target))"
            assert s.count(k)>=1
            s=s.replace(k,"""    import proto
    records, stop = proto.combine(inputs, slopes)
    if stop and supplies_inference(status):
        status = "constant_node_plugin"
"""+k,1)
            s=s.replace("_unspecified_contrast=implicit,", "_unspecified_contrast=implicit, closure=records,")
        return compile(s,self.path,"exec")
    return original(self,name)
original=SourceFileLoader.get_code
SourceFileLoader.get_code=code
import cleverly.longitudinal.estimator as E
SourceFileLoader.get_code=original

def combine(inputs,slopes):
    records=tuple((key,seen,j,h,v*b) for e,b in zip(inputs,slopes) for key,seen,j,h,v in e.closure)
    if not records or mode=="off": return (),False
    by=defaultdict(list)
    for key,seen,j,h,v in records: by[key].append((seen,j,h,v))
    if mode=="span":
        # A zero gradient cannot rule out a function of a closed total.
        if all(isinstance(key,tuple) for key in by):
            # One term over causes. Exclude differences even if one cause was absent.
            if len({key[0] for key in by})!=1 or min(slopes)<0<max(slopes):
                return records,False
        zero=all(b==0 for b in slopes)
        covers=any(g[0][0][0] and set(np.where(g[0][0][1].any(axis=1))[0]) <= {j for (_,z),j,h,v in g if h==z.shape[1]} for g in by.values())
        return records, (zero and covers) or decide(by.values())
    hits=[]
    for key,group in by.items():
        full,seen=group[0][0]
        if not full: seen=np.zeros_like(seen)
        V=np.zeros(seen.shape)
        scale=np.zeros_like(V)
        for _,j,h,v in group:
            V[j,:h]+=v
            scale[j,:h]+=abs(v)
        tol=1e-6*scale.max()
        V[abs(V)<=tol]=0
        if not V.any(): continue
        a=V[seen]
        strong=bool(seen.any() and ((a>0).all() or (a<0).all() or not a.any()))
        flat=all(np.ptp(x[m])<=tol for x,m in zip(V,seen) if m.any())
        hits.append((strong,flat))
    return records, (any(t for t,_ in hits) if mode=="old" else bool(hits) and all(t and f for t,f in hits))

def attach(data,out,ms=()):
    if len(data.cause_labels)<2: return out
    causes=data.cause_labels
    H=max(f.horizon for fs in out.contributors.values() for f in fs)
    seen={}
    for fs in out.contributors.values():
        for f in fs:
            lab=f.regimen.label
            if f.horizon!=H or lab in seen or f.simulation is not None: continue
            z=np.zeros((len(causes),H),bool)
            full=False
            for node in f.scored_nodes:
                t=node.time
                rows=node.trained_on & (node.clever!=0) & (data.weights>0) & data.uncensored_through(t)
                if t>1: rows &= data.event_by(t-1)==0
                for j,c in enumerate(causes): z[j,t-1]=(data.event_by(t,c)[rows]==1).any()
                if t==H: full=rows.any() and (data.event_by(t)[rows]==1).all()
            seen[lab]=(full,z)
    if not any(x[0] for x in seen.values()): return out
    rec={}
    if ms:
        for m in ms:
            reads=E.cells_read(m.model,data)
            for k,term in enumerate(m.model.terms):
                name=f"msm_regimen[{term}, {m.cause}]"
                rec[name]=tuple(((term,f.regimen.label,f.horizon),seen[f.regimen.label] if f.horizon==H else (False,seen[f.regimen.label][1]),causes.index(f.cause),H,1.) for f,r in zip(m.fits,reads[:,k]) if r)
    else:
        for name,fs in out.contributors.items():
            rec[name]=tuple((f.regimen.label,seen[f.regimen.label],causes.index(f.cause),f.horizon,sign) for f,sign in zip(fs,(1.,-1.)))
    return replace(out,estimates={k:replace(e,closure=rec[k]) for k,e in out.estimates.items()})
base,msm=E._estimates,E._msm_estimates
def report(data,*a,**kw): return attach(data,base(data,*a,**kw))
def coefficients(data,msm_fits,**kw): return attach(data,msm(data,msm_fits,**kw),msm_fits)
E._estimates,E._msm_estimates=report,coefficients
