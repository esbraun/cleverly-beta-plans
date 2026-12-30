from fdefs import *
# Use fit and imports above, with the original continuous frame.
f=S.frame(19,600,"q_wrong","normal")
f.pop("G")
z=fit(f,np.eye(2),"tree",("Q",),repeat=True)
p=np.array([[e.psi for e in a.estimates.values()]
            for a in z.repeats])@C.LAST["T"].T
B=np.array([[1,2],[0,1]])
print(p,np.median(p,0),np.median(p@np.linalg.inv(B).T,0)@B.T)
