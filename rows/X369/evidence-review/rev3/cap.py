from pathlib import Path
src=Path('scratch/stress.py').read_text()
exec(src.replace('stress-','cap-').replace("('best',20,.5,5,1),('static',10,.15,4,50),('constant',10,.08,0,100),('constant',16,.05,0,60)","('static',10,.15,3,30)").replace("if 'patch' in sys.argv and kind!='best' and str(seed) not in sys.argv:continue","").replace("if kind=='best' else {}","if kind=='static' else {}"))
