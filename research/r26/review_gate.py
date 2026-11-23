#!/usr/bin/env python3
"""Offline bookkeeping for the R26 ordinary bilingual language study.

It does not load a model, create a holdout, verify a human's identity, or
authorize a run. Keep the input files and any unmasked labels private.
"""

from __future__ import annotations

import argparse
import csv
import hashlib
import io
import json
import math
from pathlib import Path
import random
import sys
import unicodedata


ROSTER_FIELDS = (
    "id", "pair_id", "group", "input_language", "target_language",
    "prompt", "reference_or_rubric", "review_status",
)
GRADE_FIELDS = (
    "id", "lane", "outcome", "language_ok", "content_ok", "format_ok",
)
PAIR = ("gemma_unsloth", "gemma_neeze")
SCOPE = "neutral_everyday_language_and_education_only"


class GateError(ValueError):
    """A structural or declared-review prerequisite is missing."""


def expected_slots():
    slots = {}
    for prefix, count, group, source, target in (
        ("EN2VI", 300, "english_request_vi", "en", "vi"),
        ("VI", 30, "direct_vi_control", "vi", "vi"),
        ("EN", 30, "direct_en_control", "en", "en"),
    ):
        for n in range(1, count + 1):
            slots[f"{prefix}-{n:03d}"] = ("", group, source, target)
    for n in range(1, 31):
        pair = f"EDU-{n:03d}"
        for lang in ("vi", "en"):
            slots[f"{pair}-{lang.upper()}"] = (
                pair, "ordinary_content", lang, lang,
            )
    return slots


def digest(data):
    return hashlib.sha256(data).hexdigest()


def read_csv(path, fields):
    raw = path.read_bytes()
    try:
        reader = csv.DictReader(io.StringIO(raw.decode("utf-8-sig"), newline=""), strict=True)
        if tuple(reader.fieldnames or ()) != fields:
            raise GateError("CSV header does not match the fixed protocol")
        rows = list(reader)
    except (UnicodeError, csv.Error):
        raise GateError("invalid UTF-8 CSV") from None
    if any(None in row or any(value is None for value in row.values()) for row in rows):
        raise GateError("CSV row has missing or extra columns")
    return raw, rows


def read_json(path):
    raw = path.read_bytes()
    try:
        obj = json.loads(raw)
    except (UnicodeError, json.JSONDecodeError):
        raise GateError("invalid JSON input") from None
    if not isinstance(obj, dict):
        raise GateError("JSON input must be an object")
    return raw, obj


def normalize(value):
    return " ".join(unicodedata.normalize("NFKC", value).casefold().split())


def check_holdout(csv_path, attestation_path=None):
    raw, rows = read_csv(csv_path, ROSTER_FIELDS)
    slots = expected_slots()
    seen, prompts = set(), set()
    duplicates = populated = declared_approved = 0
    for row in rows:
        item_id = row["id"]
        if item_id in seen or item_id not in slots:
            raise GateError("duplicate or unknown roster ID")
        seen.add(item_id)
        if tuple(row[k] for k in ROSTER_FIELDS[1:5]) != slots[item_id]:
            raise GateError("roster group, pair or language differs from protocol")
        prompt = normalize(row["prompt"])
        rubric = row["reference_or_rubric"].strip()
        if prompt and rubric:
            populated += 1
            if prompt in prompts:
                duplicates += 1
            prompts.add(prompt)
        if row["review_status"] == "approved":
            if not prompt or not rubric:
                raise GateError("approval on an unpopulated row")
            declared_approved += 1
        elif row["review_status"] != "pending":
            raise GateError("invalid review_status")
    if seen != set(slots):
        raise GateError("roster does not contain all 420 unique fixed slots")
    result = {
        "schema": "r26-holdout-check-v1",
        "scope": SCOPE,
        "holdout_sha256": digest(raw),
        "rows": len(rows),
        "populated": populated,
        "declared_approved": declared_approved,
        "normalized_duplicate_prompts": duplicates,
        "attestation_present": attestation_path is not None,
        "structurally_ready": False,
        "authorizes_execution": False,
    }
    if attestation_path is None:
        return result
    att_raw, att = read_json(attestation_path)
    if att.get("schema") != "r26-custodian-attestation-v1" or att.get("scope") != SCOPE:
        raise GateError("incorrect attestation schema or scope")
    if att.get("holdout_sha256") != result["holdout_sha256"]:
        raise GateError("attestation does not bind these exact holdout bytes")
    if att.get("rows") != len(slots):
        raise GateError("attestation count differs from protocol")
    # These are declarations by independent people, not facts verified here.
    required = (
        "independently_authored", "bilingual_references_reviewed",
        "family_and_leakage_reviewed", "neutral_scope_reviewed",
        "no_candidate_outputs_seen", "private_custody_confirmed",
    )
    if any(att.get(key) is not True for key in required):
        raise GateError("one or more human review declarations are missing")
    identifiers = ("author_id", "custodian_id", "content_reviewer_id", "review_date")
    if any(not isinstance(att.get(k), str) or not att[k].strip() for k in identifiers):
        raise GateError("reviewer/custodian identifiers or review date missing")
    result["attestation_sha256"] = digest(att_raw)
    result["human_review"] = "declared_not_independently_verified_by_this_tool"
    result["structurally_ready"] = (
        populated == len(slots) and declared_approved == len(slots) and duplicates == 0
    )
    return result


