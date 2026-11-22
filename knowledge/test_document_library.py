"""K1.3/K1.4: local source rights and text-integrity gates, no external network.

The short synthetic text is a TEST FIXTURE, not real medical/survival advice.
"""
from __future__ import annotations

import json
from pathlib import Path
import tempfile
import unittest

from knowledge.document_library import DocumentLibrary, sha256_text


def doc(**overrides):
    result = {
        "document_id": "TEST:DOC-1", "topic": "supplies_planning", "title": "Mock document",
        "publisher": "Synthetic test only", "source_url": "https://example.org/mock",
        "rights_review": "CLEARED_PER_DOCUMENT",
        "permissible_offline_copy": True,
        "rights_evidence_url": "https://example.org/permission",
        "rights_verified_by": "test-fixture",
        "source_fact_review": "INDEPENDENT_REVIEWED",
        "fact_review_evidence": "test-fixture-not-real-review",
        "fact_reviewed_by": "test-fixture",
        "language": "vi",
        "publisher_region": "NZ",
        "applicability_kind": "GENERAL_INFORMATION", "applicability_regions": [],
        "scope_note": "Synthetic test only; not applicable guidance.",
        "scope_review": "INDEPENDENT_REVIEWED",
        "scope_review_evidence": "test-fixture-scope-not-real-review",
        "scope_reviewed_by": "test-fixture",
        "context_use": "MANUAL_ONLY",
    }
    result.update(overrides)
    return result


def passage(text="Tài liệu giả lập dùng để thử tìm kiếm tiếng Việt offline.", **overrides):
    result = {
        "passage_id": "TEST:P-1", "document_id": "TEST:DOC-1",
        "section": "Mục thử nghiệm", "text": text,
        "text_sha256": sha256_text(text),
    }
    result.update(overrides)
    return result


