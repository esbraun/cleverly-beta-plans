"""python grid.py known|estimated draws. Checkpoints by complete cell and draw."""
from screen import M, np, fit, truth, warnings, time, sys, Path, csv
from sklearn.base import BaseEstimator, ClassifierMixin, RegressorMixin

class Pieces(BaseEstimator):
    cleverly_learner_family="donsker"
    def __init__(self,k):
        self.k=k
    def cleverly_design_columns(self,columns):
        return self.k-1
    def group(self,x):
        return np.searchsorted(self.edges,np.asarray(x).ravel(),side='right')
    def fit(self,X,y,sample_weight=None):
        self.edges=np.quantile(np.asarray(X).ravel(),np.arange(1,self.k)/self.k)
        i=self.group(X)
        w=np.ones(len(i)) if sample_weight is None else np.asarray(sample_weight).ravel()
        n=np.bincount(i,w,minlength=self.k)
        s=np.bincount(i,w*np.asarray(y).ravel(),minlength=self.k)
        self.means=np.divide(s,n,out=np.zeros_like(s),where=n>0)
        self.classes_=np.array([0.,1.])
        return self
class Means(RegressorMixin,Pieces):
    cleverly_learner_family='donsker'
    cleverly_design_columns=Pieces.cleverly_design_columns
    def predict(self,X): return self.means[self.group(X)]
class Shares(ClassifierMixin,Pieces):
    cleverly_learner_family='donsker'
    cleverly_design_columns=Pieces.cleverly_design_columns
    def predict_proba(self,X):
        p=self.means[self.group(X)]
        return np.column_stack([1-p,p])

def jobs(known):
    if known: yield "plain",0,dict(guard=())
    yield "cubic",4,{}
    for k in (4,5,10,20,50,100):
        for name,slot,c in zip(('qr','gr1','gr2'),M.reduced('cubic'),(Means,Shares,Means)):
            yield name,k,{slot:c(k)}

def run(mode,m):
    known=mode=='known'
    path=Path('grid-'+mode+'.csv')
    t=truth('two')
    done=set()
    if path.exists():
        with path.open() as h:
            for r in csv.DictReader(h):
                if r['cpu']: done.add((int(r['i']),int(r['n']),r['slot'],int(r['k'])))
    with path.open('a',newline='') as h:
        out=csv.writer(h,lineterminator='\n')
        if not h.tell(): out.writerow('i n slot k small p se h0 h1 hit support score status cpu'.split())
        for i in range(m):
            for n in [500,1000,4000]:
                f,_=M.draw('two','binary',n,np.random.default_rng([361241,i,n]))
                a=int(min(f.A.sum(),n-f.A.sum()))
                for slot,k,kw in jobs(known):
                    if (i,n,slot,k) in done: continue
                    small=(50*(k if slot=='qr' else 4)<=a and 50*(4 if slot=='qr' else k)<=n)
                    start=time.process_time()
                    with warnings.catch_warnings():
                        warnings.simplefilter('ignore')
                        try:
                            r=fit(f,'cubic',known,**kw)
                            e=r.estimates['ate']
                            ok=all(x.passed for x in M.score_check(r).rows if x.kind not in ('identity','diagnostic'))
                            hits=[]
                            for key,b in zip(('ey0','ey1','ate'),(*t,t[1]-t[0])):
                                try:
                                    l,u=r.estimates[key].ci
                                    hits.append(int(l<=b<=u))
                                except Exception: hits.append(-1)
                            values=[e.psi,e.plugin_std_error,*hits,int(e.support.label=='supported'),int(ok),e.inference]
                        except Exception as err:
                            values=['','',-1,-1,-1,0,0,type(err).__name__]
                    out.writerow([i,n,slot,k,int(small),*values,time.process_time()-start])
                    h.flush()
if __name__=='__main__': run(sys.argv[1],int(sys.argv[2]))
