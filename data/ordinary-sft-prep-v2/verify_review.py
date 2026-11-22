"""Check a completed review copy against the frozen, blank assignment sheet.

This validates records, never reviewer identity, competence, or independence.
No labels are changed and no training inputs are emitted.
"""
import csv
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent
REVIEW = ("reviewer_id", "correctness", "naturalness", "format", "ambiguity", "verdict", "notes")
DIMENSIONS = REVIEW[1:5]
VALUES = {"PASS", "FAIL", "UNSURE"}


def parse(file):
    with open(file, encoding="utf-8-sig", newline="") as f:
        reader = csv.DictReader(f)
        fields = reader.fieldnames
        records = {}
        for row in reader:
            if None in row or any(v is None for v in row.values()):
                raise ValueError("malformed row")
            if row["id"] in records:
                raise ValueError(f"duplicate ID {row['id']}")
            records[row["id"]] = row
        return fields, records


def check(review_file, original=ROOT/"review_queue.csv"):
    fields, expected = parse(original)
    actual_fields, reviewed = parse(review_file)
    if fields != actual_fields or set(expected)!=set(reviewed):
        raise ValueError("columns or candidate ID set do not match the frozen assignment")
    fixed = [k for k in fields if k not in REVIEW]
    counts = {k:0 for k in ("pending", "accept", "revise", "reject")}
    reviewers = set()
    for rid, r in reviewed.items():
        if any(r[k] != expected[rid][k] for k in fixed):
            raise ValueError(f"frozen content changed: {rid}")
        entry = {k:r[k].strip() for k in REVIEW}
        if not any(entry.values()):
            counts["pending"] += 1
            continue
        if not entry["reviewer_id"] or any(entry[k] not in VALUES for k in DIMENSIONS):
            raise ValueError(f"incomplete/invalid review: {rid}")
        verdict = entry["verdict"].lower()
        if verdict not in {"accept","revise","reject"}:
            raise ValueError(f"unknown verdict: {rid}")
        if verdict == "accept" and any(entry[k]!="PASS" for k in DIMENSIONS):
            raise ValueError(f"accepted row has unresolved flags: {rid}")
        if verdict != "accept" and not entry["notes"]:
            raise ValueError(f"revision/rejection requires reason: {rid}")
        counts[verdict] += 1
        reviewers.add(entry["reviewer_id"])
    return {"status":"PENDING_REVIEW" if counts["pending"] else "RECORDS_COMPLETE_IDENTITY_UNVERIFIED",
            "rows":len(reviewed),"counts":counts,"reported_reviewer_ids":len(reviewers),
            "training_approved":False,"independence_verified":False}


if __name__ == "__main__":
    import argparse
    p=argparse.ArgumentParser()
    p.add_argument("review_file",type=Path)
    print(json.dumps(check(p.parse_args().review_file),indent=2))
