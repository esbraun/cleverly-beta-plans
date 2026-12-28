"""How far the largest shown standard error of a retained passing cell must grow before the second
control clause (C2, SE ratio with lost fits imputed) turns it red; and how far it did grow in the rerun."""
import sys,json,numpy as np,pandas as pd
sys.path.insert(0,'.')
from tests.studies import few_cluster_sequential as seq
D='tests/canonical/few_cluster_longitudinal_msm/'; B='/tmp/base/'
R=set(json.load(open(D+'property-run.json'))['rerun']['configurations'])
def conf(c): 
    x=c.str.extract(r"^([^-]+-[^-]+)-.*?(__[^_]+(?:_step)?__j[0-9]+)$"); return x[0]+x[1]
def rows(path,look):
    m=pd.read_parquet(path); L=np.array([100,*seq.LOOKS]); m=m[L[m.block.to_numpy()]<=m.cell.map(look).fillna(0).to_numpy()]; mn=[c for c in m if c.endswith('min')]; mx=[c for c in m if c.endswith('max')]
    f={c:'min' for c in mn}|{c:'max' for c in mx}|{'shift':'first'}
    f|={c:'sum' for c in m.columns if c not in f and c not in('cell','block')}
    return m.groupby('cell').agg(f)
def props(path):
    p=pd.read_csv(path,usecols=['cell','role','requested_draws','decision_look','decision_lost','final_look','withheld_draws','se_ratio_bound','gated_decision','heavy','licensed'])
    p=p[p.role=='control']; p['cell']=p.cell.str.replace('__iid_t_control',''); return p.set_index('cell')
def floors():
    f=pd.read_csv(D+'point-floors.csv'); return {(a+'_'+k[4:]+'-'+d):x for a,k,d,x in zip(f.family,f.kind,f.design,f.floor)}
def load(m,p):
    q=props(p); x=rows(m,q.decision_look).join(q,how='inner'); x['conf']=conf(pd.Series(x.index,index=x.index)); x['key']=x.conf.str.split('__').str[0].str.replace('_known_','_').str.replace('_estimated_','_'); x['j']=x.conf.str.extract(r'__j(\d+)$')[0].astype(int)
    x['rel']=x.scmax/(x.ps1/x.np); return x
def c2(r,mult=None):
    r=dict(r); mean=r['ps1']/r['np']
    if mult is not None and mult*mean>r['scmax']:   # one shown draw takes the larger SE, at the mean error
        s0=mean; s1=mult*mean; e=r['pe1']/r['np']
        for k,p in (('ps1',1),('ps2',2)): r[k]+=s1**p-s0**p
        r['pse1']+=e*(s1-s0); r['pse2']+=e*e*(s1-s0); r['scmax']=s1
    z=seq.Z_FINAL if r['final_look'] else seq.Z_INTERIM
    return seq.imputed_bounds(r,int(r['decision_look']),int(r['decision_lost']),z,('C2',))['C2']
if __name__=='__main__':
    new=load(D+'property-moments.parquet',D+'properties.csv'); old=load(B+'property-moments.parquet',B+'properties.csv')
    new.to_pickle('/tmp/ck/new.pkl'); old.to_pickle('/tmp/ck/old.pkl')
    chk=new.sample(400,random_state=1); d=[abs(c2(r)-r.se_ratio_bound) for _,r in chk.iterrows()]; print('replay of C2 bound, max gap',np.nanmax(d))
    F=floors(); new['floor']=new.key.map(F); print('floors missing',new.floor.isna().sum())
    a=new[(~new.conf.isin(R))&(new.j>=new.floor)&(new.gated_decision=='pass')]; print('retained cells at/above floor',len(a),'with a lost fit',(a.decision_lost>0).sum())
    b=a[a.decision_lost>0].copy()
    def need(r):
        lo,hi=max(r.rel,1),1e4
        if c2(r,hi)<=1.2: return np.inf
        for _ in range(24):
            mid=(lo*hi)**.5
            if c2(r,mid)<=1.2: lo=mid
            else: hi=mid
        return hi
    b['need']=[need(r) for _,r in b.iterrows()]; b.to_pickle('/tmp/ck/need.pkl')
    print(b.need.describe(percentiles=[.001,.01,.05,.25,.5]).round(1).to_string())
    for t in (5,10,20,30,50,100): print('needs <',t,':',(b.need<t).sum(),'cells',b[b.need<t].conf.nunique(),'configs',b[b.need<t].key.nunique(),'keys; at the measured floor',((b.need<t)&(b.j==b.floor)).sum())
    print(b.sort_values('need')[['decision_lost','decision_look','rel','se_ratio_bound','floor','need']].head(25).round(3).to_string())
    q=new[new.conf.isin(R)].join(old[['rel','se_ratio_bound','gated_decision','decision_look']],rsuffix='_o',how='inner')
    print('rerun: rel max SE, old and new'); print(q[['rel_o','rel']].describe(percentiles=[.5,.9,.99,.999]).round(2).to_string())
    g=q[q.rel>10]; print('rerun cells with rel>10:',len(g),'by key'); print(g.groupby('key').agg(n=('rel','size'),mx=('rel','max'),old=('rel_o','max'),jm=('j','max'),withheld=('withheld_draws','median')).round(1).to_string())
