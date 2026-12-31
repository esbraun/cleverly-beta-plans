from repro import *

def measure(limit, shift, seed):
    seen = set()
    t._Logged._note = lambda *_: seen.add(late.num_threads)
    r,w = fit(limit,shift,seed)
    e = r.estimates["ate"]
    return seen,(e.psi,*e.ci,e.support.label,w,len(r.fit_warnings))

setup()
for default,limit,shift in [(None,None,.04),(1,None,.04),(None,2,0),(None,2,.04)]:
    u.set_thread_limit(default)
    hits = moves = 0
    for seed in range(10):
        u._CONTROLLER = Controller()
        u._CONTROLLER.lib_controllers = [early]
        a,x = measure(limit,shift,seed)
        u.refresh_thread_pools()
        b,y = measure(limit,shift,seed)
        hits += a != b
        moves += x != y
        if seed==0: print(limit,shift,a,x,b,y)
    print("counts, results moved /10",hits,moves)
