exec(open("/home/user/cleverly-beta-plans/rows/X338/evidence/op.py").read().split("d=law(1500")[0])
from cleverly.longitudinal import LTMLE
from cleverly.msm import MSM
r=np.random.default_rng(1); n=1500; W=r.normal(size=n); A1=(r.random(n)<expit(W)).astype(int); L=(r.random(n)<expit(W+A1)).astype(int); A2=(r.random(n)<expit(W+.5*L)).astype(int)
d=pd.DataFrame(dict(W=W,A1=A1,L2=L,A2=A2,Y=(r.random(n)<expit(W*.5+A2*.3)).astype(int)))
X=lambda l,h,w: np.column_stack([np.ones(len(w)),np.full(len(w),float(str(l)=="always"))])
g=LTMLE({"never":(0,0),"always":(1,1)},reference=None,msm=MSM(design=X,terms=("1","a"),design_kind="known"),g_bounds=(.25,1.),n_folds=1,outcome_learner=GLM(),pseudo_learner=GLM(),treatment_learner=GLM(),simultaneous=False,random_state=1).fit(d,outcome="Y",treatment=["A1","A2"],baseline=["W"],time_varying=[[],[]])
exec("def t(n,c):\n    try: r=c(); print(n,'OK',type(r).__name__)\n    except Exception as e: print(n,type(e).__name__,str(e)[:330].replace('\\n',' '))")

g=LTMLE({"never":(0,0),"always":(1,1)},reference="never",g_bounds=(.25,1.),n_folds=1,outcome_learner=GLM(),pseudo_learner=GLM(),treatment_learner=GLM(),simultaneous=False,random_state=1).fit(d,outcome="Y",treatment=["A1","A2"],baseline=["W"],time_varying=[[],[]])
t("mean",lambda: g.sensitivity.simulated_confounding(estimand="ate_regimen[always vs never]"))
from cleverly.sensitivity.simulated_confounding import ConfounderStrengthGrid as G
m=LTMLE({"never":(0,0),"always":(1,1)},reference=None,msm=MSM(design=X,terms=("1","a"),design_kind="known"),g_bounds=(.25,1.),n_folds=1,outcome_learner=GLM(),pseudo_learner=GLM(),treatment_learner=GLM(),simultaneous=False,random_state=1).fit(d,outcome="Y",treatment=["A1","A2"],baseline=["W"],time_varying=[[],[]])
for nm,f_,k in (("mean",g,"ate_regimen[always vs never]"),("msm",m,"msm_regimen[a]")):
    print(nm,f_.estimates[k].inference); t(nm,lambda: f_.sensitivity.simulated_confounding(estimand=k,grid=G(treatment=(0.,.1),outcome=(0.,.1)),random_state=1))
