from common import *
for name,fn in list(globals().items()):
 if name.startswith(('test_a_paired_row_without','test_two_scores_that_nearly','test_t16')):
  for p in ([(n,s) for n in (8,30) for s in SCALES] if 'paired' in name else [()]):
   try: fn(*p);print(name[:14],p,'ok')
   except BaseException as e: print(name[:14],p,type(e).__name__,str(e)[:90],inspect.trace()[-1].lineno)
