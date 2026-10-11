import numpy as np
p=np.array([.25,.25,.25,.25]); g0=np.array([.4,.4,.6,.6]); Q0=np.array([.3,.7,.5,.2]); Qh=np.full(4,.5)
h=np.array([1.,-1.,.5,-.5])
def cond(f,key,w):
    out=np.empty(4)
    for k in np.unique(np.round(key,12)):
        m=np.isclose(key,k); out[m]=(p[m]*w[m]*f[m]).sum()/(p[m]*w[m]).sum()
    return out
F=Q0-Qh
Qr_lim=cond(F,g0,g0)  # E[Y-Qh | A=1, g0]
for t in [0.0,1e-3,1e-2,5e-2]:
    gh=g0+t*h
    Qr_fit=cond(F,gh,g0)   # exact reduction given ghat (saturated learner)
    L_fit=(p*(g0-gh)/gh*(F-Qr_fit)).sum()
    L_lim=(p*(g0-gh)/gh*(F-Qr_lim)).sum()
    R3=(p*(F-Qr_lim)/g0*(g0-gh)).sum()
    print(f"t={t:g} leftover(exact E[.|ghat])={L_fit:.3e} leftover(limit E[.|g0])={L_lim:.3e} R3={R3:.3e} R3/t={R3/t if t else 0:.4f}")
# plan's design: tie in ghat, g0 untied
g0b=np.array([.4,.45,.6,.65]); ghb=np.array([.5,.5,.55,.7])
Fb=Q0-Qh
Qr0=cond(Fb,g0b,g0b); Qrn=cond(Fb,ghb,g0b); Q0nr=cond(Fb,ghb*10+g0b,g0b)
print("plan design: R3 =",(p*(Q0nr-Qr0)/g0b*(g0b-ghb)).sum()," leftover with E[.|ghat] =",(p*(g0b-ghb)/ghb*(Fb-Qrn)).sum())
