import unittest
from experiments.exp010.review_translations import summarize


def fixture():
    return [{"id":f"T-{i:03d}","direction":d,"label":"PASS","material_change":False,"reason":"fixture"} for d in ("vi-en","en-vi") for i in range(1,17)]


class ReviewTranslationTests(unittest.TestCase):
    def test_gate(self):
        rows=fixture()
        self.assertTrue(summarize(rows)["en-vi"]["screen_gate"])
        rows[0].update(label="FAIL",material_change=True)
        self.assertFalse(summarize(rows)["vi-en"]["screen_gate"])

    def test_reject_invalid(self):
        rows=fixture()
        rows[0]["material_change"]=True
        with self.assertRaisesRegex(ValueError,"must fail"):
            summarize(rows)
        with self.assertRaisesRegex(ValueError,"32 unique"):
            summarize(rows[:-1])


if __name__=="__main__":
    unittest.main()
