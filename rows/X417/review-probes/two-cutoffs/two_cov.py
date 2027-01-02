import os,sys; os.chdir(os.environ["TMLE"]); sys.path[:0]=[os.environ["PROBES"]]
s=open(os.path.join(os.environ["PROBES"],"coverage.py")).read().split('if __name__')[0]
s=s.replace("import alt,warnings","import warnings").replace("F={c:alt.make(c) for c in(1e-9,1e-6)}","").replace(',(np.float32,1e-6)','').replace('with patch("cleverly._model_scope._row_support",F[c]):','if True:')
exec(s)
if __name__=="__main__":
    with Pool(2) as p: R=p.map(one,range(300))
    for k,l in((1,"double"),(2,"single")):
      for flat in(True,False):
        q=[r[k] for r in R if r[0]==flat]; print(l,"no cost in group" if flat else "other",len(q),"shown",sum(z is not None for z in q),"covers",sum(z is True for z in q))
