"""After small.py, whose law C had no open refit and which had no limited LTMLE. Usage: small2.py out first last"""
from small import *
if __name__=='__main__':
    with open(sys.argv[1],'w') as f:
        for seed in range(int(sys.argv[2]),int(sys.argv[3])):
            c=point(seed,20,48,2); c['wt']=1.
            e=LongitudinalData.from_frame(point(seed,20,10,0),baseline=['W'],treatment=['A'],outcome='Y',id='g')
            L=lambda **o:go(LTMLE,e,regimens={'zero':[0],'one':[1]},n_folds=1,outcome_learner=LR(),treatment_learner=LR(),cluster_variance='jackknife',**o)
            jobs={('C2','default'):lambda:P(c,20),('C2','alpha .99'):lambda:P(c,20,alpha=.99),
                  ('E','default'):lambda:L(),('E','.1x5'):lambda:L(**cap(.1,5)),('E','.002x1'):lambda:L(**cap(.002,1))}
            for (law,s),job in jobs.items():
                try: q=job()
                except Exception as x: q=dict(error=type(x).__name__+' '+str(x)[:80])
                print(json.dumps(dict(law=law,set=s,seed=seed,**q)),file=f,flush=True)
