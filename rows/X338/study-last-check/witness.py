from evidence import *
for row,fit in zip(rows,reversed(saved)):
 raw=fit.retention.factors[:,0]
 count=int((raw!=fit.retention.cumulative[:,0]).sum())
 prefix=json.loads(row['detail'])['prefix']
 assert prefix==[len(raw),int((raw==0).sum()),count,float(raw.min())]
 assert row['prefix_clipped']==count
 print('verified',row['arm'],prefix)
# B2: one ULP on either side of an upper endpoint, including equality, via parquet
for hi in (np.nextafter(truth,-np.inf),truth,np.nextafter(truth,np.inf)):
 value['public']=[truth-.05,float(hi)]
 x=pd.DataFrame(s.arm_rows(draw))
 x.to_parquet('scratch/witness.parquet')
 z=pd.read_parquet('scratch/witness.parquet')
 limits=json.loads(z.detail.iloc[1])['terms'][name][6]
 assert limits==value['public']
 print('upper',repr(limits[1]),'hit',s._covers(limits,truth),'pairs',len(s.pairs(z,'C7')))
