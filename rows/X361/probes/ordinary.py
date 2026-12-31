"""python ordinary.py. Independent checks at the other two sample sizes."""
from screen import M, fit, np, truth, Path, csv, time, warnings
from rule import install,flexible,CapabilityError

def run():
    t=truth('two')
    p=Path(__file__).with_name('ordinary.csv')
    done=set()
    if p.exists():
        with p.open() as h:
            done={(int(r['n']),int(r['i'])) for r in csv.DictReader(h) if r['cpu']}
    with p.open('a',newline='') as h:
        out=csv.writer(h,lineterminator='\n')
        if not h.tell():out.writerow('n i psi se width h0 h1 hit supported cpu'.split())
        for i in range(3000):
            for n in (500,4000):
                if (n,i) in done:continue
                f,_=M.draw('two','binary',n,np.random.default_rng([361242,i,n]))
                start=time.process_time()
                try:
                    r=fit(f,'r100',True)
                except CapabilityError as ex:
                    if 'outside the truncation bounds' not in str(ex): raise
                    out.writerow([n,i,'','','',-1,-1,-1,0,time.process_time()-start])
                    h.flush()
                    continue
                assert flexible(r.estimator,r.data)==('gr2',) and not r.solved_corrections
                e=r.estimates['ate']
                hit=[]
                for key,b in zip(('ey0','ey1','ate'),(*t,t[1]-t[0])):
                    l,u=r.estimates[key].ci
                    hit.append(int(l<=b<=u))
                out.writerow([n,i,e.psi,e.plugin_std_error,np.ptp(e.ci),*hit,int(e.support.label=='supported'),time.process_time()-start])
                h.flush()
if __name__=='__main__':
    install()
    warnings.simplefilter('ignore')
    run()
