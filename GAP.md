# Gap: in-toto (USENIX Security 2019)

## Demonstrated

- The paper argues that client-side verification of a signed layout plus signed step links rejects 4 attack classes when no key is compromised (Section 5.1): interposition between steps, a counterfeit final product, missing or reordered steps, and a step done by an unlisted party.
- Under key compromise (Section 5.2, Table 1), it argues the damage is bounded: fewer than threshold keys gives no impact, a compromised step key allows fake-check, unintended retention or product modification depending on the artifact rules, and a compromised layout key gives arbitrary control.
- Section 7.2 maps 30 public incidents (January 2010 to January 2019) onto 3 deployments and estimates that between 25 of 30 (83%) and 30 of 30 (100%) would have been caught.
- Assumptions: the project owner key is safe, developer hosts are not compromised, functionary keys are safe outside Section 5.2. All three results are design reasoning or an analytic mapping; the paper reports no executed attack matrix.

## Reproducible here

- Section 5.1 on a local 3-step chain with in-toto 3.1.0 (pip wheel, Apache-2.0): done on a 6-case development slice, 5 of 5 attacks detected and 0 of 1 clean chains rejected (BASELINE_FIDELITY.md).
- Table 1 rows 1 to 5 can be built as local cases with throwaway keys; no external data and no network.
- Not reproducible here: Table 2 storage overhead (needs the Datadog repository), the 0.6 second verification overhead (timing study, not attempted), and the Table 3 incident mapping beyond replaying the paper's own labels.

## Weakness

- Table 1 treats threshold as the mitigation for step-key compromise but does not say which part of a link the threshold check compares. In in-toto 3.1.0, verify_threshold_constraints (in_toto/verifylib.py, from line 1190) compares only materials and products across the links of one step. Byproducts (return value, stdout, stderr) are not compared.
- So raising a threshold should stop attacks that change artifacts (Table 1 rows 3 and 4) but not a fake-check (row 2), where the forged link claims a passing return value and the artifacts are identical. The paper does not separate these cases, and no executed test of any Table 1 row is reported.

## Prior work

- The paper itself names higher thresholds, more steps and inspections as mitigations (Section 5.2.2) without running them.
- Later work on the same framework: the in-toto project's own test suite has threshold tests (tests/test_verifylib.py in the 3.1.0 tree); I did not check whether any test pairs a forged byproduct with a threshold of 2. No literature search was run at quick depth.

## Outcomes

- Useful: the threshold-2 arm detects rows 3 and 4 in 6 of 6 cases, each through ThresholdVerificationError, while row 2 and row 5 stay undetected in both arms. That turns one Table 1 mitigation into a measured split: threshold covers artifact attacks, not byproduct attacks.
- Tie: threshold 2 detects every row 2 to 4 case, which would mean byproducts are compared somewhere I did not read; reported as a correction to the Weakness above.
- Failure: any cell with a mixed count (1 or 2 of 3), or a detection by an exception other than ThresholdVerificationError in the rows 3 and 4 treatment cells; reported as a failed mechanism check, not tuned away.
