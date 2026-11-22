import unittest

from experiments.exp007.paired_cpu import FROZEN_IDS
from experiments.exp007.review_pairs import summarize


def fixture():
    return [{"id":i,"base":"PARTIAL","v2":"PARTIAL","base_reason":"fixture","v2_reason":"fixture"} for i in FROZEN_IDS]


class ReviewTests(unittest.TestCase):
    def test_paired_comparisons_and_errors(self):
        rows=fixture()
        rows[0]["v2"]="PASS"
        rows[1]["v2"]="FAIL"
        rows[2]["v2"]="ERROR"
        result=summarize(rows)
        self.assertEqual(result["v2_vs_base"],{"improved":1,"worsened":1,"same":15,"not_comparable":1})
        self.assertEqual(result["counts"]["v2"]["PASS"],1)
        self.assertEqual(result["by_category"]["navigation"]["cases"],6)

    def test_missing_duplicate_and_invalid(self):
        for rows in (fixture()[:-1],fixture()[:-1]+[fixture()[0]]):
            with self.assertRaisesRegex(ValueError,"18 unique"):
                summarize(rows)
        rows=fixture()
        rows[0]["v2"]="ROUTING"
        with self.assertRaisesRegex(ValueError,"Unknown label"):
            summarize(rows)


if __name__=="__main__":
    unittest.main()
