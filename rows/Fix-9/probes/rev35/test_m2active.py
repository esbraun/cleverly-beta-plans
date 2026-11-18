def test_candidate_active():
    import m2patch, cleverly.learners.density as dm
    assert m2patch.THIN == 3.0 and dm._refine is m2patch._refine
