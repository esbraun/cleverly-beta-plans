import json, numpy as np, sys
E="/home/user/cleverly-beta-plans/rows/X106/J2/evidence/2026-11-19-j2d/rev9/"
table=json.load(open(E+"worker-share.json"))
FAM={"sdr":"sdr","ipsi":"ipsi","sdr_mtp":"sdr_continuous","ltmle_eos":"ltmle"}
def term(fam,F,j):
    t=table[fam]; fs=[x[0] for x in t]
    w=float(np.interp(F,fs,[x[1] for x in t])); m=float(np.interp(F,fs,[x[2] for x in t]))
    return m+min(j,F)*w
for f in sys.argv[1:]:
    rows=[json.loads(l) for l in open(f)]
    base={(r["est"],r["folds"]):r["parent_traced"] for r in rows if r["n_jobs"]==1}
    for r in rows:
        if r["n_jobs"]==1: continue
        b=base[(r["est"],r["folds"])]
        pred=1.35*term(FAM[r["est"]],r["folds"],r["n_jobs"])*b
        c=r["concurrent"]; c2=c+max(0,r["parent_traced"]-r["parent"]); c3=r["parent_traced"]+r["worker_sum"]
        print(f"{r['est']:9} n{r['n']} F{r['folds']:>2} j{r['n_jobs']} pred/conc {pred/c:.2f}  pred/conc(parent>=traced) {pred/c2:.2f}  pred/(traced+sum) {pred/c3:.2f}  m_obs {r['parent_traced']/b:.2f} w_obs {r['worker_max']/b:.2f}")
