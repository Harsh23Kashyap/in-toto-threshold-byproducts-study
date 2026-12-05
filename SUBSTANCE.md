# Substance

## What an expert learns

In in-toto 3.1.0, a step threshold of 2 detected the Table 1 artifact attacks (rows 3 and 4, 6 of 6 cases, all through ThresholdVerificationError) but missed fake-check (row 2, 0 of 3), because verify_threshold_constraints compares materials and products and never byproducts.

## Strongest objection

The row 2 gap could just come from how I built the case. A layout that records the test report as a product, or that adds an inspection rerunning the tests, would put the result into compared fields, and threshold would then catch it. So the finding says threshold does not cover byproducts by itself. It does not show that a well-designed layout misses fake-check. Also, the 6 primary cases are deterministic constructed inputs, so p = 0.031 measures agreement on those inputs only, not a rate over real attacks.

## Auditor verdict

Accept (auditor, 2026-12-01). 12 of 12 claims trace to validated, rerun outputs. The result is narrow but real: a measured 6 of 6 against 0 of 6 split plus a code-level reason for the row 2 miss. The strongest objection above is stated plainly on the site and in FINDINGS.md, so this is not parked as thin.
