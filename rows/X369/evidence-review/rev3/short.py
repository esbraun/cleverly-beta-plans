from pathlib import Path
src=Path('scratch/stress.py').read_text()
exec(src.replace('stress-','short-').replace("('static',10,.15,4,50),('constant',10,.08,0,100),('constant',16,.05,0,60)","('static',10,.15,3,40)").replace("if 'patch' in sys.argv and kind!='best' and str(seed) not in sys.argv:continue","if kind=='best' and 'patch' not in sys.argv:continue"))
