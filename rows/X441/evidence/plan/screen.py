"""Paired BASE endpoint replay. Run from workspace with row evidence on PYTHONPATH."""
from probes.reproduce import draw,m
import sys, inspect,time,os
from pathlib import Path
import numpy as np
from dataclasses import replace
from scipy.special import ndtr

H=m.H
out=Path(__file__).parent
cases={}
def folded(d,s,z):
    # exact symmetric normal radius for displacement d and noise s
    lo,hi=d.copy(),d+z*s
    with np.errstate(divide='ignore',invalid='ignore'):
        for _ in range(44):
            mid=(lo+hi)/2
            short=ndtr((d-mid)/s)+ndtr((-mid-d)/s)>2*ndtr(-z)
            lo,hi=np.where(short,mid,lo),np.where(short,hi,mid)
    return hi
def modify(f,pairs):
    txt=inspect.getsource(f)
    for old,new in pairs:
        assert old in txt,old
        txt=txt.replace(old,new)
    exec('from __future__ import annotations\n'+txt,vars(H))
H.cases=cases
H.folded=folded
modify(H._mar_bound,[
('total = 0.0','total = 0.0; alts=np.zeros(5); anyempty=False'),
('best = 0.0','best = 0.0; alt=np.zeros(5)'),
('ordered = rows[idx]','''ordered = rows[idx]
            anyempty |= np.isnan(v).any()
            assert len(np.unique(units))==len(units)
            amounts=np.where(seen,L*first.residuals[0]+V*second.residuals[0],0.)
            local=np.cumsum(amounts[ordered]**2)'''),
('best = max(best, float(np.max(bound**2)))','''best = max(best, float(np.max(bound**2)))
                    alt[0]=max(alt[0],np.max(bound[np.isnan(v[block])]**2,initial=0)/z**2)'''),
('best = max(best, float(np.max(reach, initial=0.0)))','''best = max(best, float(np.max(reach, initial=0.0)))
                extra=np.max(reach[empty],initial=0)/z**2
                alt[0]=max(alt[0],extra)
                alt[1]=max(alt[1],np.max(reach/z**2-local[stop],initial=0))
                if kind=="level" and empty.any():
                    alt[2]=max(alt[2],extra)
                    alt[3]=max(alt[3],np.max((folded(d[empty],moved[empty],z)/z)**2-baseline**2))
                    alt[4]=max(alt[4],np.max(reach[empty & (d>=baseline)],initial=0)/z**2)'''),
('total += max(0.0, best / z**2 - credit)','''total += max(0.0, best / z**2 - credit)
        alts+=np.maximum(alt,best/z**2-credit)
    cases[id(total)]=(total,alts,anyempty)''')])
# PAR/PAF keep production scans, record each movement and local prefix credit.
H.trace=[]
modify(H._ratio_reach,[
('best = max(best, float(reach[keep].max(initial=0.0)))','''trace.append((cuts[1][block],cuts[2][block],np.where(keep,reach,0)))
        best = max(best, float(reach[keep].max(initial=0.0)))''')])
modify(H.observed_variance,[
('bound = 0.0','bound = 0.0; alts=np.zeros(2); anyempty=False'),
('reach = 0.0','reach = 0.0; alt=np.zeros(2)'),
('if units is None:\n                small','trace.clear()\n            if units is None:\n                small'),
('binary = np.isnan(v) |','''anyempty |= np.isnan(v).any()
                local=np.cumsum((amount[rows[idx]]/total)**2)
                if len(ends):
                    sl=q*np.cumsum(mass[rows[idx]])[ends]/total
                    alt[0]=max(alt[0],np.max(sl[np.isnan(v)]**2,initial=0)/z**2)
                binary = np.isnan(v) |'''),
('finite = distance[np.isfinite(distance)]','''trace.append((args[0][1][block],args[0][2][block],np.where(np.isfinite(distance),distance,0)))
                        finite = distance[np.isfinite(distance)]'''),
('if natural.tilt is not None:\n                large','''for ends0,v0,dist in trace:
                emp=np.isnan(v0)
                cnt=1+emp.astype(int)
                alt[0]=max(alt[0],np.max(dist[np.repeat(emp,cnt)]**2,initial=0)/z**2)
                alt[1]=max(alt[1],np.max((dist/z)**2-local[np.repeat(ends0,cnt)],initial=0))
            if natural.tilt is not None:
                large'''),
('return _cluster_bound(float(bound)) if grouped is not None else float(bound)','''    alts+=np.maximum(alt,(best/z)**2-credit)
    result=float(bound)
    cases[id(result)]=(result,np.r_[alts,[result]*3],anyempty)
    return result''')])
laws={'small12':(14,.012,.02,.9),'small8':(14,.008,.02,.9),'extrap':(2,), 'fold':(8,), 'ordinary':(0,), 'moderate':(9,), 'poor':(10,), 'more':(14,.018,.02,.9),'response':(14,.012,.05,.9),'lower':(14,.012,.02,.65),'reverse':(14,.012,.02,.1),'rare':(14,.012,.005,.9)}
def one(law,i):
    cases.clear()
    j,*variant=laws[law]
    es,t,n,notes,w,data=draw(j,i+100000*(1+list(laws).index(law)),variant)
    result=[]
    for k,e in enumerate(es):
        mar=k<6
        obj=e._mar if mar else e._contrast
        value=obj.gross if mar else obj.bound
        if id(value) not in cases:
            matches=[v for v in cases.values() if v[0]==value]
            assert len(matches)==1,(k,value,[(x[0],x[2]) for x in cases.values()])
            case=matches[0]
        else: case=cases[id(value)]
        _,alts,empty=case
        cache={value:e.ci}
        for v in alts:
            if v not in cache:
                other=replace(e,_mar=replace(obj,gross=v)) if mar else replace(e,_contrast=replace(obj,bound=v))
                cache[v]=other.ci
        result.append([t[k],e.psi,n==0 if j not in (9,10) else empty,empty,*np.ravel([e.ci]+[cache[v] for v in alts])])
    return result
if __name__=='__main__':
    original=m.TMLE._calibration_shifts
    for arg in sys.argv[1:]:
        law,start,size=arg.split(':')
        start,size=int(start),int(size)
        file=out/f'{law}-{start}.npz'
        if file.exists(): continue
        rows=[]
        t=time.process_time()
        for i in range(start,start+size):
            m.TMLE._calibration_shifts=lambda *a,**kw:{}
            row=one(law,i)
            if i==start:
                m.TMLE._calibration_shifts=original
                np.testing.assert_allclose(row,one(law,i),rtol=1e-12,atol=1e-14)
            rows.append(row)
        a=np.array(rows)
        assert np.isfinite(a).all()
        np.savez_compressed(file,a=a)
        print(law,start,size,time.process_time()-t,a[:,4,2].sum(),((a[:,4,4::2]<=a[:,4,:1])&(a[:,4,:1]<=a[:,4,5::2])).sum(0),flush=True)
