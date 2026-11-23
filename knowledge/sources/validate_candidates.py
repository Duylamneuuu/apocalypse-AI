#!/usr/bin/env python3
"""K1.1: structural integrity and rights gate for offline reference candidates.

Does NOT fetch URLs, copy article text, certify legal permission, or fact-check
medical/survival guidance. A candidate is NOT an approved offline document.
"""
from __future__ import annotations

import argparse
import json
import re
from collections import Counter
from pathlib import Path
from urllib.parse import urlparse

TOPICS = frozenset({
    "water", "food", "first_aid", "fire_co", "electric_power",
    "weather_disasters", "shelter_temperature", "hygiene", "navigation",
    "communications", "supplies_planning", "vulnerable_people",
})
HOSTS = frozenset({
    "www.cdc.gov", "www.weather.gov", "www.gps.gov", "www.ready.gov",
    "www.fema.gov", "www.epa.gov", "www.fda.gov", "www.cpsc.gov",
    "www.noaa.gov", "www.usgs.gov", "www.energy.gov", "www.redcross.org",
    "vadp.gov.vn",
})
RIGHTS = frozenset({"NOT_CLEARED_PER_DOCUMENT", "CLEARED_PER_DOCUMENT", "LINK_ONLY"})


def validate(rows: list[dict]) -> dict:
    errors: list[str] = []
    ids: set[str] = set()
    topics = Counter()
    for n, row in enumerate(rows, 1):
        if not isinstance(row, dict):
            errors.append(f"row {n}: not an object")
            continue
        id_ = row.get("id")
        if not isinstance(id_, str) or not re.fullmatch(r"[A-Z][A-Z0-9-]{3,65}", id_):
            errors.append(f"row {n}: invalid id")
            continue
        if id_ in ids:
            errors.append(f"{id_}: duplicate ID")
        ids.add(id_)
        topic = row.get("topic")
        topics[topic] += 1
        if topic not in TOPICS:
            errors.append(f"{id_}: unknown topic")
        link = row.get("official_url")
        if not isinstance(link, str):
            errors.append(f"{id_}: missing source URL")
        else:
            u = urlparse(link)
            if u.scheme != "https" or u.hostname not in HOSTS or u.username or u.password:
                errors.append(f"{id_}: unapproved publisher URL")
        rights = row.get("rights_review")
        if rights not in RIGHTS:
            errors.append(f"{id_}: invalid rights_review")
        if not isinstance(row.get("title"), str) or not row["title"].strip():
            errors.append(f"{id_}: missing original title")
        if not isinstance(row.get("publisher"), str) or not row["publisher"].strip():
            errors.append(f"{id_}: missing publisher")
        if rights != "CLEARED_PER_DOCUMENT":
            if row.get("permissible_offline_copy") is not False or row.get("original_offline_file") is not None:
                errors.append(f"{id_}: uncleared source cannot be bundled offline")
            if row.get("translated_vi_file") is not None:
                errors.append(f"{id_}: uncleared source cannot be translated and bundled")
        else:
            if not row.get("rights_evidence_url") or not row.get("rights_verified_by"):
                errors.append(f"{id_}: missing exact rights evidence and reviewer")
            if row.get("permissible_offline_copy") is not True:
                errors.append(f"{id_}: cleared source needs explicit permissible copy")
        if row.get("source_fact_review") != "NOT_REVIEWED":
            if not row.get("fact_review_evidence"):
                errors.append(f"{id_}: review state without evidence")
    missing = sorted(TOPICS - set(topics))
    return {
        "candidates": len(rows), "unique_ids": len(ids),
        "topics_with_candidates": len(TOPICS) - len(missing),
        "missing_topics": missing,
        "offline_cleared_count": sum(x.get("rights_review") == "CLEARED_PER_DOCUMENT" for x in rows if isinstance(x, dict)),
        "factual_review_complete": False,
        "errors": errors,
    }


def main() -> None:
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("candidates", type=Path)
    args = p.parse_args()
    rows = [
        json.loads(line) for line in args.candidates.read_text(encoding="utf-8").splitlines()
        if line.strip()
    ]
    result = validate(rows)
    print(json.dumps(result, ensure_ascii=False, indent=2))
    if result["errors"]:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
