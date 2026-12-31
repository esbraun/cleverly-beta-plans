"""The registered performance rule on the committed tilt rows with the 8,400 refitted `par` fits spliced in. Needs PYTHONPATH=src:. in the library."""
import sys,pandas as pd
from tests.studies import missingness_tilt_inference as m
from tests.studies.evidence.performance import independent_performance_tests as score
if __name__=="__main__":
    old=pd.read_parquet(m.STUDY.artifacts/"replicates.parquet");new=pd.read_parquet(sys.argv[1])
    k=["implementation","scenario","estimand","replicate"];new=new.set_index(k)
    i=pd.MultiIndex.from_frame(old[k]);at=i.isin(new.index);s=old.copy();look=new.reindex(i[at])
    for c in old.columns:
        if c in look and c not in k: s.loc[at,c]=look[c].to_numpy()
    print("spliced",at.sum(),"of",len(new),"| largest move of an estimate",(old.estimate-s.estimate).abs().max())
    com=pd.read_csv(m.STUDY.artifacts/"performance-tests.csv");key=k[:3]
    base=score(old,record=m.STUDY,n_jobs=4).set_index(key);now=score(s,record=m.STUDY,n_jobs=4).set_index(key);com=com.set_index(key)
    v=[c for c in com if com[c].dtype==bool or "pass" in c or "equivalent" in c]
    print("rule reproduces the committed verdicts",(base[v].astype(str)==com.reindex(base.index)[v].astype(str)).all().all(),v)
    print("changed verdicts",[(a,c) for c in v for a in now.index if str(now.loc[a,c])!=str(com.loc[a,c])])
    print(now[now.index.get_level_values(2).str.startswith("par[")].T.to_string())
