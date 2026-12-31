import os,sys,time,warnings,json; warnings.simplefilter('ignore')
sys.path[:0]=[os.environ['X385_REPLAY']]
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); import withheld, streams
from cleverly.inference.influence import ParameterEstimate as P
old=P.__post_init__; force=[False]
def init(self):
    old(self)
    if force[0] and self.supplies_inference:
        object.__setattr__(self,'inference','constant_arm_cell_plugin' if 'regimen' not in str(getattr(self,'name','')) else 'constant_node_plugin')
P.__post_init__=init
part=int(sys.argv[1]); t0=time.time()
for n,slug in enumerate(streams.modules):
    if n%4!=part or slug in ('longitudinal-incremental',): continue
    seen=set()
    try:
        for i,primary,key,seed,loop,rows in streams.binding(slug,0,1):
            k=(primary,rows[0]['family'])
            if k in seen: continue
            seen.add(k)
            x=loop['draw'](key) if loop['draw'] else None
            force[0]=True
            try: loop['fit_one'](key,x); r='ok'
            except Exception as e:
                tb=e.__traceback__
                while tb.tb_next: tb=tb.tb_next
                w=withheld.refused(e); r=('WITHHELD ' if w else 'OTHER ')+type(e).__name__+': '+str(e)[:90]+' @'+tb.tb_frame.f_code.co_filename.split('/')[-1]
            force[0]=False
            print(json.dumps([slug,rows[0]['family'],r]),flush=True)
            if len(seen)>=3: break
    except Exception as e: print(json.dumps([slug,'bind',str(e)[:100]]),flush=True)
print('END',round(time.time()-t0))
