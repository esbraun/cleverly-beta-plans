import sys,os,pickle,time,math
import numpy as np
from multiprocessing import Pool
import tests.studies.sparse_arm_support as T
S=os.environ['S']
def job(a):
    c,r=a
    cell=T.BY_NAME[c]; p=T.Probe()
    row=T.one_rep(cell,r,p)
    e,rec,kw=p.call()
    out={}
    for est in cell.estimands:
        per=[d[est] for d in rec if d is not None]
        q=[(1-2*x.leverage+x.leverage_square,2*x.leverage-x.leverage_square,1/x.count,x.leverage,x.leverage_square,x.key) for d in per for x in d.arms]
        out[est]=(row[est],q,len(per))
    return c,r,out
if __name__=='__main__':
    data=pickle.load(open(f'{S}/ir/d.pkl','rb')); jobs=[]
    for c in sys.argv[1].split(','):
        cell=T.BY_NAME[c]; raw=data[c]; F=20 if cell.cross_fit else 160
        k=int(sys.argv[2]); m=np.nanmin(raw['c_fac'],1)
        above=(raw['c_lab']>=F).any(1)
        s=set(np.argsort(m)[:k])
        if c=='C4': s|=set(np.where(above)[0][np.argsort(np.where(above[:],raw['c_fac'][:,1],9e9)[above])[:k]])
        if c=='ct_equal100':
            near=np.where((raw['c_fac']>=1.7)&(raw['c_fac']<2.3))[0]; s=set(near[:k])|set(np.argsort(m)[:20])
        jobs+=[(c,int(raw['reps'][i])) for i in s]
    t=time.time()
    with Pool(3) as P: res=P.map(job,jobs)
    pickle.dump(res,open(f'{S}/ir/refit_{sys.argv[1].replace(",","_")}.pkl','wb'))
    print(len(jobs),time.time()-t)
    from collections import Counter
    cnt=Counter()
    for c,r,o in res:
        cell=T.BY_NAME[c]; raw=data[c]; 
        for est,(row,q,nd) in o.items():
            j=cell.estimands.index(est); same=all(abs(row[f]-raw[f][r,j])<1e-9 or row[f]==raw[f][r,j] for f in('lo','hi','c_lab','c_fac','lab'))
            conc=any(x[0]<.5 for x in q); rule=(row['c_lab']<cell.floor(est)) or conc
            csmin=1/max(x[2] for x in q)
            cnt[c,est,'n']+=1; cnt[c,est,'reproduced']+=same; cnt[c,est,'rule==lab']+=(rule==(row['lab']==1)); cnt[c,est,'conc']+=conc
            cnt[c,est,'above']+=row['c_lab']>=cell.floor(est)
            cnt[c,est,'c_fac<2']+=row['c_fac']<2; cnt[c,est,'conc&c_fac>=2']+=conc and row['c_fac']>=2; cnt[c,est,'conc!=(cfac<2)']+=conc!=(row['c_fac']<2)
            cnt[c,est,'conc&df==1']+=conc and row['df']==1
            if conc and cnt[c,est,'shown']<3:
                cnt[c,est,'shown']+=1; x=min(q); print(c,est,r,'c_fac',row['c_fac'],'printed',[1/y[0] for y in q],'1/(2A-B)',[1/y[1] for y in q],'cS',[1/y[2] for y in q],'A',x[3],'B',x[4],'df',row['df'],row['varies'])
    for k,v in cnt.items(): print(k,v)
