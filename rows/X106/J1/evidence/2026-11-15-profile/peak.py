import sys, tracemalloc, numpy as np
n=int(sys.argv[1]); sys.argv=['x','--n',str(n)]
import cleverly.longitudinal.collaborative as m
import cleverly.longitudinal.hazard as hz
state={'max':0,'snap':None}
orig=hz.HazardState.__post_init__
def hook(self):
    orig(self)
    cur=tracemalloc.get_traced_memory()[0]
    if cur>state['max']*1.01:
        state['max']=cur; state['snap']=tracemalloc.take_snapshot()
hz.HazardState.__post_init__=hook
tracemalloc.start(12)
exec(open('/tmp/claude-0/j1/probe.py').read())
print('peak MiB',tracemalloc.get_traced_memory()[1]/2**20,'snap at',state['max']/2**20)
for st in state['snap'].statistics('traceback')[:12]:
    print(round(st.size/2**20,1),'MiB',st.count)
    for fr in st.traceback.format()[-8:]:
        if 'cleverly' in fr and 'File' in fr: print('   ',fr.strip().replace('/home/user/cleverly-tmle/src/',''))
