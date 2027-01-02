(cd base && PYTHONPATH=$PWD/src:$PWD python -m pytest -q 'tests/unit/test_positive_weight_nodes.py::test_pooled_refusal_reads_all_followers[1-SDR]')
(cd tmle && PYTHONPATH=$PWD/src:$PWD python -m pytest -q tests/unit/test_positive_weight_nodes.py)
