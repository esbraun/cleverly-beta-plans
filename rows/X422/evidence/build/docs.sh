# From the library checkout, check API docs and the relevant doctests.
python -m pytest -q tests/unit/test_documentation_api.py -k 'not test_every_shipped_example_runs or iptw'
