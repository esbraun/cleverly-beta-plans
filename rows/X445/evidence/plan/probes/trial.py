from check import *
for j in (2,3):
    f=fit(data(j,0)[0])
    for mode in (0,1):
        with patch.object(R,'_missing_contrast',replay if mode else R._missing_contrast):
            for g in ([.5,.5],[0,1],[1,-.99]):
                a=hand(f,g) if mode==0 or g[0] else f.contrast(lambda x:x[0],['ey0'])
                print(j,mode,g,a.std_error,a._missing_drop,bool(a._inherited_flag),[(v.code,v.where) for v in a.cautions])
