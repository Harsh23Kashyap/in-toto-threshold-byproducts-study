# Ideas

## Candidates

1. Threshold split on Table 1: run rows 1 to 5 with the compromised step at threshold 1 and at threshold 2 (one honest second functionary), and check which rows a threshold actually stops. Mechanism: verify_threshold_constraints compares materials and products only.
2. Inspection coverage on Table 1: add a client inspection that rebuilds build/foo.bin from the tagged source and compare which rows move from undetected to detected. Mechanism: the inspection re-derives the product, so a modified product no longer matches.
3. Rule-order audit for row 3: generate every ordering of ALLOW, DELETE and CREATE in a step's product rules and count the orderings under which a retained file passes. Mechanism: first-match consumption in the rule engine.
4. Table 3 sensitivity: recompute the 83% and 90% figures with NotPetya relabelled as no key compromise. Mechanism: one assumed label in Section 7.2. Arithmetic only, no code.

## Novelty check

- Not searched (quick depth).
- Closest paper already met in the reading: the in-toto paper itself (Torres-Arias et al., USENIX Security 2019, https://www.usenix.org/system/files/sec19-torres-arias.pdf), Section 5.2.2, which proposes thresholds and inspections as mitigations without an executed test. The related-work section (Section 8) covers signing and reproducible builds, not executed attack matrices.

## Chosen hypothesis

- Candidate 1. Hypothesis: with a compromised build key and threshold 1, rows 2 to 5 of Table 1 are not detected (0 of 3 payloads each). With threshold 2 and one honest second functionary, rows 3 and 4 are detected in 3 of 3 payloads each, every one through ThresholdVerificationError, while row 2 (fake-check, a forged return value) and row 5 (layout key) stay at 0 of 3. Row 1 is detected in both arms.
- Mechanism link: the threshold check compares artifacts, not byproducts, so the prediction is a split by attack type, not a uniform gain.
- Outcomes that can be told apart: (a) split as predicted; (b) threshold also catches row 2, meaning byproducts are compared; (c) threshold catches neither row 3 nor row 4, meaning the check is skipped or the links agree; (d) a mixed count in any cell, which the design reads as inconclusive.
