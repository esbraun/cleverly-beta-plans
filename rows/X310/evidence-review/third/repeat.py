import contextlib,sys,traceback,warnings
from pathlib import Path
base=Path(__file__).resolve().parent
for name in 'draw gap surface preview price check bench calls private routes extras limits boot page counts blip registry inventory sources audit raw'.split():
    file=base.parent/'repeat'/(name+'.py')
    sys.argv=[str(file),str(base.parents[1]/'readings')]
    print(name,flush=True)
    with (base/(name+'.txt')).open('w',encoding='utf8',newline='\n') as out, contextlib.redirect_stdout(out), warnings.catch_warnings():
        try: exec(compile(file.read_bytes(),file.name,'exec'),dict(__file__=str(base/file.name),__name__='__main__'))
        except Exception: traceback.print_exc(file=out)
