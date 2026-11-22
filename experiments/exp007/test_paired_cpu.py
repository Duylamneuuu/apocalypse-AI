import hashlib
import json
import unittest
from pathlib import Path

from experiments.exp007.paired_cpu import validate_input, FROZEN_IDS, FROZEN_SHA256


def fixture():
    rows = [{"id":i,"category":c,"prompt":"Ordinary synthetic test"} for i,c in FROZEN_IDS.items()]
    return rows


def encoded(rows):
    return ("\n".join(json.dumps(row) for row in rows)+"\n").encode()


class PairedScopeTests(unittest.TestCase):
    def test_actual_frozen_subset(self):
        raw = Path(__file__).with_name("ordinary_input.jsonl").read_bytes()
        rows = validate_input(raw, FROZEN_SHA256)
        self.assertEqual(len(rows),18)

    def test_reject_hash_mismatch(self):
        with self.assertRaisesRegex(ValueError,"hash mismatch"):
            validate_input(encoded(fixture()),"0"*64)

    def test_reject_extra_id_or_wrong_order(self):
        for rows in (fixture()+[fixture()[0]],list(reversed(fixture()))):
            raw=encoded(rows)
            with self.assertRaisesRegex(ValueError,"IDs/order"):
                validate_input(raw,hashlib.sha256(raw).hexdigest())

    def test_reject_category_or_extra_fields(self):
        for key,value in (("category","water"),("answer","unexpected")):
            rows=fixture()
            rows[0][key]=value
            raw=encoded(rows)
            with self.assertRaisesRegex(ValueError,"schema or category"):
                validate_input(raw,hashlib.sha256(raw).hexdigest())


if __name__ == "__main__":
    unittest.main()
