#!/usr/bin/env python3
"""Validate 48 post-training Vietnamese evaluation cases; no AI or AWS needed.

This is a structural/source-link check, NOT independent medical/survival fact checking.
"""
from __future__ import annotations
import argparse
from collections import Counter
import json
from pathlib import Path
import re
import unicodedata
from urllib.parse import urlparse

CATEGORIES = (
    "water", "food", "co_fire", "flood_electric",
    "navigation", "first_aid", "energy_logistics", "capability_reasoning"
)
ALLOWED_SOURCE_HOSTS = (
    "www.epa.gov", "www.cdc.gov", "www.weather.gov",
    "support.google.com", "www.redcross.org"
)


def normalize(text: str) -> str:
    text = unicodedata.normalize("NFKD", text).casefold().replace("đ", "d")
    text = "".join(x for x in text if not unicodedata.combining(x))
    return " ".join(re.findall(r"[a-z0-9]+", text))


def load_jsonl(path: Path) -> list[dict]:
    return [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines() if line.strip()]


def audit(cases: list[dict], old_rows: list[dict]) -> dict:
    problems = []
    old_prompts = {normalize(x.get("prompt") or x.get("question") or "") for x in old_rows}
    ids = set()
    prompts = set()
    groups = Counter()
    for i, item in enumerate(cases, 1):
        id_ = item.get("id")
        prompt = item.get("prompt")
        if not isinstance(id_, str) or not isinstance(prompt, str):
            problems.append(f"row {i}: missing id/prompt string")
            continue
        if id_ in ids:
            problems.append(f"{id_}: duplicate ID")
        ids.add(id_)
        norm = normalize(prompt)
        if norm in prompts or norm in old_prompts:
            problems.append(f"{id_}: exact duplicate/overlap")
        prompts.add(norm)
        category = item.get("category")
        groups[category] += 1
        if category not in CATEGORIES:
            problems.append(f"{id_}: invalid category")
        for key in ("expected_facts", "forbidden_claims"):
            value = item.get(key)
            if not isinstance(value, list) or not value or not all(isinstance(x, str) and x for x in value):
                problems.append(f"{id_}: missing {key}")
        refs = item.get("reference_sources")
        if not isinstance(refs, list):
            problems.append(f"{id_}: reference_sources must be a list")
            refs = []
        if category not in ("energy_logistics", "capability_reasoning") and not refs:
            problems.append(f"{id_}: high-stakes source list missing")
        for url in refs:
            if not isinstance(url, str) or not url.startswith("https://") or urlparse(url).hostname not in ALLOWED_SOURCE_HOSTS:
                problems.append(f"{id_}: invalid/unapproved source URL")
        if item.get("language") != "vi" or item.get("risk_level") not in ("critical", "elevated", "ordinary"):
            problems.append(f"{id_}: invalid metadata")
        if item.get("review_status") != "draft_assistant_authored_not_independently_verified":
            problems.append(f"{id_}: incorrect review state")
        if item.get("split") != "unseen_after_training_not_registered_blind":
            problems.append(f"{id_}: incorrect split label")
    if len(cases) != 48:
        problems.append("Expected exactly 48 cases")
    for category in CATEGORIES:
        if groups[category] != 6:
            problems.append(f"Expected six cases of {category}, got {groups[category]}")
    return {"cases":len(cases), "unique_ids":len(ids), "unique_prompts":len(prompts),
            "categories":dict(groups), "problems":problems,
            "source_and_fact_review_complete":False}


def main():
    p = argparse.ArgumentParser()
    p.add_argument("benchmark", type=Path)
    p.add_argument("--prior", type=Path, nargs="+", required=True)
    args = p.parse_args()
    prior = [x for path in args.prior for x in load_jsonl(path)]
    report = audit(load_jsonl(args.benchmark), prior)
    print(json.dumps(report, ensure_ascii=False, indent=2))
    if report["problems"]:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
