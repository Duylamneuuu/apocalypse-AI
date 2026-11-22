from pathlib import Path
import unittest
import json

from experiments.exp009.english_cpu import EN_SHA
from experiments.exp007.paired_cpu import FROZEN_SHA256, validate_input


class EnglishScopeTests(unittest.TestCase):
    def test_exact_scope_and_alignment(self):
        root=Path(__file__).parents[1]
        en=validate_input((root/"exp009/ordinary_english.jsonl").read_bytes(),EN_SHA)
        vi=validate_input((root/"exp007/ordinary_input.jsonl").read_bytes(),FROZEN_SHA256)
        self.assertEqual([(r['id'],r['category']) for r in en],[(r['id'],r['category']) for r in vi])
        self.assertTrue(all(x['prompt']!=y['prompt'] for x,y in zip(en,vi)))


if __name__=="__main__":
    unittest.main()
