from fdefs import *
# Use fit and imports from f.py.
f=S.frame(19,600,"q_wrong","normal")
f.pop("G")
C.LAST["T"]=np.eye(2)
C.EM.EffectModificationSet.evaluate=classmethod(C._ev)
a=fit(f,np.eye(2),"linear",(),"raw")
C.EM.EffectModificationSet.evaluate=classmethod(C.evaluate)
b=fit(f,np.eye(2),"linear",(),"raw")

def bits(z):
    x=next(iter(z.fluctuations.values()))
    return [np.asarray(v).tobytes() for v in
            [x.score,x.epsilon]+
            [v for e in z.estimates.values()
             for v in (e.psi,e.plugin_std_error,e.influence_curve)]]

print(bits(a)==bits(b))
z=fit(f,np.eye(2),"linear",("Q",),stopping="scaled_var")
x=next(iter(z.fluctuations.values()))
T=C.LAST["T"]
print(np.linalg.solve(T.T,x.mechanism.score.reshape(2,2))*50)
report(z)
