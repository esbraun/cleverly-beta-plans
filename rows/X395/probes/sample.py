"""One process per invocation. Resume by law and seed. Arguments: N, then law names."""
from reproduce import fit, Path, np, pd
import sys, time

from laws import laws
def law(k):
    return laws[k.split('_')[0]]
def run(k,N):
    f=Path(__file__).with_name(k+'.csv')
    if not f.exists():
        f.write_bytes(b'i,label,shown,psi,lo,hi,se,acc,df,ref,cap,margin,na,fail,warn,cpu\n')
    start=len(pd.read_csv(f))
    rep=3 if '_r' in k else 1
    key=sum((j+1)*ord(c) for j,c in enumerate(k))
    for i in range(start,N):
        t=time.process_time()
        try:
            e,w,res,(_,A,Y)=fit(i,law(k),39512,key,rep,folds=15 if "_15" in k else 5,fixed=k.startswith(("trial","known")),known=k.startswith(("known","iid")),targets=('rr',))
            row=[e.support.label,int(e.supplies_inference),e.psi,*e.plugin_interval,
                 e.plugin_std_error,e.acceleration,e.small_sample_df,e.effective_df,
                 e.deciding_df,e.residual_margin,A.sum(),A@(1-Y),
                 '+'.join(sorted(set(w)-{'FutureWarning'}))]
        except Exception as err:
            if i==0: raise
            row=[type(err).__name__,0]+[None]*12
        with f.open('a',newline='') as out:
            print(i,*row,round(time.process_time()-t,5),sep=',',file=out)
    print(k,N,flush=True)

if __name__=='__main__':
    for k in sys.argv[2:]:
        run(k,int(sys.argv[1]))
