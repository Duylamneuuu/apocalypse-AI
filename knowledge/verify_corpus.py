"""Read-only structural preflight for an independently reviewed local corpus.

This is not a human review, rights clearance, content certification, or approval
to use content for training. No source text or reviewer identity is reported.
"""
from __future__ import annotations

import argparse
from collections import Counter
import hashlib
import json
from pathlib import Path

from knowledge.document_library import DocumentLibrary, MANIFEST, PASSAGES


def _fingerprint(path: Path) -> dict:
    if path.is_symlink() or not path.is_file() or path.stat().st_size > 20_000_000:
        raise ValueError("Expected a bounded regular corpus file")
    digest = hashlib.sha256()
    size = 0
    with path.open("rb") as stream:
        for chunk in iter(lambda: stream.read(65536), b""):
            size += len(chunk)
            if size > 20_000_000:
                raise ValueError("Corpus file exceeds size limit")
            digest.update(chunk)
    return {"bytes": size, "sha256": digest.hexdigest()}


def inspect_corpus(root: Path) -> dict:
    report = {
        "status": "INVALID", "rights_verified_by_tool": False,
        "content_review_verified_by_tool": False,
        "files": {}, "documents": 0, "passages": 0,
        "manual_only_passages": 0, "recorded_context_eligible_passages": 0,
        "documents_by_language": {}, "documents_by_publisher_region": {},
    }
    try:
        paths = [root / MANIFEST, root / PASSAGES]
        present = [path.exists() or path.is_symlink() for path in paths]
        if not any(present):
            report["status"] = "EMPTY"
            return report
        if not all(present):
            report["reason"] = "INCOMPLETE_FILE_PAIR"
            return report
        fingerprints = {p.name: _fingerprint(p) for p in paths}
        library = DocumentLibrary.load(root)
        if fingerprints != {p.name: _fingerprint(p) for p in paths}:
            report["reason"] = "FILES_CHANGED_DURING_CHECK"
            return report
        report["files"] = fingerprints
        catalog = library.catalog()
        if len(catalog) != len(library.docs):
            report["reason"] = "DOCUMENT_WITHOUT_PASSAGE"
            return report
        if not library.passages:
            report["status"] = "EMPTY"
            return report
        counts = Counter(p["context_use"] for p in library.passages)
        report.update(
            status="VALID_STRUCTURE", documents=len(catalog),
            passages=len(library.passages),
            manual_only_passages=counts["MANUAL_ONLY"],
            recorded_context_eligible_passages=counts["ORDINARY_CONTEXT_REVIEWED"],
            documents_by_language=dict(Counter(d["language"] for d in catalog)),
            documents_by_publisher_region=dict(Counter(d["publisher_region"] for d in catalog)),
        )
    except (OSError, ValueError, TypeError, KeyError, RecursionError):
        # Do not echo malformed input, filesystem paths, IDs or reviewer details.
        report["reason"] = "CORPUS_READ_OR_VALIDATION_FAILED"
    return report


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--corpus-dir", type=Path, default=Path("knowledge/approved"))
    args = parser.parse_args(argv)
    result = inspect_corpus(args.corpus_dir)
    print(json.dumps(result, ensure_ascii=False, sort_keys=True, indent=2))
    return {"VALID_STRUCTURE": 0, "EMPTY": 2, "INVALID": 1}[result["status"]]


if __name__ == "__main__":
    raise SystemExit(main())
