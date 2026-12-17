import ctypes, gc, sys, numpy as np, pickle
from catboost import CatBoostClassifier
def rss():
    for l in open('/proc/self/status'):
        if l.startswith('VmRSS'): return int(l.split()[1])*1024/1e9
def hwm():
    for l in open('/proc/self/status'):
        if l.startswith('VmHWM'): return int(l.split()[1])*1024/1e9
def trim(): ctypes.CDLL("libc.so.6").malloc_trim(0); open('/proc/self/clear_refs','w').write('5')
R=int(sys.argv[1]); c=357
rng=np.random.default_rng(0)
X=rng.standard_normal((R,c)); y=(rng.random(R)<0.3).astype(int)
trim(); b=rss(); print('table GB', X.nbytes/1e9, 'base', round(b,2))
m=CatBoostClassifier(iterations=500,depth=6,random_seed=0,allow_writing_files=False,verbose=False,thread_count=4)
m.fit(X,y); print('fit peak above', round(hwm()-b,2), 'after fit', round(rss()-b,2))
trim(); print('after trim, model kept', round(rss()-b,2), 'model pickle MB', len(pickle.dumps(m))/1e6)
del m; gc.collect(); trim(); print('after del', round(rss()-b,2))
