import warnings, time, sys
from multiprocessing import Pool
import pandas as pd
def job(r):
    warnings.simplefilter("ignore")
    from tests.studies import drtmle_foldwise as s
    from tests.studies import drtmle_foldwise_properties as p
    from tests.studies.evidence.seeds import stream_seed
    group=p.GROUPS["spline_qr"]; config=group.fits[0][3]
    seed=stream_seed(s.STUDY,"x83_sizing_pilot","spline_qr",r)
    frame,truth=s.draw_paper("treatment_correct",group.n,seed,group.n_folds)
    t=time.time()
    x=s.fit_cleverly(frame,"treatment_correct",config).estimates["ate"]
    return ("spline_qr","foldwise","ate",r,float(x.psi)-truth["ate"],float(x.std_error),time.time()-t)
if __name__=="__main__":
    rows=[]
    with Pool(4) as pool:
        for row in pool.imap_unordered(job, range(800)):
            rows.append(row)
            if len(rows)%50==0:
                pd.DataFrame(rows,columns=["cell","arm","estimand","r","error","se","seconds"]).to_csv(sys.argv[1],index=False)
    pd.DataFrame(rows,columns=["cell","arm","estimand","r","error","se","seconds"]).to_csv(sys.argv[1],index=False)
