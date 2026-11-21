#!/usr/bin/env python3
"""Validate v2 candidate SFT data, reject duplicate/benchmark-leaking prompts.

This is a structural / arithmetic audit, NOT an expert factual audit.
Usage: python tools/validate_sft_v2.py data/sft-v2/candidates.jsonl --benchmark benchmarks/v1/holdout_100.jsonl --old-train data/prototype-v1/train.jsonl
"""
from __future__ import annotations

import argparse
import json
import re
import unicodedata
from collections import Counter
from pathlib import Path


def read_jsonl(path: Path) -> list[dict]:
    result = []
    for number, line in enumerate(path.read_text(encoding="utf-8").splitlines(), 1):
        if not line.strip():
            continue
        try:
            value = json.loads(line)
        except json.JSONDecodeError as exc:
            raise ValueError(f"{path}:{number}: {exc}") from exc
        if not isinstance(value, dict):
            raise ValueError(f"{path}:{number}: expected JSON object")
        result.append(value)
    return result


def normalize(value: str) -> str:
    value = unicodedata.normalize("NFKD", value).casefold().replace("đ", "d")
    value = "".join(c for c in value if not unicodedata.combining(c))
    return " ".join(re.sub(r"[^a-z0-9]+", " ", value).split())


def check_arithmetic(row: dict) -> bool:
    """Check exact arithmetic templated examples in candidate dataset."""
    q, answer = row["question"], row["answer"]
    if "đã dùng" in q:
        m = re.search(r"còn (\d+) chai.*đã dùng (\d+) chai.*tìm thêm (\d+) chai", q)
        if not m:
            return False
        a, b, c = map(int, m.groups())
        return f"= {a-b+c} chai" in answer
    if "tiêu thụ đều" in q:
        m = re.search(r"tiêu thụ đều (\d+) W.*pin danh định (\d+) Wh", q)
        if not m:
            return False
        w, wh = map(int, m.groups())
        return w > 0 and f"= {wh / w:g} giờ" in answer
    if "phân đều" in q:
        m = re.search(r"Có (\d+) pin sạc.*cho (\d+) người", q)
        if not m:
            return False
        n, people = map(int, m.groups())
        return people > 0 and n % people == 0 and f"= {n // people} chiếc" in answer
    return False


def audit(rows: list[dict], forbidden_prompts: list[dict]) -> dict:
    problems: list[str] = []
    ids: set[str] = set()
    prompts: set[str] = set()
    forbidden = {normalize(r.get("prompt") or r.get("question") or "") for r in forbidden_prompts}
    topics = Counter()
    statuses = Counter()
    for n, row in enumerate(rows, 1):
        id_ = row.get("id")
        q, a = row.get("question"), row.get("answer")
        if not isinstance(id_, str) or not isinstance(q, str) or not isinstance(a, str):
            problems.append(f"row {n}: id/question/answer must be strings")
            continue
        if not q.strip() or not a.strip():
            problems.append(f"row {n}: empty text")
        if id_ in ids:
            problems.append(f"row {n}: repeated ID {id_}")
        ids.add(id_)
        normalized = normalize(q)
        if normalized in prompts:
            problems.append(f"row {n}: duplicated prompt")
        if normalized in forbidden:
            problems.append(f"row {n}: exact normalized benchmark/prototype overlap")
        prompts.add(normalized)
        if row.get("split") != "candidate_train":
            problems.append(f"row {n}: unexpected split")
        topic = row.get("topic")
        topics[topic] += 1
        status = row.get("review_status")
        statuses[status] += 1
        if topic in ("water", "food", "co", "electric", "navigation") and not row.get("source_url"):
            problems.append(f"row {n}: safety/source-backed topic missing URL")
        if topic == "arithmetic" and not check_arithmetic(row):
            problems.append(f"row {n}: incorrect or unrecognized arithmetic")
        if status not in ("agent_source_topic_checked_needs_independent_review", "agent_authored_logic_needs_review", "arithmetic_programmatically_checked", "independently_reviewed"):
            problems.append(f"row {n}: unsupported review status")
    return {"count": len(rows), "distinct_ids": len(ids), "distinct_prompts": len(prompts), "topics": dict(topics), "review_status": dict(statuses), "problems": problems,
            "training_ready": not problems and all(r.get("review_status") == "independently_reviewed" for r in rows)}


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("candidates", type=Path)
    ap.add_argument("--benchmark", type=Path, required=True)
    ap.add_argument("--old-train", type=Path, required=True)
    opts = ap.parse_args()
    rows = read_jsonl(opts.candidates)
    forbidden = read_jsonl(opts.benchmark) + read_jsonl(opts.old_train)
    result = audit(rows, forbidden)
    print(json.dumps(result, ensure_ascii=False, indent=2))
    if result["problems"]:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
