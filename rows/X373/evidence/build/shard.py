"""From the library root. Shard existing unmodified unit cases by node ID."""
import hashlib,sys,pytest
part=int(sys.argv[1])
assert part in range(8)
class Select:
    def pytest_collection_modifyitems(self,items):
        items[:]=[t for t in items if int(hashlib.sha256(t.nodeid.encode()).hexdigest(),16)%8==part]
raise SystemExit(pytest.main(["-q","-n","0","tests/unit/test_continuous_survival_memory.py"
    ],plugins=[Select()]))