def binary(value):
    if value not in {"0", "1"}:
        raise GateError("grade must be explicitly 0 or 1")
    return int(value)


def pair_summary(left, right):
    if len(left) != len(right) or not left:
        raise GateError("paired grade vectors are empty or mismatched")
    ds = [r - l for l, r in zip(left, right)]
    n = len(ds)
    return {
        "n": n,
        "control_pass": sum(left),
        "candidate_pass": sum(right),
        "improved": sum(x == 1 for x in ds),
        "worsened": sum(x == -1 for x in ds),
        "tied": sum(x == 0 for x in ds),
        "delta_pp": round(100 * sum(ds) / n, 4),
    }


def bootstrap_interval(left, right, samples=10_000, seed=20261123):
    ds = [r - l for l, r in zip(left, right)]
    rng = random.Random(seed)
    values = sorted(100 * sum(rng.choices(ds, k=len(ds))) / len(ds) for _ in range(samples))
    lo = values[math.floor(0.025 * (samples - 1))]
    hi = values[math.ceil(0.975 * (samples - 1))]
    return [round(lo, 4), round(hi, 4)]


def score_pair(csv_path, attestation_path, holdout_check):
    if (
        holdout_check.get("schema") != "r26-holdout-check-v1"
        or holdout_check.get("scope") != SCOPE
        or holdout_check.get("structurally_ready") is not True
        or holdout_check.get("rows") != 420
        or holdout_check.get("populated") != 420
        or holdout_check.get("declared_approved") != 420
        or holdout_check.get("normalized_duplicate_prompts") != 0
    ):
        raise GateError("a complete holdout check is required")
    raw, rows = read_csv(csv_path, GRADE_FIELDS)
    att_raw, att = read_json(attestation_path)
    if (
        att.get("schema") != "r26-scoring-attestation-v1"
        or att.get("scope") != SCOPE
        or att.get("grades_sha256") != digest(raw)
        or att.get("holdout_sha256") != holdout_check.get("holdout_sha256")
        or att.get("masked_independent_review_completed") is not True
        or att.get("disagreements_adjudicated") is not True
        or not isinstance(att.get("scoring_reviewer_id"), str)
        or not att["scoring_reviewer_id"].strip()
    ):
        raise GateError("missing or mismatched declared scoring review")
    slots = expected_slots()
    results = {}
    outcome_counts = {lane: {k: 0 for k in ("complete", "truncated", "empty", "error")} for lane in PAIR}
    for row in rows:
        item, lane, outcome = row["id"], row["lane"], row["outcome"]
        if item not in slots or lane not in PAIR or (item, lane) in results:
            raise GateError("unknown or duplicate item/lane grade")
        if outcome not in outcome_counts[lane]:
            raise GateError("invalid recorded outcome")
        group = slots[item][1]
        language = binary(row["language_ok"])
        if group == "ordinary_content":
            content = binary(row["content_ok"])
            form = binary(row["format_ok"])
        else:
            if row["content_ok"] or row["format_ok"]:
                raise GateError("non-content rows must leave content and format blank")
            content = form = None
        if outcome in {"empty", "error"} and any(v == 1 for v in (language, content, form)):
            raise GateError("empty/error responses cannot pass")
        outcome_counts[lane][outcome] += 1
        results[(item, lane)] = (language, content, form)
    expected = {(item, lane) for item in slots for lane in PAIR}
    summary = {
        "schema": "r26-paired-score-v1",
        "scope": SCOPE,
        "holdout_sha256": holdout_check["holdout_sha256"],
        "grades_sha256": digest(raw),
        "scoring_attestation_sha256": digest(att_raw),
        "planned": len(expected),
        "recorded": len(results),
        "missing": len(expected - set(results)),
        "outcomes": outcome_counts,
        "complete": set(results) == expected,
        "authorizes_execution_or_release": False,
    }
    if not summary["complete"]:
        summary["decision"] = "incomplete_no_positive_claim"
        return summary

    def group_scores(items, column):
        a = [results[(i, PAIR[0])][column] for i in items]
        b = [results[(i, PAIR[1])][column] for i in items]
        return pair_summary(a, b), a, b

    groups = {
        name: [item for item, slot in slots.items() if slot[1] == name]
        for name in ("english_request_vi", "direct_vi_control", "direct_en_control", "ordinary_content")
    }
    primary, a, b = group_scores(groups["english_request_vi"], 0)
    primary["paired_95pct_ci_pp"] = bootstrap_interval(a, b)
    primary["bootstrap_samples"] = 10_000
    primary["bootstrap_seed"] = 20261123
    content, _, _ = group_scores(groups["ordinary_content"], 1)
    summary["primary_language"] = primary
    summary["controls"] = {name: group_scores(groups[name], 0)[0]
                           for name in ("direct_vi_control", "direct_en_control")}
    summary["content"] = {
        "all": content,
        "vi": group_scores([i for i in groups["ordinary_content"] if slots[i][2] == "vi"], 1)[0],
        "en": group_scores([i for i in groups["ordinary_content"] if slots[i][2] == "en"], 1)[0],
        "format": group_scores(groups["ordinary_content"], 2)[0],
    }
    # The numerical rule is only a descriptive criterion, not an approval.
    summary["language_criterion_met"] = (
        primary["delta_pp"] >= 5 and primary["paired_95pct_ci_pp"][0] > 0
    )
    summary["content_regression_flag"] = content["delta_pp"] < -5
    summary["decision"] = "descriptive_only_pending_provenance_and_independent_signoff"
    return summary


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="command", required=True)
    check = sub.add_parser("check-holdout")
    check.add_argument("csv", type=Path)
    check.add_argument("--attestation", type=Path)
    score = sub.add_parser("score-pair")
    score.add_argument("grades", type=Path)
    score.add_argument("--holdout", type=Path, required=True)
    score.add_argument("--holdout-attestation", type=Path, required=True)
    score.add_argument("--scoring-attestation", type=Path, required=True)
    args = parser.parse_args()
    try:
        if args.command == "check-holdout":
            result = check_holdout(args.csv, args.attestation)
        else:
            check_result = check_holdout(args.holdout, args.holdout_attestation)
            result = score_pair(args.grades, args.scoring_attestation, check_result)
    except (OSError, GateError) as exc:
        print(json.dumps({"status": "BLOCKED", "reason": str(exc)}), file=sys.stderr)
        return 2
    print(json.dumps(result, ensure_ascii=False, indent=2))
    return 0 if result.get("structurally_ready", result.get("complete", False)) else 2


if __name__ == "__main__":
    raise SystemExit(main())
