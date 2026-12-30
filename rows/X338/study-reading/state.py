import numpy as np
print(np.__version__)
for a,b in [((1,18,21747),(2,1,10997)),((1,19,2361),(2,3,3101)),((1,16,1410),(2,3,7073))]:
 for purpose in (1,2,3):
  for key in a,b:
   seq=np.random.SeedSequence([338903,*key,purpose])
   print(key,purpose,seq.generate_state(4),np.random.default_rng(seq).random())
