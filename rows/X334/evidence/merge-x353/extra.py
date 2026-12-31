from pathlib import Path
def edit(file,a,b):
 p=Path(file)
 t=p.read_text(encoding='utf8')
 assert t.count(a)==1
 p.write_text(t.replace(a,b),encoding='utf8',newline='\n')
edit("src/cleverly/longitudinal/estimator.py","experimental_for(estimate.support, _BOUNDARY_NODE_UNMEASURED)","experimental_for(estimate.support._ordinary, _BOUNDARY_NODE_UNMEASURED)")
edit("tests/unit/test_correlated_contrast_interval.py","weights, (1,), False, 100, ()), np.ones(1), e.variance","weights, (1,), False, 100, (), decision=weights / 2),\n            np.ones(1),\n            e.variance,")
edit("tests/unit/test_hidden_flag.py",'''    node = NodeVariance(
        NodeLoadings(("a",), np.full((100, 1, 1), np.sqrt(100 * extra)), (1,), False, 100, ()),''','''    weights = np.full((100, 1, 1), np.sqrt(100 * extra))
    node = NodeVariance(
        NodeLoadings(("a",), weights, (1,), False, 100, (), decision=weights / 2),''')
edit("tests/unit/test_hidden_flag.py","def test_flag_mean():",'''def test_boundary_reason_survives_removing_the_contrast_flag():
    from cleverly.inference.node_variance import NodeLoadings, NodeVariance
    from cleverly.longitudinal.estimator import _boundary_node_labels

    e = _two(2.0)
    weights = np.full((100, 1, 1), np.sqrt(100 * e._hidden / 10))
    node = NodeVariance(
        NodeLoadings(("a",), weights, (1,), False, 100, (), decision=weights / 2),
        np.ones(1),
        e.variance,
    )
    both = replace(e, variance=node.variance, node=node)
    assert both._flag and both._added > 0
    shown = _boundary_node_labels({"contrast": both})["contrast"]
    plain = replace(both, components=None)
    expected = _boundary_node_labels({"contrast": plain})["contrast"]
    assert expected.support.label == "experimental"
    assert shown._flag in shown.support.reason
    assert expected.support.reason in shown.support.reason
    assert replace(shown, components=None).support == expected.support


def test_flag_mean():''')
