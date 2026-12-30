"""python price.py draws. Paired public intervals, three guards, two laws."""
from screen import M, fit, LinearRegression, warnings, np, csv, Path, sys, time, DRTMLE
from tests.studies import canonical_known_mechanism_drtmle as D, known_mechanism_law as L
from summary import show
warnings.simplefilter("ignore")
m=int(sys.argv[1])
for law in ("two","D06","L"):
    p=Path("price"+law+".csv")
    n=len(p.read_text().splitlines())-1 if p.exists() else 0
    with p.open("a",newline="") as h:
        writer=csv.writer(h,lineterminator="\n")
        if not h.tell(): writer.writerow("seed k form cpu fail p0 p1 diff se0 se1 sed hit0 hit1 hitd width".split())
        for i in range(n,3*m):
            s=36100+i//3
            g=[("Q","g"),("Q",),()][i%3]
            t=time.process_time()
            if law=="two":
                f,_=M.draw("two","continuous",1000,np.random.default_rng([s,1000]))
                r=fit(f,"cubic",True,guard=g,outcome_learner=LinearRegression())
                target=dict(ey0=0.,ey1=1.,ate=1.)
            elif law=="L":
                study=M.L
                f=study.draw_law_l(study.PRIMARY_N,s)
                setting=study.SETTINGS[study.PRIMARY_SCENARIO]
                r=DRTMLE(guard=g,reduction="univariate",cross_fit=setting.cross_fit,
                    outcome_learner=study.outcome_learner(setting,len(f)),
                    treatment_learner=study.mechanism_learner(setting,len(f)),
                    **M.reduced("cubic"),reduced_crossfit="foldwise",estimands=study.ESTIMANDS,
                    simultaneous=False,g_bounds=study.G_BOUNDS,random_state=0).fit(
                    f,outcome="Y",treatment="A",covariates=study.COVARIATES,
                    treatment_probabilities={0.:"p0",1.:"p1"}).single()
                target=study.truth()
            else:
                f=L.sample(2000,seed=s)
                r=D.fit_cleverly(f,g)
                target=L.truth()
            c=time.process_time()-t
            keys=["ey0","ey1","ate"]
            e=[r.estimates[j] for j in keys]
            hit=[int(x.ci[0]<=target[j]<=x.ci[1]) for x,j in zip(e,keys)]
            writer.writerow([s,law,"".join(g) or "plain",c,0,*[x.psi for x in e],*[x.plugin_std_error for x in e],*hit,np.ptp(e[-1].ci)])
            h.flush()
    show(M.pd.read_csv(p))
