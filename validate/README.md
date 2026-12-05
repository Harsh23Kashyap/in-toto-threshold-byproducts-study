# validate

validate_extension.py rechecks the saved outputs from PROTOCOL.md alone and imports nothing from src/ or scripts/. It uses only the Python standard library.

- With two arguments it checks any output pair and prints the result without writing: `python3 -B validate/validate_extension.py results/extension results/baseline`
- With no arguments it also checks the receipt and the seal, runs 8 planted corruptions and writes results/extension-validation.json (15 of 15 checks passed, 8 of 8 corruptions rejected on 2026-12-01).