class DocumentLibraryTests(unittest.TestCase):
    def test_absent_pack_is_empty_and_never_downloaded(self):
        with tempfile.TemporaryDirectory() as d:
            library = DocumentLibrary.load(Path(d))
        self.assertEqual(library.catalog(), [])
        self.assertEqual(library.search("nước"), [])

    def test_incomplete_pack_fails_closed(self):
        with tempfile.TemporaryDirectory() as d:
            (Path(d) / "manifest.jsonl").write_text(json.dumps(doc()), encoding="utf-8")
            with self.assertRaisesRegex(ValueError, "Incomplete"):
                DocumentLibrary.load(Path(d))

    def test_reviewed_fixture_indexes_original_passage(self):
        library = DocumentLibrary([doc()], [passage()])
        self.assertEqual(len(library.catalog()), 1)
        self.assertEqual(library.catalog()[0]["passages_count"], 1)
        self.assertEqual(library.catalog()[0]["context_use"], "MANUAL_ONLY")
        self.assertEqual(library.catalog()[0]["publisher_region"], "NZ")
        self.assertEqual(library.search("tieng viet offline")[0]["id"], "TEST:P-1")
        self.assertEqual(library.search_context("tieng viet offline"), [])
        self.assertEqual(library.get_document("TEST:DOC-1")["passages"][0]["section"], "Mục thử nghiệm")

    def test_missing_rights_cannot_be_queried(self):
        for changed in (
            {"rights_review": "NOT_CLEARED_PER_DOCUMENT"},
            {"permissible_offline_copy": False},
            {"rights_evidence_url": None},
            {"rights_verified_by": None},
        ):
            with self.subTest(changed=changed):
                with self.assertRaisesRegex(ValueError, "rights"):
                    DocumentLibrary([doc(**changed)], [passage()])

    def test_missing_fact_review_cannot_be_queried(self):
        for changed in (
            {"source_fact_review": "NOT_REVIEWED"},
            {"fact_review_evidence": None},
            {"fact_reviewed_by": None},
        ):
            with self.subTest(changed=changed):
                with self.assertRaisesRegex(ValueError, "source/factual"):
                    DocumentLibrary([doc(**changed)], [passage()])

    def test_scope_metadata_required_and_global_claim_rejected(self):
        for changed in (
            {"publisher_region": None},
            {"publisher_region": "GLOBAL"},
            {"scope_review": "NOT_REVIEWED"},
            {"scope_note": ""},
            {"scope_review_evidence": None},
            {"scope_reviewed_by": None},
            {"applicability_kind": "GLOBAL_CERTIFIED"},
            {"applicability_kind": "REGION_SPECIFIC", "applicability_regions": []},
            {"applicability_regions": ["NZ"]},
        ):
            with self.subTest(changed=changed), self.assertRaises(ValueError):
                DocumentLibrary([doc(**changed)], [passage()])

    def test_context_requires_explicit_separate_ordinary_review(self):
        reviewed = {"context_use":"ORDINARY_CONTEXT_REVIEWED",
                    "context_rights_evidence_url":"https://example.org/context-permission",
                    "context_review_evidence":"synthetic-context-fixture",
                    "context_reviewed_by":"test-fixture"}
        for changed in ({"context_use":None}, {"context_use":"ORDINARY_CONTEXT_REVIEWED"},
                        {**reviewed, "context_reviewed_by":None},
                        {**reviewed, "context_rights_evidence_url":"not-https"},
                        {**reviewed, "applicability_kind":"REGION_SPECIFIC", "applicability_regions":["NZ"]},
                        {"context_use":"MANUAL_ONLY", "context_reviewed_by":"fake-context"}):
            with self.subTest(changed=changed), self.assertRaisesRegex(ValueError, "context|region-specific"):
                DocumentLibrary([doc(**changed)], [passage()])
        library = DocumentLibrary([doc(**reviewed)], [passage()])
        self.assertEqual(library.search_context("tieng viet offline")[0]["id"], "TEST:P-1")

    def test_manual_region_document_is_searchable_but_never_ai_context(self):
        manual = doc(applicability_kind="REGION_SPECIFIC", applicability_regions=["NZ"])
        ctx = doc(document_id="TEST:DOC-2", context_use="ORDINARY_CONTEXT_REVIEWED",
                  context_rights_evidence_url="https://example.org/context-permission",
                  context_review_evidence="synthetic-context-fixture", context_reviewed_by="test-fixture")
        library = DocumentLibrary([manual, ctx], [
            passage("Purplebookmark là tên nhãn giả lập chỉ đọc thủ công."),
            passage("Orangebookmark là nhãn giả lập cho ngữ cảnh thông thường.",
                    passage_id="TEST:P-2", document_id="TEST:DOC-2"),
        ])
        result = library.search("purplebookmark")
        self.assertEqual(result[0]["id"], "TEST:P-1")
        self.assertEqual(result[0]["applicability_regions"], ["NZ"])
        self.assertEqual(library.search_context("purplebookmark"), [])
        self.assertEqual(library.search_context("orangebookmark")[0]["id"], "TEST:P-2")

    def test_bad_source_url_rejected(self):
        with self.assertRaisesRegex(ValueError, "https source"):
            DocumentLibrary([doc(source_url="http://example.org/mock")], [passage()])

    def test_missing_and_duplicate_documents_fail(self):
        with self.assertRaisesRegex(ValueError, "Duplicate document"):
            DocumentLibrary([doc(), doc()], [])
        with self.assertRaisesRegex(ValueError, "missing approved document"):
            DocumentLibrary([], [passage()])

    def test_passage_checksum_tampering_rejected(self):
        with self.assertRaisesRegex(ValueError, "checksum mismatch"):
            DocumentLibrary([doc()], [passage(text_sha256="0" * 64)])

    def test_duplicate_passages_rejected(self):
        with self.assertRaisesRegex(ValueError, "Duplicate passage"):
            DocumentLibrary([doc()], [passage(), passage()])

    def test_search_requires_valid_size_and_stays_offline(self):
        library = DocumentLibrary([doc()], [passage()])
        self.assertEqual(library.search("không liên quan"), [])
        self.assertEqual(library.search(""), [])
        with self.assertRaisesRegex(ValueError, "query too long"):
            library.search("x" * 501)

    def test_load_indexed_pack_from_disk(self):
        with tempfile.TemporaryDirectory() as d:
            folder = Path(d)
            (folder / "manifest.jsonl").write_text(json.dumps(doc()) + "\n", encoding="utf-8")
            (folder / "passages.jsonl").write_text(json.dumps(passage(), ensure_ascii=False) + "\n", encoding="utf-8")
            library = DocumentLibrary.load(folder)
            self.assertEqual(len(library.search("tài liệu")), 1)

    def test_unreviewed_original_never_promoted_to_model_sources(self):
        with self.assertRaises(ValueError):
            DocumentLibrary([doc()], [passage(document_id="UNKNOWN")])

if __name__ == "__main__":
    unittest.main()
