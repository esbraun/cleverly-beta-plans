"""Independent screen using original draw laws with fresh RNGs. No row-iid assumption."""
from more import *
import long as lg
import missing
from tests.studies import stratified_law as st
from contextlib import contextmanager
import zlib
@contextmanager
def fresh(name):
    base=zlib.crc32(name.encode())
    old=np.random.default_rng
    series=old(np.random.SeedSequence([345,base]))
    seen=[]
    def rng(seed=None):
        if isinstance(seed,np.random.Generator):return seed
        seen.append(1)
        return old(int(series.integers(2**62)))
    np.random.default_rng=rng
    try:yield seen
    finally:np.random.default_rng=old
def st_prob(n):
    v,_,a,y=np.array(st.SUPPORT).T
    total=0.
    for j in range(3):
        for b in range(2):
            z=(v==j)&(a==b)
            u,t=[st.PROBS[z&(y==i)].sum() for i in (0,1)]
            total+=(1-u)**n+(1-t)**n-2*(1-u-t)**n
    return total
def run(k):
    target=D/f'{k}.expected'
    done={line.split()[0] for line in target.read_text().splitlines() if len(line.split())==6} if target.exists() else set()
    mod=R[k].runner()
    if k=='projection_evidence':mod.cde.truth=functools.cache(mod.cde.truth)
    if k=='omitted_variable_bound_plugin':mod.truths=functools.cache(mod.truths)
    if k=='adaptive_iptw_pairing':mod.gate.truths=functools.cache(mod.gate.truths)
    if k=='score_assessment_compositions':mod.truth=functools.cache(mod.truth)
    for p in 'PG':
        if not list(D.glob(f'{k}.{p}.*.tsv')):continue
        for i,(keys,fit,draw,kw) in enumerate(loops(k,p)):
            for ix,(tag,own) in enumerate(groups(keys).items()):
                if k=='learner_assessment_longitudinal' and p=='G':
                    from tests.studies import _learner_assessment_longitudinal_laws as al
                    def draw(key):
                        _,pipe,index,_,stream=key
                        name,nn=pipe.split('@')
                        return al.draw(al.PIPELINES[name].law,int(nn),mod.draw_seed(stream,pipe,index))
                if k=='replicate_weight_tmle' and p=='G' and tag[1].startswith('refit'):continue
                path=D/f'{k}.{p}.{i}.{ix}.tsv'
                if not path.exists() or not path.stat().st_size or path.name in done:continue
                n=int(path.read_text().splitlines()[-1].split('\t')[1])
                if n!=len(own):own=own[:n]
                n=sum(int(x.split('\t')[5]) for x in path.read_text().splitlines()) if k=='working_model_few_events' else n
                if 'st_known' in tag:method='exact';ex=n*st_prob(len(frame(draw(own[0]))));hits=0;size=0
                else:
                    method='MC';hits=0
                    size=min(20,len(own))
                    generated=frame(draw(own[0]))
                    with fresh(path.name) as calls:
                        for b in range(size):
                            key=own[b*len(own)//size]
                            f=frame(draw(key))
                            if b==0 and f.equals(generated):raise ValueError(('unchanged RNG',path.name))
                            if k=='learner_assessment_longitudinal' and p=='G':
                                y=f.Y.to_numpy();sets=[np.isfinite(y)]
                                if 'A3' in f and 'IPSI' not in tag[1]:sets=[np.isfinite(y)&(f.A1==a)&(f.A2==a)&(f.A3==a) for a in (0,1)]
                                h=[1 for mask in sets if not mask.any() or np.ptp(y[mask])<=8*np.finfo(float).eps*np.nanmax(abs(y))]
                            elif (k,p,tag) in lg.C:m,h=lg.assess(k,(k,p,tag),f)
                            elif not (D/'freeze'/f'{k}.{p}.parquet').exists():m,h=missing.inspect_mask(k,'/'.join(tag),f)
                            else:m,h=check(k,tag[0] if tag else '',f)
                            hits+=len(h)
                        assert calls
                    ex=n*hits/size
                with target.open('a',newline='\n') as out:print(path.name,method,n,size,hits,ex,file=out,flush=True)
    print(k,'expected',round(time.process_time()),flush=True)
if __name__=='__main__':
    for k in sorted({path.name.split('.')[0] for path in D.glob('*.tsv')}-{'targeting_curves'}):
        if k in ('projection_thin_cells','replicate_thin_projections'):continue
        if len(sys.argv)>1 and k not in sys.argv[1:]:continue
        try:run(k)
        except Exception:traceback.print_exc()
