"""Expected corrected variance over the truth, under the working law, on one fitted weighted design."""
import warnings; warnings.simplefilter('ignore')
import numpy as np, proto2 as P, laws
for wsd in (0.,.75):
    rng=np.random.default_rng(5); f,_=laws.draw(rng,K=12,rare=0,kind='gau',wsd=wsd); laws.fit(f,'gau',1)
    st,sol=P.CAP['stage'],P.CAP['sol']; U,D=P.designs(st); w=sol.weights; n=len(w); r=np.column_stack(sol.residuals)
    U=U*w[:,None,None]; G=np.linalg.inv(sol.gram)/n; S=(w[:,None]*r).T@r/w.sum(); E=D@G
    Vi=np.einsum('itp,ts,isq->ipq',U,S,U); V=Vi.sum(0); X=E@np.swapaxes(U,1,2)@S
    O=S-X-np.swapaxes(X,1,2)+E@V@np.swapaxes(E,1,2)      # cov of the fitted residuals
    ev,Q=np.linalg.eigh(S); h=(Q*np.sqrt(ev))@Q.T; hi=(Q/np.sqrt(ev))@Q.T; a,q=np.linalg.eigh(hi@O@hi)
    R=h@((q/np.sqrt(a)[:,None,:])@np.swapaxes(q,1,2))@hi
    ex=lambda M: np.diag(G@np.einsum('itp,its,isu,ivu,ivq->pq',U,M,O,M,U)@G.T)/np.diag(G@V@G.T)
    H=np.einsum('itp,pq,isq->its',D,G,U); old=[]
    I=np.eye(r.shape[1])
    from scipy.linalg import sqrtm
    M=np.array([np.linalg.inv(np.real(sqrtm(I-x))) for x in H])
    print('weights sd',wsd,'E var/true: none',ex(np.broadcast_to(I,R.shape)).round(4),'today',ex(M).round(4),'new',ex(R))
