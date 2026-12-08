"""Accept an exported query card only if it matches the published data exactly.

Usage (from the package folder): python3 website/tools/check_export.py <card.json> [data.json]
The default data file is website/dist/data.json."""
import hashlib
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))


def check(card, data):
    problems = []
    body = {k: v for k, v in data.items() if k != "data_sha256"}
    if hashlib.sha256(json.dumps(body, sort_keys=True).encode()).hexdigest() != data["data_sha256"]:
        problems.append("data file does not match its own data_sha256")
    for key in ("schema", "package_version", "data_sha256"):
        if card.get(key) != data.get(key):
            problems.append(f"{key} differs from the published data")
    ids = {c["id"] for c in data["claims"]}
    if not card.get("claim_ids") or not set(card["claim_ids"]) <= ids:
        problems.append("claim_ids missing or not in the published claims")
    case = card.get("case", {})
    b, q = case.get("bin"), case.get("query")
    cases = data["cases"].get(b) if isinstance(b, str) else None
    if not cases or not isinstance(q, int) or not 1 <= q <= len(cases):
        problems.append("case bin or query number not in the published data")
        return problems
    ref = cases[q - 1]
    for key in ("lo", "hi", "truth", "ST", "PASS", "exact_share"):
        if case.get(key) != ref[key]:
            problems.append(f"case.{key} differs from the published data")
    if case.get("seeds") != data["seeds"]:
        problems.append("case.seeds differs from the published data")
    if card.get("bin_summary") != data["bins"][b]:
        problems.append("bin_summary differs from the published data")
    return problems


def main():
    card = json.load(open(sys.argv[1]))
    data_path = sys.argv[2] if len(sys.argv) > 2 else os.path.join(HERE, "..", "dist", "data.json")
    problems = check(card, json.load(open(data_path)))
    for p in problems:
        print("FAIL", p)
    print("export check", "FAIL" if problems else "PASS")
    sys.exit(1 if problems else 0)


if __name__ == "__main__":
    main()
