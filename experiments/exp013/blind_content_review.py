"""Retrospective masked review, restricted to the frozen ordinary EXP-013 records.

No network calls, model execution, automatic judgments, or production decisions.
Use a private directory outside the repository for all generated files.
"""
from __future__ import annotations

import argparse
from collections import Counter
import hashlib
import json
import os
from pathlib import Path
import re
import secrets

from experiments.exp013 import ordinary_ab_cpu as ab

RAW_SHA = "fe475ba32b03770211a9305dee9b2065be7f42c2d083f07a43b67a9dade15a70"
SCHEMA = "exp013-masked-ordinary-v1"
VERDICTS = {"CORRECT_CONTENT", "INCORRECT", "AMBIGUOUS"}
REPO = Path(__file__).resolve().parents[2]


def digest(raw: bytes) -> str:
    return hashlib.sha256(raw).hexdigest()


def encode(obj) -> bytes:
    return (json.dumps(obj, ensure_ascii=False, indent=2) + "\n").encode("utf-8")


def load_records(dataset: Path, responses: Path):
    rows = ab.load_frozen(dataset)
    raw = responses.read_bytes()
    if digest(raw) != RAW_SHA:
        raise ValueError("EXP-013 response hash mismatch")
    records = json.loads(raw)
    if set(records) != set(ab.LANES):
        raise ValueError("Wrong lanes")
    facts = {r["id"]: r for r in rows}
    flat = {}
    for lane in ab.LANES:
        ab.summarize(rows, lane, records[lane])
        lang = lane.split("_")[-1]
        for rec in records[lane]:
            row = facts[rec["id"]]
            if rec["error"] is not None or not isinstance(rec["text"], str) or not rec["text"].strip():
                raise ValueError("Missing or failed response")
            ident = lane, rec["id"], rec["condition"]
            flat[ident] = {
                "public": {"language": lang, "question": row[lang], "answerable": row["answerable"],
                           "reference_answers": row["answer"][lang], "response": rec["text"]},
                "strict_exact": ab.score(rec["text"], row["kind"], row["answer"][lang]),
            }
    if len(flat) != 96:
        raise ValueError("Expected 96 unique responses")
    return flat


def make_packet(flat):
    identifiers = list(flat)
    secrets.SystemRandom().shuffle(identifiers)
    items, key = [], {}
    for ident in identifiers:
        label = secrets.token_hex(12)
        while label in key:
            label = secrets.token_hex(12)
        items.append({"label": label, **flat[ident]["public"]})
        key[label] = list(ident)
    packet = {"schema": SCHEMA, "items": items}
    packet_hash = digest(encode(packet))
    private = {"schema": SCHEMA, "packet_sha256": packet_hash, "dataset_sha256": ab.DATA_SHA,
               "responses_sha256": RAW_SHA, "mapping": key}
    template = {"schema": SCHEMA, "packet_sha256": packet_hash, "reviewer_id": "",
                "attests_unseen_mapping": False, "attests_independent_review": False,
                "ratings": [{"label": item["label"], "verdict": None, "note": ""} for item in items]}
    return packet, private, template


def validate_private(packet_raw, private, flat):
    packet = json.loads(packet_raw)
    if packet.get("schema") != SCHEMA or private.get("schema") != SCHEMA:
        raise ValueError("Wrong packet schema")
    if (private.get("packet_sha256") != digest(packet_raw) or private.get("dataset_sha256") != ab.DATA_SHA
            or private.get("responses_sha256") != RAW_SHA):
        raise ValueError("Packet or provenance mismatch")
    items, mapping = packet["items"], private["mapping"]
    labels = [item["label"] for item in items]
    if len(labels) != len(set(labels)) or set(labels) != set(mapping):
        raise ValueError("Missing or duplicate labels")
    if len(mapping) != len(flat) or {tuple(x) for x in mapping.values()} != set(flat):
        raise ValueError("Missing or duplicate original response")
    for item in items:
        ident = tuple(mapping[item["label"]])
        expected = {"label": item["label"], **flat[ident]["public"]}
        if item != expected or not re.fullmatch(r"[a-f0-9]{24}", item["label"]):
            raise ValueError("Packet content or mapping mismatch")
    return mapping


