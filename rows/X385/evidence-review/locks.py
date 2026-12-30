import pandas as pd
for k in ('designs','msm'):
    d=pd.read_csv('tmle/tests/canonical/few_cluster_longitudinal_'+k+'/properties.csv')
    d=d[d.role=='positive']
    print(k,d.groupby(['decision_look','gated_decision']).size().to_dict())
    print(d.cell.iloc[0])
