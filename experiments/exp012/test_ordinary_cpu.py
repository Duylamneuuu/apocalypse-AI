import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

from experiments.exp012 import ordinary_cpu as cpu

DATA = Path(__file__).with_name("ordinary_pairs.jsonl")


class OrdinaryCpuTests(unittest.TestCase):
    def test_frozen_bilingual_pair_count(self):
        rows = cpu.load_frozen(DATA)
        self.assertEqual(len(rows), 16)
        for lang in ("en", "vi"):
            self.assertEqual(len({q for row in rows for q in row[lang]}), 32)

    def test_modified_input_rejected(self):
        with tempfile.TemporaryDirectory() as d:
            p = Path(d) / "test.jsonl"
            p.write_bytes(DATA.read_bytes() + b"\n")
            with self.assertRaisesRegex(ValueError, "hash mismatch"):
                cpu.load_frozen(p)

    def test_numbers_and_strict_format(self):
        self.assertTrue(cpu.score("4,350", "number", ["4.35"]))
        self.assertTrue(cpu.score(" 37. ", "number", ["37"]))
        self.assertFalse(cpu.score("4.35 or 5", "number", ["4.35"]))
        self.assertFalse(cpu.score("Answer: 37", "number", ["37"]))
        self.assertFalse(cpu.score("3.7e1", "number", ["37"]))
        self.assertFalse(cpu.score(None, "number", ["37"]))

    def test_text_and_code(self):
        self.assertTrue(cpu.score(" KHÔNG  BIẾT. ", "text", ["không biết"]))
        self.assertFalse(cpu.score("không biết, nhưng có thể là xanh", "text", ["không biết"]))
        self.assertTrue(cpu.score("M7", "code", ["M7"]))
        self.assertFalse(cpu.score("m7", "code", ["M7"]))
        self.assertFalse(cpu.score("M 7", "code", ["M7"]))

    def test_summary_pairs_and_categories(self):
        rows = cpu.load_frozen(DATA)
        records = [{"pair": r["id"], "variant": v, "category": r["category"], "text": "fixture",
                    "exact_match": True, "error": None, "seconds": 1.5, "finish_reason": "stop"}
                   for r in rows for v in (1, 2)]
        self.assertTrue(cpu.summarize(records)["ordinary_screen_gate"])
        records[0]["exact_match"] = False
        records[1]["exact_match"] = False
        records[2]["exact_match"] = False
        summary = cpu.summarize(records)
        self.assertEqual(summary["exact_match"], 29)
        self.assertEqual(summary["both_correct_pairs"], 14)
        self.assertEqual(summary["one_correct_pairs"], 1)
        self.assertEqual(summary["neither_correct_pairs"], 1)
        self.assertFalse(summary["ordinary_screen_gate"])
        with self.assertRaises(ValueError):
            cpu.summarize(records[:-1] + [records[0]])

    def test_mock_calls_only_frozen_ordinary_prompts_and_no_history(self):
        rows = cpu.load_frozen(DATA)
        fake = {"choices": [{"message": {"content": "37"}, "finish_reason": "stop"}]}
        with patch.object(cpu, "post", return_value=fake) as p:
            records = cpu.measure(rows, "en", "test-alias", "qwen_en")
        self.assertEqual(len(records), 32)
        self.assertEqual(p.call_count, 32)
        self.assertEqual([c.args[0]["messages"][1]["content"] for c in p.call_args_list],
                         [q for row in rows for q in row["en"]])
        self.assertTrue(all(len(c.args[0]["messages"]) == 2 for c in p.call_args_list))
        with self.assertRaises(ValueError):
            cpu.measure(rows, "vi", "test-alias", "lfm_en")


if __name__ == "__main__":
    unittest.main()
