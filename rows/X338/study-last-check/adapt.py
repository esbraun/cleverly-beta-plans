from pathlib import Path
def change(name,a,b):
 p=Path('scratch',name+'.py')
 x=p.read_text()
 assert a in x
 p.write_text(x.replace(a,b))
change('collect','memory=1,','memory=1,worker=1,')
change('collect',"collect('blank losses',x,'O')","probe('blank losses',lambda:collect('blank losses',x,'O'))")
change('limits','dict(failures=[],','dict(worker=block[1]%n,failures=[],')
change('extra','s.NORMAL','__import__("scipy").stats.norm.ppf(.975)')
change('extra'," print('reference mismatch after',p.decisions(v).decision.tolist(),s.term_table(v).open_hits.unique(),s.pairs(v,'C4').reference.sum())"," probe('reference mismatch after',lambda:p.decisions(v).decision.tolist())")
change('evidence','41,712349','27,843901')
change('replay','import cleverly','import cleverly,pyarrow as pa\npa.set_cpu_count(1);pa.set_io_thread_count(1)')
