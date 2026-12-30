from common import *
import common as c
def loss(s,h,scale,t,r):
 z=s+h; h=z-s
 if scale=='difference': x,y,v=2*h,-2*h,-h*(s+z)
 else: x,y,v=np.log1p(expit(-z)*np.expm1(h)),np.log1p(expit(z)*np.expm1(-h)),0.
 m=t*x+r*y+v
 return m.mean(),np.sqrt(m.var()+2*np.mean(x*x*t*(1-t)+y*y*r*(1-r)))
if not BASE: ec._pair_holds=observe
def law(scale,eps,frac=1,strong=False):
 w=(np.arange(40000)+.5)/20000-1;b=(abs(w)>.5)*1.
 t,r=(expit(-1+3*b),expit(-1)) if strong else (expit(-.1+.6*w+.8*b),expit(-.4+.6*w))
 return loss(.15+.25*w,eps*(1-frac+frac*(2*b-1)),scale,t,r)
def check():
 for right in [True,False]:
  for scale in scales:
   rows=[]; eps=1e-11;truth,sd=law(scale,eps)
   for i in range(841,881):
    run,w,b,s=setup(i,right=right)
    z=s+eps*(2*b-1)
    try: a=run(scale,s,z)
    except ec.DataError as x:
     assert 'too close' in str(x)
     if i==841: print(x)
     rows.append([1,0,0,*c.met]); continue
    e=last(a);rows.append([0,support(a),not e.plugin_interval[0]<=truth<=e.plugin_interval[1],e.plugin_std_error*np.sqrt(1200)/sd,(e.psi-truth)*np.sqrt(1200)/sd])
   a=np.array(rows)
   print(scale,right,'ref support miss',a[:,:3].sum(0),'mean se/oracle or delta, mean z or eq, sd',a[:,3:].mean(0),a[:,4].std(ddof=1))
def ordinary():
 counts=Counter()
 for i in range(120):
  run,w,b,s=setup(2500+i,600)
  for scale in scales:
   for name,x,y in [('pred',expit(s),expit(.11+.3*w+.09*b)),('round',s,s.round(2)),('binary',b,(w>0)*1.),('recal',s,.9*s+.02),('sameSplit',b,.2+.6*b)]:
    try:
     a=run(scale,x,y); counts[name,'ok']+=1; counts['dropped']+=a.span['rank']<a.span['columns']
    except Exception as e: counts[name,'refused' if 'too close' in str(e) else str(e)[:55]]+=1
 print(counts)
def stress():
 for mode in ['plain','tiny','row','cluster','arms']:
  stats={k:[] for k in scales}; cnt=Counter()
  for i in range(931,937):
   run,w,b,s=setup(i,1200,False,5,mode)
   for scale in scales:
    for x,y in [(s,s+eps*(2*b-1)) for eps in (1e-9,1e-8,1e-7,1e-6)]+[(s*1e12,(b+.1*w)*1e-12),(s*1e-6,b*1e6),(s*1e4,b*.01)]:
     try: a=run(scale,x,y)
     except Exception as e: cnt[str(e)[:40]]+=1; continue
     if a.span['rank']<a.span['columns']: cnt['lower']+=1;continue
     t,r=(-2*(x-y),2*(x-y)) if scale=='difference' else (ec._softplus_change(-y,y-x),ec._softplus_change(y,x-y))
     stats[scale].append(metrics(c.target.pooled,c.data,np.asarray(c.data.weights),t,r))
  print(mode,cnt,[(k,len(v),np.max(v,axis=0) if v else '-') for k,v in stats.items()])
if __name__=='__main__':
 check()
 if not BASE: ordinary();stress()
