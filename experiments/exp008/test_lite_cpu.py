import hashlib
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

from experiments.exp008 import lite_cpu
from experiments.exp007 import paired_cpu


class LiteTests(unittest.TestCase):
    def test_exact_frozen_scope(self):
        path=Path(__file__).parents[1]/"exp007"/"ordinary_input.jsonl"
        self.assertEqual(lite_cpu.FROZEN_SHA,paired_cpu.FROZEN_SHA256)
        self.assertEqual(len(paired_cpu.validate_input(path.read_bytes(),lite_cpu.FROZEN_SHA)),18)

    def test_candidate_requires_size_magic_and_hash(self):
        with tempfile.TemporaryDirectory() as directory:
            p=Path(directory)/"test.gguf"
            p.write_bytes(b"GGUFtest")
            with self.assertRaisesRegex(ValueError,"size"):
                lite_cpu.verify_candidate(p)
            # Sparse file avoids allocating a model in test; stub size threshold
            # for exact tiny fixtures without downloading real weights.
            with patch.object(Path,"stat") as stat:
                stat.return_value.st_size=100_000_000
                with self.assertRaisesRegex(ValueError,"hash"):
                    lite_cpu.verify_candidate(p)
                correct=lite_cpu.verify_candidate(p,hashlib.sha256(b"GGUFtest").hexdigest())
                self.assertEqual(correct["revision"],lite_cpu.LFM_REV)
                p.write_bytes(b"TEST")
                with self.assertRaisesRegex(ValueError,"Not a GGUF"):
                    lite_cpu.verify_candidate(p)

    def test_output_stats_no_assumed_tokens(self):
        self.assertEqual(lite_cpu.output_stats([{"text":"abc","error":None,"usage":{"completion_tokens":4}}])["completion_tokens"],4)
        self.assertIsNone(lite_cpu.output_stats([{"text":"abc","error":None}])["completion_tokens"])


if __name__=="__main__":
    unittest.main()
