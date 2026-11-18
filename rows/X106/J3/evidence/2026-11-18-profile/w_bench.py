import sys, time, resource, hashlib, io, pickle, numpy as np, os, cleverly, tracemalloc
import matplotlib; matplotlib.use('Agg'); matplotlib.rcParams['svg.hashsalt']='x'; matplotlib.rcParams['svg.id']='x'
res=pickle.load(open(sys.argv[1],'rb'))
regs=sys.argv[2].split(',')
from cleverly import plotting
# warm matplotlib (fonts) so the timed call is the library's work
f=plotting.weights(res, regimens=regs[:1]); import matplotlib.pyplot as plt; plt.close(f)
tracemalloc.start(); t=time.perf_counter(); fig=plotting.weights(res, regimens=regs); el=time.perf_counter()-t
cur,peak=tracemalloc.get_traced_memory(); tracemalloc.stop()
b=io.BytesIO(); fig.savefig(b,format='svg',metadata={'Date':None}); 
print(cleverly.__file__.split('/src/')[0], 'construct_s',round(el,3),'traced_peak_MiB',round(peak/2**20,1),'svg',hashlib.sha256(b.getvalue()).hexdigest()[:16], 'notes', hashlib.sha256(repr(plotting.notes(fig)).encode()).hexdigest()[:16])
