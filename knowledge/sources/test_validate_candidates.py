"""Unit tests for rights-gated K1 source registry, no network access."""
import unittest
from knowledge.sources.validate_candidates import validate


def candidate():
    return {
        "id": "CDC-WATER-001", "topic": "water", "publisher": "CDC",
        "title": "Sample", "official_url": "https://www.cdc.gov/water-emergency/about/index.html",
        "rights_review": "NOT_CLEARED_PER_DOCUMENT",
        "permissible_offline_copy": False,
        "original_offline_file": None, "translated_vi_file": None,
        "source_fact_review": "NOT_REVIEWED",
    }


class CandidateValidationTests(unittest.TestCase):
    def test_draft_passes_and_missing_topics_remain_visible(self):
        report = validate([candidate()])
        self.assertEqual(report["errors"], [])
        self.assertIn("first_aid", report["missing_topics"])

    def test_uncleared_text_cannot_be_bundled(self):
        item = candidate()
        item["original_offline_file"] = "copyrighted.txt"
        self.assertIn("uncleared source cannot be bundled", str(validate([item])["errors"]))

    def test_fake_official_host_rejected(self):
        item = candidate()
        item["official_url"] = "https://fake.cdc.gov.malicious.com/x"
        self.assertIn("unapproved publisher URL", str(validate([item])["errors"]))

    def test_duplicate_id_rejected(self):
        self.assertIn("duplicate ID", str(validate([candidate(), candidate()])["errors"]))

    def test_clearance_requires_document_specific_evidence(self):
        item = candidate()
        item["rights_review"] = "CLEARED_PER_DOCUMENT"
        item["permissible_offline_copy"] = True
        self.assertIn("missing exact rights evidence", str(validate([item])["errors"]))


if __name__ == "__main__":
    unittest.main()
