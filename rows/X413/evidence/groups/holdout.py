"""Laws written before any of them was run (2026-12-31), to test the count for small groups. F: the outcome model misses the group.
S: sound fits (correct models or none needed). M: the outcome model is mildly wrong everywhere."""
import numpy as np
def sets(grp,smooth,ex):
    def g2(n,s,p,b1,b0,dt,est="ate",flip=False,sd=None,cf=False,known=False,rest=.5,bounds="auto",extra=0):
        """Group of share s with chance p (of the arm concerned); that arm's mean moves by dt in the group. flip: the rare arm is control."""
        def f(r):
            x=r.binomial(1,s,n); g=np.where(x,p,rest); a=r.binomial(1,g); 
            if flip: g,a=1-g,1-a
            rare=(a==0) if flip else (a==1); m=np.where(a==1,b1,b0)+dt*x*rare
            y=m+sd*r.normal(size=n) if sd else r.binomial(1,m)
            t1=b1+(0 if flip else dt*s); t0=b0+(dt*s if flip else 0)
            pt=(1-p)*s if flip else p*s; pr=(1-rest) if flip else rest; P1=pt+pr*(1-s)
            att=b1-b0+(0 if flip else dt*pt/P1)-(dt*pt/P1 if flip else 0)
            X=np.column_stack([x*1.]+[r.normal(size=n) for _ in range(extra)])
            return dict(X=X,g=g,a=a,y=y,t={"ey1":t1,"ate":t1-t0,"att":att}[est],known=known,bounds=bounds,est=est,cf=cf)
        return f
    wr=lambda x,a: ex(-1.5+.5*x[:,0]+1.5*a*(x[:,0]<-1.2))
    wr3=lambda x,a: ex(-2+.6*np.abs(x[:,0])+.5*a+.4*a*x[:,1])
    def hidden(n):
        "The rarely treated group is an interaction that a main-effect treatment model cannot see."
        def f(r):
            u=r.binomial(1,.3,(n,2)); x=u[:,0]*u[:,1]; g=np.where(x,.02,.5); a=r.binomial(1,g); y=r.binomial(1,.1+.6*x*a)
            return dict(X=u*1.,g=g,a=a,y=y,t=.1+.6*.09,known=False,bounds="auto",est="ey1")
        return f
    F={"F1 ate control rare n3000":g2(3000,.03,.02,.3,.2,.6,flip=True),
     "F2 att control rare n2000":g2(2000,.06,.02,.3,.2,.6,est="att",flip=True),
     "F3 ate mid risk n2000":g2(2000,.05,.02,.5,.5,.4),
     "F4 ate cross-fit n3000":g2(3000,.04,.015,.15,.1,.6,cf=True),
     "F5 ate m5 n1000":g2(1000,.1,.05,.1,.1,.6), "F6 ate m10 n1000":g2(1000,.1,.1,.1,.1,.6), "F7 ate m2.5 n500":g2(500,.1,.05,.1,.1,.6),
     "F8 ey1 tiny risk n10000":g2(10000,.004,.02,.01,.01,.5,est="ey1"),
     "F9 cont 1sd n1000":g2(1000,.05,.02,0,0,1.,sd=1.),"F10 cont 2sd n1000":g2(1000,.05,.02,0,0,2.,sd=1.),"F11 cont 3sd n1000":g2(1000,.05,.02,0,0,3.,sd=1.),
     "F12 mild d.2 n3000":g2(3000,.05,.015,.2,.2,.2),"F13 smooth wrong 1.5 n1000":smooth(1000,1.5,est="ate",q=wr),"F14 smooth wrong 1 n1000":smooth(1000,1.,est="ate",q=wr),
     "F15 smooth wrong 2 n3000":smooth(3000,2.,est="ate",q=wr),"F16 hidden group n2000":hidden(2000),"F17 1:9 trial+grp n2000":g2(2000,.08,.01,.1,.1,.5,rest=.1),
     "F18 group .5% n8000":g2(8000,.005,.01,.1,.1,.8,extra=2)}
    S={"S1 trial 1:1 n200":smooth(200,0,est="ate"),"S2 trial n1000 risk .05":smooth(1000,0,est="ate",bin0=-3.3),"S3 good n500 ate":smooth(500,.5,est="ate",p=3),
     "S4 good n2000 att":smooth(2000,.5,est="att",p=3),"S5 fair n500 ate":smooth(500,1.,est="ate",p=3),"S6 fair n2000 ate risk .05":smooth(2000,1.,est="ate",p=3,bin0=-3.3),
     "S7 cont fair n500 ate":smooth(500,1.,1.,est="ate",p=3),"S8 cont good n200 ate":smooth(200,.5,1.,est="ate",p=3),"S9 cont fair n2000 att":smooth(2000,1.,1.,est="att",p=3),
     "S10 fair n1000 cf ate":smooth(1000,1.,est="ate",p=3,cf=True),"S11 group no effect n2000":g2(2000,.05,.02,.3,.2,0.),"S12 1.5 n2000 ate":smooth(2000,1.5,est="ate"),
     "S13 good n10000 ate":smooth(10000,1.,est="ate",p=3)}
    M={"M1 good n1000":smooth(1000,.5,est="ate",p=3,q=wr3),"M2 fair n2000":smooth(2000,1.,est="ate",p=3,q=wr3),"M3 fair n500 att":smooth(500,1.,est="att",p=3,q=wr3),"M4 1.5 n4000":smooth(4000,1.5,est="ate",p=3,q=wr3)}
    return {"F":F,"SM":{**S,**M}}
