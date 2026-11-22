import unittest
from model.compare_checkpoints import compare


def fixtures():
    old = [{"id": f"TEST_{i}", "prompt": f"Question {i}", "baseline": {"text": f"Base {i}"}, "lora": {"text": "old"}} for i in range(20)]
    labels = [{"id": x["id"], "baseline_score": 1, "lora_score": 0} for x in old]
    new = [{"id": x["id"], "prompt": x["prompt"], "before": {"text": x["baseline"]["text"]}, "after": {"text": "new"}} for x in old]
    reviews = [{"id": x["id"], "baseline_score": 1, "v2_score": 2} for x in old]
    return ({"samples": old}, {"cases": labels}, {"dev_results": new}, {"rows": reviews})


class CompareCheckpointTests(unittest.TestCase):
    def test_identical_baseline_and_ordinal_scores(self):
        result = compare(*fixtures())
        self.assertEqual(result["same_prompt_and_base_response"], 20)
        self.assertEqual(result["means"], {"base": 1, "lora_v1": 0, "lora_v2": 2})
        self.assertEqual(result["v2_vs_v1"]["improved"], 20)
        self.assertEqual(result["v2_vs_base"]["improved"], 20)
        self.assertEqual(result["counts"], {"base": [0, 20, 0], "lora_v1": [20, 0, 0], "lora_v2": [0, 0, 20]})

    def test_comparators_are_not_interchangeable(self):
        args = list(fixtures())
        args[1]["cases"][0]["lora_score"] = 2
        args[3]["rows"][1]["v2_score"] = 0
        result = compare(*args)
        self.assertEqual(result["v2_vs_base"], {"improved": 19, "worsened": 1, "same": 0})
        self.assertEqual(result["v2_vs_v1"], {"improved": 18, "worsened": 0, "same": 2})

    def test_refuses_duplicate_review_ids(self):
        args = list(fixtures())
        args[3]["rows"].append(args[3]["rows"][0])
        with self.assertRaisesRegex(ValueError, "Duplicate case ID"):
            compare(*args)

    def test_refuses_changed_base_outputs(self):
        args = list(fixtures())
        args[2]["dev_results"][0]["before"]["text"] = "CHANGED"
        with self.assertRaisesRegex(ValueError, "Base outputs differ"):
            compare(*args)

    def test_refuses_different_prompt(self):
        args = list(fixtures())
        args[2]["dev_results"][0]["prompt"] = "DIFFERENT"
        with self.assertRaisesRegex(ValueError, "Prompts differ"):
            compare(*args)

    def test_refuses_inconsistent_scores(self):
        args = list(fixtures())
        args[3]["rows"][3]["baseline_score"] = 0
        with self.assertRaisesRegex(ValueError, "reviews disagree"):
            compare(*args)


if __name__ == "__main__":
    unittest.main()
