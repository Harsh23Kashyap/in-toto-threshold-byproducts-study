# Baseline fidelity: in-toto Section 5.1 detection on a local chain

Written 2026-12-01 before the baseline ran. The Verdict section is filled after the run.

## Reported

- Source: Torres-Arias et al., "in-toto: Providing farm-to-table guarantees for bits and bytes", USENIX Security 2019, Section 5.1 (page 9 to 10, read in full).
- Claim: with no key compromise, in-toto verification rejects (a) an attacker who interposes between two steps, (b) a counterfeit final product, (c) a product with a missing step or steps done out of order, and (d) a step performed by a party whose key the layout does not list.
- The paper gives this as design reasoning, not as an executed test. There is no number to match, only an ordering: every attack case is rejected and an honest chain is accepted.
- The authors release code (in-toto 3.1.0 on PyPI, commit c82fe5d) but no attack logs or outputs, so this baseline runs the smallest case set that shows the ordering instead of replaying released outputs.

## Ours

- Chain after the paper's Figure 1: three steps (tag, build, package) and one client inspection that matches the received tarball against the package step's product. One functionary key per step, threshold 1, every rule list ends in DISALLOW *.
- Throwaway ed25519 keys generated per case (securesystemslib 1.6.0 CryptoSigner); links are written with the in-toto Link and Metablock classes and hashed with in_toto.runlib.record_artifacts_as_dict instead of wrapping real build commands, because only the recorded hashes enter verification.
- Verification is in_toto.verifylib.in_toto_verify from in-toto 3.1.0, unmodified. A case counts as detected when it raises any exception.
- Development slice: 6 cases, the clean chain plus 5 attacks (interposition, counterfeit, missing step, reordered steps, unauthorized signer). Section 5.1 names 4 classes; "missing or reordered" is split into 2 cases.
- Differences from the paper: a toy Python source file stands in for a real project, there is no version control system and no real build tool, and no timing is recorded.

## Tolerance

- Exact match required: 5 of 5 attack cases detected and the clean chain accepted (0 of 1 false rejections).
- Any other count is a discrepancy: the case is kept with its log, the cause is traced in the code before the seal, and it is reported, not patched over.

## Verdict

Run 2026-12-01, actual local execution, attempt 1 of 1 (log results/logs/baseline-attempt1.log, per-case rows in results/baseline/progress.jsonl, totals in results/baseline/summary.json), run through the toolkit heavy lock.

| Case | Expected | Detected | Exception raised by in_toto_verify |
|---|---|---|---|
| clean | accepted | no | none |
| interposition | rejected | yes | RuleVerificationError |
| counterfeit | rejected | yes | RuleVerificationError |
| missing_step | rejected | yes | LinkNotFoundError |
| reordered | rejected | yes | RuleVerificationError |
| unauthorized_signer | rejected | yes | LinkNotFoundError |

- 5 of 5 attack cases detected, 0 of 1 clean chains rejected: within tolerance (exact match).
- The unauthorized signer is caught as a missing link (no link signed by a listed key), not as a bad signature, because in_toto_verify only loads links whose keyid the layout lists.
- Limitation next to the claim: 6 hand-built cases on one toy chain show the paper's ordering holds in in-toto 3.1.0; they do not test other layouts or real build tools.
