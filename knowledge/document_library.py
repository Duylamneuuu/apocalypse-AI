#!/usr/bin/env python3
"""K1.2–K1.4: offline original-source corpus, rights/review gated.

Only documents with explicit per-document rights and a separately evidenced
source review can enter this *research prototype* search index. A manifest
record is not itself proof that a publisher granted permission or a medical
professional reviewed it: human approval and legal review remain mandatory.

No cloud, downloads, full-PDF copying or web requests occur in this module.
If no approved corpus has been provided, the library is deliberately EMPTY.
"""
from __future__ import annotations

import hashlib
import json
from pathlib import Path
import re
from urllib.parse import urlsplit

from knowledge.retriever import BM25Retriever

ID_PATTERN = re.compile(r"^[A-Za-z0-9][A-Za-z0-9_.:-]{2,99}$")
ALLOWED_TOPICS = frozenset({
    "water", "food", "first_aid", "fire_co", "electric_power",
    "weather_disasters", "shelter_temperature", "hygiene", "navigation",
    "communications", "supplies_planning", "vulnerable_people",
})
MANIFEST = "manifest.jsonl"
PASSAGES = "passages.jsonl"


def sha256_text(text: str) -> str:
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def read_jsonl(path: Path) -> list[dict]:
    if path.stat().st_size > 20_000_000:
        raise ValueError(f"Corpus metadata exceeds 20 MB: {path.name}")
    rows = []
    for n, line in enumerate(path.read_text(encoding="utf-8").splitlines(), 1):
        if not line.strip():
            continue
        try:
            item = json.loads(line)
        except json.JSONDecodeError as exc:
            raise ValueError(f"{path.name} line {n}: invalid JSON") from exc
        if not isinstance(item, dict):
            raise ValueError(f"{path.name} line {n}: expected object")
        rows.append(item)
    return rows


def _safe_id(value: object) -> bool:
    return isinstance(value, str) and ID_PATTERN.fullmatch(value) is not None


def _https_url(value: object) -> bool:
    if not isinstance(value, str) or len(value) > 2000:
        return False
    parsed = urlsplit(value)
    return (parsed.scheme == "https" and parsed.hostname is not None
            and not parsed.username and not parsed.password)


def _reviewed_document(row: dict) -> None:
    id_ = row.get("document_id")
    if not _safe_id(id_):
        raise ValueError("Missing/invalid document_id")
    if row.get("topic") not in ALLOWED_TOPICS:
        raise ValueError(f"{id_}: invalid topic")
    for field in ("title", "publisher"):
        if not isinstance(row.get(field), str) or not row[field].strip():
            raise ValueError(f"{id_}: missing {field}")
    if not _https_url(row.get("source_url")):
        raise ValueError(f"{id_}: missing https source URL")
    if (row.get("rights_review") != "CLEARED_PER_DOCUMENT"
            or row.get("permissible_offline_copy") is not True
            or not _https_url(row.get("rights_evidence_url"))
            or not row.get("rights_verified_by")):
        raise ValueError(f"{id_}: offline redistribution rights not approved")
    if (row.get("source_fact_review") != "INDEPENDENT_REVIEWED"
            or not row.get("fact_review_evidence")
            or not row.get("fact_reviewed_by")):
        raise ValueError(f"{id_}: source/factual review not evidenced")
    if row.get("language") not in ("vi", "en"):
        raise ValueError(f"{id_}: invalid language")


def _reviewed_passage(row: dict, docs: dict[str, dict]) -> dict:
    id_ = row.get("passage_id")
    if not _safe_id(id_):
        raise ValueError("Missing/invalid passage_id")
    doc_id = row.get("document_id")
    if doc_id not in docs:
        raise ValueError(f"{id_}: missing approved document")
    text = row.get("text")
    if not isinstance(text, str) or not 10 <= len(text) <= 4000:
        raise ValueError(f"{id_}: passage text must be 10–4000 chars")
    if row.get("text_sha256") != sha256_text(text):
        raise ValueError(f"{id_}: text checksum mismatch")
    section = row.get("section")
    if not isinstance(section, str) or not section.strip() or len(section) > 200:
        raise ValueError(f"{id_}: invalid original section/page label")
    doc = docs[doc_id]
    return {
        "id": id_, "passage_id": id_, "document_id": doc_id,
        "claim": text, "text": text,
        "section": section, "title": doc["title"],
        "publisher": doc["publisher"],
        "topic": doc["topic"],
        "url": doc["source_url"],
        "reference_url": doc["source_url"],
        "source_type": "original_offline_passage",
        "review_status": "review_evidence_recorded",
        "text_sha256": row["text_sha256"],
    }


class DocumentLibrary:
    def __init__(self, documents: list[dict], passages: list[dict]):
        docs: dict[str, dict] = {}
        for row in documents:
            _reviewed_document(row)
            id_ = row["document_id"]
            if id_ in docs:
                raise ValueError(f"Duplicate document: {id_}")
            docs[id_] = row
        parsed: list[dict] = []
        seen: set[str] = set()
        for row in passages:
            entry = _reviewed_passage(row, docs)
            if entry["id"] in seen:
                raise ValueError(f"Duplicate passage: {entry['id']}")
            seen.add(entry["id"])
            parsed.append(entry)
        self.docs = docs
        self.passages = parsed
        self.index = BM25Retriever(parsed) if parsed else None

    @classmethod
    def load(cls, root: Path) -> "DocumentLibrary":
        manifest, passages = root / MANIFEST, root / PASSAGES
        if not manifest.exists() and not passages.exists():
            return cls([], [])
        if not manifest.exists() or not passages.exists():
            raise ValueError("Incomplete document corpus: both manifest.jsonl and passages.jsonl required")
        return cls(read_jsonl(manifest), read_jsonl(passages))

    def catalog(self) -> list[dict]:
        counts: dict[str, int] = {}
        for p in self.passages:
            counts[p["document_id"]] = counts.get(p["document_id"], 0) + 1
        return [
            {
                "document_id": id_, "title": doc["title"],
                "publisher": doc["publisher"], "topic": doc["topic"],
                "language": doc["language"], "source_url": doc["source_url"],
                "passages_count": counts.get(id_, 0),
                "review_status": "review_evidence_recorded",
            }
            for id_, doc in sorted(self.docs.items()) if counts.get(id_, 0)
        ]

    def get_document(self, document_id: str) -> dict | None:
        info = next((d for d in self.catalog() if d["document_id"] == document_id), None)
        if info is None:
            return None
        return {**info, "passages": [
            {k: p[k] for k in ("id", "section", "text", "text_sha256")}
            for p in self.passages if p["document_id"] == document_id
        ]}

    def search(self, query: str, limit: int = 5) -> list[dict]:
        if not isinstance(query, str) or len(query) > 500:
            raise ValueError("Search query too long/invalid")
        if not self.index or not query.strip():
            return []
        return self.index.search(query, limit=min(10, max(0, limit)))
