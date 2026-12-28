"""200 sites of unequal size, clustered bootstrap on two workers, no max_memory_bytes set.

Prints the refusal, or the peak resident memory of the process and its workers."""
import os, sys, threading, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from cluster_boot_sizes import sites
import probe
from cleverly.utils.memory import available_memory
s = sites(200000, 200, 1.)
e, d = probe.build(dict(n=int(s.sum()), W=int(sys.argv[1]), m=5, clusters=[[1, int(v)] for v in s], jobs=2, folds=2, opts=dict(n_bootstrap=4)))
def tree():
    total = 0; me = os.getpid(); par = {}
    for p in filter(str.isdigit, os.listdir("/proc")):
        try: par[int(p)] = int(open(f"/proc/{p}/stat").read().rsplit(")", 1)[1].split()[1])
        except OSError: pass
    for p in par:
        q = p
        while q in par and q != me: q = par[q]
        if q == me:
            try: total += int([l for l in open(f"/proc/{p}/smaps_rollup") if l.startswith("Pss:")][0].split()[1]) * 1024
            except (OSError, IndexError): pass
    return total
start = tree(); peak = [start]; stop = [False]
def watch():
    while not stop[0]: peak[0] = max(peak[0], tree()); time.sleep(.05)
t = threading.Thread(target=watch); t.start()
print(f"available {available_memory()/1e9:.1f} GB", end="; ")
try: r = e.fit(d); print("fit ran", r.single().bootstrap is not None, end="; ")
except Exception as x: print(type(x).__name__, str(x)[:330], end="; ")
stop[0] = True; t.join(); print(f"peak above data {(peak[0]-start)/1e9:.2f} GB")
