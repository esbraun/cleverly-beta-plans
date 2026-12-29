import sys,glob,pandas as pd,numpy as np
d=pd.concat([pd.read_pickle(f) for f in sorted(glob.glob('/tmp/s/design/sim_*.pkl'))])
pd.set_option('display.width',250,'display.max_columns',50)
o=[]
for c,g in d.groupby('cell',sort=False):
    m=lambda k:g[k].astype(float).mean() if k in g else np.nan   # among kept
    f=lambda k:g[k].fillna(False).astype(float).mean() if k in g else np.nan # gate reading
    o.append(dict(cell=c,R=len(g),lost=g.lost.mean(),cov=f('covered'),bel=f('below'),abv=f('above'),none=f('none_covered'),nonek=m('none_covered'),plain=f('plain_covered'),mov=f('mover_covered'),movk=m('mover_covered'),mb=f('mover_below'),ma=f('mover_above'),lr=m('length')/m('none_length'),mlr=m('mover_length')/m('length'),wa=f('wald_above'),ra=f('reverse_above'),r=m('correlation'),bias=(g.estimate-g.truth).mean()/g.estimate.std(),sec=g.sec.mean(),**{k:f(k+'_covered') for k in('no3','no2','whole','noempty')},big=m('big_length')/m('none_length')))
print(pd.DataFrame(o).round(3).to_string())
print(d.groupby(['cell','lost','status','scale','label'],dropna=False).size().to_string())
if 'error' in d: print(d.error.value_counts())
