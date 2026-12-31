# X392 section 2a, question 1

3. First try the raw signed AIPW Jacobian after the fit. [Prototype](probes/trial.py),
   [seeded finite draws](probes/small.py) and [counts](probes/raw.txt). False/True keys are
   scope/random then assessment/projection. Negative row totals common. At 40 rows
   2/150 scope projections have an indefinite matrix (minimum generalized eigenvalue
   -.176165). Keep the original positive plug-in B in Newton and as reference. For
   inference take the first k=1,1/2,1/4,... for which (1-k)B+kA has minimum eigenvalue
   relative to B at least norm(w)/sum(w). No point step changes. Keep positive local
   plug-in pulls and pass the replacement to the curve solve and leverage map.

4. [Population derivative](probes/oracle.py), [results](probes/oracle.txt).
   Use the joint projection and targeting equations, differentiate all coordinates by
   central differences and solve for contamination at each atom. The comparison replaces
   the arm total by the true conditional total under the same floor and same numerator.
   At the scope law the assessment needs a factor 1/.613903 and projection 1/.612802.
   Both get it to 1e-8. The assessment also solves the risk moment, omitted when the
   scope computed .612802. At all 150 laws, old assessment ratios span .92238 to
   1.22625 with 6 outside 5%. Projection local roots span .32979 to 6.13259 with 141
   outside 5%. Neither population check asserts convergence of the finite solver.
   Both new ratios and oracle within 2e-9 of one and relative curve error below 4e-9.
   At n=24000 [raw fit](probes/trial.txt) gives .061944 and .061918 with over 7200
   negative totals each.
