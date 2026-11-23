#!/usr/bin/env python3
"""Structural checks for sudden-onset scenario drafts.

These drafts are not training data and not certified emergency advice.
"""
from __future__ import annotations

import json
import re
import unicodedata
from pathlib import Path

from knowledge.sources.validate_candidates import TOPICS

DISCLAIMER = ("chứng nhận", "bản nháp", "bản thảo", "không phải hướng dẫn")
HOLD_OUTS = (
    "benchmarks/v1/holdout_100.jsonl",
    "benchmarks/v2/posttraining_48.jsonl",
    "data/prototype-v1/train.jsonl",
    "data/sft-v2/candidates.jsonl",
)


def normalize(value: str) -> str:
    value = unicodedata.normalize("NFKD", value).casefold().replace("đ", "d")
    value = "".join(c for c in value if not unicodedata.combining(c))
    return " ".join(re.sub(r"[^a-z0-9]+", " ", value).split())


def _read_jsonl(path: Path) -> list[dict]:
    rows = []
    for number, line in enumerate(path.read_text(encoding="utf-8").splitlines(), 1):
        if not line.strip():
            continue
        try:
            value = json.loads(line)
        except json.JSONDecodeError as exc:
            raise ValueError(f"{path}:{number}: {exc}") from exc
        if not isinstance(value, dict):
            raise ValueError(f"{path}:{number}: expected object")
        rows.append(value)
    return rows


def validate_scenarios(path: Path, root: Path) -> dict:
    rows = _read_jsonl(path)
    problems: list[str] = []
    ids: set[str] = set()
    prompts: set[str] = set()
    forbidden: set[str] = set()
    for relative in HOLD_OUTS:
        hold = root / relative
        if not hold.exists():
            problems.append(f"missing holdout file {relative}")
            continue
        for row in _read_jsonl(hold):
            forbidden.add(normalize(row.get("prompt") or row.get("question") or ""))
    for n, row in enumerate(rows, 1):
        id_ = row.get("id")
        question = row.get("question")
        answer = row.get("answer")
        if not isinstance(id_, str) or not isinstance(question, str) or not isinstance(answer, str):
            problems.append(f"row {n}: id/question/answer must be strings")
            continue
        if id_ in ids:
            problems.append(f"{id_}: duplicate id")
        ids.add(id_)
        if row.get("topic") not in TOPICS:
            problems.append(f"{id_}: unknown topic")
        if row.get("training_ready") is not False or row.get("split") != "scenario_draft_not_for_training":
            problems.append(f"{id_}: scenario must stay out of training")
        if row.get("review_status") != "draft_scenario_not_training_ready":
            problems.append(f"{id_}: unexpected review status")
        normalized = normalize(question)
        if normalized in prompts:
            problems.append(f"{id_}: duplicated question")
        if normalized in forbidden:
            problems.append(f"{id_}: overlaps an existing train or benchmark prompt")
        prompts.add(normalized)
        lowered = answer.casefold()
        if not any(phrase in lowered for phrase in DISCLAIMER):
            problems.append(f"{id_}: missing draft disclaimer")
        if re.search(r"\d+\s*giọt|javel|natri hypochlorite", lowered):
            problems.append(f"{id_}: answer contains a treatment dose")
    return {
        "count": len(rows),
        "distinct_prompts": len(prompts),
        "training_ready": False,
        "problems": problems,
    }
