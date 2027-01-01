from pathlib import Path
folder=Path(__file__).parent
for name,count in [('bits',10),('phase',4),('rev2',8)]:
    def selected(suffix):
        return [s for s in (folder/(name+suffix+'.txt')).read_text().splitlines() if name!='rev2' or s.startswith(('+ ','dose 500 '))]
    assert len(selected(''))==count and selected('')==selected('-base')
    print(name,count,'identical')
