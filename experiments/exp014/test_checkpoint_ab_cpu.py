from pathlib import Path
import copy
import unittest

from experiments.exp014 import checkpoint_ab_cpu as cp

DATA = Path(__file__).resolve().parents[1] / "exp013" / "ordinary_ab.jsonl"


class CheckpointABTests(unittest.TestCase):
    def setUp(self):
        self.rows = cp.ab.load_frozen(DATA)
        self.raw = {f"{model}_{lang}": [
            {"id": row["id"], "condition": c, "answerable": row["answerable"],
             "text": row["answer"][lang][0], "error": None, "finish_reason": "stop", "seconds": 0.1}
            for row in self.rows for c in cp.ab.CONDITIONS
        ] for model in cp.CHECKPOINTS for lang in cp.LANGUAGES}

    def test_matched_lanes_and_deltas(self):
        data = copy.deepcopy(self.raw)
        data["base_vi"][0]["text"] = "không biết"
        data["v2_vi"][2]["text"] = "không biết"
        scores = cp.compare(self.rows, data)
        self.assertEqual(scores["vi/A"]["base_to_v2_gains"], 1)
        self.assertEqual(scores["vi/A"]["base_to_v2_losses"], 1)
        self.assertEqual(scores["vi/A"]["identical_text"], 14)
        self.assertEqual(scores["en/B"]["base"]["exact"], 16)

    def test_reject_partial_or_duplicate(self):
        data = copy.deepcopy(self.raw)
        del data["v2_en"]
        with self.assertRaises(ValueError):
            cp.compare(self.rows, data)
        data = copy.deepcopy(self.raw)
        data["base_en"][-1] = data["base_en"][0]
        with self.assertRaises(ValueError):
            cp.compare(self.rows, data)

    def test_base_identity_is_exact(self):
        # These independent literal values are from the verified EXP-007 report.
        # Do not construct this fixture using the constants under test.
        report = {"base_source": {"repository": "Qwen/Qwen3-0.6B", "revision": "c1899de289a04d12100db370d81485cdf75e47ca",
                    "safetensors":[{"sha256":"f47f71177f32bcd101b7573ec9171e6a57f4f4d31148d38e382306f42996874b","bytes":1503300328}]},
                  "base_gguf":{"bytes":484219840,"sha256":"69c2290171811af2256b9280187092a862af6b4b12afb53b09fb405531d6267e","quantization":"Q4_K_M"}}
        self.assertEqual(len(cp.BASE_TENSOR_SHA), 64)
        self.assertEqual(len(cp.BASE_GGUF_SHA), 64)
        cp.verify_base_identity(report)
        report["base_gguf"]["sha256"] = "modified"
        with self.assertRaisesRegex(ValueError, "gguf_sha256"):
            cp.verify_base_identity(report)

    def test_same_items_and_settings(self):
        for lang in cp.LANGUAGES:
            self.assertEqual(len(cp.ab.order(self.rows, f"qwen_{lang}")), 32)
        self.assertEqual(sum(len(v) for v in self.raw.values()), 128)


if __name__ == "__main__":
    unittest.main()
