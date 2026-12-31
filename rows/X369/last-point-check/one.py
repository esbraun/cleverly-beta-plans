import pytest,sys
raise SystemExit(pytest.main(["-q","-o","addopts=","-p","no:cacheprovider","--basetemp=tmp/"+sys.argv[1],"scratch/test_repair.py::TestTheLimitNearATie::test_a_pooled_early_risk_reads_the_later_policy"]))
