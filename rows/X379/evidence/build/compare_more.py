import json
from pathlib import Path
for core in ('Haswell','Sandybridge'):
    def read(tree):
        return json.loads(Path('more-'+tree+'-'+core+'.log').read_text().splitlines()[-1])
    a,b=read('base'),read('tmle')
    for key,value in a.items():
        new=b[key]
        assert isinstance(new,list)
        if key.startswith('bounded'):
            assert value==new and len(new[0])==64
            print(core,key,'same')
        elif isinstance(value,str):
            print(core,key,'recovered')
        elif key.startswith('boot'):
            assert value[1]==new[1]
            assert all(new[0][i]==v for i,v in value[0].items())
            print(core,key,'same draws',len(value[0]),'now',len(new[0]))
        else:
            assert value[0]==new[0][:len(value[0])]
            if len(value[0])==2: assert value==new
            print(core,key,'risks',len(value[0]),'now',len(new[0]),value[1],new[1])
