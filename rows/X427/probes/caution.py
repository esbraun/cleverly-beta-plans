from routes import *
print(cleverly.__file__)
warnings.simplefilter('ignore')
for r in (one(1,cross_fit=False),one(1,n_folds=5),one(1,pt=.5,cross_fit=False)):
    a,u,b=replay(r)
    for v in (r.estimates,a,b):
        e=v['ate']
        print(e.variance,[(i.code,i.count) for i in e.cautions])
