"""Run from tmle. Spot-check seeds and time a replay. One numerical thread."""
from studies import *
def smoke():
    start=time.process_time()
    for study in [ss.STUDY,cv.STUDY]:
        rows=pq.read_table(study.artifacts/'replicates.parquet',columns=['scenario','replicate','n','estimand','estimate'],use_threads=False).to_pandas()
        for setting in sorted(set(rows.scenario)):
            first=rows[(rows.scenario==setting)&(rows.replicate==0)]
            assert len(first)
            n=int(first.n.iloc[0])
            t=time.process_time()
            if study is ss.STUDY:
                a=replicate_seed(study,setting,0)
                b=stream_seed(study,'fold_partition','primary',setting,0)
                z=ss.law.draw(setting,n,a)
                result=ss.law.fit(z,setting,b)
                counts=tuple(np.min([np.bincount(z.S.values[j],minlength=3) for _,j in result.nuisance.folds],axis=0).tolist())
                assert counts==cells('primary',setting,n,0)[:3]
            else:
                z,_=cv.draw_scenario(setting,n,0)
                result=cv.fit_cleverly(z,setting)
                if hasattr(result,'single'):result=result.single()
                counts=tuple(min(int((z.A.values[j]==k).sum()) for _,j in result.nuisance.folds) for k in (0,1))
                assert counts==arms(setting,n,0)
            error=max(abs(result[r.estimand].psi-r.estimate) for r in first.itertuples())
            print(study.slug,setting,counts,time.process_time()-t,error,flush=True)
    print('total',time.process_time()-start)
if __name__=='__main__':smoke()
