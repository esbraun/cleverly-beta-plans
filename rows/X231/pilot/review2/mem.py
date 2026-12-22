from cleverly.longitudinal._structural_memory import *
from cleverly.longitudinal import _structural_memory as m
import inspect
def c(n,T,P,R,rep=1): return StructuralCounts(n=n,n_times=T,width=20,blips=P,pairs=P*(T+1)//2,codings=T,folds=5,repeats=rep,regimens=R,features=P,levels=2,panel=8*n*20,simultaneous=False,n_multiplier=1000)
for n,T,P,R in ((300000,3,3,2),(300000,8,16,2),(300000,8,90,2)):
    x=c(n,T,P,R);print(n,T,P,'predicted GB',round(structural_prediction(x).predicted/1e9,2),'one n*T*T array',round(8*n*T*T/1e9,3),'one n*P*P (singleton clusters)',round(8*n*P*P/1e9,2),'one 2-row-cluster J*P*P',round(4*n*P*P/1e9,2))
x=c(300000,3,3,8,3);print('kept vectors per repeat now',x.blips+x.codings+x.regimens+1,'after (+pure psi beside corrected, pure mu0, levels)',2*x.blips+x.codings+2*x.regimens+2)
