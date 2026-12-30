"""count.py SECONDS study...: replay committed property and primary seeds and count the fits with a flagged node."""
import os,sys,time; os.environ.update(OMP_NUM_THREADS="1",OPENBLAS_NUM_THREADS="1")
sys.path.insert(0,"CHECKOUT")
import warnings; warnings.simplefilter("ignore")
import importlib,collections
import cleverly.longitudinal.estimator as est
SEEN=[]; ship=est.boundary_loadings
def hook(levels,**k):
    out=ship(levels,**k); SEEN.append([] if out is None else [n.units for n in out.nodes]); return out
est.boundary_loadings=hook
I=lambda n: importlib.import_module("tests.studies."+n)
CAP=float(sys.argv[1])
def go(study,groups):
    for cell,jobs in groups.items():
        SEEN.clear(); k=0; bad=collections.Counter(); t=time.time()
        for f in jobs:
            if time.time()-t>CAP: break
            try: f(); k+=1
            except Exception as x: bad[type(x).__name__+": "+str(x)[:90]]+=1
        h=[x for x in SEEN if x]
        print(f"{study}|{cell}|draws {k}|calls {len(SEEN)}|flagged {len(h)}|fewest {min([min(x) for x in h],default='-')}|{dict(bad) or ''}",flush=True)
def by(keys,cell,run):
    g=collections.OrderedDict()
    for k in keys: g.setdefault(cell(k),[]).append(lambda k=k: run(k))
    return g
def prim(name,mod):
    n=mod.STUDY.sizes(mod.STUDY.n) if hasattr(mod.STUDY,"sizes") else {}
    keys=[(s,r,n.get(s,mod.STUDY.n)) for s in mod.STUDY.scenarios for r in range(400)]
    return keys
for s in sys.argv[2:]:
    if s=="stopping":
        m=I("canonical_option_stopping_ltmle"); p=I("option_stopping_ltmle_properties")
        go(s,by(prim(s,m),lambda k:"primary/"+k[0],lambda k:m._replicate(k,m._draw(k))))
        go(s,by(p._payloads(400),p.cell_of,lambda k:p._fit_key(k,p._draw(k))))
    elif s.startswith("horizon"):
        m=I({"horizonL":"canonical_long_horizon_ltmle","horizonC":"canonical_long_horizon_categorical_ltmle"}[s]); q=I("long_horizon_primary"); lp=I("long_horizon_properties")
        table={x.name:x for x in m.SCENARIOS}
        go(s,by(prim(s,m),lambda k:"primary/"+k[0],lambda k:q.fit(q._draw(m.STUDY,table,k),table[k[0]],"LTMLE",bootstrap=False)))
        tg=next(t for t in lp.D.STUDIES if lp.D.STUDIES[t] is m or lp.D.STUDIES[t].STUDY.slug==m.STUDY.slug)
        reps=collections.defaultdict(lambda:400); keys=[k for f in dict.fromkeys(x.family for x in lp.fit_sets(tg)) for k in lp.keys(tg,f,reps)]
        def run(k):
            fr=lp.draw(k)
            for arm in lp._fit_set(k[0],k[1]).arms: lp.estimate(arm,fr)
        go(s,by(keys,lp.cell_of,run))
    elif s=="calib":
        m=I("longitudinal_calibration"); p=I("longitudinal_calibration_properties")
        go(s,by(prim(s,m),lambda k:"primary/"+k[0],lambda k:m._primary_fit(k,m._primary_draw(k))))
        go(s,by(p.payloads(),lambda k:k[0],lambda k:p._fit_key(k,p._draw(k))))
    elif s in("thin","repthin"):
        p=I({"thin":"projection_thin_cells_properties","repthin":"replicate_thin_projections_properties"}[s])
        go(s,by(p.payloads(),lambda k:k[0],lambda k:p._fit(k,p._draw(k))))
    elif s=="rep":
        m=I("replicate_weight_ltmle"); p=I("replicate_weight_ltmle_properties")
        import inspect
        go(s,by(p.keys(),p._cell_of,lambda k:p._fit_key(k,p._draw(k))))
