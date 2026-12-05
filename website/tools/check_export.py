"""Check a case-pair export from the site against the shipped data.json. Usage: python3 tools/check_export.py <export.json> [data.json]"""
import hashlib
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
DEFAULT_DATA = os.path.join(HERE, "..", "dist", "data.json")
FIELDS = ("row", "arm", "payload", "predicted", "detected", "exception")


def check(export, data):
    problems = []
    body = {k: v for k, v in data.items() if k != "data_sha256"}
    if hashlib.sha256(json.dumps(body, sort_keys=True).encode()).hexdigest() != data["data_sha256"]:
        problems.append("data.json does not match its own data_sha256")
    if export.get("schema") != 1:
        problems.append("schema is not 1")
    if export.get("data_sha256") != data["data_sha256"]:
        problems.append("data_sha256 does not match data.json")
    if export.get("package_version") != data["package_version"]:
        problems.append("package_version does not match data.json")
    known = {c["id"] for c in data["claims"]}
    ids = export.get("claim_ids") or []
    if not ids or any(i not in known for i in ids):
        problems.append("claim_ids missing or not in data.json")
    by_id = {c["id"]: c for c in data["cases"]}
    pair = export.get("cases") or []
    if len(pair) != 2:
        problems.append("expected 2 cases (one per arm)")
    for case in pair:
        src = by_id.get(case.get("id"))
        if src is None:
            problems.append(f"unknown case {case.get('id')}")
            continue
        for k in FIELDS:
            if case.get(k) != src[k]:
                problems.append(f"case {case['id']} field {k} differs from data.json")
    if len(pair) == 2 and {c.get("arm") for c in pair} != {"t1", "t2"}:
        problems.append("the two cases must be the t1 and t2 arms")
    if len(pair) == 2 and len({(c.get("row"), c.get("payload")) for c in pair}) != 1:
        problems.append("the two cases must share row and payload")
    return problems


def main():
    export = json.load(open(sys.argv[1]))
    data = json.load(open(sys.argv[2] if len(sys.argv) > 2 else DEFAULT_DATA))
    problems = check(export, data)
    for p in problems:
        print("FAIL", p)
    print("export check", "FAIL" if problems else "PASS")
    sys.exit(1 if problems else 0)


if __name__ == "__main__":
    main()
