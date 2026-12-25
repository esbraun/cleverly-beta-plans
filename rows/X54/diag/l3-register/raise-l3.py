"""Apply rows/X54/raise-rule-l3.md: python raise-l3.py STAGE1.parquet[,..] [STAGE2.parquet,..]"""
import sys; import numpy as np,pandas as pd; from scipy import stats
D='tests/canonical/few_cluster_longitudinal_msm/'
PAT=r'^(?P<fit>[^-]+)-(?P<design>[^-]+)-.*__(?P<sizes>[^_]+(?:_step)?)__j(?P<j>\d+)$'
crit=lambda d: stats.t.ppf(.975,np.where(np.isfinite(d),d,1e9))
def load(files):
    n=pd.concat([pd.read_parquet(f) for f in files.split(',')],ignore_index=True)
    n=n[n['cell'].str.endswith('__t_reference')]; n=n.assign(estimate_cell=n['cell'].str[:-13])
    n=n.drop_duplicates(['estimate_cell','replicate'])
    a=pd.read_parquet(D+'property-audit-rows.parquet',filters=[('replicate','<=',int(n.replicate.max()))])
    j=n[['estimate_cell','replicate','estimate','std_error','reference_df','trigger']].merge(a,on=['estimate_cell','replicate'],suffixes=('_n',''),how='inner')
    z=(j.estimate-j.truth).abs(); so=j.trigger.fillna('').eq('')&j.std_error.notna(); sn=j.trigger_n.fillna('').eq('')&j.std_error_n.notna()
    j['d']=(sn&(z<=j.std_error_n*crit(j.reference_df_n))).astype(int)-(so&(z<=j.std_error*crit(j.reference_df))).astype(int)
    j['hid']=so&~sn; j['r']=(j.std_error_n/j.std_error).where(so&sn)
    assert (j.estimate_n-j.estimate).abs().max()<1e-9
    g=j.groupby('estimate_cell').agg(m=('d','size'),d=('d','mean'),sd=('d','std'),hid=('hid','mean'),nh=('hid','sum'),r=('r','median')).reset_index()
    return g.join(g.estimate_cell.str.extract(PAT))
def finish(g):
    g['j']=g.j.astype(int); g['key']=g.fit.str.replace('_estimated','').str.replace('_known','')+'-'+g.design
    q=pd.read_csv(D+'properties.csv',usecols=['cell','coverage_bound','se_ratio_bound']); q[['estimate_cell','arm']]=q['cell'].str.rsplit('__',n=1,expand=True).values
    g=g.merge(q[q.arm=='t_reference'][['estimate_cell','coverage_bound']],on='estimate_cell').merge(q[q.arm=='iid_t_control'][['estimate_cell','se_ratio_bound']],on='estimate_cell')
    g['width']=~((g.se_ratio_bound<=1.2)&(g.se_ratio_bound*g.r>1.2)); return g
if __name__=='__main__':
    one=finish(load(sys.argv[1])); two=finish(load(sys.argv[2])) if len(sys.argv)>2 else None
    k=one.groupby(['key','j']).agg(nh=('nh','sum'),n=('m','sum'),width=('width','all'),m=('m','max')).reset_index()
    need=k[(k.nh>0)|~k.width]; print(len(k),'key counts read;',len(need),'need 100 draws')
    fits=one.merge(need[['key','j']],on=['key','j'])[['fit','design','sizes','j','key']].drop_duplicates(); fits.to_csv('/tmp/probe/stage2.csv',index=False); print(len(fits),'fits for stage 2')
    if two is not None:
        p=two.groupby(['key','j']).hid.transform('mean'); s=np.where(two.sd.fillna(0)>0,two.sd/np.sqrt(two.m),np.sqrt(p*(1-p)/two.m)); s=np.where(p>0,s,0)
        two['proj']=two.coverage_bound+two.d-2.33*s; two['cov']=(two.proj>=.9)|((p==0)&(two.d>=0)); two['ok']=two['cov']&two.width
        t=two.groupby(['key','j']).agg(ok=('ok','all'),worst=('proj','min'),hid=('hid','max'),bad=('ok',lambda x:(~x).sum()),width=('width','all'),m=('m','min')).reset_index()
        k=k[['key','j','nh','n','width']].merge(t,on=['key','j'],how='outer',suffixes=('1','')); k['ok']=[bool(o) or (h==0 and bool(w)) if o==o and o is not None else (n==0 and bool(w1)) for o,h,w,n,w1 in zip(k.ok,k.hid,k.width,k.nh,k.width1)]
        assert k[(k.nh>0)&k.m.isna()].empty
        full=pd.read_csv('/tmp/probe/all.csv')[['key','j']].drop_duplicates()
        rows=[]
        for key,x in k.sort_values('j').groupby('key'):
            bad=x[~x.ok]; first=x.j.min()
            if bad.empty: continue
            rows.append((key,first,(sorted(full[(full.key==key)&(full.j>bad.j.max())].j) or [40])[0],x[~x.ok].hid.max()));
            last=bad.j.max(); later=sorted(full[(full.key==key)&(full.j>last)].j)
            read=set(x[x.ok].j); print(f"{key}: measured {first} -> {later[0] if later else 40}", '' if later and later[0] in read and later[0]!=last else 'READ MORE', x[['j','ok','worst','hid','bad','width']].round(3).values.tolist())
        r=pd.DataFrame(rows,columns=['key','measured','entry','hidden']); r.to_csv('/tmp/probe/raises.csv',index=False); print(len(r),'keys raised')
