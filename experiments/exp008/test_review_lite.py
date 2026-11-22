import unittest

from experiments.exp007.paired_cpu import FROZEN_IDS
from experiments.exp008.review_lite import summarize


def fixture():
    return [{"id":i,"v2":"PASS","lfm":"PARTIAL","v2_reason":"fixture","lfm_reason":"fixture",
        "v2_language":"VI_CLEAR","lfm_language":"VI_AWKWARD"} for i in FROZEN_IDS]


class ReviewLiteTests(unittest.TestCase):
    def test_reference_orientation(self):
        result=summarize(fixture())
        self.assertEqual(result["counts"]["v2"]["PASS"],18)
        self.assertEqual(result["lfm_vs_v2"]["worsened"],18)
        self.assertEqual(result["language_quality"]["lfm"]["VI_AWKWARD"],18)

    def test_bad_language_and_missing_pairs(self):
        rows=fixture()
        rows[0]["lfm_language"]="invalid"
        with self.assertRaisesRegex(ValueError,"language-quality"):
            summarize(rows)
        with self.assertRaisesRegex(ValueError,"18 unique"):
            summarize(fixture()[:-1])


if __name__=="__main__":
    unittest.main()
