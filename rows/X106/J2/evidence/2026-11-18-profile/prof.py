import sys, time, gc, tracemalloc, cProfile, pstats, io, runpy
import numpy as np
case, n, mode = sys.argv[1], int(sys.argv[2]), sys.argv[3]
def run(nn, instrument):
    holder = {}
    sys.argv = ['probe.py', '--case', case, '--n', str(nn)]
    orig = time.perf_counter; state = {'k': 0}
    def pc():
        state['k'] += 1
        if instrument and state['k'] == 1:
            gc.collect()
            if mode == 'mem': tracemalloc.reset_peak(); holder['before'] = tracemalloc.get_traced_memory()[0]
            if mode == 'prof': holder['pr'] = cProfile.Profile(); holder['pr'].enable()
        elif instrument and state['k'] == 2:
            if mode == 'prof': holder['pr'].disable()
            if mode == 'mem': holder['cur'], holder['peak'] = tracemalloc.get_traced_memory()
        return orig()
    time.perf_counter = pc
    g = runpy.run_path('/tmp/claude-0/j2/probe.py', run_name='__main__')
    time.perf_counter = orig
    return g, holder
run(2000, False)
if mode == 'mem': tracemalloc.start(1)
g, h = run(n, True)
res = g['result']
if mode == 'mem':
    del g; gc.collect()
    cur = tracemalloc.get_traced_memory()[0]
    print(f"MEM {case} n={n} fit_peak={(h['peak']-h['before'])/2**20:.1f}MiB retained_at_fit_end={(h['cur']-h['before'])/2**20:.1f}MiB retained_result_only={(cur-h['before'])/2**20:.1f}MiB")
    # walk result for arrays
    seen=set(); tot={}
    def walk(o, path, depth):
        if id(o) in seen or depth>12: return
        seen.add(id(o))
        if isinstance(o, np.ndarray):
            if o.base is None or True:
                key = path.split('.')[0:4]; key='.'.join(key)
                tot[key]=tot.get(key,0)+o.nbytes
            return
        if isinstance(o,(str,bytes,int,float,bool,type(None))): return
        if isinstance(o, dict): it = [(str(k)[:20], v) for k,v in o.items()]
        elif isinstance(o,(list,tuple,set,frozenset)): it=[('[]',v) for v in o]
        else:
            d = getattr(o,'__dict__',None)
            it = list(d.items()) if d else []
            for s in getattr(type(o),'__slots__',()) or ():
                if hasattr(o,s): it.append((s,getattr(o,s)))
            if hasattr(o,'__dataclass_fields__'):
                for f in o.__dataclass_fields__:
                    try: it.append((f,getattr(o,f)))
                    except Exception: pass
        for k,v in it: walk(v, path+'.'+k, depth+1)
    walk(res,'R',0)
    for k,v in sorted(tot.items(), key=lambda x:-x[1])[:25]: print(f"  {v/2**20:8.1f} MiB {k}")
if mode == 'prof':
    s = io.StringIO(); pstats.Stats(h['pr'], stream=s).sort_stats('cumulative').print_stats(60); print(s.getvalue()[:15000])
