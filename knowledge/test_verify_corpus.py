"""Structural checks on synthetic, non-advisory fixtures only."""
from __future__ import annotations

import hashlib
import io
import json
from contextlib import redirect_stdout
from pathlib import Path
import tempfile
import unittest

from knowledge.test_document_library import doc, passage
from knowledge.verify_corpus import inspect_corpus, main


class CorpusPreflightTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)

    def write(self, documents, passages):
        for filename, records in (("manifest.jsonl", documents), ("passages.jsonl", passages)):
            (self.root / filename).write_text("".join(json.dumps(r) + "\n" for r in records), encoding="utf-8")

    def test_missing_and_empty_packs_exit_two(self):
        for explicit in (False, True):
            if explicit:
                self.write([], [])
            with redirect_stdout(io.StringIO()) as buffer:
                self.assertEqual(main(["--corpus-dir", str(self.root)]), 2)
            self.assertEqual(json.loads(buffer.getvalue())["status"], "EMPTY")

    def test_valid_manual_fixture_hashes_and_counts(self):
        self.write([doc(applicability_kind="REGION_SPECIFIC", applicability_regions=["NZ"])], [passage()])
        report = inspect_corpus(self.root)
        self.assertEqual(report["status"], "VALID_STRUCTURE")
        self.assertEqual(report["documents"], 1)
        self.assertEqual(report["manual_only_passages"], 1)
        self.assertEqual(report["recorded_context_eligible_passages"], 0)
        self.assertEqual(report["documents_by_language"], {"vi": 1})
        self.assertEqual(report["documents_by_publisher_region"], {"NZ": 1})
        self.assertFalse(report["rights_verified_by_tool"])
        self.assertFalse(report["content_review_verified_by_tool"])
        for filename, info in report["files"].items():
            data = (self.root / filename).read_bytes()
            self.assertEqual(info, {"bytes": len(data), "sha256": hashlib.sha256(data).hexdigest()})
        self.assertNotIn("test-fixture", json.dumps(report))

    def test_context_counts_are_separate(self):
        self.write([doc(context_use="ORDINARY_CONTEXT_REVIEWED",
                        context_rights_evidence_url="https://example.org/context-permission",
                        context_reviewed_by="test-fixture", context_review_evidence="test-fixture")], [passage()])
        result = inspect_corpus(self.root)
        self.assertEqual(result["recorded_context_eligible_passages"], 1)
        self.assertEqual(result["manual_only_passages"], 0)

    def test_incomplete_and_invalid_packs_fail(self):
        (self.root / "manifest.jsonl").write_text("", encoding="utf-8")
        self.assertEqual(inspect_corpus(self.root)["reason"], "INCOMPLETE_FILE_PAIR")
        for documents, passages in (([doc()], [passage(text_sha256="bad")]),
                                   ([doc(scope_review=None)], [passage()]),
                                   ([doc(rights_verified_by=None)], [passage()])):
            self.write(documents, passages)
            self.assertEqual(inspect_corpus(self.root)["status"], "INVALID")
        (self.root / "manifest.jsonl").write_text("{not-json private content", encoding="utf-8")
        with redirect_stdout(io.StringIO()) as buffer:
            self.assertEqual(main(["--corpus-dir", str(self.root)]), 1)
        self.assertNotIn("private content", buffer.getvalue())

    def test_orphan_document_rejected(self):
        self.write([doc()], [])
        self.assertEqual(inspect_corpus(self.root)["reason"], "DOCUMENT_WITHOUT_PASSAGE")

    def test_symlink_rejected(self):
        self.write([doc()], [passage()])
        (self.root / "manifest.jsonl").rename(self.root / "other.jsonl")
        (self.root / "manifest.jsonl").symlink_to(self.root / "other.jsonl")
        self.assertEqual(inspect_corpus(self.root)["status"], "INVALID")


if __name__ == "__main__":
    unittest.main()
