from pathlib import Path
for name,start,end in [('edge','ns=','def probe'),('signalprobe','def monitor','def trial'),('bias','raw=','for scale')]:
 p=Path('scratch/'+name+'.py')
 s=p.read_text()
 s=s[:s.index(start)]+s[s.index(end):]
 p.write_text(s.replace('str(e)[:98]','str(e)').replace('str(e)[:78]','str(e)'))
