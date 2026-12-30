import tarfile,pathlib
d=pathlib.Path('scratch/read')
d.mkdir()
with tarfile.open('record/six-floors.tar.gz') as t:
 t.extractall(d,filter='data')
 print(len(t.getnames()),t.getnames()[:5])
