import re,sys,pandas as pd
f=pd.read_csv('/tmp/probe/all.csv'); pick=[]; read=set()
for l in open(sys.argv[1]):
    m=re.match(r'(\S+): measured (\d+) -> (\d+) (.*)',l)
    if not m or 'READ MORE' not in l: continue
    js=[int(a) for a in re.findall(r'\[(\d+),',m[4])]; k=m[1]
    more=sorted(j for j in f[f.key==k].j.unique() if j>max(js))[:2]; pick+=[(k,j) for j in more]
p=pd.DataFrame(pick,columns=['key','j']); x=f.merge(p,on=['key','j']); x[['fit','design','sizes','j','key']].drop_duplicates().to_csv(sys.argv[2],index=False); print(p.key.nunique(),'keys',len(p),'counts',len(x),'fits'); print(x.j.value_counts().sort_index().to_dict())
