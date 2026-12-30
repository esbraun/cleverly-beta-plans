"""Run with method full, select, or oracle then optional law keys."""
from read import data,p,laws,np,pd,sys
from scipy.stats import norm,t
ordinary='low low2 middle equal upper edge mix high'.split()
stress='rare small wide tiny common near rare_r trial trial_15 trial_15b reverse'.split()
z=norm.ppf(.975)
K=2*z*z+1
def evaluate(k,method):
    d=data(k)
    n,g,b,a=laws[k.split('_')[0]]
    x=d[d.shown==1].copy()
    y=np.log(x.psi)
    s=x.se
    ref=x.ref.fillna(np.inf)
    m=x.margin
    L,H=np.log(x.lo),np.log(x.hi)
    assert max(abs(y-t.ppf(.975,ref)*s-m-L).max(),abs(y+t.ppf(.975,ref)*s+m-H).max())<1e-11
    acc=x.acc
    df=x.df
    take=np.ones(len(x),bool)
    if method=='select':
        take=abs(acc)>s
    elif method=='three':
        take=2*abs(acc)>s
    elif method in ('one','two'):
        take=6*abs(acc)>s*(1 if method=='one' else 2)
    elif method.startswith('oracle'):
        def moment(j):
            return sum(h*(sign/(h*q))**j*(q*(1-q)**j+(1-q)*(-q)**j)
                       for h,q,sign in [(g,a,1),(1-g,b,-1)])
        v=moment(2)
        acc=moment(3)/(6*np.sqrt(n)*v**1.5)
        df=2*n/(moment(4)/v**2-1) if moment(4)>v**2 else np.inf
        s=np.maximum(s,np.sqrt(v/n))
        if method in ('oracle','oracle3'):
            take=(2 if method=="oracle3" else 1)*abs(acc)>np.sqrt(v/n)
    elif method!='full':
        raise ValueError(method)
    q=t.ppf(.975,np.minimum(ref,np.maximum(5,df)))
    l=np.minimum(L,y-s*(q+np.maximum(0,-K*acc))-m)
    h=np.maximum(H,y+s*(q+np.maximum(0,K*acc))+m)
    x['l']=np.where(take,l,L)
    x['h']=np.where(take,h,H)
    x['on']=take
    x['len']=(x.h-x.l)/(H-L)
    x['raw']=(np.exp(x.h)-np.exp(x.l))/(x.hi-x.lo)
    x['above']=x.l>np.log(a/b)
    x['below']=x.h<np.log(a/b)
    x['new']=~(x.above|x.below)
    x['oldrej']=(L>0)|(H<0)
    x['rej']=(x.l>0)|(x.h<0)
    assert not (x.hit&~x.new).any()
    assert not (x.rej&~x.oldrej).any()
    x['seconds']=d.cpu.mean()
    return x,len(d)
def show(k,x,n):
    u=x[x.sup]
    print(k,n,len(x),len(u),x.on.sum(),u.on.sum(),x.hit.sum(),x.new.sum(),
          *(round(v,5) for v in (u.hit.mean(),u.new.mean(),x.new.sum()/n,
            x.above.mean(),x.below.mean(),x.len.mean(),x.len.std(),x.raw.mean(),
            x.oldrej.mean(),x.rej.mean(),x.seconds.mean())))
if __name__=='__main__':
    method=sys.argv[1]
    print(method,'N shown supported changed sup_changed old_hits hits old_sup sup all above below log_length sd raw_length old_rej rej cpu_per_fit')
    for k in sys.argv[2:] or ordinary+stress:
        show(k,*evaluate(k,method))
    xs=[evaluate(k,method) for k in ordinary]
    show('ordinary',pd.concat([x for x,n in xs]),sum(n for x,n in xs))
