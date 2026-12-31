"""Record concise causes for the two-module run without expanding thousands of tracebacks."""
from pathlib import Path
import sys
import pytest
class Outcomes:
    def __init__(self,stream):
        self.stream=stream
    def pytest_runtest_makereport(self,item,call):
        if call.excinfo is not None and not call.excinfo.errisinstance(pytest.skip.Exception):
            err=call.excinfo.value
            print(item.nodeid,call.when,type(err).__name__,str(err).split('\n')[0][:300],file=self.stream,flush=True)
if __name__=='__main__':
    with Path('../tmp/reasons392.txt').open('w',encoding='utf8') as out:
        sys.exit(pytest.main(sys.argv[1:],plugins=[Outcomes(out)]))
