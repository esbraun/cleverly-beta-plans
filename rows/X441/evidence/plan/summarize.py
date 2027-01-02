import numpy as np, csv
from pathlib import Path
root=Path(__file__).parent
names=['rr','natural','or','risk0','risk1','difference','PAR','PAF']
def ci(x,n):
    if n==0:return ['']*3
    p=x/n
    z=1.95996398454
    a=(p+z*z/(2*n))/(1+z*z/n)
    b=z*np.sqrt(p*(1-p)/n+z*z/(4*n*n))/(1+z*z/n)
    return [p,a-b,a+b]
def report():
    with (root/'paired.csv').open('w') as f:
        wr=csv.writer(f,lineterminator='\n')
        wr.writerow('law output rule N coverage lo95 hi95 below above condition share conditional lo95 hi95 empty_prefix median p95 changed gained lost'.split())
        for law in 'small12 small8 extrap fold ordinary moderate poor more response lower rare reverse'.split():
            files=sorted(root.glob(law+'-*.npz'))
            if not files:continue
            a=np.concatenate([np.load(p)['a'] for p in files if p.stem.split('-')[1]!='0'])
            for k,name in enumerate(names):
                b=a[:,k]
                t=b[:,0,None]
                cond=b[:,2].astype(bool)
                lo,hi=b[:,4::2],b[:,5::2]
                below,above=hi<t,lo>t
                hit=~(below|above)
                width=hi-lo
                assert (width>0).all()
                ratios=width/width[:,:1]
                for i,r in enumerate(['base','A','B','C','D','E']):
                    y=hit[:,i]
                    row=[len(y),*ci(y.sum(),len(y)),below[:,i].sum(),above[:,i].sum(),cond.sum(),cond.mean(),*ci(y[cond].sum(),cond.sum()),b[:,3].mean(),*np.quantile(ratios[:,i],[.5,.95]),(abs(ratios[:,i]-1)>1e-10).mean(),(y&~hit[:,0]).sum(),(~y&hit[:,0]).sum()]
                    wr.writerow([law,name,r,*[round(float(x),6) if x!='' else '' for x in row]])
if __name__=='__main__':report()
