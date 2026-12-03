import json, collections
from tests.studies import _learner_assessment_dose_rules as r
rows=[json.loads(l) for l in open('/tmp/claude-0/x130-m3/rows.jsonl')]
c=collections.defaultdict(lambda:[0,0,0,[]])
for x in rows:
    d=c[x['pipeline']]; d[1]+=1; d[0]+= int(x['pvalue']<0.05 and x['rho']>1); d[2]+=int(x['pvalue']<0.05); d[3].append(x['cpu'])
for k,(up,n,anyr,cpu) in sorted(c.items()): print(f"{k}: upward {up}/{n}, any {anyr}/{n}, cpu/key {sum(cpu)/n:.1f}s")
pairs={"G5":("Q-ok","Q-ins"),"G6":("Q-ok-C","Q-ins-C"),"G9":("Q-ok-M","Q-ins-M")}
for g,(ok,ins) in pairs.items():
    (fx,fn),(vx,vn)=r.PILOTS[g]
    conf_f=(c[ins][0],c[ins][1]); conf_v=(c[ok][0],c[ok][1])
    pilot=r.jeffreys_pass_probability((fx,fn),(vx,vn))
    alone=r.jeffreys_pass_probability(conf_f,conf_v)
    pooled=r.jeffreys_pass_probability((fx+conf_f[0],fn+conf_f[1]),(vx+conf_v[0],vn+conf_v[1]))
    print(f"{g}: pilot {r.PILOTS[g]} -> {pilot:.3f}; confirmation f={conf_f} v={conf_v} -> {alone:.3f}; pooled -> {pooled:.3f}")
