import pandas as pd,numpy as np
pd.set_option('display.width',220,'display.max_rows',400)
a=pd.read_pickle('old.pkl');b=pd.read_pickle('new.pkl')
for f in (a,b):
  p=f.cell.str.extract(r'^(tmle_\w+?)_(known|estimated)-.*\[(.*)\]__(\w+?)__j(\d+)__(.*)$');f[['arm','fit','term','law','J','ref']]=p.values;f['J']=f.J.astype(int)
print(a.ref.unique())
num=['mean_estimate','empirical_se','mean_std_error','all_draw_coverage','withheld_draws','shown_se_ratio','bias']
for fit in('known','estimated'):
  m=a.fit==fit
  print(fit,{c:(float((b[c]-a[c])[m].abs().max())) for c in num}, 'verdict changes',(a.passed!=b.passed)[m].sum())
c=b.ref.str.fullmatch('t_reference')
A=a[c];B=b[c]
t=B[['arm','fit','term','law','J']].copy();
t['c0']=A.all_draw_coverage;t['c1']=B.all_draw_coverage;t['lo0']=A.all_draw_ci_lower;t['lo1']=B.all_draw_ci_lower;t['w0']=A.withheld_draws;t['w1']=B.withheld_draws;t['r0']=A.shown_se_ratio;t['r1']=B.shown_se_ratio;t['biasz']=B.standardized_bias;t['p0']=A.passed;t['p1']=B.passed
t.to_pickle('t.pkl');k=t[t.fit=='known']
print(k.assign(d=k.c1-k.c0,dw=k.w1-k.w0).groupby(['arm','term','J'])[['d','dw','lo0','lo1','r0','r1']].agg({'d':['mean','min'],'dw':'sum','lo0':'min','lo1':'min','r0':'min','r1':'min'}).round(4).to_string())
print('positives red J>=9');print(t[(~t.p1)&(t.J>=8)].round(4).to_string())
for f,nm in((a,'old'),(b,'new')):
  r=f[(~f.passed)&(f.J>=9)];print(nm,'reds J>=9',r.groupby(['role','ref','arm','fit','term','J']).size().to_string())
