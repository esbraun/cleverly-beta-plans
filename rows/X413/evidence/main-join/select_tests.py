"""Select one close witness per shared or reader file and record exact nodes."""
import pathlib,re,pytest,sys
class Select:
    def pytest_collection_modifyitems(self,items):
        groups={}
        for test in items:
            path,name=test.nodeid.split("::",1)
            if re.search('whole_family|level_pair_reader|shared_follower_difference',name): continue
            score=sum(w for w,s in [(12,'caution'),(9,'summary|note|export|assessment'),(6,'repeat|split|tilt|zero_weight'),(4,'label|support|band|positive'),(-10,'peak|heavy|large|slow|full_refit|study|simulat|memory_prediction')] if re.search(s,name.lower()))
            groups.setdefault(path,[]).append((score,test))
        items[:]=[max(g,key=lambda x:x[0])[1] for g in groups.values()]
        pathlib.Path(sys.argv[1]).write_text(''.join(t.nodeid+'\n' for t in items))
raise SystemExit(pytest.main(['-q','--tb=short','-v',*sys.argv[2:]],plugins=[Select()]))
