"""Tests for the chain helpers and the runner guards. None of them runs a Table 1 case."""
import json
import os
import sys

import pytest

PKG = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(PKG, "src"))
sys.path.insert(0, os.path.join(PKG, "scripts"))

import chain  # noqa: E402
import run_baseline  # noqa: E402
import run_extension  # noqa: E402


def test_clean_chain_verifies():
    assert chain.run_in_tmp(chain.case_clean) == {"detected": False, "exception": None}


def test_interposition_detected():
    assert chain.run_in_tmp(chain.case_interposition)["detected"] is True


def test_cohort_shape():
    cohort = chain.extension_cohort()
    assert len(cohort) == 30
    assert len(set(cohort)) == 30
    assert {(r, a) for r, a, _ in cohort} == set(chain.PREDICTED)


def test_extension_refuses_without_seal(tmp_path):
    assert run_extension.preflight(pkg=str(tmp_path)) == ["no seal at results/freeze.json"]


def test_extension_refuses_changed_file(tmp_path):
    (tmp_path / "results").mkdir()
    (tmp_path / "a.txt").write_text("one")
    (tmp_path / "results" / "freeze.json").write_text(json.dumps({"files": {"a.txt": "0" * 64}}))
    assert run_extension.preflight(pkg=str(tmp_path)) == ["changed: a.txt"]


def test_extension_refuses_existing_output(tmp_path):
    (tmp_path / "results").mkdir()
    (tmp_path / "results" / "freeze.json").write_text(json.dumps({"files": {}}))
    out = tmp_path / "out"
    out.mkdir()
    assert run_extension.preflight(pkg=str(tmp_path), out_dir=str(out)) == [f"output exists: {out}"]


def test_baseline_refuses_existing_output(tmp_path):
    with pytest.raises(SystemExit):
        run_baseline.main(out_dir=str(tmp_path))


def test_summarise_flags_mixed_cell():
    rows = [{"row": "row4_product_modification", "arm": "t2", "predicted": True, "detected": d,
             "exception": "ThresholdVerificationError" if d else None} for d in (True, False, True)]
    s = run_extension.summarise(rows)
    assert s["cells"]["row4_product_modification|t2"]["status"] == "inconclusive"
    assert s["primary_t2_detected_rows3_4"] == 2
    assert s["mechanism_threshold_error_rows3_4"] == 2
