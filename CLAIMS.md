# Claims

Every sentence and number that may appear on the site or in the email. Machine-readable copy: claims.json. Paper: Torres-Arias et al., USENIX Security 2019 (https://www.usenix.org/system/files/sec19-torres-arias.pdf).

## C1

With the build step's threshold raised to 2 and one honest second functionary, 6 of 6 cases in Table 1 rows 3 and 4 were detected.

- Label: actual local execution
- Evidence: results/extension/summary.json#/primary_t2_detected_rows3_4, results/extension/summary.json#/primary_t2_total_rows3_4
- Display values: 2, 6, 6, 3, 4

## C2

At threshold 1, with the same layout, rules, payloads and attacker actions, 0 of the 6 matching cases were detected.

- Label: actual local execution
- Evidence: results/extension-validation.json#/recomputed/control_t1_detected_rows3_4, results/extension-validation.json#/recomputed/control_denominator
- Display values: 1, 0, 6

## C3

Each of the 6 threshold-2 detections raised ThresholdVerificationError.

- Label: actual local execution
- Evidence: results/extension/summary.json#/mechanism_threshold_error_rows3_4
- Display values: 6, 2

## C4

An exact two-sided sign test on the 6 discordant pairs gives p = 0.031.

- Label: separately implemented local validation
- Evidence: results/extension-validation.json#/recomputed/sign_test_p_two_sided, results/extension-validation.json#/recomputed/discordant_pairs_t2_only
- Display values: 6, 0.031

## C5

All 10 of 10 cells (5 rows x 2 arms, 3 payloads each) came out as predicted in the sealed protocol.

- Label: actual local execution
- Evidence: results/extension-validation.json#/recomputed/cells_as_predicted, results/extension-validation.json#/recomputed/cells_total, results/freeze.json
- Display values: 10, 10, 5, 2, 3

## C6

Fake-check (row 2) was detected in 0 of 3 cases in both arms, because in 3.1.0 the threshold check compares materials and products only, not byproducts.

- Label: actual local execution
- Evidence: results/extension/summary.json#/cells/row2_fake_check|t1, results/extension/summary.json#/cells/row2_fake_check|t2, PROTOCOL.md
- Display values: 2, 0, 3, 3.1.0

## C7

Row 1 was detected in 3 of 3 cases in both arms, and row 5 (compromised layout key) in 0 of 3 in both arms.

- Label: actual local execution
- Evidence: results/extension/summary.json#/cells/row1_under_threshold|t1, results/extension/summary.json#/cells/row1_under_threshold|t2, results/extension/summary.json#/cells/row5_layout_key|t1, results/extension/summary.json#/cells/row5_layout_key|t2
- Display values: 1, 3, 5, 0

## C8

On the 4 Section 5.1 attack classes, 5 of 5 attack cases were detected and the clean chain was accepted.

- Label: actual local execution
- Evidence: results/baseline/summary.json#/attacks_detected, results/baseline/summary.json#/attacks_total, results/baseline/summary.json#/clean_rejected
- Display values: 4, 5.1, 5, 5

## C9

An independent validator passed 15 of 15 checks and rejected 8 of 8 planted corruptions.

- Label: separately implemented local validation
- Evidence: results/extension-validation.json#/checks, results/extension-validation.json#/corruption_tests
- Display values: 15, 15, 8, 8

## C10

A clean rerun gave the same detected flag and exception class for 30 of 30 extension cases and 6 of 6 baseline cases.

- Label: clean rerun
- Evidence: results/rerun.json#/extension_cases_identical, results/rerun.json#/baseline_cases_identical, results/rerun.json#/matched
- Display values: 30, 30, 6, 6

## C11

The evidence covers in-toto 3.1.0, one rule set and a toy 3-step chain; other versions, real build tools and the Table 3 incidents are untested.

- Label: actual local execution
- Evidence: PROTOCOL.md, environment/uv.lock
- Display values: 3.1.0, 3, 3

## C12

Inspection coverage, a rule-order audit and Table 3 sensitivity are proposed and unrun.

- Label: unrun
- Evidence: IDEAS.md
- Display values: 3

