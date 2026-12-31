from common import *
for name,args in [
 ('test_unequal_weights_leave_a_redundant_pair_without_design_variance',[(f,s) for f in (1e3,1e4) for s in SCALES]),
 ('test_the_directions_of_two_scores_are_counted_by_algebra',[('difference','W',2),('log_ratio','W',6),('log_ratio','S',7)]),
 ('test_a_real_difference_that_was_lost_without_design_variance_is_refused',[(f,s) for f in ('apart','close') for s in SCALES]),
 ('test_a_tiny_lost_part_is_judged_by_its_error',[()])]:
 for a in args:
    fn=globals()[name]
    print(fn.__code__.co_firstlineno,a,end=' ')
    with pytest.MonkeyPatch.context() as m:
        try:
            if 'monkeypatch' in inspect.signature(fn).parameters:fn(*a,m)
            else:fn(*a)
            print('ok')
        except BaseException as e:print(type(e).__name__,str(e)[:85],inspect.trace()[-1].lineno)
