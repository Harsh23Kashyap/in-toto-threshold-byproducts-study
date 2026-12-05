# Findings: a step threshold in in-toto 3.1.0 stops artifact attacks from Table 1, not fake-check

Paper: Torres-Arias, Afzali, Kuppusamy, Curtmola and Cappos, "in-toto: Providing farm-to-table guarantees for bits and bytes", USENIX Security 2019. Verifier: in_toto_verify from the in-toto 3.1.0 wheel (Apache-2.0). All data is synthetic and local.

## Primary result

With the compromised build step's threshold raised to 2 and one honest second functionary, 6 of 6 cases in Table 1 rows 3 (unintended retention) and 4 (product modification) were detected (actual local execution). Each of the 6 detections raised ThresholdVerificationError, which is the mechanism the protocol named in advance.

## Control

With the same layout, rules, payloads and attacker actions at threshold 1, the configuration Table 1 describes, 0 of the 6 matching cases were detected. All 6 pairs differ in the predicted direction. An exact two-sided sign test on the 6 discordant pairs gives p = 0.031, which matches the minimum the protocol set before the run (6 of 6 discordant pairs).

## Other cells

All 10 of 10 cells (5 rows x 2 arms, 3 payloads each) came out as predicted in the sealed protocol:

- Row 1 (fewer keys than the threshold): detected in 3 of 3 cases in both arms, through LinkNotFoundError at threshold 1 and ThresholdVerificationError at threshold 2.
- Row 2 (fake-check): detected in 0 of 3 cases in both arms. The forged test link claims return value 0 while the honest link records 1, and the threshold check still passes. In 3.1.0, verify_threshold_constraints compares materials and products only, not byproducts.
- Row 5 (compromised layout key): detected in 0 of 3 cases in both arms, as Table 1 expects.

Baseline, run before the seal on the 4 Section 5.1 attack classes: 5 of 5 attack cases detected and the clean chain accepted (0 of 1 rejected).

## Checks on the result

- An independent validator that imports nothing from the producer code passed 15 of 15 checks and rejected 8 of 8 planted corruptions (separately implemented local validation).
- A clean rerun in the same locked environment gave the same detected flag and exception class for 30 of 30 extension cases and 6 of 6 baseline cases (clean rerun).

## What failed

Nothing in the sealed plan failed. There were no amendments, no runner crashes and no mixed cells (1 or 2 of 3).

## Limits

- The evidence covers one in-toto version (3.1.0), one rule set and a toy 3-step chain with throwaway keys. It does not cover other versions, real build tools, sublayouts or the Table 3 incidents.
- I built the Table 1 rows from the paper's text. A different construction of the same row could behave differently.
- The verifier is deterministic, so the 3 payloads per cell are distinct inputs, not samples. The p value describes the 6 constructed pairs and says nothing about attacks in general.
- Row 2 at threshold 2 could be caught by an inspection or a rule that hashes the test output as a product. This study did not test either.
- The paper gives threshold as a mitigation without saying which link fields it compares. This result narrows that mitigation for 3.1.0 and does not contradict any measured result in the paper.

## Unrun

- IDEAS.md candidates 2 to 4 (inspection coverage, rule-order audit, Table 3 sensitivity): proposed, no command written.
- A fresh environment build from uv.lock followed by a rerun (the clean rerun reused the existing .venv): `cd ./environment && uv sync --frozen`, then the PROTOCOL.md runner command into a new results directory.
- Other in-toto versions and a novelty search: not attempted at quick depth.
