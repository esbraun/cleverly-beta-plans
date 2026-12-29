from inventory import *
import time,functools,traceback
from pathlib import Path
from cleverly.datasets import synthetic
synthetic.linear_dgp=functools.cache(synthetic.linear_dgp)
def masks(k,tag,f):
    x={str(c).lower():f[c].to_numpy() for c in f}
    a,y=x['a'],x['y']
    keep=pd.notna(a)&np.isfinite(y)
    for c in ('weight','obs_weight','delta','deltaa'):
        if c in x:keep &= x[c]>0
    if k.startswith('adaptive_tmle'):keep &= x['s']==1
    sets={'all':keep}
    if k in ('tmle_cde','learned_rule_intermediate'):sets={f'z{i}':keep&(x['z']==i) for i in range(2)}
    if 'st_known' in tag:sets={f'v{i}':keep&(x['v']==i) for i in range(3)}
    if k.startswith('score_assessment'):
        for col in ['s','sb','w1']:
            if col in x and len(pd.unique(x[col]))==2:
                sets.update({col+str(i):keep&(x[col]==i) for i in pd.unique(x[col])})
    tol=8*np.finfo(float).eps*np.max(abs(y[keep]),initial=0)
    arms=pd.unique(a[keep])
    if 'assess_arms3_4k' in tag:arms=[0,2]
    assert len(arms)>=2
    low=len(a)
    hits=[]
    for arm in arms:
        armset=a==arm
        for name,m in sets.items():
            z=y[m&armset]
            low=min(low,len(z))
            if len(z)==0 or np.ptp(z)<=tol:hits.append([str(arm),name,len(z)])
    return low,hits
def scan(k,p):
    r=R[k];mod=r.runner()
    if k=='omitted_variable_bound_plugin':mod.truths=functools.cache(mod.truths)
    if k=='adaptive_iptw_pairing':mod.gate.truths=functools.cache(mod.gate.truths)
    if k=='score_assessment_compositions':mod.truth=functools.cache(mod.truth)
    for i,(keys,fit,draw,kw) in enumerate(loops(k,p)):
        for ix,(tag,own) in enumerate(groups(keys).items()):
            if k=='omitted_variable_bound_plugin' and 'ate' not in '/'.join(tag):continue
            if draw is None and k=='adaptive_iptw_repeats':continue
            path=D/f'{k}.{p}.{i}.{ix}.tsv'
            old=path.read_text().splitlines() if path.exists() else []
            if old and not path.read_bytes().endswith(b'\n'):
                old.pop();path.write_text(''.join(x+'\n' for x in old),newline='\n')
            start=int(old[-1].split('\t')[1]) if old else 0
            if start==len(own):continue
            with path.open('a',newline='\n') as out:
                for j in range(start,len(own),250):
                    hits=[];low=10**9
                    for b,key in enumerate(own[j:j+250],j):
                        f=frame(draw(key))
                        m,h=masks(k,tag,f)
                        low=min(low,m)
                        if h:hits.append((b,str(key),h))
                    print('/'.join(tag),b+1,low,json.dumps(hits),time.process_time(),file=out,sep='\t',flush=True)
            print(k,p,tag,len(own),round(time.process_time()),flush=True)
if __name__=='__main__':
    for p in 'PG':
        for k in sys.argv[1:]:
            try:scan(k,p)
            except Exception:traceback.print_exc()
