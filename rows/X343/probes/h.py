import warnings, sys, numpy as np, pandas as pd
warnings.simplefilter('ignore')
from cleverly.longitudinal import LTMLE, LongitudinalData
import cleverly.longitudinal.msm as M
import cleverly.inference._projection_leverage as L
from cleverly.longitudinal._structural_leverage import one_value_rows, events_behind
from cleverly.msm import MSM
from sklearn.linear_model import LinearRegression, LogisticRegression
CAP={}
_r=M.read_constant_cells
def rcc(data,model,fits):
    CAP['a']=(data,model,fits); return _r(data,model,fits)
M.read_constant_cells=rcc
_c=M.correct_working_model
def cwm(pieces,jac,data,**k):
    CAP['p']=(pieces,jac); return _c(pieces,jac,data,**k)
M.correct_working_model=cwm
def rules():
    """rule A loads; silent share; events; per coefficient"""
    data,model,fits=CAP['a']; pieces,jac=CAP['p']
    n,C,p=model.design.shape
    obs,val=M.cell_outcomes(data,fits)
    w=model.weights*np.asarray(data.weights)[:,None]
    obs=obs&(w>0)
    D=model.design[obs]; y=val[obs]
    flag=one_value_rows(D,np.ones(len(y)),y)
    F=np.zeros_like(obs); F[obs]=flag
    # directions only flagged rows read
    sc=np.linalg.norm(D,axis=0); 
    N=L._null_space((D/sc)[~flag]) if flag.any() else np.zeros((p,0))
    # rule A loads: estimability of e_j from non-silent rows
    loadA=np.array([np.linalg.norm(N[j])>1e-8 for j in range(p)]) if N.shape[1] else np.zeros(p,bool)
    inv=np.linalg.inv(jac)
    tot=np.zeros(p); sil=np.zeros(p); own=np.zeros((n,p)); rows_=np.zeros((n,p)); oth=np.zeros((n,p))
    V=np.zeros((n,p)); valrow=np.full((n,),np.nan)
    byval={}
    last=pieces[0]  # last node piece
    for k,pc in enumerate(pieces):
        cnt=L._shape(pc)[0]; r=np.arange(cnt)
        s,root,pull,des=L._piece_block(pc,r)
        load=inv@pc.loading
        # root (m,R,q)
        f=root@load.T
        place=r if pc.rows is None else pc.rows
        V[place]+= (f**2).sum(1)
    # silent share: node pieces, zero the flagged cells' residual with cross covariance
    return dict(F=F,obs=obs,val=val,loadA=loadA,V=V,D=model.design,pieces=pieces,inv=inv)
def last_piece_parts(R):
    pc=R['pieces'][0]; 
    m=L._shape(pc)
    return m
