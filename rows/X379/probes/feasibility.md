2a.1 Pass. Keep the same likelihood, 1e-12 condition and step tests. Need 55/80 Haswell,
57/80 Sandybridge extra sample fits (oracle.py). Both known and learned coordinates recover
all. Worst probability errors 2.33e-15 (retry, rounded up to 2.34e-15) vs 2.28e-15 (known)
against QR root and 2.23e-16 or less on planted truth. small.py shows why a score-only
exit cannot recover first-iteration singularities. Use a failure-only centered solve and
carry its coordinates through the stack.
