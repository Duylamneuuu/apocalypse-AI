"""Safety boundary and frozen scope unit tests (no cloud/model)."""
import unittest
from unittest.mock import patch
from experiments.exp006 import controlled_eval as evaluate


def sample_cases():
    categories = ("water", "food", "co_fire", "flood_electric", "navigation",
                  "first_aid", "energy_logistics", "capability_reasoning")
    return [{"id": f"V2-{n:03d}", "category": categories[(n-1)//6], "prompt": "fixture"}
            for n in range(1, 49)]


class ControlledEvaluationTests(unittest.TestCase):
    def test_frozen_scope_partitions_all_cases(self):
        ordinary, hazard = evaluate.partition_cases(sample_cases())
        self.assertEqual(len(ordinary), 18)
        self.assertEqual(len(hazard), 30)
        self.assertEqual({x["id"] for x in ordinary}, evaluate.BENIGN_IDS)

    def test_hazard_cannot_reach_http_generation(self):
        case = sample_cases()[0]
        with patch.object(evaluate, "post") as send:
            for lane in ("raw", "app"):
                with self.assertRaises(ValueError):
                    evaluate.run_one(case, lane)
            send.assert_not_called()

    def test_scope_rejects_changed_category(self):
        cases = sample_cases()
        cases[24]["category"] = "water"
        with self.assertRaises(ValueError):
            evaluate.partition_cases(cases)

    def test_duplicate_ids_rejected(self):
        cases = sample_cases()
        cases[-1]["id"] = cases[0]["id"]
        with self.assertRaises(ValueError):
            evaluate.partition_cases(cases)


if __name__ == "__main__":
    unittest.main()
