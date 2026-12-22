"""Diagnostic, not registered: DRTMLE_scale's registered draws refitted at the run commit with the
calibrated variance off for DRTMLE (the setting the library will ship). Reads, never gates."""
import sys,warnings; warnings.simplefilter('ignore')
S,k,n=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]); sys.path[:0]=[S+'/diagrun/src',S+'/diagrun']
import numpy as np
from tests.studies import sparse_arm_support as sas
from cleverly.estimators import DRTMLE
DRTMLE._calibrates_variance=False
cell=sas.BY_NAME['DRTMLE_scale']; out=[]
for r in range(k,cell.R,n):
    row=sas.one_rep(cell,r); out.append([r]+[row[e][f] for e in cell.estimands for f in('psi','truth','lo','hi','df','lab','c_lab','raw_lo','raw_hi','shift')])
    if len(out)%10==0: np.save(f'{S}/drraw/{k}.npy',np.array(out,float))
np.save(f'{S}/drraw/{k}.npy',np.array(out,float)); print('done',len(out))
