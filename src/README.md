# src

chain.py builds the local supply chain for each case: a fresh temporary directory, a toy Python source file, throwaway ed25519 keys, a layout, signed links for each step and a gzip tarball. It applies one Table 1 or Section 5.1 attack and calls in_toto_verify from the in-toto 3.1.0 wheel. It is sealed in results/freeze.json; do not edit it without a new seal and an amendment.
