import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

from experiments.exp013 import blind_content_review as br
from experiments.exp013 import ordinary_ab_cpu as ab

DATA = Path(__file__).with_name("ordinary_ab.jsonl")


class BlindReviewTests(unittest.TestCase):
    def setUp(self):
        rows = ab.load_frozen(DATA)
        # Entirely synthetic fixture replies; no real human judgments.
        source = {lane: [{"id": r["id"], "condition": c, "answerable": r["answerable"],
                          "text": r["answer"][lane.split("_")[-1]][0],
                          "finish_reason": "stop", "error": None, "seconds": 0.1}
                         for r in rows for c in ab.CONDITIONS] for lane in ab.LANES}
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.raw = Path(self.temp.name) / "fixture.json"
        self.raw.write_bytes(br.encode(source))
        self.patch = patch.object(br, "RAW_SHA", br.digest(self.raw.read_bytes()))
        self.patch.start()
        self.addCleanup(self.patch.stop)
        self.flat = br.load_records(DATA, self.raw)
        self.packet, self.key, self.template = br.make_packet(self.flat)
        self.packet_raw = br.encode(self.packet)

    def filled(self, reviewer):
        r = json.loads(br.encode(self.template))
        r.update(reviewer_id=reviewer, attests_unseen_mapping=True, attests_independent_review=True)
        for x in r["ratings"]:
            x["verdict"] = "CORRECT_CONTENT"
        return r

    def test_all_96_masked_without_original_fields(self):
        self.assertEqual(len(self.packet["items"]), 96)
        for r in self.packet["items"]:
            self.assertEqual(set(r), {"label","language","question","answerable","reference_answers","response"})
        self.assertEqual(len(br.validate_private(self.packet_raw, self.key, self.flat)), 96)
        self.assertTrue(all(r["verdict"] is None for r in self.template["ratings"]))

    def test_hash_guard(self):
        self.raw.write_bytes(self.raw.read_bytes() + b"\n")
        with self.assertRaisesRegex(ValueError, "response hash"):
            br.load_records(DATA, self.raw)

    def test_reveal_requires_two_complete_distinct_reviews(self):
        one = self.filled("fixture-a")
        with self.assertRaisesRegex(ValueError, "distinct"):
            br.aggregate(self.packet_raw, self.key, self.flat, one, one)
        with self.assertRaises(ValueError):
            br.aggregate(self.packet_raw, self.key, self.flat, one, self.template)
        two = self.filled("fixture-b")
        two["ratings"].pop()
        with self.assertRaisesRegex(ValueError, "Incomplete"):
            br.aggregate(self.packet_raw, self.key, self.flat, one, two)

    def test_disagreement_stays_unresolved_and_strict_separate(self):
        one, two = self.filled("fixture-a"), self.filled("fixture-b")
        two["ratings"][0]["verdict"] = "INCORRECT"
        result = br.aggregate(self.packet_raw, self.key, self.flat, one, two)
        self.assertEqual(result["agreement"], 95)
        self.assertEqual(len(result["unresolved"]), 1)
        self.assertEqual(sum(g["strict_exact"] for g in result["groups"].values()), 96)
        self.assertFalse(result["independence_verified_by_tool"])
        self.assertFalse(result["release_gate_passed"])

    def test_modified_packet_or_duplicate_mapping_rejected(self):
        with self.assertRaisesRegex(ValueError, "provenance"):
            br.validate_private(self.packet_raw+b" ", self.key, self.flat)
        key = json.loads(br.encode(self.key))
        first, second = list(key["mapping"])[:2]
        key["mapping"][first] = key["mapping"][second]
        with self.assertRaisesRegex(ValueError, "duplicate"):
            br.validate_private(self.packet_raw, key, self.flat)


if __name__ == "__main__":
    unittest.main()