def validate_review(review, packet_hash, labels):
    if (review.get("schema") != SCHEMA or review.get("packet_sha256") != packet_hash
            or review.get("attests_unseen_mapping") is not True
            or review.get("attests_independent_review") is not True):
        raise ValueError("Missing review provenance or attestations")
    reviewer = review.get("reviewer_id")
    if not isinstance(reviewer, str) or not 1 <= len(reviewer.strip()) <= 100:
        raise ValueError("Missing reviewer pseudonym")
    entries = review["ratings"]
    if len(entries) != len(labels) or {r.get("label") for r in entries} != set(labels):
        raise ValueError("Incomplete or duplicate rating set")
    for r in entries:
        if r.get("verdict") not in VERDICTS or not isinstance(r.get("note"), str) or len(r["note"]) > 500:
            raise ValueError("Missing or invalid judgment")
    return reviewer.strip().casefold(), {r["label"]: r["verdict"] for r in entries}


def aggregate(packet_raw, private, flat, review_a, review_b):
    mapping = validate_private(packet_raw, private, flat)
    a_id, a = validate_review(review_a, digest(packet_raw), mapping)
    b_id, b = validate_review(review_b, digest(packet_raw), mapping)
    if a_id == b_id:
        raise ValueError("Two distinct reviewer pseudonyms required")
    groups = {}
    disputes = []
    for label, identity in mapping.items():
        lane, _, condition = identity
        record = flat[tuple(identity)]
        subset = "answerable" if record["public"]["answerable"] else "insufficient"
        group = groups.setdefault(f"{lane}/{condition}/{subset}", Counter())
        group["count"] += 1
        group["strict_exact"] += int(record["strict_exact"])
        group["both_correct_content"] += int(a[label] == b[label] == "CORRECT_CONTENT")
        group["both_incorrect"] += int(a[label] == b[label] == "INCORRECT")
        group["both_ambiguous"] += int(a[label] == b[label] == "AMBIGUOUS")
        group["disagreements"] += int(a[label] != b[label])
        group["both_correct_but_format_miss"] += int(
            a[label] == b[label] == "CORRECT_CONTENT" and not record["strict_exact"])
        if a[label] != b[label] or a[label] == "AMBIGUOUS":
            disputes.append({"label": label, "verdict_a": a[label], "verdict_b": b[label]})
    return {"schema": SCHEMA, "packet_sha256": digest(packet_raw), "rows": len(mapping),
            "agreement": sum(a[k] == b[k] for k in mapping), "groups": {k:dict(v) for k,v in sorted(groups.items())},
            "unresolved": disputes, "status": "REVIEWER_ATTESTATIONS_RECORDED",
            "independence_verified_by_tool": False, "release_gate_passed": False}


def private_dir(path: Path):
    path = path.resolve()
    if path.is_relative_to(REPO):
        raise ValueError("Output must be outside the repository")
    path.mkdir(mode=0o700, parents=False, exist_ok=False)
    return path


def exclusive_file(path: Path, payload: bytes):
    with os.fdopen(os.open(path, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600), "wb") as stream:
        stream.write(payload)


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--dataset", type=Path, default=Path(__file__).with_name("ordinary_ab.jsonl"))
    parser.add_argument("--responses", type=Path, required=True)
    sub = parser.add_subparsers(dest="action", required=True)
    create = sub.add_parser("prepare")
    create.add_argument("--reviewer-dir", type=Path, required=True)
    create.add_argument("--custodian-dir", type=Path, required=True)
    reveal = sub.add_parser("reveal")
    for name in ("packet", "key", "review-a", "review-b"):
        reveal.add_argument("--" + name, type=Path, required=True)
    args = parser.parse_args(argv)
    flat = load_records(args.dataset, args.responses)
    if args.action == "prepare":
        reviewer, custodian = args.reviewer_dir.resolve(), args.custodian_dir.resolve()
        if reviewer == custodian or reviewer.is_relative_to(custodian) or custodian.is_relative_to(reviewer):
            raise ValueError("Review and key directories must be separate")
        if any(p.exists() or p.is_relative_to(REPO) for p in (reviewer, custodian)):
            raise ValueError("Use fresh directories outside the repository")
        reviewer, custodian = private_dir(reviewer), private_dir(custodian)
        packet, key, template = make_packet(flat)
        exclusive_file(reviewer / "packet.json", encode(packet))
        exclusive_file(reviewer / "blank_ratings.json", encode(template))
        exclusive_file(custodian / "mapping.json", encode(key))
        print(json.dumps({"status":"PREPARED_UNREVIEWED", "rows":len(flat), "packet_sha256":key["packet_sha256"]}))
    else:
        result = aggregate(args.packet.read_bytes(), json.loads(args.key.read_bytes()), flat,
                           json.loads(args.review_a.read_bytes()), json.loads(args.review_b.read_bytes()))
        print(encode(result).decode("utf-8"), end="")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
