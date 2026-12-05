"""Write public/data.json from validated results only. Fails if a validation did not pass or its input hash changed."""
import hashlib
import json
import os

PKG = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
OUT = os.path.join(os.path.dirname(__file__), "..", "public", "data.json")


def sha256(path):
    return hashlib.sha256(open(path, "rb").read()).hexdigest()


def jsonl(rel):
    return [json.loads(line) for line in open(os.path.join(PKG, rel)) if line.strip()]


def load(rel):
    return json.load(open(os.path.join(PKG, rel)))


def build():
    validations = [f for f in os.listdir(os.path.join(PKG, "results")) if f.endswith("-validation.json")]
    assert validations, "no validation results"
    for name in validations:
        rec = load(os.path.join("results", name))
        assert rec["passed"] is True, f"{name} did not pass"
        for rel, digest in rec["inputs"].items():
            assert sha256(os.path.join(PKG, rel)) == digest, f"{rel} changed after {name}"
    rerun = load("results/rerun.json")
    assert rerun["matched"] is True, "clean rerun did not match"

    claims = load("claims.json")["claims"]
    rerun_ext = {(r["row"], r["arm"], r["payload"]): r for r in jsonl("results/rerun/extension/progress.jsonl")}
    rerun_base = {r["case"]: r for r in jsonl("results/rerun/baseline/progress.jsonl")}
    cases = []
    for r in jsonl("results/extension/progress.jsonl"):
        again = rerun_ext[(r["row"], r["arm"], r["payload"])]
        cases.append({
            "id": f"{r['row']}|{r['arm']}|{r['payload']}", "row": r["row"], "arm": r["arm"], "payload": r["payload"],
            "predicted": r["predicted"], "detected": r["detected"], "exception": r["exception"],
            "rerun_same": again["detected"] == r["detected"] and again["exception"] == r["exception"],
        })
    baseline = []
    for r in jsonl("results/baseline/progress.jsonl"):
        again = rerun_base[r["case"]]
        baseline.append({
            "case": r["case"], "expected_detected": r["expected_detected"], "detected": r["detected"], "exception": r["exception"],
            "rerun_same": again["detected"] == r["detected"] and again["exception"] == r["exception"],
        })
    cells = load("results/extension/summary.json")["cells"]
    data = {
        "schema": 1, "package_version": "1.0.0",
        "claims": [{k: c[k] for k in ("id", "text", "display_values")} for c in claims],
        "cases": cases, "baseline": baseline,
        "cells": {k: {"detected": v["detected"], "n": v["n"], "predicted": v["predicted"]} for k, v in cells.items()},
    }
    body = json.dumps(data, sort_keys=True)
    data["data_sha256"] = hashlib.sha256(body.encode()).hexdigest()
    return data


def main():
    data = build()
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    with open(OUT, "w") as f:
        json.dump(data, f, indent=1)
    print("wrote", os.path.relpath(OUT, PKG), len(data["cases"]), "cases", len(data["baseline"]), "baseline cases")


if __name__ == "__main__":
    main()
