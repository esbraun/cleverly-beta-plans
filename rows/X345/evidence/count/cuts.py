from point import *
from tests.studies import targeting_curves as s,targeting_curves_properties as prop
from tests.studies.evidence.seeds import stream_seed
def test(f,score,law):
    order=np.argsort(-score)
    neg=-score[order]
    n=len(f)
    edges=np.arange(11)*n//10
    starts=np.searchsorted(neg,neg[edges[:-1]])
    ends=np.searchsorted(neg,neg[edges[1:]-1],side='right')
    left=np.r_[np.zeros(10,int),starts[1:],starts[::2]]
    right=np.r_[ends,np.full(9,n),ends[1::2]]
    a=f.A.to_numpy()[order];y=f.Y.to_numpy()[order]
    tol=8*np.finfo(float).eps*abs(y).max()
    w=f[['W1','W2','W3']].to_numpy()[order]
    g=s.propensity(w)
    hits=[];low=n;expected=0.
    def total(x):
        c=np.r_[0,np.cumsum(x)]
        return c[right]-c[left]
    for j,pr in enumerate((1-g,g)):
        take=a==j
        sizes=total(take)
        low=min(low,int(sizes.min()))
        if law.binary:
            q=s.binary_mean(w,j)
            def none(v):return np.exp(total(np.log1p(-v)))
            expected+=float((none(pr*q)+none(pr*(1-q))-none(pr)).sum())
            bad=(total(take&(y==0))==0)|(total(take&(y==1))==0)
        else:
            expected+=float((np.exp(total(np.log1p(-pr)))*(1+total(pr/(1-pr)))).sum())
            # Adjacent ordered outcomes in the arm witness variation within any cut.
            sub=y[take];idx=np.r_[0,np.cumsum(take)]
            bad=np.array([v-u<2 or np.ptp(sub[u:v])<=tol for u,v in zip(idx[left],idx[right])])
        hits.extend([j,int(z)] for z in np.flatnonzero(bad))
    return low,hits,expected
for p in 'PG':
    for ix,group in enumerate(s.GROUPS):
        t=group.label
        if p=='P' and t!='H':continue
        law=s.law_of(group)
        path=D/f'targeting_curves.{p}.0.{ix}.tsv'
        old=path.read_text().splitlines() if path.exists() else []
        if old and not path.read_bytes().endswith(b'\n'):
            old.pop();path.write_text(''.join(x+'\n' for x in old),newline='\n')
        start=int(old[-1].split('\t')[1]) if old else 0
        with path.open('a',newline='\n') as out:
            for j in range(start,group.replicates,25 if t=='S' else 250):
                hits=[];low=group.n;ex=0.
                if t=='S':
                    if not (D/f'split{j}.npz').exists():break
                    scores=np.load(D/f'split{j}.npz')['score']
                for b in range(j,min(j+(25 if t=='S' else 250),group.replicates)):
                    seed=s.replicate_seed(s.STUDY,t,b) if p=='P' else stream_seed(s.STUDY,'property_sample',t,b)
                    f=s.sample(law,group.n*(1+(t=='S')),np.random.default_rng(seed))
                    if t=='S':
                        f=f.iloc[np.sort(np.random.default_rng(b).permutation(len(f))[group.n:])]
                        cols=[scores[b-j]]
                    else:cols=[f.S.to_numpy()]+([f.S_B.to_numpy()] if t=='H' and p=='G' else [])
                    for col,v in enumerate(cols):
                        m,h,e=test(f,v,law)
                        low=min(low,m);ex+=e
                        if h:hits.append([b,col,h])
                print(t,b+1,low,json.dumps(hits),time.process_time(),b-j+1,ex,file=out,sep='\t',flush=True)
        print(p,t,path.read_text().splitlines()[-1],flush=True)
