import json, numpy as np
E="/home/user/cleverly-beta-plans/rows/X106/J2/evidence/2026-11-19-j2d/rev9/"
table=json.load(open(E+"worker-share.json"))
FAM={"ltmle_eos":"ltmle","ltmle_surv":"ltmle","sdr":"sdr","ipsi":"ipsi","mtp":"ltmle_continuous","sdr_mtp":"sdr_continuous","hz_point":"hazard_one_node","hz_back":"hazard_backward","hz_path":"hazard_paths","hz_separable":"hazard_separable"}
def term(fam,F,j):
    t=table[fam]; fs=[x[0] for x in t]
    return float(np.interp(F,fs,[x[2] for x in t]))+min(j,F)*float(np.interp(F,fs,[x[1] for x in t]))
for f in ("workers-100k","workers-f5-100k","workers-f10-100k"):
    rows=[json.loads(l) for l in open(E+f+".jsonl")]
    base={(r["est"],r["T"],r["folds"],r.get("boot",0)):r["parent_traced"] for r in rows if r["n_jobs"]==1}
    for r in rows:
        if r["n_jobs"]==1 or r.get("boot"): continue
        b=base[(r["est"],r["T"],r["folds"],0)]
        pred=1.35*term(FAM[r["est"]],r["folds"],r["n_jobs"])*b
        print(f"{f:17} {r['est']:11} F{r['folds']:>2} j{r['n_jobs']} pred/(ptr+wsum) {pred/(r['parent_traced']+r['worker_sum']):.2f} pred/(prss+wsum) {pred/(max(r['parent'],0)+r['worker_sum']):.2f}")
