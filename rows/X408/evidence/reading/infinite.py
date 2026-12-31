"""A possible Part B panel, constructed directly, with the exact worker settings."""
from rows import w,np
import pandas as pd,traceback
from expected import name
np.random.seed(88002)
W,A,i=np.indices((2,2,25)).reshape(3,-1)
P=(W==0)&(i<10)
Q=(~P)&((A==W)|(i==13))
d=pd.DataFrame(dict(W=W,A=A,P1=P.astype(int),Q1=Q.astype(int),E1=(P|Q).astype(int),wt=1.))
m=dict(n=100,K=1,cs='PQ',static=False,weighted=False,label='rule',
       paths=dict(rule=dict(seen=[['P',1],['Q',1]],full=True,survivor=False,paid=False),
                  ctl=dict(seen=[['P',1],['Q',1]],full=False,survivor=True,paid=False)))
def probe():
    try:w.fit(d.copy(),m,False)
    except AssertionError as err:
        trace=traceback.extract_tb(err.__traceback__)
        print([(x.name,x.lineno) for x in trace])
        assert trace[-1].name=='display' and err.args==(('effective_df',np.inf),)
        tb=err.__traceback__
        while tb.tb_frame.f_code.co_name!='snapshot':tb=tb.tb_next
        e=tb.tb_frame.f_locals['e']
        assert w.df(e.effective_df)=='infinite' and e.small_sample_df==np.inf
        print(e.to_dict())
        assert np.isfinite([e.psi,e.variance,e.plugin_std_error,*e.ci,e.pvalue,*e.influence_curve]).all()
        return
    raise AssertionError('did not reproduce')
probe()
