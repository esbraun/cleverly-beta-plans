"""Which of the second rerun's configurations can turn red on the changed code, by which route, at what cost."""
import sys,json,numpy as np,pandas as pd; sys.path.insert(0,'WORK'); sys.path.insert(0,'.')
from margin import c2; from tests.studies import few_cluster_sequential as seq
D='tests/canonical/few_cluster_longitudinal_msm/'; R=set(json.load(open(D+'property-run.json'))['rerun']['configurations'])
n=pd.read_pickle('WORK/new.pkl'); f=pd.read_csv(D+'point-floors.csv'); F=dict(zip(f.family+'_'+f.kind.str[4:]+'-'+f.design,f.floor)); n['floor']=n.key.map(F)
g=pd.read_csv('PLANS/rows/X54/diag/l3-rerun2/gates.csv.gz'); g=g[g.gated&~g.deferred]; g['conf']=g.fit+'-'+g.design+'__'+g.sizes+'__j'+g.clusters.astype(str); G=set(g.conf)
a=n[(~n.conf.isin(R))&(n.j>=n.floor)&(n.floor<40)].copy(); print('brief configs',len(G),'cells',len(g),'| mine',a.conf.nunique(),len(a),'| same set',set(a.conf)==G)
t=pd.read_csv('PLANS/rows/X54/diag/l3-rerun2/timing.csv'); t['conf']=t.fit+'-'+t.design+'__'+t.sizes+'__j'+t.clusters.astype(str); t=t[t.conf.isin(G)]; t['h']=t.cpu_seconds/t.replicates*t['share']*8000*1.2/3600; t['cap']=t.cpu_seconds/t.replicates*8000*1.2/3600; H=t.set_index('conf')[['h','cap']]; print('CPU-h brief',H.h.sum().round(0),'at cap',H.cap.sum().round(0))
L=pd.read_parquet(D+'property-lost.parquet'); lc=set(L.fit+'-'+L.design+'__'+L.sizes+'__j'+L.clusters.astype(str)); a['lossy']=a.conf.isin(lc)
c=a.groupby('conf').agg(lossy=('lossy','max'),j=('j','first'),floor=('floor','first')).join(H); c['at']=c.j==c.floor
print(c.groupby(['lossy','at']).agg(n=('h','size'),h=('h','sum'),cap=('cap','sum')).round(0))
# route 1: the SE clause with no lost fit, taken to the last look
z=a[~a.lossy].copy()
SUM=['nb','be1','be2','np','pe1','pe2','pe3','pe4','ps1','ps2','pse1','pse2']
def at_cap(r,mult):
    r=dict(r); k=8000/r['decision_look']
    for s in SUM: r[s]*=k
    r.update(final_look=True,decision_look=8000,decision_lost=0); return c2(r,mult)
z['se31']=[at_cap(r,31.7) for _,r in z.iterrows()]; z['se300']=[at_cap(r,307) for _,r in z.iterrows()]
print('no lost fit: C2 bound at 8,000 draws with one SE of 31.7 / 307 times the mean: max',z.se31.max().round(3),z.se300.max().round(3))
# route 2: coverage. The share of draws newly withheld that a cell can take at the last look
p=pd.read_csv(D+'properties.csv',usecols=['cell','role','all_draw_coverage','withheld_draws']); p=p[p.role=='positive']; p.index=p.cell.str.replace('__t_reference',''); 
a['room']=p.all_draw_coverage.reindex(a.index)-(1-730/8000)
print('coverage room at the last look'); print(a.groupby('lossy').room.describe(percentiles=[.01,.05,.5]).round(4).to_string())
fr=[]
for q in ('a','lo','hi','refits/s2','refits/s3','refits/s4','refits/s5','refits/s6','refits/s7','refits/s8','refits/s9'):
    d=pd.read_parquet('PROBE/'+q+'.parquet',columns=['cell','replicate','std_error','reference_df']); fr.append(d[d.cell.str.endswith('__t_reference')])
d=pd.concat(fr); d['cell']=d.cell.str[:-13]; d=d.drop_duplicates(['cell','replicate']); d=d[d.cell.isin(a.index)]
s=d.groupby('cell').agg(n=('std_error','size'),hid=('std_error',lambda x:x.isna().sum()),df=('reference_df','min')); a=a.join(s)
print('retained cells probed',a.n.notna().sum(),'hidden draws',a.hid.sum(),'of',a.n.sum())
k=a[~a.lossy].groupby(['key','j']).agg(floor=('floor','first'),room=('room','min'),n=('n','sum'),hid=('hid','sum'),df=('df','min')).reset_index()
k=k[k.j==k.floor]; print(k.sort_values('df').head(45).round(3).to_string()); a.to_pickle('WORK/ret.pkl')
