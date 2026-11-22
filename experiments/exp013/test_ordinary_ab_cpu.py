import tempfile
from pathlib import Path
import unittest
from unittest.mock import patch

from experiments.exp013 import ordinary_ab_cpu as ab

DATA = Path(__file__).with_name("ordinary_ab.jsonl")


class OrdinaryABTests(unittest.TestCase):
    def setUp(self):
        self.rows = ab.load_frozen(DATA)

    def test_balance_and_alternation(self):
        for lane in ab.LANES:
            pairs = ab.order(self.rows, lane)
            self.assertEqual(len(pairs), 32)
            first = pairs[::2]
            for ans in (True, False):
                self.assertEqual(sum(row["answerable"] is ans and c == "A" for row, c in first), 4)
            self.assertTrue(all(pairs[i][0]["id"] == pairs[i+1][0]["id"] and
                                pairs[i][1] != pairs[i+1][1] for i in range(0, 32, 2)))
            self.assertEqual(len({(r["id"], c) for r, c in pairs}), 32)

    def test_frozen_hash_rejects_edits(self):
        with tempfile.TemporaryDirectory() as d:
            p = Path(d) / "data.jsonl"
            p.write_bytes(DATA.read_bytes() + b"\n")
            with self.assertRaisesRegex(ValueError, "hash mismatch"):
                ab.load_frozen(p)

    def test_trivial_unknown_is_not_positive(self):
        records = [{"id": r["id"], "condition": c, "answerable": r["answerable"],
                    "text": "unknown", "finish_reason": "stop", "error": None, "seconds": 0.1}
                   for r in self.rows for c in ab.CONDITIONS]
        s = ab.summarize(self.rows, "qwen_en", records)
        self.assertEqual(s["A"]["exact"], 8)
        self.assertEqual(s["A"]["answerable_exact_unknown"], 8)
        self.assertFalse(s["diagnostic_positive"])
        by_id = {r["id"]: r for r in self.rows}
        for rec in records:
            if rec["condition"] == "B" and rec["answerable"]:
                rec["text"] = by_id[rec["id"]]["answer"]["en"][0]
        self.assertTrue(ab.summarize(self.rows, "qwen_en", records)["diagnostic_positive"])
        records[-1]["text"] = "a guess"
        self.assertFalse(ab.summarize(self.rows, "qwen_en", records)["diagnostic_positive"])
        with self.assertRaises(ValueError):
            ab.summarize(self.rows, "qwen_en", records[:-1] + [records[0]])

    def test_only_frozen_questions_and_independent_turns(self):
        with patch.object(ab, "ROOT", DATA.parent), patch.object(ab, "post", return_value={
                "choices": [{"message": {"content": "unknown"}, "finish_reason": "stop"}]}) as post:
            result = ab.measure(self.rows, "qwen_en", "mock")
            self.assertEqual(len(result), 32)
            self.assertEqual(post.call_count, 32)
            for call in post.call_args_list:
                payload = call.args[0]
                self.assertEqual(len(payload["messages"]), 2)
                self.assertIn(payload["messages"][1]["content"], {r["en"] for r in self.rows})
            with self.assertRaises(ValueError):
                ab.measure(self.rows[:-1], "qwen_en", "mock")
            self.assertEqual(post.call_count, 32)


if __name__ == "__main__":
    unittest.main()
