import sys; sys.argv=["replay.py","0"]; exec(open("/tmp/x353/replay.py").read().split("D=int")[0])
def run(name,f,R):
    SEEN.clear(); k=0; t=time.time()
    for r in range(R):
        if time.time()-t>18: break
        try: f(r); k+=1
        except Exception as x: print(name,type(x).__name__,str(x)[:90]); break
    h=[x for x in SEEN if x]; print(f"{name}: draws {k}, calls {len(SEEN)}, with a cell {len(h)}, fewest units {min([min(x) for x in h],default='-')}",flush=True)
I=importlib.import_module
for n in ("canonical_point_survival","canonical_point_survival_policies","canonical_point_survival_crossfit"):
    m=I("tests.studies."+n)
    for s in m.SCENARIOS: run(n+" "+s,lambda r:m.fit(s,m.draw_scenario(s,m.PRIMARY_N,r)[0]),8)
for n in ("canonical_ltmle_survival_crossfit","canonical_ltmle_competing_crossfit"):
    m=I("tests.studies."+n); s=[x for x in dir(m) if x=="SCENARIO"]; sc=getattr(m,"SCENARIO",None) or getattr(getattr(m,"ordinary",m),"SCENARIO",None) or "?"
    run(n+" "+str(sc),lambda r:m.fit_cleverly(m.draw_scenario(sc,m.PRIMARY_N,r)[0]),6)
