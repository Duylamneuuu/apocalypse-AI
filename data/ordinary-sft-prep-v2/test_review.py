import csv
import tempfile
import unittest
from pathlib import Path

from verify_review import ROOT, check, parse


class ReviewTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.path = Path(self.temp.name)/"copy.csv"
        self.fields,self.rows = parse(ROOT/"review_queue.csv")
        self.first = next(iter(self.rows.values()))

    def tearDown(self):
        self.temp.cleanup()

    def save(self):
        with self.path.open("w",encoding="utf-8",newline="") as f:
            writer=csv.DictWriter(f,fieldnames=self.fields)
            writer.writeheader()
            writer.writerows(self.rows.values())

    def test_blank_sheet_is_pending(self):
        out=check(ROOT/"review_queue.csv")
        self.assertEqual(out["counts"]["pending"],400)
        self.assertFalse(out["training_approved"])

    def test_one_valid_review_is_counted_but_not_approved(self):
        self.first.update(reviewer_id="fixture-reviewer",correctness="PASS",naturalness="PASS",format="PASS",ambiguity="PASS",verdict="accept")
        self.save()
        r=check(self.path)
        self.assertEqual(r["counts"]["accept"],1)
        self.assertEqual(r["counts"]["pending"],399)
        self.assertFalse(r["independence_verified"])

    def test_editing_frozen_answer_is_rejected(self):
        self.first["answer"] += " changed"
        self.save()
        with self.assertRaisesRegex(ValueError,"frozen content changed"):
            check(self.path)

    def test_accepted_flagged_row_rejected(self):
        self.first.update(reviewer_id="fixture-reviewer",correctness="PASS",naturalness="FAIL",format="PASS",ambiguity="PASS",verdict="accept")
        self.save()
        with self.assertRaisesRegex(ValueError,"unresolved flags"):
            check(self.path)

    def test_missing_row_rejected(self):
        self.rows.pop(next(iter(self.rows)))
        self.save()
        with self.assertRaisesRegex(ValueError,"ID set"):
            check(self.path)

    def test_revision_requires_reason(self):
        self.first.update(reviewer_id="fixture-reviewer",correctness="PASS",naturalness="UNSURE",format="PASS",ambiguity="PASS",verdict="revise")
        self.save()
        with self.assertRaisesRegex(ValueError,"requires reason"):
            check(self.path)


if __name__ == "__main__":
    unittest.main()
