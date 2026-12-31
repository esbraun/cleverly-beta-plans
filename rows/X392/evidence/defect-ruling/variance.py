import warnings,sys;warnings.simplefilter('ignore')
import numpy as np
sys.path[:0]=['src','.']
from tests.studies import few_cluster_point_estimands as s
from tests.diagnostics.x392_withheld_intervals import run as w
O=w.OPTION;rat=[];n=0;fail=0
for law,j in w.DESIGNS:
  for rep in range(10):
    fr=s.draw(law,j,O,s.draw_seed(law,O,j,rep,w.STREAM))
    for fit in w.FITS:
      try:r=s.fit_result(fit,O,law,fr,j)
      except Exception as e: fail+=1;continue
      ics=r.influence_curves
      if n==0: print(fr.columns.tolist(),list(ics),type(ics))
      cl=np.asarray(fr['cluster'] if 'cluster' in fr else fr[[c for c in fr if 'clust' in c or c=='id'][0]])
      for name,e in r.estimates.items():
        ic=np.asarray(ics[name]);sh=np.array([(cl==c).mean() for c in np.unique(cl)]);S=np.array([ic[cl==c].sum() for c in np.unique(cl)]);se=w._std_error(e);n+=1
        T=(S-sh*S.sum())/(1-sh);v3=np.sqrt((j-1)/j*(T@T))/len(ic);r1=max(1.0,1.0);rat.append((fit,law,j,rep,name,se/(np.sqrt((S**2).sum())/len(ic)),se/(np.sqrt(((S-S.mean())**2).sum())/len(ic)),se/v3))
import pandas as pd
d=pd.DataFrame(rat,columns='fit law j rep est r0 rc r3'.split());print(n,fail);print(d.groupby(['fit','est']).r3.describe().to_string())
