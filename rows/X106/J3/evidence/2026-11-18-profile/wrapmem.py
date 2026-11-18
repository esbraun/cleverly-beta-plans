import tracemalloc, functools, sys, runpy, importlib
targets=sys.argv[1].split(','); sys.argv=['prof.py']+sys.argv[2:]
tracemalloc.start()
def wrap(modname, fname):
    mod=importlib.import_module(modname); f=getattr(mod,fname)
    @functools.wraps(f)
    def g(*a,**k):
        c0,_=tracemalloc.get_traced_memory(); tracemalloc.reset_peak()
        r=f(*a,**k); c1,pk=tracemalloc.get_traced_memory()
        print(f'[mem] {fname}: before {c0/2**20:.0f} peak {pk/2**20:.0f} after {c1/2**20:.0f} MiB',flush=True); return r
    setattr(mod,fname,g)
    import cleverly.longitudinal.estimator as E, cleverly.longitudinal.drift as D
    if hasattr(D,fname) and D is not mod: setattr(D,fname,g)
    if hasattr(E,fname): setattr(E,fname,g)
for t in targets:
    m,f=t.rsplit('.',1); wrap(m,f)
runpy.run_path('prof.py',run_name='__main__')
