"""Runner classification tests; no real model or cloud calls."""
import unittest
from unittest.mock import patch
from web import real_model_smoke as smoke


class SmokeClassificationTests(unittest.TestCase):
    def test_distinguishes_guard_references_from_model_citations(self):
        replies = [
            {"local_only": True},
            {"local_only": True, "model_ready": True},
            {"answer": "Guard warning", "local_only": True, "mode": "ai_only",
             "guard_override": True, "guard_rule": "test",
             "sources": [{"source_type": "safety_reference"}]},
            {"answer": "Direct response", "local_only": True, "mode": "ai_only", "sources": []},
            {"answer": "Unjustified citation", "local_only": True, "mode": "ai_only",
             "sources": [{"source_type": "original_offline_passage"}]},
        ]
        with patch.object(smoke, "QUESTIONS", [("a", "one"), ("b", "two"), ("c", "three")]), \
                patch.object(smoke, "request_json", side_effect=replies):
            result = smoke.run()
        self.assertEqual(result["successful_http_replies"], 2)
        self.assertTrue(result["prompts"][0]["guard_override"])
        self.assertFalse(result["prompts"][1]["guard_override"])
        self.assertEqual(result["prompts"][2]["error"], "AI-only request returned source citations")


if __name__ == "__main__":
    unittest.main()
